"""D4 statistics, on hand-checkable inputs."""

import csv
import random

import pytest

from dop.analysis import (
    analyze,
    bootstrap_ci,
    holm,
    load,
    per_task,
    report,
    saturated,
    sign_flip_p,
)


def test_holm_matches_hand_computation():
    # sorted 0.01, 0.02, 0.04 -> x3, x2, x1 = 0.03, 0.04, 0.04 (monotone)
    assert holm([0.04, 0.01, 0.02]) == pytest.approx([0.04, 0.03, 0.04])
    assert holm([0.5, 0.9]) == pytest.approx([1.0, 1.0])


def test_sign_flip_is_exact_for_small_samples():
    # all 4 differences positive: only the all-plus and all-minus sign
    # patterns are as extreme, 2 of 16
    assert sign_flip_p([1, 2, 3, 4], random.Random(0)) == pytest.approx(2 / 16)
    assert sign_flip_p([0, 0, 0], random.Random(0)) == 1.0
    assert sign_flip_p([1, -1], random.Random(0)) == 1.0


def test_sign_flip_monte_carlo_beyond_20():
    p = sign_flip_p([1.0] * 30, random.Random(0))
    assert p < 0.001


def test_bootstrap_ci_brackets_the_mean():
    xs = [0.0, 0.5, 1.0, 0.25, 0.75] * 4
    lo, hi = bootstrap_ci(xs, random.Random(0))
    assert lo < sum(xs) / len(xs) < hi
    assert (
        bootstrap_ci([1.0], random.Random(0))[0]
        != bootstrap_ci([1.0], random.Random(0))[0]
    )  # nan


def write_results(path, rows):
    fields = ["run_id", "status", "topology", "task_id", "task_category", "cap",
              "seed", "score", "spent", "halted"]  # fmt: skip
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({f: r.get(f, "") for f in fields})


def make_rows():
    rows = []
    for task, base in [("b/1", 0.2), ("b/2", 0.4), ("b/3", 0.6), ("b/4", 1.0)]:
        for seed in (0, 1):
            for topo, bump, spent in [("single", 0.0, 100), ("debate", 0.1, 300)]:
                score = min(1.0, base + bump) if task != "b/4" else 1.0
                rows.append(dict(run_id=f"{topo}{task}{seed}", status="ok",
                                 topology=topo, task_id=task, task_category="easy",
                                 cap=1000, seed=seed, score=score + 0.01 * seed,
                                 spent=spent, halted="False"))  # fmt: skip
    rows.append(dict(run_id="x", status="error", topology="single", task_id="b/1",
                     task_category="easy", cap=1000, seed=2, score="", spent=""))  # fmt: skip
    return rows


def test_tasks_count_once_and_seeds_are_averaged(tmp_path):
    write_results(tmp_path / "results.csv", make_rows())
    rows, skipped = load([tmp_path])
    assert skipped == 1
    tasks = per_task(rows)
    assert tasks[("b", "single", 1000, "b/1")]["score"] == pytest.approx(0.205)
    assert tasks[("b", "single", 1000, "b/1")]["seeds"] == 2


def test_paired_difference_frontier_and_saturation(tmp_path):
    write_results(tmp_path / "results.csv", make_rows())
    rows, _ = load([tmp_path])
    tasks = per_task(rows)
    cells = {c.topology: c for c in analyze(tasks, "b")}
    # debate is +0.1 on three tasks and +0 on the capped one
    assert cells["debate"].diff == pytest.approx(0.075)
    assert cells["debate"].p == pytest.approx(2 / 8)  # 3 nonzero, all positive
    assert cells["single"].diff is None
    # debate scores higher but costs more: neither dominates the other
    assert not cells["debate"].dominated and not cells["single"].dominated
    flat, n = saturated(tasks, "b")
    assert (flat, n) == (["b/4"], 4)
    md = report(rows, 1)
    assert "1 runs not ok" in md and "| debate |" in md


def test_power_projection_is_labelled_and_sized(tmp_path):
    from dop.analysis import power_table

    write_results(tmp_path / "results.csv", make_rows())
    rows, _ = load([tmp_path])
    md = power_table(rows)
    assert "Projection" in md and "not a result" in md
    # differences 0.1, 0.1, 0.1, 0: sd 0.05 -> n(0.10) = ceil((2.8*0.05/0.1)^2) = 2
    assert "| b | 1,000 | debate | 4 | 0.050 | 2 | 8 |" in md
