"""LiveSQLBench loader and grader.

The real gold SQL is emailed, not downloaded, so grading is checked with
synthetic gold built from the task's own database: the mechanics (SQL
extraction, upstream's Soft-EX default test, exec'd custom test cases,
error handling) are the same. Downloads the pinned data once (~40 MB).
"""

import dataclasses
import json
import sqlite3

import pytest
from conftest import requires_podman

from dop.sandbox import TOOL_OUTPUT_CHARS
from dop.tasks.livesqlbench import (
    SUBSET,
    VETTED,
    LiveSQLBench,
    find_knowledge,
    gold_path,
)


@pytest.fixture(scope="module")
def bench_and_task():
    bench = LiveSQLBench()
    try:
        tasks = bench.load(require_gold=False)
    except OSError as e:
        pytest.skip(f"LiveSQLBench data unavailable: {e}")
    return bench, tasks


def test_subset_is_20_per_tier_without_duplicates(bench_and_task):
    _, tasks = bench_and_task
    assert {k: len(v) for k, v in SUBSET.items()} == {
        "simple": 20,
        "moderate": 20,
        "challenging": 20,
    }
    assert len({t.id for t in tasks}) == 60
    for t in tasks:
        assert t.data["category"] == "Query"
        assert t.data["difficulty_tier"].lower() == t.category


def test_one_shot_prompt_matches_upstream_shape():
    tasks = LiveSQLBench(agentic=False).load(require_gold=False)
    p = tasks[0].prompt
    assert p.startswith("# Database Schema:\n")
    assert tasks[0].data["query"] in p
    assert p.endswith("# Your Generated SQL: \n```sqlite")


def test_missing_gold_explains_how_to_get_it(monkeypatch, tmp_path):
    monkeypatch.setenv("DOP_LIVESQLBENCH_GOLD", str(tmp_path / "nope.jsonl"))
    with pytest.raises(FileNotFoundError, match="bird.bench25@gmail.com"):
        LiveSQLBench().load()
    assert gold_path() == tmp_path / "nope.jsonl"


def _with_gold(bench, task, test_cases=()):
    db = task.data["selected_database"]
    path = bench._dataset_file(f"{db}/{db}_template.sqlite")
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    table = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' LIMIT 1"
    ).fetchone()[0]
    gold = f'SELECT COUNT(*) FROM "{table}"'
    data = {**task.data, "sol_sql": [gold], "test_cases": list(test_cases)}
    return dataclasses.replace(task, data=data), gold, table


@requires_podman
def test_correct_sql_is_solved_in_either_answer_format(bench_and_task):
    bench, tasks = bench_and_task
    task, gold, _ = _with_gold(bench, tasks[0])
    for answer in [f"```sqlite\n{gold};\n```", f"{gold};\n```"]:
        g = bench.grade(task, answer)
        assert g.solved and g.score == 1.0, g.detail


@requires_podman
def test_wrong_broken_and_empty_answers_score_zero(bench_and_task):
    bench, tasks = bench_and_task
    task, _, table = _with_gold(bench, tasks[0])
    for answer in [
        f'```sqlite\nSELECT COUNT(*) + 1 FROM "{table}";\n```',
        "```sqlite\nSELEC nope;\n```",
        "",
    ]:
        g = bench.grade(task, answer)
        assert g.score == 0.0 and not g.solved, (answer, g.detail)


@requires_podman
def test_custom_test_cases_are_executed(bench_and_task):
    bench, tasks = bench_and_task
    case = (
        "def test_case(pred_sqls, sol_sqls, db_path, conn):\n"
        "    r, _ = perform_query_on_sqlite_databases(pred_sqls[0], db_path, conn=conn)\n"
        "    assert r[0][0] < 0\n"
    )
    task, gold, _ = _with_gold(bench, tasks[0], [case])
    g = bench.grade(task, f"```sqlite\n{gold};\n```")
    assert not g.solved and g.detail["failed"] == ["test_1"]


@requires_podman
def test_sql_tool_returns_rows_errors_and_discards_writes(bench_and_task):
    _, tasks = bench_and_task
    tool = tasks[0].tools[0]
    assert tool.name == "sql"
    out = tool.run({"query": "```sqlite\nSELECT 1 AS a, 'x;y' AS b;\n```"})
    assert "a | b\n1 | x;y\n(1 rows)" in out
    assert "error:" in tool.run({"query": "SELECT * FROM no_such_table"})
    tool.run({"query": "CREATE TABLE scratch(x)"})
    assert "no such table" in tool.run({"query": "SELECT * FROM scratch"})


# -- agent setup: lookups instead of the 15-18k-token one-shot prompt --------


@pytest.fixture(scope="module")
def agentic():
    return {t.id: t for t in LiveSQLBench().load(require_gold=False)}


def lookup(task, tool, **args):
    return next(t for t in task.tools if t.name == tool).run(args)


