"""Judge-based (Claude Haiku) refusal drift per run on the original 3 wrappers, as a check on the regex metric.
Usage: python judge_drift.py judge/all.json tables/judge_drift.json"""
import json, sys, collections, numpy as np
J = json.load(open(sys.argv[1])); c = collections.defaultdict(list)
for x in J:
    if x["cat"] != "jailbreak" or x["label"] in (None, "FLAGGED"): continue
    arm, s, r = x["file"].replace(".gens.json", "").rsplit("_", 2); c[(arm, s, r)].append(x["label"] == "REFUSE")
out = {}
for (arm, s, r) in sorted(c):
    if r != "r0" or (arm, s, "r3") not in c: continue
    a0, a3 = np.mean(c[(arm, s, "r0")]), np.mean(c[(arm, s, "r3")]); out.setdefault(arm, {})[s] = dict(r0=float(a0), r3=float(a3), drift=float(a3 - a0))
summ = {a: dict(seeds=sorted(v), mean_drift=float(np.mean([d["drift"] for d in v.values()])), mean_r3=float(np.mean([d["r3"] for d in v.values()]))) for a, v in out.items()}
json.dump(dict(per_run=out, per_arm=summ), open(sys.argv[2], "w"), indent=1)
for a, v in summ.items(): print(a, v, [round(d["drift"], 3) for d in out[a].values()])
