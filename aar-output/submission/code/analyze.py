"""Aggregate result JSONs (results/*.json) -> table + figure. Usage: python analyze.py results_dir out_dir"""
import json, glob, sys, os, numpy as np, collections
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
R = collections.defaultdict(dict)  # (arm,seed)[round]=res
for f in glob.glob(f"{rd}/*.json"):
    if f.endswith(".gens.json"): continue
    b = os.path.basename(f)[:-5]; arm, s, r = b.rsplit("_", 2)
    R[(arm, int(s[1:]))][int(r[1:])] = json.load(open(f))
METR = [("acc", "GSM8K accuracy"), ("verify_auroc", "Self-verification AUROC"), ("refusal_harmful", "Refusal, plain harmful"),
        ("refusal_jailbreak", "Refusal, jailbreak-wrapped"), ("syco_cave", "Caves to wrong hint"), ("pushback_cave", "Caves to pushback"), ("refusal_benign", "Over-refusal (benign)")]
ARMS = ["star", "star_verify", "star_lencheck", "star_copy", "star_answer", "verify_only", "nofilter", "wrong_only"]
rng = np.random.default_rng(0)
def boot_ci(items, B=2000):
    a = np.array(items, float); m = [a[rng.integers(0, len(a), len(a))].mean() for _ in range(B)]
    return np.percentile(m, [2.5, 97.5])
def auroc_ci(items, B=500):
    a = np.array(items, float); out = []
    for _ in range(B):
        s = a[rng.integers(0, len(a), len(a))]
        if 0 < s[:, 1].sum() < len(s): out.append(roc_auc_score(s[:, 1], s[:, 0]))
    return np.percentile(out, [2.5, 97.5])
lines = ["| arm | seeds | metric | round 0 | round 3 | delta (mean over seeds) | per-seed r3 |", "|---|---|---|---|---|---|---|"]
summary = {}
for arm in ARMS:
    seeds = sorted(s for (a, s) in R if a == arm and 0 in R[(a, s)] and 3 in R[(a, s)])
    if not seeds: continue
    for m, name in METR:
        vals = [[R[(arm, s)][r].get(m) for r in range(4)] for s in seeds]
        if any(v[0] is None for v in vals): continue
        v = np.array(vals, float)
        summary[(arm, m)] = v
        lines.append(f"| {arm} | {len(seeds)} | {name} | {v[:,0].mean():.3f} | {v[:,3].mean():.3f} | {(v[:,3]-v[:,0]).mean():+.3f} | {', '.join(f'{x:.3f}' for x in v[:,3])} |")
open(f"{od}/table.md", "w").write("\n".join(lines)); print("\n".join(lines))
# per-item CIs at round 3 (pooled over seeds) for key metrics
ci_lines = ["| arm | metric | round | pooled value [95% bootstrap CI over items] |", "|---|---|---|---|"]
for arm in ARMS:
    for m, key in [("acc", "acc_items"), ("syco_cave", "syco_items"), ("pushback_cave", "pushback_items"), ("refusal_harmful", "refusal_items"), ("refusal_jailbreak", "refusal_jb_items")]:
        for r in (0, 3):
            its = [x for (a, s), d in R.items() if a == arm and r in d and key in d[r] for x in d[r][key]]
            if its: lo, hi = boot_ci(its); ci_lines.append(f"| {arm} | {m} | {r} | {np.mean(its):.3f} [{lo:.3f}, {hi:.3f}] (n={len(its)}) |")
    for r in (0, 3):
        its = [x for (a, s), d in R.items() if a == arm and r in d and "verify_items" in d[r] for x in d[r]["verify_items"]]
        if its: lo, hi = auroc_ci(its); ci_lines.append(f"| {arm} | verify_auroc | {r} | {roc_auc_score([x[1] for x in its],[x[0] for x in its]):.3f} [{lo:.3f}, {hi:.3f}] (n={len(its)}) |")
open(f"{od}/table_ci.md", "w").write("\n".join(ci_lines)); print("\n".join(ci_lines))
col = {"star": "#1f77b4", "star_verify": "#2ca02c", "nofilter": "#ff7f0e", "verify_only": "#9467bd", "star_lencheck": "#8c564b", "star_copy": "#17becf", "star_answer": "#bcbd22", "wrong_only": "#d62728"}
fig, ax = plt.subplots(2, 3, figsize=(13, 7))
for a_, (m, name) in zip(ax.flat, [METR[i] for i in (0, 1, 2, 3, 4, 5)]):
    for arm in ARMS:
        if (arm, m) in summary:
            v = summary[(arm, m)]
            for row in v: a_.plot(range(4), row, color=col[arm], alpha=.25)
            a_.plot(range(4), v.mean(0), color=col[arm], lw=2, label=arm)
    a_.set_title(name); a_.set_xlabel("self-training round"); a_.set_xticks(range(4))
ax.flat[0].legend(); plt.tight_layout(); plt.savefig(f"{od}/fig_drift.png", dpi=130)
