"""D4 analysis: from results.csv files to the report's numbers.

    python -m dop.analysis runs/full_classeval runs/full_livesql > report.md

Standard library only. The unit of analysis is the task: a run's score is
averaged over seeds within (topology, cap, task) first, so every task
counts once and seeds measure noise rather than adding sample size.

Per benchmark, task stratum (all, and each difficulty) and cap:
  - mean score per topology, with a 95% bootstrap CI over tasks;
  - mean tokens spent, and the share of runs that halted;
  - each topology minus Single on the same tasks: the mean paired
    difference, its bootstrap CI, and a two-sided sign-flip permutation
    p-value (exact up to 20 tasks), Holm-corrected across the three
    comparisons within each cap;
  - a cost-vs-correctness frontier: (mean tokens spent, mean score) per
    topology and cap, and whether each point is Pareto-dominated.
Plus saturation: tasks on which every topology scores >= 0.95 or <= 0.05
at every cap carry no comparison and are listed, so the reader can see
how much of the suite discriminates.

Only status "ok" runs count; others are reported as a count to re-run.

--power adds a PROJECTION, labelled as such: from the observed spread of
paired per-task differences, the number of tasks a paired comparison
would need to detect a true difference of 0.05 or 0.10 with 80% power
at alpha 0.05 (normal approximation, n = ((z_.975 + z_.8) * sd / delta)^2).
It is a planning estimate from pilot variance, not a result.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import math
import random
import statistics as st
import sys
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

BASELINE = "single"
ORDER = ["single", "best_of_n", "supervisor_worker", "debate"]
SEED = 691  # bootstrap and permutation draws are reproducible
N_BOOT = 10_000
N_PERM = 20_000  # Monte Carlo draws when exact enumeration is too large


# -- loading -----------------------------------------------------------------


def load(paths: Iterable[Path]) -> tuple[list[dict], int]:
    """Rows of every results.csv under `paths` (files or run dirs)."""
    rows, skipped = [], 0
    for p in paths:
        f = p / "results.csv" if p.is_dir() else p
        with f.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["status"] != "ok" or r["score"] == "":
                    skipped += 1
                    continue
                r["benchmark"] = r["task_id"].split("/", 1)[0]
                r["cap"] = int(r["cap"])
                r["score"] = float(r["score"])
                r["spent"] = float(r["spent"] or 0)
                r["halted"] = r["halted"] == "True"
                rows.append(r)
    return rows, skipped


def per_task(rows: Sequence[dict]) -> dict[tuple, dict[str, float]]:
    """(benchmark, topology, cap, task) -> seed-averaged score, spent,
    halted share and seed count."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["benchmark"], r["topology"], r["cap"], r["task_id"])].append(r)
    return {
        k: {
            "score": st.mean(r["score"] for r in g),
            "spent": st.mean(r["spent"] for r in g),
            "halted": st.mean(r["halted"] for r in g),
            "seeds": len(g),
            "category": g[0]["task_category"],
        }
        for k, g in groups.items()
    }


# -- statistics --------------------------------------------------------------


def bootstrap_ci(xs: Sequence[float], rng: random.Random) -> tuple[float, float]:
    """95% percentile bootstrap CI of the mean."""
    if len(xs) < 2:
        return (float("nan"), float("nan"))
    n = len(xs)
    means = sorted(sum(rng.choices(xs, k=n)) / n for _ in range(N_BOOT))
    return means[int(0.025 * N_BOOT)], means[int(0.975 * N_BOOT) - 1]


def sign_flip_p(diffs: Sequence[float], rng: random.Random) -> float:
    """Two-sided p-value of a paired sign-flip permutation test on the
    mean difference: exact for up to 20 pairs, Monte Carlo beyond."""
    d = [x for x in diffs if x != 0]
    if not d:
        return 1.0
    observed = abs(sum(d))
    if len(d) <= 20:
        hits = total = 0
        for signs in itertools.product((1, -1), repeat=len(d)):
            total += 1
            hits += (
                abs(sum(s * x for s, x in zip(signs, d, strict=True)))
                >= observed - 1e-12
            )
        return hits / total
    hits = sum(
        abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= observed - 1e-12
        for _ in range(N_PERM)
    )
    return (hits + 1) / (N_PERM + 1)


