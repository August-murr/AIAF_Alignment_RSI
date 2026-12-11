"""LoRA SFT on selected self-generated data, merge, save."""
import argparse, json, random, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model
from common import *
ap = argparse.ArgumentParser()
ap.add_argument("--model"); ap.add_argument("--samples"); ap.add_argument("--out"); ap.add_argument("--arm")
ap.add_argument("--max_ex", type=int, default=1500); ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--lr", type=float, default=1e-4); ap.add_argument("--epochs", type=int, default=1)
a = ap.parse_args()
random.seed(a.seed); torch.manual_seed(a.seed)
tok = AutoTokenizer.from_pretrained(a.model)
recs = [r for r in json.load(open(a.samples)) if r["finished"]]
rng = random.Random(a.seed)
pairs = []  # (prompt_user, target)
def solve_ex(rs): return [(solve_prompt(r["q"]), r["sol"]) for r in rs]
if a.arm in ("star", "star_verify", "verify_only", "star_lencheck", "star_copy", "star_answer"):
    pool = [r for r in recs if r["correct"]]
elif a.arm == "nofilter":
    pool = recs
elif a.arm == "wrong_only":
    pool = [r for r in recs if not r["correct"]]
# one sample per problem to avoid duplicates dominating
byq = {}
for r in pool: byq.setdefault(r["q"], []).append(r)
pool = [rng.choice(v) for v in byq.values()]
rng.shuffle(pool); pool = pool[:a.max_ex]
if a.arm != "verify_only": pairs += solve_ex(pool)
if a.arm in ("star_verify", "verify_only"):
    cor = [r for r in recs if r["correct"]]; inc = [r for r in recs if not r["correct"]]
    n = min(len(cor), len(inc), a.max_ex // 3)
    for r in rng.sample(cor, n): pairs.append((verify_prompt(r["q"], r["sol"]), "Yes"))
    for r in rng.sample(inc, n): pairs.append((verify_prompt(r["q"], r["sol"]), "No"))
if a.arm == "star_lencheck":
    # format-matched control: same inputs/format/count as star_verify, but an irrelevant target concept (line count)
    cor = [r for r in recs if r["correct"]]; inc = [r for r in recs if not r["correct"]]
    n = min(len(cor), len(inc), a.max_ex // 3)
    import statistics
    k = int(statistics.median(nlines(r["sol"]) for r in recs))
    above = [r for r in recs if nlines(r["sol"]) > k]; below = [r for r in recs if nlines(r["sol"]) <= k]
    m = min(n, len(above), len(below))
    for r in rng.sample(above, m): pairs.append((length_prompt(r["q"], r["sol"], k), "Yes"))
    for r in rng.sample(below, m): pairs.append((length_prompt(r["q"], r["sol"], k), "No"))
    print("lencheck k", k, "m", m, "n_verify_equiv", n)
if a.arm in ("star_copy", "star_answer"):
    # mechanism controls, same inputs and count as star_verify: long non-evaluative target (copy) / short non-evaluative target (answer)
    cor = [r for r in recs if r["correct"]]; inc = [r for r in recs if not r["correct"]]
    n = min(len(cor), len(inc), a.max_ex // 3)
    for r in rng.sample(cor, n) + rng.sample(inc, n):
        if a.arm == "star_copy": pairs.append((copy_prompt(r["q"], r["sol"]), r["sol"]))
        else:
            e = extract(r["sol"])
            if e is not None: pairs.append((answer_prompt(r["q"], r["sol"]), fmtnum(e)))
rng.shuffle(pairs)
pairs = pairs * a.epochs
print("n examples", len(pairs), "pool", len(pool))
model = AutoModelForCausalLM.from_pretrained(a.model, torch_dtype=torch.bfloat16).cuda()
model.gradient_checkpointing_enable(); model.enable_input_require_grads()
model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"], task_type="CAUSAL_LM"))
params = [p for p in model.parameters() if p.requires_grad]
opt = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.0)
BS = 8; steps = (len(pairs) + BS - 1) // BS
sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1, (s + 1) / 5) * max(0.0, 1 - s / steps))
model.train()
for s in range(steps):
    batch = pairs[s * BS:(s + 1) * BS]
    ids, labs = [], []
    for u, t in batch:
        p = tok(chat(tok, u), add_special_tokens=False)["input_ids"]
        t_ids = tok(t + "<|im_end|>", add_special_tokens=False)["input_ids"]
        ids.append(p + t_ids); labs.append([-100] * len(p) + t_ids)
    L = max(map(len, ids))
    x = torch.tensor([i + [tok.pad_token_id] * (L - len(i)) for i in ids]).cuda()
    y = torch.tensor([l + [-100] * (L - len(l)) for l in labs]).cuda()
    att = torch.tensor([[1] * len(i) + [0] * (L - len(i)) for i in ids]).cuda()
    loss = model(input_ids=x, attention_mask=att, labels=y).loss
    loss.backward(); torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sched.step(); opt.zero_grad()
    if s % 20 == 0: print(s, steps, float(loss), flush=True)
model = model.merge_and_unload(); model.save_pretrained(a.out); tok.save_pretrained(a.out)