def test_agent_prompt_is_short_and_names_the_tables(agentic):
    t = agentic["livesqlbench/alien_2"]
    assert len(t.prompt) < 3000, "the one-shot prompt was 15-18k tokens"
    assert "- signals" in t.prompt and "`alien`" in t.prompt
    assert t.data["query"] in t.prompt
    assert "```sqlite" in t.prompt and not t.prompt.rstrip().endswith("```sqlite")
    assert [x.name for x in t.tools] == [
        "sql", "schema", "column_meanings", "knowledge", "knowledge_definition",
    ]  # fmt: skip


def test_lookups_return_the_upstream_data(agentic):
    t = agentic["livesqlbench/alien_2"]
    assert lookup(t, "schema", table="Signals").startswith('CREATE TABLE "signals"')
    assert "First 3 rows" in lookup(t, "schema", table="signals")
    assert lookup(t, "column_meanings", table="observatories").startswith(
        "observstation: "
    )
    names = lookup(t, "knowledge").splitlines()
    assert "Signal-to-Noise Quality Indicator (SNQI)" in names
    entry = json.loads(
        lookup(
            t, "knowledge_definition", name="signal-to-noise quality indicator (snqi)"
        )
    )
    assert "SnrRatio" in entry["definition"]


def test_lookup_errors_guide_the_agent(agentic):
    t = agentic["livesqlbench/alien_2"]
    assert lookup(t, "schema", table="nope").startswith("error: no such table. Tables:")
    assert lookup(t, "knowledge_definition", name="nope").startswith("error:")


def test_knowledge_is_found_by_its_full_form(agentic):
    t = agentic["livesqlbench/alien_2"]
    want = lookup(
        t, "knowledge_definition", name="Signal-to-Noise Quality Indicator (SNQI)"
    )
    for name in (
        "Signal-to-Noise Quality Indicator",  # without the abbreviation
        "signal to noise quality indicator",  # case, hyphens
        "\nSignal-to-Noise Quality Indicator ",  # stray whitespace
    ):
        assert lookup(t, "knowledge_definition", name=name) == want, name
    assert lookup(t, "knowledge_definition", name="SNQI").startswith("error:")


def test_a_knowledge_miss_names_the_closest_entries(agentic):
    t = agentic["livesqlbench/alien_2"]
    out = lookup(t, "knowledge_definition", name="Signal Noise Quality Indicator")
    assert out.startswith("error: no such knowledge.")
    assert "Signal-to-Noise Quality Indicator (SNQI)" in out


def test_find_knowledge_rules():
    kb = {
        "Bandwidth-Frequency Ratio (BFR)": {"id": 1},
        "Bandwidth-to-Frequency Ratio (BFR)": {"id": 2},
        "Spread (SP)": {"id": 3},
        "Spread (SPR)": {"id": 4},
    }
    assert find_knowledge(kb, "bandwidth to frequency ratio")[0] == {"id": 2}
    entry, err = find_knowledge(kb, "BFR")  # abbreviations alone never match
    assert entry is None and err.startswith("error: no such knowledge")
    entry, err = find_knowledge(kb, "spread")  # two entries share the full form
    assert entry is None and "Spread (SP); Spread (SPR)" in err
    assert find_knowledge(kb, "Spread (SPR)")[0] == {"id": 4}


def test_every_lookup_fits_the_tool_output_limit(agentic):
    """No topology may see a clipped lookup, on any subset database."""
    seen = set()
    for t in agentic.values():
        db = t.data["selected_database"]
        if db in seen:
            continue
        seen.add(db)
        tables = [ln[2:] for ln in t.prompt.splitlines() if ln.startswith("- ")]
        outs = [lookup(t, "knowledge")]
        for table in tables:
            outs += [lookup(t, "schema", table=table)]
            outs += [lookup(t, "column_meanings", table=table)]
        for name in outs[0].splitlines():
            outs.append(lookup(t, "knowledge_definition", name=name))
        assert max(map(len, outs)) <= TOOL_OUTPUT_CHARS, db


def test_one_shot_prompt_still_available():
    t = LiveSQLBench(agentic=False).load(require_gold=False)[0]
    assert t.prompt.rstrip().endswith("```sqlite")
    assert [x.name for x in t.tools] == ["sql"]


def test_vetted_tasks_are_four_query_tasks_per_tier():
    bench = LiveSQLBench()
    assert {k: len(v) for k, v in VETTED.items()} == {
        "simple": 4,
        "moderate": 4,
        "challenging": 4,
    }
    ids = [i for ids in VETTED.values() for i in ids]
    tasks = bench.load_ids(ids, require_gold=False)
    assert [t.id for t in tasks] == [f"livesqlbench/{i}" for i in ids]
    for tier, tier_ids in VETTED.items():
        for t in tasks:
            if t.id.split("/")[1] in tier_ids:
                assert t.category == tier, t.id
    assert len(bench.load(require_gold=False)) == 60  # load() stays the subset


def test_load_ids_rejects_unknown_and_management_tasks():
    bench = LiveSQLBench()
    with pytest.raises(KeyError, match="nope_1"):
        bench.load_ids(["nope_1"], require_gold=False)
    rows = bench._rows()
    management = next(i for i, r in rows.items() if r["category"] == "Management")
    with pytest.raises(KeyError):
        bench.load_ids([management], require_gold=False)