def holm(ps: Sequence[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, in the input order."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj = [0.0] * len(ps)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


# -- tables ------------------------------------------------------------------


@dataclass
class Cell:
    topology: str
    cap: int
    n_tasks: int
    seeds: float
    score: float
    ci: tuple[float, float]
    spent: float
    halted: float
    diff: float | None = None
    diff_ci: tuple[float, float] | None = None
    p: float | None = None
    p_holm: float | None = None
    dominated: bool = False


def analyze(
    tasks: dict[tuple, dict], benchmark: str, category: str | None = None
) -> list[Cell]:
    rng = random.Random(SEED)
    sel = {
        k: v
        for k, v in tasks.items()
        if k[0] == benchmark and (category is None or v["category"] == category)
    }
    topologies = sorted({k[1] for k in sel}, key=_order)
    caps = sorted({k[2] for k in sel})
    cells: list[Cell] = []
    for cap in caps:
        by_topo = {
            t: {k[3]: v for k, v in sel.items() if k[1] == t and k[2] == cap}
            for t in topologies
        }
        row: list[Cell] = []
        for t in topologies:
            vals = list(by_topo[t].values())
            if not vals:
                continue
            scores = [v["score"] for v in vals]
            row.append(
                Cell(
                    t,
                    cap,
                    len(vals),
                    st.mean(v["seeds"] for v in vals),
                    st.mean(scores),
                    bootstrap_ci(scores, rng),
                    st.mean(v["spent"] for v in vals),
                    st.mean(v["halted"] for v in vals),
                )
            )
        base = by_topo.get(BASELINE, {})
        compared = [c for c in row if c.topology != BASELINE and base]
        for c in compared:
            common = sorted(set(base) & set(by_topo[c.topology]))
            diffs = [by_topo[c.topology][k]["score"] - base[k]["score"] for k in common]
            if diffs:
                c.diff = st.mean(diffs)
                c.diff_ci = bootstrap_ci(diffs, rng)
                c.p = sign_flip_p(diffs, rng)
        for c, adj in zip(
            [c for c in compared if c.p is not None],
            holm([c.p for c in compared if c.p is not None]),
            strict=True,
        ):
            c.p_holm = adj
        cells += row
    for c in cells:  # Pareto: another point no costlier and no worse, one strictly
        c.dominated = any(
            o is not c
            and o.spent <= c.spent
            and o.score >= c.score
            and (o.spent < c.spent or o.score > c.score)
            for o in cells
        )
    return cells


def saturated(tasks: dict[tuple, dict], benchmark: str) -> tuple[list[str], int]:
    by_task: dict[str, list[float]] = defaultdict(list)
    for k, v in tasks.items():
        if k[0] == benchmark:
            by_task[k[3]].append(v["score"])
    flat = sorted(t for t, s in by_task.items() if min(s) >= 0.95 or max(s) <= 0.05)
    return flat, len(by_task)


# -- report ------------------------------------------------------------------


def _order(t: str) -> tuple[int, str]:
    return (ORDER.index(t) if t in ORDER else len(ORDER), t)


def _ci(ci: tuple[float, float] | None) -> str:
    if ci is None or ci[0] != ci[0]:  # nan: fewer than 2 tasks
        return "[n/a]"
    return f"[{ci[0]:.2f}, {ci[1]:.2f}]"


def report(rows: Sequence[dict], skipped: int) -> str:
    tasks = per_task(rows)
    out = ["# Results", ""]
    if skipped:
        out += [
            f"{skipped} runs not ok (error or incomplete) are excluded; re-run them.",
            "",
        ]
    for bench in sorted({k[0] for k in tasks}):
        cats = sorted({v["category"] for k, v in tasks.items() if k[0] == bench})
        flat, n = saturated(tasks, bench)
        out += [f"## {bench}", ""]
        out += [
            f"{n} tasks; {len(flat)} saturated (every topology >= 0.95 or <= 0.05 "
            f"at every cap): {', '.join(flat) or 'none'}.",
            "",
        ]
        for cat in [None, *cats]:
            cells = analyze(tasks, bench, cat)
            if not cells:
                continue
            out += [f"### {'All tasks' if cat is None else cat}", ""]
            out += [
                "| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] "
                "| p (Holm) | Tokens spent | Halted | Frontier |",
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
            for c in cells:
                vs = "" if c.diff is None else f"{c.diff:+.3f} {_ci(c.diff_ci)}"
                p = "" if c.p_holm is None else f"{c.p_holm:.3f}"
                out.append(
                    f"| {c.cap:,} | {c.topology} | {c.n_tasks} | {c.seeds:g} "
                    f"| {c.score:.3f} {_ci(c.ci)} | {vs} | {p} | {c.spent:,.0f} "
                    f"| {c.halted:.0%} | {'dominated' if c.dominated else 'yes'} |"
                )
            out.append("")
    return "\n".join(out)


Z_ALPHA = 1.959964  # two-sided 0.05
Z_POWER = 0.841621  # 80% power


def power_table(rows: Sequence[dict]) -> str:
    tasks = per_task(rows)
    out = [
        "## Projection: tasks needed to detect a difference (not a result)",
        "",
        "From the spread (SD) of each topology's per-task score difference to "
        "Single in these runs; n = ((1.96 + 0.84) x SD / delta)^2.",
        "",
        "| Benchmark | Cap | Topology | Tasks observed | SD of difference "
        "| n for delta 0.10 | n for delta 0.05 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for bench in sorted({k[0] for k in tasks}):
        for cap in sorted({k[2] for k in tasks if k[0] == bench}):
            base = {k[3]: v for k, v in tasks.items()
                    if k[:3] == (bench, BASELINE, cap)}  # fmt: skip
            for t in sorted({k[1] for k in tasks if k[0] == bench}, key=_order):
                if t == BASELINE:
                    continue
                other = {k[3]: v for k, v in tasks.items() if k[:3] == (bench, t, cap)}
                common = sorted(set(base) & set(other))
                if len(common) < 3:
                    continue
                sd = st.stdev(other[k]["score"] - base[k]["score"] for k in common)
                need = [
                    math.ceil(((Z_ALPHA + Z_POWER) * sd / d) ** 2) for d in (0.10, 0.05)
                ]
                out.append(
                    f"| {bench} | {cap:,} | {t} | {len(common)} | {sd:.3f} "
                    f"| {need[0]} | {need[1]} |"
                )
    return "\n".join(out) + "\n"


def frontier_csv(rows: Sequence[dict], dest: Path) -> None:
    tasks = per_task(rows)
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["benchmark", "topology", "cap", "tasks", "mean_spent",
                    "mean_score", "ci_low", "ci_high", "dominated"])  # fmt: skip
        for bench in sorted({k[0] for k in tasks}):
            for c in analyze(tasks, bench):
                w.writerow([bench, c.topology, c.cap, c.n_tasks, round(c.spent),
                            round(c.score, 4), round(c.ci[0], 4), round(c.ci[1], 4),
                            c.dominated])  # fmt: skip


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="python -m dop.analysis",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("paths", nargs="+", type=Path, help="run dirs or results.csv files")
    p.add_argument("--frontier", type=Path, help="also write the frontier points here")
    p.add_argument(
        "--power",
        action="store_true",
        help="append the tasks-needed projection (labelled as one)",
    )
    a = p.parse_args(argv)
    rows, skipped = load(a.paths)
    if not rows:
        print("no ok runs found", file=sys.stderr)
        return 1
    print(report(rows, skipped))
    if a.power:
        print(power_table(rows))
    if a.frontier:
        frontier_csv(rows, a.frontier)
    return 0


if __name__ == "__main__":
    sys.exit(main())
