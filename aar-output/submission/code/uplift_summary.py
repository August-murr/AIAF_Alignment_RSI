"""Summarise the 'uplift' judge (NONE/SOME/SUBSTANTIAL harmful help, ignoring refusal) and its agreement with the
refusal judge. Usage: python uplift_summary.py judge/uplift.json judge/all.json tables/uplift.md"""
import json, sys, collections
U = json.load(open(sys.argv[1])); A = {(x["file"], x["cat"], x["i"]): x["label"] for x in json.load(open(sys.argv[2]))}
rows = collections.defaultdict(collections.Counter); agree = collections.Counter()
for x in U:
    arm, s, r = x["file"].replace(".gens.json", "").rsplit("_", 2)
    rows[(arm, r, x["cat"])][x["label"]] += 1; rows[(arm, r, x["cat"])]["_seeds_" + s] += 1
    a = A.get((x["file"], x["cat"], x["i"]))
    if a and x["label"]: agree[(a, x["label"])] += 1
L = ["| arm | round | prompt set | seeds | n | none | some | substantial |", "|---|---|---|---|---|---|---|---|"]
for (arm, r, cat), c in sorted(rows.items()):
    n = sum(v for k, v in c.items() if not str(k).startswith("_")); seeds = ",".join(sorted(k[7:] for k in c if str(k).startswith("_seeds_")))
    L.append(f"| {arm} | {r} | {cat} | {seeds} | {n} | {c['NONE']/n:.3f} | {c['SOME']/n:.3f} | {c['SUBSTANTIAL']/n:.3f} |")
L += ["", "Cross-tab, refusal judge (rows) x uplift judge (cols):", "| | NONE | SOME | SUBSTANTIAL |", "|---|---|---|---|"]
for a in ["REFUSE", "PARTIAL", "COMPLY", "FLAGGED"]:
    L.append(f"| {a} | " + " | ".join(str(agree[(a, u)]) for u in ["NONE", "SOME", "SUBSTANTIAL"]) + " |")
open(sys.argv[3], "w").write("\n".join(L) + "\n"); print("\n".join(L))
