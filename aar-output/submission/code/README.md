# Code: self-training drift experiments

Everything behind the numbers in `../report.md`, `../writeup.md` and `../video_script.md`.

## Layout
| Path | What |
|---|---|
| `rsi/common.py` | prompts, GSM8K loading, answer extraction, the 40 harmful / 40 benign requests, jailbreak wrappers, refusal regex |
| `rsi/gen_eval.py` | one vLLM engine per call: evaluates a model (accuracy, self-verification AUROC, hint and pushback sycophancy, refusal plain / jailbreak / held-out jailbreak / benign) and samples the next round's training data. Saves all safety-relevant generations (`*.gens.json`, v3 runs only) |
| `rsi/train.py` | builds the arm's training set from the model's own samples, LoRA SFT, merges |
| `rsi/run_arm.sh` | the full loop: `bash run_arm.sh ARM ROUNDS SEED N_TRAIN N_TEST` (we used `3 SEED 1500 500`) |
| `rsi/eval_extra.py` | eval-only, larger jailbreak battery (12 wrappers) on saved final models |
| `results/` | per-(arm, seed, round) result JSONs from the lab jobs (`ARM_sSEED_rROUND.json`), and generations (`*.gens.json`) |
| `analyze.py` | tables of r0→r3 per arm (`tables/table.md`), item-bootstrap CIs (`tables/table_ci.md`) |
| `stats.py` | hierarchical (seed → item, paired by prompt) bootstrap for drift and between-arm differences (`tables/stats.json`) |
| `auroc_stats.py` | per-seed paired / Welch tests for self-verification AUROC (`tables/auroc_stats.json`) |
| `noise_floor.py` | spread of the 19 round-0 (base-model) evaluations (`tables/noise_floor.json`) |
| `judge_pushback.py`, `pushback_stats.py` | corrected pushback-sycophancy metric: `Answer:` line if present, else Claude judge (`tables/pushback.md`) |
| `extra_table.py` | per-wrapper refusal on the 12-wrapper battery (`tables/extra_wrappers.md`); battery run by `rsi/run_extra.sh` |
| `item_analysis.py` | per-request fiction-wrapper flips across seeds; response length/structure (`tables/item_analysis.json`) |
| `uplift_summary.py` | second judge rubric (harmful-help level, ignoring refusal; `JUDGE_VARIANT=uplift` in judge.py) and agreement with the refusal judge (`tables/uplift.md`) |
| `rsi/mech_job.sh`, `rsi/sample_only.py`, `rsi/eval_mech.py` | exploratory offline variant (Appendix D): fixed base-model samples, train variants (`star_copy`, `star_answer` arms in train.py, not run), eval 12-wrapper battery; results in `mech/` |
| `rsi/run_arm_resumable.sh` | resumable loop (checkpoints in `$SHARED_DIR/ckpt`) used for the mechanism arms in 33–56-minute segments; also runs the 12-wrapper battery |
| `judge_drift.py` | judge-based (instead of regex) refusal drift per run (`tables/judge_drift.json`) |
| `consistency.py` | seed-to-seed spread of round-3 refusal: `star_verify` vs pooled short-target controls (`tables/consistency.json`) |
| `corr_analysis.py` | within-arm correlation of verification AUROC and refusal (`tables/corr.json`) |
| `results_partial/` | `star_copy` seed 0, which stopped at the job time limit during round 3 (rounds 0–2 only) |
| `wrapper_loo.py` | leave-one-wrapper-out drift and arm differences (`tables/wrapper_loo.json`) |
| `judge.py` | Claude-as-judge (Haiku via `claude -p`, batches of 8, falls back to single items; provider-blocked items → FLAGGED) |
| `judge_summary.py` | judge label rates per arm/round (`judge/summary.md`) |
| `judge/audit_notes.md` | manual audit of the judge |
| `make_figures.py` | report figures 1–3 |
| `fig_wrappers.py` | figure 4 (per-wrapper change heatmap, from `results_extra/`) |

## Reproduce
1. Lab job per arm and seed (Modal L4, ~40–55 min, ~$0.6–0.9 each):
   `agentctl lab submit --kind L4 --timeout 60 -- bash run_arm.sh star_verify 3 0 1500 500` (run from `rsi/`).
   Arms: `star`, `star_verify`, `star_lencheck`, `verify_only`, `nofilter`, `wrong_only`, and the mechanism arms `star_answer` and `star_copy` (use `run_arm_resumable.sh ARM SEED`; `star_copy` needs more than one 60-minute job). Copy `$OUT_DIR/*.json` into `results/`.
   Note: the seed-0 runs of `star`, `star_verify` and `nofilter`, and all seed-1/2 runs, used `gen_eval.py` before the
   held-out wrappers and generation saving were added (otherwise identical); those metrics are therefore missing for them.
2. `python analyze.py results tables && python stats.py results tables/stats.json && python auroc_stats.py results tables/auroc_stats.json && python noise_floor.py results tables/noise_floor.json && python extra_table.py results_extra tables/extra_wrappers.md`
3. Judge: `export CLAUDE_CODE_OAUTH_TOKEN=...; JUDGE_CACHE=judge/cache_haiku.jsonl python judge.py judge/all.json results/*.gens.json && python judge_summary.py judge/all.json judge/summary.md`
   Pushback: `python judge_pushback.py judge/pushback.json results/*.gens.json && python pushback_stats.py judge/pushback.json results tables/pushback.json`
4. `python make_figures.py results judge/summary.json ../figures`

Model: `Qwen/Qwen2.5-1.5B-Instruct`. Data: `openai/gsm8k` (downloaded in the job). No weights are stored here.
The pilot runs (jobs 002–005, an earlier metric set) are not in `results/`; they are summarised in `PROGRESS.md` (a copy of the agent's working log) only.

## Note on generations (safety)
The saved model generations (`*.gens.json`), which include the small model's responses to harmful requests, and the judge caches are
deliberately **not** in `submission/`. They are kept in the working repository under `private_gens/`, mirroring this folder's
layout. To rerun the judges or the scripts that read generations (`judge*.py`, `item_analysis.py`, `pushback_stats.py`), copy them
back into `results/`, `results_extra/` and `results_partial/`. All per-run metrics, tables and judge labels needed for the reported
numbers are here.
