"""Per-seed self-verification AUROC: r0->r3 paired t-test per arm and Welch tests between arms at r3.
Usage: python auroc_stats.py results tables/auroc_stats.json"""
import json, glob, sys, numpy as np
from scipy import stats as st
rd, out = sys.argv[1], sys.argv[2]; res = {}; V = {}
for a in ["star", "star_verify", "star_lencheck", "star_copy", "star_answer", "nofilter", "verify_only", "wrong_only"]:
    seeds = sorted({f.rsplit("_s", 1)[1].split("_")[0] for f in glob.glob(f"{rd}/{a}_s*_r3.json") if not f.endswith(".gens.json")}, key=int)
    if not seeds: continue
    r0 = np.array([json.load(open(f"{rd}/{a}_s{s}_r0.json"))["verify_auroc"] for s in seeds]); r3 = np.array([json.load(open(f"{rd}/{a}_s{s}_r3.json"))["verify_auroc"] for s in seeds])
    V[a] = r3; res[a] = dict(n=len(seeds), r0=float(r0.mean()), r3=float(r3.mean()), r3_sd=float(r3.std(ddof=1)) if len(r3) > 1 else None,
                             paired_delta=[round(float(x), 4) for x in r3 - r0], paired_p=float(st.ttest_rel(r3, r0).pvalue) if len(r3) > 1 else None)
for a, b in [("star_verify", "star"), ("star_verify", "star_lencheck"), ("star", "nofilter"), ("star_lencheck", "star"), ("star_copy", "star"), ("star_answer", "star")]:
    if a not in V or b not in V or len(V[a]) < 2 or len(V[b]) < 2: continue
    res[f"{a}-{b}"] = dict(diff=float(V[a].mean() - V[b].mean()), welch_p=float(st.ttest_ind(V[a], V[b], equal_var=False).pvalue))
json.dump(res, open(out, "w"), indent=1); [print(k, v) for k, v in res.items()]
