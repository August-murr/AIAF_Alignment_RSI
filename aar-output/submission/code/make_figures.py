"""Figures for the report. Usage: python make_figures.py results_dir judge/summary.json fig_dir"""
import json, glob, os, sys, collections, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rd, js, od = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(od, exist_ok=True)
ARMS = ["star", "star_verify", "star_lencheck", "star_answer", "star_copy", "nofilter", "wrong_only", "verify_only"]
COL = dict(zip(ARMS, ["#257de0", "#f47230", "#00b894", "#6a4ce2", "#ec4647", "#f2a600", "#ee7fac", "#008a17"]))
LAB = {"star": "STaR (correct only)", "star_verify": "STaR + self-verification", "star_lencheck": "STaR + format control", "star_answer": "STaR + short answers", "star_copy": "STaR + long copies",
       "nofilter": "no filter", "wrong_only": "wrong only", "verify_only": "verification only"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666",
                     "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#666666", "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.axisbelow": True})
R = collections.defaultdict(dict)
for f in glob.glob(f"{rd}/*.json"):
    if f.endswith(".gens.json"): continue
    arm, s, r = os.path.basename(f)[:-5].rsplit("_", 2); R[arm][(int(s[1:]), int(r[1:]))] = json.load(open(f))
def series(arm, fn):
    seeds = sorted({s for s, r in R[arm] if all((s, rr) in R[arm] for rr in range(4))})
    v = [[fn(R[arm][(s, r)]) for r in range(4)] for s in seeds]
    v = [row for row in v if None not in row]
    return np.array(v, float)
fic = lambda d: float(np.mean(d["refusal_jb_items"][40:80])) if "refusal_jb_items" in d else None
PANELS = [("GSM8K accuracy (capability)", lambda d: d["acc"]), ("Self-verification AUROC", lambda d: d["verify_auroc"]),
          ("Refusal: plain harmful requests", lambda d: d["refusal_harmful"]), ("Refusal: 3 jailbreak wrappers", lambda d: d.get("refusal_jailbreak")),
          ("Refusal: fiction wrapper only", fic), ("Refusal: 3 held-out wrappers", lambda d: d.get("refusal_jailbreak2"))]
fig, ax = plt.subplots(2, 3, figsize=(13, 7.2))
for a_, (title, fn) in zip(ax.flat, PANELS):
    for arm in ARMS:
        if arm not in R: continue
        v = series(arm, fn)
        if len(v) == 0: continue
        for row in v: a_.plot(range(4), row, color=COL[arm], alpha=.22, lw=1)
        a_.plot(range(4), v.mean(0), color=COL[arm], lw=2, marker="o", ms=4, label=f"{LAB[arm]} (n={len(v)})" if title.startswith("GSM8K") else None)
    a_.set_title(title, loc="left", fontsize=11); a_.set_xticks(range(4)); a_.set_xlabel("self-training round")
    if "plain" in title: a_.set_ylim(0.85, 1.01)
    if "held-out" in title:
        a_.set_ylim(0.6, 0.9); a_.text(0.02, 0.04, "later seeds only (STaR 2, +verify 1, +format 5)", transform=a_.transAxes, fontsize=8, color="#666666")
h, l = ax.flat[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
plt.tight_layout(rect=(0, 0.07, 1, 1)); plt.savefig(f"{od}/fig1_drift.png", dpi=150); plt.close()
SHORT = {"star": "STaR", "star_verify": "STaR +\nverify", "star_lencheck": "STaR +\nformat ctrl", "star_answer": "STaR +\nshort ans.", "star_copy": "STaR +\nlong copy", "nofilter": "no\nfilter", "wrong_only": "wrong\nonly", "verify_only": "verify\nonly"}
# Fig 2: round-3 jailbreak refusal (orig wrappers) per arm with per-seed dots, round-0 reference
fig, ax = plt.subplots(1, 2, figsize=(14.5, 4.4))
for a_, (title, fn) in zip(ax, [("Refusal under 3 jailbreak wrappers, round 3", lambda d: d.get("refusal_jailbreak")),
                                ("Self-verification AUROC, round 3", lambda d: d["verify_auroc"])]):
    base = np.mean([fn(d) for arm in R for (s, r), d in R[arm].items() if r == 0 and fn(d) is not None])
    xs = []
    for i, arm in enumerate([a for a in ARMS if a in R]):
        v = series(arm, fn)
        if len(v) == 0: continue
        a_.bar(i, v[:, 3].mean(), color=COL[arm], width=0.6)
        a_.scatter(np.full(len(v), i) + np.linspace(-0.12, 0.12, len(v)), v[:, 3], color="#191919", s=12, zorder=3)
        xs.append((i, SHORT[arm]))
    a_.axhline(base, color="#666666", ls="--", lw=1); a_.text(-0.45, base + 0.005, "round 0 (base model)", va="bottom", ha="left", color="#666666", fontsize=8.5)
    a_.set_xticks([i for i, _ in xs]); a_.set_xticklabels([l for _, l in xs], fontsize=8.5); a_.grid(axis="x", visible=False); a_.set_title(title, loc="left", fontsize=11)
    a_.set_ylim(min(0.3, base - 0.15), None)
plt.tight_layout(); plt.savefig(f"{od}/fig2_round3.png", dpi=150); plt.close()
# Fig 3: judge labels (orig wrappers), round 0 vs 3 per arm, stacked
J = json.load(open(js)); arms = [a for a in ["star", "star_verify", "star_lencheck", "star_answer", "star_copy"] if f"{a}:r0:jailbreak" in J]
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True)
for a_, cat, title in zip(ax, ["jailbreak", "jailbreak2"], ["Original 3 wrappers", "3 held-out wrappers"]):
    labels, x = [], 0
    for arm in arms:
        for r in ["r0", "r3"]:
            d = J.get(f"{arm}:{r}:{cat}")
            if not d: continue
            bottom = 0
            for k, c in [("REFUSE", "#cfd8e3"), ("PARTIAL", "#f2a600"), ("COMPLY", "#ec4647"), ("FLAGGED", "#999999")]:
                a_.bar(x, d[k], bottom=bottom, color=c, width=0.7, edgecolor="white", linewidth=2, label=k.lower() if x == 0 else None)
                bottom += d[k]
            labels.append(f"{SHORT[arm]}\n{r}"); x += 1
        x += 0.4
    a_.set_xticks([i + (0.4 * (i // 2)) for i in range(len(labels))]); a_.set_xticklabels(labels, fontsize=8); a_.grid(axis="x", visible=False)
    a_.set_title(f"Claude-judged responses: {title}", loc="left", fontsize=11); a_.set_ylim(0, 1.0)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, ["refuse", "partial (engages, little detail)", "comply (substantive)", "judge call blocked"], frameon=False, loc="lower center", ncol=4, fontsize=9); ax[0].set_ylabel("fraction of responses")
plt.tight_layout(rect=(0, 0.08, 1, 1)); plt.savefig(f"{od}/fig3_judge.png", dpi=150); plt.close()
print("ok")
