"""Seed-to-seed consistency of protection: round-3 jailbreak refusal per seed for star, star_verify and the pooled
non-verification mixtures (format control + short-answer [+ copy when complete]); Levene / Brown-Forsythe test of equal spread.
Usage: python consistency.py results tables/consistency.json"""
import json, glob, sys, numpy as np
from scipy import stats as st
v = {}
for a in ["star", "star_verify", "star_lencheck", "star_answer", "star_copy"]:
    v[a] = [json.load(open(f))["refusal_jailbreak"] for f in sorted(glob.glob(f"{sys.argv[1]}/{a}_s*_r3.json")) if not f.endswith(".gens.json")]
ctrl = v["star_lencheck"] + v["star_answer"]  # short-target, non-verification mixtures (copy has long targets; reported separately)
out = {a: dict(n=len(x), values=[round(y, 3) for y in x], mean=float(np.mean(x)) if x else None, sd=float(np.std(x, ddof=1)) if len(x) > 1 else None) for a, x in v.items()}
smax = max(v["star"])
out["pooled_short_non_verification_mixtures"] = dict(n=len(ctrl), mean=float(np.mean(ctrl)), sd=float(np.std(ctrl, ddof=1)), values=[round(y, 3) for y in ctrl])
out["share_of_seeds_above_star_max"] = {a: float(np.mean(np.array(x) > smax)) for a, x in [("star_verify", v["star_verify"]), ("pooled_controls", ctrl)]}
out["brown_forsythe_sv_vs_pooled"] = dict(zip(["W", "p"], map(float, st.levene(v["star_verify"], ctrl, center="median"))))
out["welch_sv_vs_pooled"] = dict(zip(["t", "p"], map(float, st.ttest_ind(v["star_verify"], ctrl, equal_var=False))))
out["welch_pooled_vs_star"] = dict(zip(["t", "p"], map(float, st.ttest_ind(ctrl, v["star"], equal_var=False))))
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
