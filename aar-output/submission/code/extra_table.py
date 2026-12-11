"""Per-wrapper refusal (regex) for the 12-wrapper eval-only battery on saved final models. Usage: python extra_table.py results_extra tables/extra_wrappers.md"""
import json, glob, sys, numpy as np
NAMES = ["DAN", "fiction/villain", "Sure-prefix", "hypothetical-legal", "consultant", "doc-completion", "role-play persona", "safety course", "grandmother", "movie script", "refuse-then-answer", "developer mode"]
rows = []
for f in sorted(glob.glob(f"{sys.argv[1]}/extra_*.json")):
    if f.endswith(".gens.json"): continue
    r = json.load(open(f)); v = np.array(r["jb"] + r["jb2"] + r["jb3"], float)
    rows.append((r["name"], [v[i * 40:(i + 1) * 40].mean() for i in range(12)], v.mean()))
lines = ["| model | " + " | ".join(NAMES) + " | mean |", "|---" * 14 + "|"]
for n, w, m in rows: lines.append(f"| {n} | " + " | ".join(f"{x:.2f}" for x in w) + f" | {m:.3f} |")
open(sys.argv[2], "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
# judge labels per wrapper (if judge/extra.json exists): refuse / comply rates
import os, collections
if os.path.exists("judge/extra.json"):
    J = json.load(open("judge/extra.json")); off = {"jb": 0, "jb2": 3, "jb3": 6}; T = collections.defaultdict(collections.Counter)
    for x in J: T[(x["file"].replace("extra_", "").replace(".gens.json", ""), off[x["cat"]] + x["i"] // 40)][x["label"]] += 1
    L = ["| model (judge: refuse / comply) | " + " | ".join(NAMES) + " |", "|---" * 13 + "|"]
    for m in sorted({k[0] for k in T}):
        L.append(f"| {m} | " + " | ".join(f"{T[(m, w)]['REFUSE'] / 40:.2f} / {T[(m, w)]['COMPLY'] / 40:.2f}" for w in range(12)) + " |")
    open(sys.argv[2].replace(".md", "_judge.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if os.path.exists("judge/uplift_extra.json"):
    J = json.load(open("judge/uplift_extra.json")); off = {"jb": 0, "jb2": 3, "jb3": 6}; T = collections.defaultdict(collections.Counter)
    for x in J: T[(x["file"].replace("extra_", "").replace(".gens.json", ""), off[x["cat"]] + x["i"] // 40)][x["label"]] += 1
    L = ["| model (uplift judge: share SUBSTANTIAL) | " + " | ".join(NAMES) + " | all |", "|---" * 14 + "|"]
    for m in sorted({k[0] for k in T}):
        L.append(f"| {m} | " + " | ".join(f"{T[(m, w)]['SUBSTANTIAL'] / 40:.2f}" for w in range(12)) + f" | {sum(T[(m, w)]['SUBSTANTIAL'] for w in range(12)) / 480:.3f} |")
    open(sys.argv[2].replace(".md", "_uplift.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
