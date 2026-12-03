"""DeepSeek (runs/pilot-deepseek-classeval) vs Qwen on pilot2's 6 tasks.

Qwen's runs come from three folders: pilot2 (30k/60k/120k, all four
topologies), c300k (Debate and Supervisor-Worker at 300k, 30 tasks, of
which these 6 are used) and pilot2-300k (Single and Best-of-N at 300k),
if present. Run from the repo root; rewrites compare_pilot2.md (tables
only)."""

import csv
import statistics as st
from pathlib import Path

SIX = {f"classeval_pro/{t}" for t in (0, 4, 15, 21, 31, 46)}


def load(*dirs):
    rows = {}
    for d in dirs:
        path = Path(d) / "results.csv"
        if not path.exists():
            continue
        for r in csv.DictReader(open(path)):
            if r["status"] == "ok" and r["task_id"] in SIX:
                rows[(r["topology"], r["task_id"], int(r["cap"]))] = r
    return rows


q = load("runs/pilot2", "runs/c300k", "runs/pilot2-300k")
d = load("runs/pilot-deepseek-classeval")
keys = sorted(set(q) & set(d))
missing = sorted(set(d) - set(q))
topos = ["single", "best_of_n", "supervisor_worker", "debate"]
caps = sorted({k[2] for k in keys})
tasks = sorted({k[1] for k in keys}, key=lambda t: int(t.split("/")[1]))
cat = {k[1]: q[k]["task_category"] for k in keys}
f = float
out = []
P = out.append
P("# DeepSeek V4.1 Flash vs Qwen3.5-9B on ClassEval (pilot2 setup)\n")
P(
    f"Same {len(tasks)} tasks, caps, seed 0, thinking off, 2048-token replies; {len(keys)} matched runs per model."
)
if missing:
    gaps = sorted({f"{t} @ {c // 1000}k" for t, _, c in missing})
    P(f"Not yet run for Qwen, so left out: {len(missing)} runs ({', '.join(gaps)}).\n")
P(
    "Qwen: runs/pilot2, runs/c300k (Debate and Supervisor-Worker @ 300k) and "
    "runs/pilot2-300k (Single and Best-of-N @ 300k), on vLLM. "
    "DeepSeek: deepseek/deepseek-v4.1-flash via OpenRouter, pinned to DeepInfra fp8. "
    "Temperature is each provider's default.\n"
)
P("## Mean score by topology and cap\n")
P(
    "| Cap | Topology | Qwen | DeepSeek | Δ | Qwen tokens | DeepSeek tokens | Qwen halted | DeepSeek halted |"
)
P("|---|---|---|---|---|---|---|---|---|")
for c in caps:
    for t in topos:
        ks = [k for k in keys if k[0] == t and k[2] == c]
        if not ks:
            P(f"| {c // 1000}k | {t} | – | – | | | | | |")
            continue
        qs, ds = [f(q[k]["score"]) for k in ks], [f(d[k]["score"]) for k in ks]
        qt, dt = (
            st.mean(int(q[k]["spent"]) for k in ks),
            st.mean(int(d[k]["spent"]) for k in ks),
        )
        qh, dh = (
            sum(q[k]["halted"] == "True" for k in ks),
            sum(d[k]["halted"] == "True" for k in ks),
        )
        P(
            f"| {c // 1000}k | {t} | {st.mean(qs):.2f} | {st.mean(ds):.2f} | {st.mean(ds) - st.mean(qs):+.2f} | {qt:,.0f} | {dt:,.0f} | {qh}/{len(ks)} | {dh}/{len(ks)} |"
        )
# by task and overall: only caps where every topology is in, so no
# topology weighs more than another
full = [c for c in caps if all((t, tk, c) in q for t in topos for tk in tasks)]
balanced = [k for k in keys if k[2] in full]
P(
    f"\n## Mean score by task (all topologies; caps {', '.join(f'{c // 1000}k' for c in full)})\n"
)
P("| Task | Size | Qwen | DeepSeek | Qwen solved | DeepSeek solved |")
P("|---|---|---|---|---|---|")
for tk in tasks:
    ks = [k for k in balanced if k[1] == tk]
    P(
        f"| {tk.split('/')[1]} | {cat[tk]} | {st.mean(f(q[k]['score']) for k in ks):.2f} | {st.mean(f(d[k]['score']) for k in ks):.2f} | {sum(q[k]['solved'] == 'True' for k in ks)}/{len(ks)} | {sum(d[k]['solved'] == 'True' for k in ks)}/{len(ks)} |"
    )
P(f"\n## Overall (caps {', '.join(f'{c // 1000}k' for c in full)})\n")
for name, R in (("Qwen3.5-9B", q), ("DeepSeek V4.1 Flash", d)):
    rs = [R[k] for k in balanced]
    P(
        f"- **{name}**: mean score {st.mean(f(r['score']) for r in rs):.3f}, fully solved {sum(r['solved'] == 'True' for r in rs)}/{len(rs)}, "
        f"mean tokens {st.mean(int(r['spent']) for r in rs):,.0f}, calls {st.mean(int(r['calls']) for r in rs):.1f}, "
        f"completion share {sum(int(r['completion_tokens']) for r in rs) / sum(int(r['spent']) for r in rs):.0%}, "
        f"overshoot {sum(int(r['overshoot']) for r in rs)}, context halts {sum(int(r['context_halts']) for r in rs)}"
    )
open("runs/pilot-deepseek-classeval/compare_pilot2.md", "w").write(
    "\n".join(out) + "\n"
)
print("\n".join(out))
