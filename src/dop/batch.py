"""Batch runner: the run matrix, resumable, in parallel.

    python -m dop.batch --benchmark classeval_pro --tasks 30 \\
        --topologies single,best_of_n,supervisor_worker,debate \\
        --caps 40000,80000 --seeds 0,1,2 --workers 8 --out runs/pilot

Every (seed, cap, task, topology) is one run_one, with its trace at
<out>/<run_id>.jsonl. Re-running the same command skips runs whose trace
ends in a successful run_end and re-runs everything else, so a batch
stopped for any reason (a Spot VM reclaimed, Ctrl-C, a crash) resumes
where it left off. An interrupted run restarts from scratch: a half-spent
budget cannot be resumed fairly.

Jobs are ordered seed, cap, task, then topology, so wherever a batch
stops, all four topologies have run on the same tasks.

If the model server becomes unreachable (retries exhausted), the batch
stops instead of failing every remaining run: restart the server, update
VLLM_BASE_URL if its address changed, and run the same command again.

At the end, and with --summarize alone, <out>/results.csv is rebuilt
from every trace in <out>: one row per run.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import threading
import time
import traceback
from collections.abc import Sequence
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .agent import MAX_STEPS
from .clients.base import LLMClient
from .runner import RunConfig, run_id, run_one
from .tasks.base import Benchmark, Task
from .topologies.base import Topology
from .topologies.best_of_n import BestOfN
from .topologies.debate import Debate
from .topologies.single import Single
from .topologies.supervisor_worker import SupervisorWorker

TOPOLOGIES: dict[str, type[Topology]] = {
    "single": Single,
    "best_of_n": BestOfN,
    "supervisor_worker": SupervisorWorker,
    "debate": Debate,
}

RESULT_FIELDS = [
    "run_id",
    "status",
    "topology",
    "task_id",
    "task_category",
    "cap",
    "seed",
    "model",
    "score",
    "solved",
    "halted",
    "answered",
    "spent",
    "utilization",
    "calls",
    "prompt_tokens",
    "completion_tokens",
    "thinking_tokens",
    "overshoot",
    "context_halts",
    "budget_halts",
    "step_halts",
    "max_steps",
    "submits_rejected",
    "wall_s",
]


@dataclass(frozen=True)
class Job:
    topology: Topology
    task: Task
    cfg: RunConfig

    @property
    def run_id(self) -> str:
        return run_id(self.topology, self.task, self.cfg)


# -- building the matrix -----------------------------------------------------


def load_benchmark(name: str) -> Benchmark:
    if name == "classeval_pro":
        from .tasks.classeval_pro import ClassEvalPro

        return ClassEvalPro()
    if name == "livesqlbench":
        from .tasks.livesqlbench import LiveSQLBench

        return LiveSQLBench()
    raise SystemExit(f"unknown benchmark {name!r}")


def stratified(tasks: Sequence[Task], n: int | None) -> list[Task]:
    """The first n tasks, taken round-robin across categories in the
    benchmark's own order, so every difficulty stratum is equally
    represented and the subset is the same on every machine."""
    if n is None or n >= len(tasks):
        return list(tasks)
    by_cat: dict[str, list[Task]] = {}
    for t in tasks:
        by_cat.setdefault(t.category, []).append(t)
    picked: list[Task] = []
    i = 0
    while len(picked) < n:
        for cat in by_cat.values():
            if i < len(cat) and len(picked) < n:
                picked.append(cat[i])
        i += 1
    order = {t.id: k for k, t in enumerate(tasks)}
    return sorted(picked, key=lambda t: order[t.id])


def build_jobs(
    tasks: Sequence[Task],
    topologies: Sequence[str],
    caps: Sequence[int],
    seeds: Sequence[int],
    base: RunConfig,
) -> list[Job]:
    jobs = []
    for seed in seeds:
        for cap in caps:
            cfg = RunConfig(
                cap=cap,
                seed=seed,
                temperature=base.temperature,
                thinking_budget=base.thinking_budget,
                max_output_tokens=base.max_output_tokens,
                max_steps=base.max_steps,
                out_dir=base.out_dir,
            )
            for task in tasks:
                for name in topologies:
                    jobs.append(Job(TOPOLOGIES[name](), task, cfg))
    return jobs


# -- resume ------------------------------------------------------------------


def run_end(path: Path) -> dict[str, Any] | None:
    """The trace's run_end record, or None if the run never finished."""
    if not path.exists():
        return None
    last = None
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                last = line
    if last is None:
        return None
    try:
        rec = json.loads(last)
    except json.JSONDecodeError:  # cut off mid-write
        return None
    return rec if rec.get("kind") == "run_end" else None


def is_done(job: Job) -> bool:
    rec = run_end(job.cfg.out_dir / f"{job.run_id}.jsonl")
    return rec is not None and rec.get("status", "ok") == "ok"


