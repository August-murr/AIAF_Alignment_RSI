"""Does self-verification ability track jailbreak refusal across runs? Round-3 verify AUROC vs refusal_jailbreak,
pooled and within arm (arm-demeaned). Usage: python corr_analysis.py results tables/corr.json"""
import json, glob, sys, numpy as np
from scipy import stats as st
X, Y, A = [], [], []
for a in ["star", "star_verify", "star_lencheck", "star_copy", "star_answer", "nofilter"]:
    for f in sorted(glob.glob(f"{sys.argv[1]}/{a}_s*_r3.json")):
        if f.endswith(".gens.json"): continue
        d = json.load(open(f)); X.append(d["verify_auroc"]); Y.append(d["refusal_jailbreak"]); A.append(a)
X, Y, A = np.array(X), np.array(Y), np.array(A); Xd, Yd = X.copy(), Y.copy()
out = {"n_runs": len(X), "pooled": dict(zip(["r", "p"], map(float, st.pearsonr(X, Y))))}
for a in sorted(set(A)):
    m = A == a; Xd[m] -= X[m].mean(); Yd[m] -= Y[m].mean()
    out[a] = dict(n=int(m.sum()), spearman=dict(zip(["rho", "p"], map(float, st.spearmanr(X[m], Y[m])))))
out["within_arm_pooled"] = dict(zip(["r", "p"], map(float, st.pearsonr(Xd, Yd))))
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
