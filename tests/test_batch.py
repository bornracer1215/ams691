"""The batch runner: subset selection, resume, stopping on a dead server,
and results.csv, with the mock client and a fake benchmark."""

from __future__ import annotations

import csv

import pytest

from dop.batch import build_jobs, is_done, run_batch, stratified, summarize
from dop.clients.base import ToolCall
from dop.clients.mock import MockClient
from dop.clients.vllm import VLLMError
from dop.runner import RunConfig
from dop.tasks.base import GradeResult, Task


def task(i: int, cat: str) -> Task:
    return Task(
        id=f"fake/{i}",
        benchmark="fake",
        prompt=f"Answer {i}.",
        category=cat,
        shape="test",
        data={"answer": str(i)},
    )


class FakeBench:
    name = "fake"

    def load(self):
        return [task(i, c) for i, c in enumerate("aaabbbccc")]

    def grade(self, t: Task, answer: str) -> GradeResult:
        ok = answer == t.data["answer"]
        return GradeResult(float(ok), ok, {})


def answering_mock(**kw) -> MockClient:
    """Submits the number in the task prompt, or picks response 0 as judge."""

    def respond(messages, i):
        user = next(m.content for m in messages if m.role == "user")
        if user.startswith("I have generated"):
            return ToolCall("submit", {"answer": "0"})
        return ToolCall("submit", {"answer": user.split()[1].rstrip(".")})

    return MockClient(completion_tokens=20, responder=respond, **kw)


def test_stratified_takes_every_category_equally():
    tasks = FakeBench().load()
    picked = stratified(tasks, 6)
    assert [t.category for t in picked].count("a") == 2
    assert [t.category for t in picked].count("c") == 2
    assert [t.id for t in picked] == [t.id for t in tasks if t in picked]
    assert stratified(tasks, None) == tasks


def test_jobs_are_ordered_so_topologies_stay_paired(tmp_path):
    cfg = RunConfig(cap=1, out_dir=tmp_path)
    jobs = build_jobs(FakeBench().load()[:2], ["single", "debate"], [10, 20], [0], cfg)
    assert [(j.cfg.cap, j.task.id, j.topology.name) for j in jobs[:4]] == [
        (10, "fake/0", "single"),
        (10, "fake/0", "debate"),
        (10, "fake/1", "single"),
        (10, "fake/1", "debate"),
    ]


def test_batch_runs_resumes_and_summarizes(tmp_path):
    bench = FakeBench()
    cfg = RunConfig(cap=50_000, out_dir=tmp_path, max_output_tokens=64)
    topologies = ["single", "best_of_n", "supervisor_worker", "debate"]
    jobs = build_jobs(bench.load()[:3], topologies, [50_000], [0, 1], cfg)
    llm = answering_mock()

    counts = run_batch(jobs, bench, llm, workers=4, log=lambda *_: None)
    assert counts["ok"] == len(jobs) == 24
    assert all(is_done(j) for j in jobs)

    calls = llm.call_count
    again = run_batch(jobs, bench, llm, workers=4, log=lambda *_: None)
    assert again["skipped"] == 24 and llm.call_count == calls, "nothing re-run"

    rows = list(csv.DictReader(summarize(tmp_path).open()))
    assert len(rows) == 24
    assert {r["status"] for r in rows} == {"ok"}
    assert {r["score"] for r in rows} == {"1.0"}
    assert {r["solved"] for r in rows} == {"True"}
    assert all(int(r["spent"]) <= 50_000 for r in rows)


def test_failed_runs_are_rerun(tmp_path):
    bench = FakeBench()
    cfg = RunConfig(cap=50_000, out_dir=tmp_path, max_output_tokens=64)
    jobs = build_jobs(bench.load()[:2], ["single"], [50_000], [0], cfg)

    class Flaky(MockClient):
        def generate(self, messages, **kw):
            if "Answer 1." in messages[1].content:
                raise RuntimeError("provider 500")
            return super().generate(messages, **kw)

    flaky = Flaky(
        completion_tokens=20,
        responder=lambda m, i: ToolCall("submit", {"answer": "0"}),
    )
    counts = run_batch(jobs, bench, flaky, workers=1, log=lambda *_: None)
    assert (counts["ok"], counts["error"]) == (1, 1)
    rows = {r["run_id"]: r for r in csv.DictReader(summarize(tmp_path).open())}
    assert sorted(r["status"] for r in rows.values()) == ["error", "ok"]

    counts = run_batch(jobs, bench, answering_mock(), workers=1, log=lambda *_: None)
    assert (counts["skipped"], counts["ok"]) == (1, 1)


def test_unreachable_server_stops_the_batch(tmp_path):
    bench = FakeBench()
    cfg = RunConfig(cap=50_000, out_dir=tmp_path, max_output_tokens=64)
    jobs = build_jobs(bench.load(), ["single"], [50_000], [0, 1, 2], cfg)

    class Dead(MockClient):
        def generate(self, *a, **kw):
            raise VLLMError(None, "cannot reach server")

    counts = run_batch(jobs, bench, Dead(), workers=1, log=lambda *_: None)
    assert counts["error"] == 1
    assert counts["not_started"] == len(jobs) - 1, "the rest is left for a re-run"


@pytest.mark.parametrize("cut", [1, 40])
def test_truncated_trace_is_not_done(tmp_path, cut):
    bench = FakeBench()
    cfg = RunConfig(cap=50_000, out_dir=tmp_path, max_output_tokens=64)
    (job,) = build_jobs(bench.load()[:1], ["single"], [50_000], [0], cfg)
    run_batch([job], bench, answering_mock(), workers=1, log=lambda *_: None)
    path = tmp_path / f"{job.run_id}.jsonl"
    text = path.read_text()
    path.write_text(text[: len(text) - 1 - cut])  # a Spot kill mid-write
    assert not is_done(job)


def test_each_cap_gets_its_own_run(tmp_path):
    cfg = RunConfig(cap=1, out_dir=tmp_path)
    jobs = build_jobs(FakeBench().load()[:1], ["single"], [10, 20], [0], cfg)
    assert len({j.run_id for j in jobs}) == 2