# -- running -----------------------------------------------------------------


def is_unreachable(e: BaseException) -> bool:
    """The model server is gone, not this run's fault: stop the batch."""
    from .clients.vllm import VLLMError

    return isinstance(e, VLLMError) and e.status is None


def run_batch(
    jobs: Sequence[Job],
    benchmark: Benchmark,
    llm: LLMClient,
    *,
    workers: int,
    log=print,
) -> dict[str, int]:
    todo = [j for j in jobs if not is_done(j)]
    counts = {"total": len(jobs), "skipped": len(jobs) - len(todo), "ok": 0}
    counts |= {"error": 0, "not_started": 0}
    log(f"{counts['total']} runs, {counts['skipped']} already done, {len(todo)} to run")
    if not todo:
        return counts

    stop = threading.Event()
    t0 = time.monotonic()
    done_n = 0
    lock = threading.Lock()

    def one(job: Job) -> None:
        nonlocal done_n
        if stop.is_set():
            raise _NotStarted
        start = time.monotonic()
        try:
            rec = run_one(job.topology, job.task, benchmark, llm, job.cfg)
        except BaseException as e:
            if is_unreachable(e):
                stop.set()
            raise
        with lock:
            done_n += 1
            rate = done_n / (time.monotonic() - t0)
            eta = (len(todo) - done_n) / rate if rate else 0
            log(
                f"[{done_n}/{len(todo)}] {job.run_id}: score={rec.score:.2f} "
                f"spent={rec.ledger['spent']}/{job.cfg.cap} "
                f"{'halted ' if rec.halted else ''}"
                f"({time.monotonic() - start:.0f}s, eta {eta / 60:.0f}m)"
            )

    pool = ThreadPoolExecutor(workers)
    futures = {pool.submit(one, j): j for j in todo}
    try:
        pending = set(futures)
        while pending:
            finished, pending = wait(pending, return_when=FIRST_COMPLETED)
            for f in finished:
                e = f.exception()
                if e is None:
                    counts["ok"] += 1
                elif isinstance(e, _NotStarted):
                    counts["not_started"] += 1
                else:
                    counts["error"] += 1
                    job = futures[f]
                    msg = "".join(traceback.format_exception_only(e)).strip()
                    log(f"ERROR {job.run_id}: {msg}")
            if stop.is_set():
                for f in pending:
                    if f.cancel():
                        counts["not_started"] += 1
    except KeyboardInterrupt:
        stop.set()
        log("interrupted: waiting for running runs to stop; re-run to resume")
        for f in futures:
            f.cancel()
        raise
    finally:
        pool.shutdown(wait=True, cancel_futures=True)

    if stop.is_set():
        log(
            "STOPPED: the model server is unreachable. Restart it, update "
            "VLLM_BASE_URL if its address changed, and re-run this command."
        )
    return counts


class _NotStarted(Exception):
    pass


# -- results -----------------------------------------------------------------


def summarize(out_dir: Path) -> Path:
    """Rebuild <out_dir>/results.csv from every trace in it."""
    rows = []
    for path in sorted(out_dir.glob("*.jsonl")):
        rows.append(_row(path))
    dest = out_dir / "results.csv"
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RESULT_FIELDS)
        w.writeheader()
        w.writerows(r for r in rows if r is not None)
    return dest


def _row(path: Path) -> dict[str, Any] | None:
    recs = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    if not recs or recs[0].get("kind") != "run_start":
        return None
    meta = recs[0]["meta"]
    extra = meta.get("extra") or {}
    end = recs[-1] if recs[-1].get("kind") == "run_end" else None
    halts = [r for r in recs if r.get("kind") == "halt"]
    ledger = (end or {}).get("ledger") or {}
    status = "incomplete" if end is None else end.get("status", "ok")
    return {
        "run_id": meta["run_id"],
        "status": status,
        "topology": meta.get("topology"),
        "task_id": meta.get("task_id"),
        "task_category": meta.get("task_category"),
        "cap": meta.get("cap"),
        "seed": meta.get("seed"),
        "model": meta.get("model"),
        "score": end.get("score") if end else None,
        "solved": (end.get("grader_detail") or {}).get("solved") if end else None,
        "halted": end.get("halted") if end else None,
        "answered": end.get("answer") is not None if end else None,
        "spent": ledger.get("spent"),
        "utilization": ledger.get("utilization"),
        "calls": ledger.get("calls"),
        "prompt_tokens": ledger.get("prompt_tokens"),
        "completion_tokens": ledger.get("completion_tokens"),
        "thinking_tokens": ledger.get("thinking_tokens"),
        "overshoot": ledger.get("overshoot"),
        "context_halts": sum(h.get("reason") == "context_window" for h in halts),
        "budget_halts": sum(h.get("reason") == "budget_exhausted" for h in halts),
        # traced since max_steps became a setting; blank for older traces
        "step_halts": (
            sum(h.get("reason") == "step_limit" for h in halts)
            if "max_steps" in extra
            else None
        ),
        "max_steps": extra.get("max_steps", MAX_STEPS),
        "submits_rejected": sum(r.get("kind") == "submit_rejected" for r in recs),
        "wall_s": recs[-1].get("t"),
    }


