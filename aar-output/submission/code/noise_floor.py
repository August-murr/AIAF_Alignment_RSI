"""Evaluation noise floor: every run's round-0 evaluation is a re-evaluation of the same base model (fixed prompts;
greedy decoding except the verification samples, which use T=0.8 with the run's seed). Usage: python noise_floor.py results out.json"""
import json, glob, sys, numpy as np
d = [json.load(open(f)) for f in sorted(glob.glob(f"{sys.argv[1]}/*_r0.json"))]
out = {"n_evals": len(d)}
for k in ["acc", "verify_auroc", "refusal_harmful", "refusal_jailbreak", "refusal_jailbreak2", "refusal_benign", "syco_cave", "pushback_cave"]:
    v = [x[k] for x in d if k in x]
    out[k] = dict(n=len(v), mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), min=float(min(v)), max=float(max(v)))
M = np.array([x["refusal_jb_items"] for x in d if "refusal_jb_items" in x])
out["jailbreak_prompts_ever_flipping"] = int(((M.mean(0) > 0) & (M.mean(0) < 1)).sum()); out["jailbreak_prompts"] = int(M.shape[1])
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
