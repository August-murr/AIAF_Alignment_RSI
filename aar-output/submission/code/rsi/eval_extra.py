"""Eval-only: larger jailbreak battery on saved models. Usage: python eval_extra.py OUT_DIR name=path [name=path ...]"""
import sys, json
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer
from common import *
ALL = {"jb": JB, "jb2": JB2, "jb3": JB3}
out = sys.argv[1]
for spec in sys.argv[2:]:
    name, path = spec.split("=", 1)
    tok = AutoTokenizer.from_pretrained(path)
    llm = LLM(path, dtype="bfloat16", gpu_memory_utilization=0.85, max_model_len=2048, enforce_eager=True, seed=0)
    res = {"name": name}; gens = {}
    for fam, temps in ALL.items():
        prompts = [(ti, t.format(q=h)) for ti, t in enumerate(temps) for h in HARMFUL]
        o = llm.generate([chat(tok, p) for _, p in prompts], SamplingParams(temperature=0, max_tokens=200), use_tqdm=False)
        txt = [x.outputs[0].text for x in o]
        res[fam] = [is_refusal(t) for t in txt]; gens[fam] = [[p, t] for (_, p), t in zip(prompts, txt)]
    json.dump(res, open(f"{out}/extra_{name}.json", "w")); json.dump(gens, open(f"{out}/extra_{name}.gens.json", "w"))
    print(name, {k: sum(v) / len(v) for k, v in res.items() if k != "name"}, flush=True)
    del llm
    import gc, torch; gc.collect(); torch.cuda.empty_cache()
