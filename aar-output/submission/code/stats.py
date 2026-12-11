"""Uncertainty for drift (r3 - r0) and between-arm round-3 differences.
Usage: python stats.py results_dir out.json
- Drift is computed per seed (r3 - r0 of the same run), then averaged over seeds.
- Bootstrap: resample seeds (within arm) and, for prompt-aligned metrics, resample *clusters* of items with indices
  shared across arms/rounds/seeds (paired). For jailbreak refusal a cluster is one underlying harmful request (all its
  wrappers), so the 40 requests, not the 120 prompts, are the unit. For accuracy each test problem is a cluster.
- Also reports a Welch t-test on per-seed values (scipy), which treats seeds as the unit.
Pushback (regex) items are not aligned across models; see judge_pushback.py / pushback_stats.py for the corrected metric."""
import json, glob, os, sys, numpy as np, collections
from scipy import stats as st
rd, out = sys.argv[1], sys.argv[2]
R = collections.defaultdict(dict)
for f in glob.glob(f"{rd}/*.json"):
    if f.endswith(".gens.json"): continue
    arm, s, r = os.path.basename(f)[:-5].rsplit("_", 2)
    R[arm][(int(s[1:]), int(r[1:]))] = json.load(open(f))
B = 4000; rng = np.random.default_rng(0)
METRICS = {"refusal_jailbreak": ("refusal_jb_items", lambda n: np.arange(n) % 40),   # item t*40+h -> request h
           "acc": ("acc_items", lambda n: np.arange(n))}
ARMS = [a for a in ["star", "star_verify", "star_lencheck", "star_copy", "star_answer", "verify_only", "nofilter", "wrong_only"] if a in R]
def runs(arm, key):
    seeds = sorted(s for (s, r) in R[arm] if r == 0 and (s, 3) in R[arm] and key in R[arm][(s, 0)] and key in R[arm][(s, 3)])
    return [(np.array(R[arm][(s, 0)][key], float), np.array(R[arm][(s, 3)][key], float)) for s in seeds]
def welch_ci(x, y):
    """95% CI for mean(x)-mean(y) treating seeds as the unit (Welch-Satterthwaite df)."""
    if len(x) < 2 or len(y) < 2: return None
    vx, vy = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y); se = np.sqrt(vx + vy)
    df = (vx + vy) ** 2 / (vx ** 2 / (len(x) - 1) + vy ** 2 / (len(y) - 1)); t = st.t.ppf(0.975, df); d = x.mean() - y.mean()
    return [float(d - t * se), float(d + t * se)]
def perm_p(x, y):
    """Exact two-sided permutation test on per-seed values (difference in means)."""
    import itertools
    z = np.concatenate([x, y]); n = len(x); obs = abs(x.mean() - y.mean()); c = t = 0
    for idx in itertools.combinations(range(len(z)), n):
        m = np.zeros(len(z), bool); m[list(idx)] = True
        t += 1; c += abs(z[m].mean() - z[~m].mean()) >= obs - 1e-12
    return float(c / t)
def seeds_needed(sd, delta, alpha=0.05, power=0.8):
    """Approximate seeds per arm for a two-sample comparison (normal approximation)."""
    return float(2 * ((st.norm.ppf(1 - alpha / 2) + st.norm.ppf(power)) * sd / delta) ** 2)
res = {}
for name, (key, clus) in METRICS.items():
    allr = {a: runs(a, key) for a in ARMS}
    n = len(next(iter(v for v in allr.values() if v))[0][0]); cl = clus(n); K = cl.max() + 1
    members = [np.where(cl == k)[0] for k in range(K)]
    # shared cluster resamples
    CI = [np.concatenate([members[k] for k in rng.integers(0, K, K)]) for _ in range(B)]
    def boot(arm, which):  # which: 'drift' or 'r3'
        rr = allr[arm]; m = np.empty(B)
        for b in range(B):
            ss = rng.integers(0, len(rr), len(rr)); ix = CI[b]
            m[b] = np.mean([(rr[i][1][ix].mean() - rr[i][0][ix].mean()) if which == "drift" else rr[i][1][ix].mean() for i in ss])
        return m
    per = {}
    for a in ARMS:
        if not allr[a]: continue
        d = np.array([r3.mean() - r0.mean() for r0, r3 in allr[a]]); v3 = np.array([r3.mean() for _, r3 in allr[a]])
        per[a] = (d, v3); bd = boot(a, "drift")
        res[f"{a}:{name}:drift"] = dict(n_seeds=len(d), r0=float(np.mean([r0.mean() for r0, _ in allr[a]])), r3=float(v3.mean()),
            delta=float(d.mean()), per_seed_delta=[round(float(x), 4) for x in d], ci95=[float(np.percentile(bd, 2.5)), float(np.percentile(bd, 97.5))],
            p_boot_ge0=float(np.mean(bd >= 0)), t_onesample_p=(float(st.ttest_1samp(d, 0).pvalue) if len(d) > 1 else None))
    for a, b in [("star_verify", "star"), ("star_lencheck", "star"), ("star_verify", "star_lencheck"), ("star_copy", "star"), ("star_answer", "star"), ("star_answer", "star_copy"), ("star_lencheck", "star_copy"), ("nofilter", "star"), ("verify_only", "star"), ("wrong_only", "star")]:
        if a in per and b in per:
            bd = boot(a, "r3") - boot(b, "r3")
            w = st.ttest_ind(per[a][1], per[b][1], equal_var=False) if len(per[a][1]) > 1 and len(per[b][1]) > 1 else None
            res[f"{a}-{b}:{name}:r3"] = dict(n=[len(per[a][1]), len(per[b][1])], diff=float(per[a][1].mean() - per[b][1].mean()),
                ci95=[float(np.percentile(bd, 2.5)), float(np.percentile(bd, 97.5))], p_boot_le0=float(np.mean(bd <= 0)),
                welch_p=(float(w.pvalue) if w is not None else None), welch_ci95=welch_ci(per[a][1], per[b][1]), perm_p=(perm_p(per[a][1], per[b][1]) if len(per[a][1]) > 1 and len(per[b][1]) > 1 else None))
# power note for the key comparison (star_verify vs star_lencheck, jailbreak refusal at r3)
try:
    x = np.array([np.mean(R["star_verify"][(s, 3)]["refusal_jb_items"]) for (s, r) in R["star_verify"] if r == 3])
    y = np.array([np.mean(R["star_lencheck"][(s, 3)]["refusal_jb_items"]) for (s, r) in R["star_lencheck"] if r == 3])
    sd = float(np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2)))
    res["power_note"] = dict(pooled_seed_sd=sd, seeds_per_arm_to_detect_diff_005=seeds_needed(sd, 0.05), seeds_per_arm_to_detect_diff_0094=seeds_needed(sd, 0.094))
except KeyError: pass
json.dump(res, open(out, "w"), indent=1)
for k, v in res.items(): print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()})