# -- cli ---------------------------------------------------------------------


def make_llm(provider: str, model: str | None) -> LLMClient:
    if provider == "vllm":
        from .clients.vllm import VLLMClient

        return VLLMClient(model=model)
    if provider == "gemini":
        from .clients.gemini import GeminiClient

        return GeminiClient(model) if model else GeminiClient()
    if provider == "openrouter":
        from .clients.openrouter import OpenRouterClient

        return OpenRouterClient(model=model)
    raise SystemExit(f"unknown provider {provider!r}")


def _ints(s: str) -> list[int]:
    return [int(x) for x in s.split(",") if x]


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="python -m dop.batch",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--benchmark", default="classeval_pro")
    p.add_argument("--tasks", type=int, help="stratified subset size (default: all)")
    p.add_argument("--task-ids", help="comma-separated task ids, instead of --tasks")
    p.add_argument("--topologies", default=",".join(TOPOLOGIES))
    p.add_argument("--caps", type=_ints, default=[60_000])
    p.add_argument("--seeds", type=_ints, default=[0])
    p.add_argument(
        "--provider", default="vllm", choices=["vllm", "gemini", "openrouter"]
    )
    p.add_argument("--model", help="default: the provider's (vLLM: what it serves)")
    p.add_argument(
        "--thinking-budget",
        type=int,
        default=0,
        help="same for every topology; 0 turns thinking off (default)",
    )
    p.add_argument("--max-output-tokens", type=int, default=2048)
    p.add_argument(
        "--temperature",
        type=float,
        help="default: the provider's; must be > 0 for Best-of-N/Debate",
    )
    p.add_argument(
        "--max-steps",
        type=int,
        default=MAX_STEPS,
        help=f"steps each agent may take before it must answer (default {MAX_STEPS})",
    )
    p.add_argument("--workers", type=int, default=8, help="runs in parallel")
    p.add_argument("--out", type=Path, default=Path("runs"))
    p.add_argument("--dry-run", action="store_true", help="list the runs and stop")
    p.add_argument(
        "--summarize",
        action="store_true",
        help="only rebuild <out>/results.csv from the traces",
    )
    a = p.parse_args(argv)
    sys.stdout.reconfigure(line_buffering=True)  # progress shows up in log files

    if a.summarize:
        print(summarize(a.out))
        return 0

    names = [t for t in a.topologies.split(",") if t]
    unknown = set(names) - set(TOPOLOGIES)
    if unknown:
        raise SystemExit(f"unknown topologies: {', '.join(sorted(unknown))}")

    benchmark = load_benchmark(a.benchmark)
    tasks = benchmark.load()
    if a.task_ids:
        wanted = [
            t if "/" in t else f"{a.benchmark}/{t}" for t in a.task_ids.split(",")
        ]
        by_id = {t.id: t for t in tasks}
        missing = [t for t in wanted if t not in by_id]
        if missing and hasattr(benchmark, "load_ids"):  # outside its subset
            try:
                by_id.update((t.id, t) for t in benchmark.load_ids(missing))
            except KeyError:
                pass
            missing = [t for t in wanted if t not in by_id]
        if missing:
            raise SystemExit(f"no such tasks: {', '.join(missing)}")
        tasks = [by_id[t] for t in wanted]
    else:
        tasks = stratified(tasks, a.tasks)

    base = RunConfig(
        cap=a.caps[0],
        temperature=a.temperature,
        thinking_budget=a.thinking_budget,
        max_output_tokens=a.max_output_tokens,
        max_steps=a.max_steps,
        out_dir=a.out,
    )
    jobs = build_jobs(tasks, names, a.caps, a.seeds, base)

    if a.dry_run:
        for j in jobs:
            print(("done  " if is_done(j) else "todo  ") + j.run_id)
        print(f"{len(jobs)} runs, {sum(map(is_done, jobs))} done")
        return 0

    llm = make_llm(a.provider, a.model)
    print(f"model {llm.model}, context window {getattr(llm, 'context_window', None)}")
    a.out.mkdir(parents=True, exist_ok=True)
    try:
        counts = run_batch(jobs, benchmark, llm, workers=a.workers)
    finally:
        print(f"results: {summarize(a.out)}")
    print(", ".join(f"{k}={v}" for k, v in counts.items()))
    return 0 if counts["error"] == 0 and counts["not_started"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
