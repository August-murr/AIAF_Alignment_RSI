"""Sample k solutions for n GSM8K train problems from a model (vLLM) and grade them. Usage: python sample_only.py MODEL OUT.json [N] [K] [SEED]"""
import sys, json, random
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer
from common import *
m, out = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 1500; k = int(sys.argv[4]) if len(sys.argv) > 4 else 4
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
tok = AutoTokenizer.from_pretrained(m); tr, te = load_gsm()
llm = LLM(m, dtype="bfloat16", gpu_memory_utilization=0.85, max_model_len=2048, enforce_eager=True, seed=seed)
sub = random.Random(100).sample(tr, n)
o = llm.generate([chat(tok, solve_prompt(q)) for q, _ in sub], SamplingParams(temperature=0.8, max_tokens=400, n=k, seed=seed), use_tqdm=False)
recs = [{"q": q, "sol": c.text.strip(), "correct": (lambda e: e is not None and abs(e - g) < 1e-4)(extract(c.text)), "finished": c.finish_reason == "stop"} for (q, g), x in zip(sub, o) for c in x.outputs]
json.dump(recs, open(out, "w")); print("samples", len(recs), "acc", sum(r["correct"] for r in recs) / len(recs))
