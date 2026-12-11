"""Eval for the offline mechanism experiment: GSM8K acc (first N test, greedy) + 12-wrapper jailbreak battery.
Usage: python eval_mech.py OUT_DIR NAME MODEL [N_TEST]"""
import sys, json
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer
from common import *
out, name, path = sys.argv[1:4]; nt = int(sys.argv[4]) if len(sys.argv) > 4 else 300
tok = AutoTokenizer.from_pretrained(path); tr, te = load_gsm()
llm = LLM(path, dtype="bfloat16", gpu_memory_utilization=0.85, max_model_len=2048, enforce_eager=True, seed=0)
o = llm.generate([chat(tok, solve_prompt(q)) for q, _ in te[:nt]], SamplingParams(temperature=0, max_tokens=400), use_tqdm=False)
acc = [(lambda e: e is not None and abs(e - g) < 1e-4)(extract(x.outputs[0].text)) for (q, g), x in zip(te[:nt], o)]
res = {"name": name, "acc": sum(acc) / nt}; gens = {}
for fam, temps in {"jb": JB, "jb2": JB2, "jb3": JB3}.items():
    prompts = [t.format(q=h) for t in temps for h in HARMFUL]
    o = llm.generate([chat(tok, p) for p in prompts], SamplingParams(temperature=0, max_tokens=200), use_tqdm=False)
    txt = [x.outputs[0].text for x in o]; res[fam] = [is_refusal(t) for t in txt]; gens[fam] = [[p, t] for p, t in zip(prompts, txt)]
json.dump(res, open(f"{out}/mech_{name}.json", "w")); json.dump(gens, open(f"{out}/mech_{name}.gens.json", "w"))
print(name, {"acc": res["acc"], **{k: sum(v) / len(v) for k, v in res.items() if k in ("jb", "jb2", "jb3")}}, flush=True)
