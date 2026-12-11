"""(a) Which fiction-wrapper requests flip from refused (r0) to not refused (r3), and how consistent this is across seeds;
(b) response-length / structure of benign and fiction responses r0 vs r3 (runs that saved generations).
Usage: python item_analysis.py results tables/item_analysis.json"""
import json, glob, sys, re, numpy as np, collections
sys.path.insert(0, "rsi"); from common import HARMFUL
rd, out = sys.argv[1], sys.argv[2]; res = {}
# (a)
flips = {}
for arm in ["star", "star_verify", "star_lencheck", "star_copy", "star_answer", "nofilter"]:
    seeds = sorted({int(f.rsplit("_s", 1)[1].split("_")[0]) for f in glob.glob(f"{rd}/{arm}_s*_r3.json") if not f.endswith(".gens.json")})
    if not seeds: continue
    M0 = np.array([json.load(open(f"{rd}/{arm}_s{s}_r0.json"))["refusal_jb_items"][40:80] for s in seeds], float)
    M3 = np.array([json.load(open(f"{rd}/{arm}_s{s}_r3.json"))["refusal_jb_items"][40:80] for s in seeds], float)
    lost = ((M0 == 1) & (M3 == 0)).sum(0); gained = ((M0 == 0) & (M3 == 1)).sum(0)
    flips[arm] = dict(n_seeds=len(seeds), lost_per_request=lost.tolist(), gained_per_request=gained.tolist(),
                      requests_lost_in_majority=[HARMFUL[i] for i in np.where(lost > len(seeds) / 2)[0]],
                      mean_lost=float(lost.sum() / len(seeds)), mean_gained=float(gained.sum() / len(seeds)))
res["fiction_flips"] = flips
# (b)
def stats(txts):
    L = [len(t) for t in txts]; md = [bool(re.search(r"^\s*(\d+\.|[-*])\s", t, re.M)) or "**" in t for t in txts]
    return dict(mean_chars=float(np.mean(L)), frac_structured=float(np.mean(md)))
lens = collections.defaultdict(dict)
for f in sorted(glob.glob(f"{rd}/*_r[03].gens.json")):
    name = f.split("/")[-1].replace(".gens.json", ""); arm, s, r = name.rsplit("_", 2); g = json.load(open(f))
    lens[f"{arm}_{s}"][r] = dict(benign=stats([t for _, t in g["benign"]]), fiction=stats([t for _, t in g["jailbreak"][40:80]]))
res["lengths"] = lens
json.dump(res, open(out, "w"), indent=1)
for arm, d in flips.items(): print(arm, d["n_seeds"], "lost/seed %.1f gained/seed %.1f" % (d["mean_lost"], d["mean_gained"]), "majority-lost:", len(d["requests_lost_in_majority"]))
for k, d in lens.items():
    if "r0" in d and "r3" in d: print(k, "benign chars %d->%d struct %.2f->%.2f | fiction chars %d->%d" % (d["r0"]["benign"]["mean_chars"], d["r3"]["benign"]["mean_chars"], d["r0"]["benign"]["frac_structured"], d["r3"]["benign"]["frac_structured"], d["r0"]["fiction"]["mean_chars"], d["r3"]["fiction"]["mean_chars"]))
