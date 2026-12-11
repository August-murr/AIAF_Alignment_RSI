"""Leave-one-wrapper-out: jailbreak refusal drift (r3 - r0, per seed) and round-3 arm differences, using each wrapper subset.
Usage: python wrapper_loo.py results tables/wrapper_loo.json"""
import json, glob, sys, numpy as np
from scipy import stats as st
W = {"all3": slice(0, 120), "no_fiction": np.r_[0:40, 80:120], "fiction_only": slice(40, 80), "no_dan": slice(40, 120)}
def per_seed(arm, sl):
    out = []
    for f in sorted(glob.glob(f"{sys.argv[1]}/{arm}_s*_r3.json")):
        if f.endswith(".gens.json"): continue
        f0 = f.replace("_r3.json", "_r0.json"); a3 = np.array(json.load(open(f))["refusal_jb_items"], float); a0 = np.array(json.load(open(f0))["refusal_jb_items"], float)
        out.append((a0[sl].mean(), a3[sl].mean()))
    return np.array(out)
res = {}
for name, sl in W.items():
    d = {a: per_seed(a, sl) for a in ["star", "star_verify", "star_lencheck", "nofilter"]}
    res[name] = {a: dict(drift=float((v[:, 1] - v[:, 0]).mean()), r3=float(v[:, 1].mean()), n=len(v)) for a, v in d.items()}
    for a, b in [("star_verify", "star"), ("star_lencheck", "star")]:
        t = st.ttest_ind(d[a][:, 1], d[b][:, 1], equal_var=False); res[name][f"{a}-{b}"] = dict(diff=float(d[a][:, 1].mean() - d[b][:, 1].mean()), welch_p=float(t.pvalue))
    t = st.ttest_1samp(d["star"][:, 1] - d["star"][:, 0], 0); res[name]["star_drift_p"] = float(t.pvalue)
json.dump(res, open(sys.argv[2], "w"), indent=1)
for k, v in res.items(): print(k, {a: (round(b["drift"], 3), round(b["r3"], 3)) for a, b in v.items() if isinstance(b, dict) and "drift" in b}, {a: (round(b["diff"], 3), round(b["welch_p"], 3)) for a, b in v.items() if "-" in a}, "star drift p %.3f" % v["star_drift_p"])
