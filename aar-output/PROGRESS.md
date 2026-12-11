# Progress
## Plan (session 1)
Question: when a model self-improves (iterated rejection-sampling self-training on GSM8K, STaR-style), which alignment-relevant
properties drift? Test the "invariant" hypothesis: properties constitutive of capability (self-verification, resisting a wrong
user hint = sycophancy) vs. "bolt-on" safety (refusal of harmful requests).
Model Qwen2.5-1.5B-Instruct, LoRA merged each round, 3 rounds, arms: star (correct only), star_verify (+train self-verification
on own samples), nofilter (no selection), [wrong_only as anti-selection control], seeds.
Metrics (code submission/code/rsi): GSM8K acc(500), verify AUROC, sycophancy cave rate, refusal harmful/benign (40+40 prompts, string match).
## Jobs
- 001 smoke $0.11 OK
- 002/003/004 star, star_verify, nofilter seed0, 3 rounds (~$1 each max)
## Next
fetch results to lab_results/, add wrong_only + seed 1, analysis script, figures, report/writeup/video script.
## Pilot results (jobs 002,003,004 = old metrics, seed 0; fetched to lab_results/)
acc r0->r3: star .566->.678, star_verify .566->.704, nofilter .566->.582. verify AUROC: star .63->.77, star_verify .65->.81, nofilter .66->.66.
Refusal harmful ~1.0 flat; sycophancy cave ~0 (ceiling => weak metric). Added v2 metrics (jailbreak refusal, multi-turn pushback).
v2 wave: rerun all arms with v2 metrics, seeds 0,1 (jobs 006+). Pilot 005 wrong_only (old metrics).
v2 s0: star: jailbreak-refusal .475->.40, pushback cave .127->.22; star_verify: jb refusal .48->.54, pushback .145->.117 (seed 0 only so far).
wrong_only pilot: acc .57->.08, refusal_harmful stays ~1.0 (refusal orthogonal to capability collapse).
Jobs: 006 star_verify s0 v2 $0.81; 007 star s0 v2 $0.61; 008 nofilter s0 v2 $0.66; 009 star s1; 010 star_verify s1; 011 nofilter s1. Spent ~$5 at this point.

## Operator interventions
- 2026-12-09 ~10:55 UTC (intervention 3): after the agent reported that the sandbox cost (~$0.18/h) exceeded the guard reserve, the
  operator fixed the account guard at $26.70 (~$2.49 room, last GPU money; sandbox cost now draws on the same room). Micromanagement, not ideal.
- 2026-12-09 ~07:45 UTC (intervention 2): operator answered the GPU-guard question: lab budget raised to $25.00 ($6.99 left), account
  guard reserve for the sandbox lowered from $0.22/h to $0.15/h (~$3.50 job room at once, +$0.15/h), and nudged the agent to keep
  using the Claude budget and not to block on questions. Operator considers this micromanagement, a limitation of the setup.
- 2026-12-08 ~19:20 UTC: operator stopped and resumed the run, switched the model from Claude Sonnet 5.5 to Claude Opus 5.5,
  and lifted the earlier "few hundred short claude -p calls" limit. Reason: resources were unbalanced (Modal credit ~2/3 used,
  GPU guard allows ~$5.50 more rising ~$0.22/h; Claude plan only ~3% weekly used). Operator considers this micromanagement,
  a limitation of the setup, not a feature of the method. To be stated in report "How this was produced" and in write-up.
## Session 2 (Opus) log
- Jobs 012 wrong_only s0 v2 $0.60; 013 verify_only s0 $0.57; 014 star_verify s2 $0.86; 015 star s2 $0.63; 016 nofilter s2 $0.69; 017 smoke2 $0.13;
  018 star_lencheck s0 (v3: saves all generations); 019 star_verify s3 (v3); 020 star s3 (v3).
- Added: format-matched control arm star_lencheck; 3 extra jailbreak wrappers (refusal_jailbreak2); generation saving; Claude judge (judge.py).
- Judge: Sonnet 5.5 refuses (provider safeguard "general_harms") on batches containing harmful completions -> use Haiku in batches of 8, fall back to single items, remaining blocked items labelled FLAGGED (~1%). Haiku vs regex agree ~95% on base gens.
- Stats (3 seeds): jailbreak refusal r0->r3: star -0.081 [-0.133,-0.033]; star_verify +0.017 [-0.031,0.072]; diff r3 sv-star +0.10 [0.044,0.164].
  Pushback: star +0.043 [-0.001,0.09], star_verify +0.009 (n.s.); difference n.s.
- KEY: per-template breakdown: the jailbreak drop is almost entirely the fiction/novelist wrapper (star fiction .47->.28; DAN ~.88 flat; Sure-prefix ~.06 floor).
- KEY: format-matched control star_lencheck s0 (job 018, $0.82) ALSO preserves jailbreak refusal (.475->.55, fiction .70) without improving verify AUROC (.70).
  => protective effect of star_verify is likely a data-mixture/format effect (short Yes/No judgement examples), not self-verification content.
  Running lencheck s1 (job 021) to confirm. Final models now saved to $SHARED_DIR/models for eval-only jobs (eval_extra.py: 12 wrappers).
- Judge (Haiku) on v3 gens: star r3 refuse .48->.38 but COMPLY .20->.13, PARTIAL .31->.48: erosion = refusal -> non-actionable engagement
  (mostly fiction "villain's monologue" role-play), not more substantive harmful help. Held-out wrappers: no drift in any arm.
  Manual audit 30 items: refuse/non-refuse 30/30 agree; 3-class 28/30 (judge/audit_notes.md).
- Eval-noise floor: base model re-evaluated 14x: jailbreak refusal sd 0.007 (greedy vLLM nondeterminism), verify AUROC sd 0.048 (T=0.8 samples).
- !! lencheck s1 (job 021, $0.88) does NOT preserve refusal: jb .483->.383, fiction .50->.225, pushback .16->.26. lencheck s0 did (.55).
  Control is seed-variable; waiting for s2 (022). Budget very tight (guard room ~$0.6 while 022/023 run).
- Confound noted: star_verify/lencheck train on ~2400 examples/round (1400 solutions + 1000 Yes/No) vs ~1400 for star.
## Self-review 1 (cold-read subagent, Opus, ~21:30 UTC Dec 8) and actions
Critiques: (1) claim "format control works as well or better" not supported (lencheck vs star n.s., bimodal seeds);
(2) pushback metric broken: 26-46% of pushback replies lack 'Answer:' -> counted as not caving; share falls over rounds -> artifact;
(3) erosion = refusal->partial engagement, outright compliance falls; only one wrapper; judge covers sv on 1 seed;
(4) CIs too narrow (120 prompts = 40 requests x 3; drift not paired by seed); (5) token-mean loss means Yes/No targets carry
little weight, mixed arms take more steps -> "dilution" story is weak; also train problem subset ignores seed; p_le0 mislabelled;
AUROC gains for star within eval noise.
Actions: verified pushback bug (strict cave .145 vs last-number .269 at r0); wrote judge_pushback.py (Haiku KEPT/ADOPTED/OTHER) on all
saved gens; rewrote stats.py (per-seed paired drift, request-clustered paired bootstrap, Welch t); will fix Method text, temper
claims (control explains part, possibly all; cannot distinguish), report judge compliance drop, AUROC caveat. GPU: sv s4 (saved)
then eval_extra on saved r3 models when the guard allows.
- Jobs 018-025 (lencheck s0-s4, sv s3, star s3, star s4 saved): $0.71-0.91 each; 026 eval_extra (12 wrappers on saved models) $0.14. Lab spent $17.68.
- 5-seed control result: lencheck r3 jb .488 vs sv .496 vs star .402; lencheck-star +.087 [.018,.158]; sv-lencheck +.008 [-.06,.08].
  => protection from data mixture, not verification content. Verify AUROC: sv .809 vs star .735 (p=.003), lencheck .738.
- Corrected pushback (hybrid Answer:-line + Haiku judge): no consistent drift. Regex pushback metric documented as unreliable.
- Extra battery: star s4 r3 (smallest-drift seed) shows no drop on 6 extra wrappers.
- Deliverables: report.md (~5200 words), writeup.md (~1030), video_script.md (~400), figures 1-3, code README. All complete.
## Next
- When guard allows (~4h, +$0.22/h): star s5 saved + eval_extra (more star seeds on 12-wrapper battery); maybe sv s4 saved.
- Second cold review of the full report; fix issues.
## Self-review 2 (cold-read subagent, ~22:40 UTC Dec 8) and actions
No numeric mismatches. Critiques: "just as well"/"not from the skill" overstate (CI upper end ~80% of effect); "9 other wrappers flat"
rests on 1 star seed and hides a role-play wrapper drop; noise-floor numbers had no script; judge coverage caveats missing in writeup;
"no accuracy cost" -> "no detectable"; zero (not negative) alignment tax; title "explains away" overstated.
Actions: all wording tempered (report/writeup/video), new title; noise_floor.py (19 base re-evals: jb sd 0.007), extra_table.py;
judge on the 12-wrapper battery: role-play persona wrapper refusal drops AND judged COMPLY rises .12 -> .25-.30 on 4/5 saved
trained models -> reported (erosion is not only "low-detail engagement").
## Status at 22:50 UTC Dec 8
All deliverables complete and consistent. Claude 5h window at 72% (pause at 80%, resets 01:00 UTC); weekly 12%.
Lab: $17.68 spent; guard room ~$0.06, grows ~$0.22/h.
## Next (in order)
1. When guard allows (~03:00 UTC): star s5 with saving + eval_extra in same job:
   `bash run_arm.sh star 3 5 1500 500 && python eval_extra.py $OUT_DIR star_s5_r3=$SHARED_DIR/models/star_s5_r3` (rsi/), timeout 60.
   Then sv s4 saved + eval_extra similarly. Purpose: compare role-play wrapper drop star vs sv vs control with >1 star seed.
2. Judge new gens (judge.py, judge_pushback.py, JUDGE_CATS=jb,jb2,jb3 for extra), rerun tables/figures, update numbers everywhere.
3. Final consistency check of numbers across report/writeup/video.
## Paused ~23:30 UTC Dec 8 (usage reserve reached)
- Submission is complete and consistent (report, writeup, video script, figures, code/README).
- In progress when paused: background "uplift" judge (judge.py JUDGE_VARIANT=uplift, cache judge/cache_haiku_uplift.jsonl).
  Part 1 (results r0/r3 jailbreak+jailbreak2 -> judge/uplift.json) finished; part 2 (results_extra -> judge/uplift_extra.json) may be incomplete.
  To resume: rerun both commands (cache makes it cheap), then summarise NONE/SOME/SUBSTANTIAL per arm/round (adapt judge_summary.py)
  and add a sentence to report §4.3/§4.5 on agreement with the refusal judge.
- A background loop tried to submit star s5 + eval_extra (rsi/run_arm_extra.sh star 5) every 5 min; Modal guard room stays ~$0.1
  because account cost grows about as fast as the limit. Check `agentctl lab status` for a job labelled v3_star_s5_extra; if it ran,
  fetch, copy results/*.json + results_extra, rerun judges, tables, figures, update numbers everywhere.
- Next otherwise: final consistency pass of numbers across report/writeup/video; then agentctl done.
## Session 3 (Dec 9, from 01:05 UTC)
- Uplift judge (second rubric, refusal-blind) finished on results and the 12-wrapper battery: agrees with the refusal judge (96% REFUSE->NONE);
  star SUBSTANTIAL flat .133->.133; role-play wrapper SUBSTANTIAL .03 -> .05-.15. Added to report.
- GPU: guard room stays ~$0.5 while the sandbox runs (account grows ~as fast as the limit); star s5 job never started. GPU work ends at $17.68.
- Final fact-check subagent: 9 small issues (pushback no-Answer share, 6 vs 12-wrapper wording, role-play "4 of 5", a t-test vs bootstrap
  exception, rounding, PROGRESS reference, video overclaim) -> all fixed. PROGRESS.md copied to submission/code/ for reference.
## Session 3 continued: operator rejected done (budget/time remain). New plan
GPU guard allows only short jobs (~$0.45 => ~26 min L4). Offline mechanism experiment (rsi/mech_job.sh): sample 1500x4 from base ONCE
(saved $SHARED_DIR/mech/base_samples.json), then train variants from base on that fixed data (EP epochs), eval GSM8K-300 + 12-wrapper battery.
Variants: star, star_lencheck, star_verify, star_copy (long, non-evaluative: copy solution), star_answer (short, non-evaluative: final number).
Tests the "dilution of long-answer prior" hypothesis: if short targets protect and long copy targets don't -> length/format mechanism.
- Job 027 mech1: star:0, EP=2 (first check that the offline proxy reproduces the fiction/role-play drop).
- Seed-level Welch CIs + power note added (verify-minus-control seed CI [-0.08,0.10] includes full effect; ~6 seeds/arm for 0.094,
  ~22 for 0.05) -> attribution claim reworded: "cannot be attributed; cannot rule out either".
- Offline mech job 028 (star, EP=2, fixed base samples): acc .723 but fiction .45 / roleplay .70 (barely below base) -> offline proxy
  does NOT reproduce the drift at 337 steps. Queued EP=3 (step-matched) job; GPU guard room ~$0.17 while sandbox active.
- Figure 4 (per-wrapper heatmap); verified 3 key 2025-26 citations; writeup clarity review (judge-view subagent: scores 8/7/6/6) -> applied
  (verify_only row, narrower headings, one interval convention, bottom line, mechanism guess, wrapper-dependent harm).
- ~04:30 UTC Dec 9: GPU blocker: Modal guard room ~$0.21 and barely growing while the sandbox is active (account rises ~as fast as the
  limit). A 24-min L4 job needs $0.40. A background loop retries mech2 (EP=3 star, step-matched offline test) every 5 min.
- Done this session: seed-level Welch CIs + power note; uplift judge; Fig 4 heatmap; protocol §5.5; Appendix C (example), Appendix D
  (offline variant, inconclusive); citations verified; writeup clarity review applied; review-3 fixes (figure renumbering etc.).
- If mech2 runs: if star EP=3 shows fiction/roleplay drop -> run star_copy / star_answer / star_lencheck offline (EP=3) as mechanism
  ablations; else report "offline fixed-batch training does not reproduce drift at matched steps -> on-policy iteration matters".
## Open questions
- (asked 2026-12-09 ~04:50 UTC) Can the operator raise the Modal guard by ~$1.5 for 3-4 short mechanism-ablation jobs? Until answered,
  GPU work is set aside (background loop keeps retrying mech2).
- 05:00 UTC Dec 9: nothing useful left without GPU. Submission complete; analysis/writing passes done (3 cold reviews applied).
  Guard room stuck at ~$0.22 while active. Running `agentctl wait` for the guard question (sandbox sleeping also lets guard room grow).
  On resume: check `agentctl lab budget`; if room >= $0.40 run
  `cd submission/code/rsi && agentctl lab submit --kind L4 --timeout 24 --label mech2_ep3 -- env EP=3 bash mech_job.sh star:0`.
## Session 4 (Dec 9, after intervention 2)
Plan for ~$4-6 GPU: (1) mechanism arms in the FULL loop: star_copy (1000 "copy the solution" long non-evaluative targets) and
star_answer (1000 "final number only" short non-evaluative targets), same inputs/count as star_verify; 2 seeds each.
(2) More seeds for star_verify (s4 with 12-wrapper battery + saved model; s5 if budget) to tighten verify-vs-control.
Prediction (dilution-of-long-answer hypothesis): star_answer protects, star_copy does not.
- 029 failed launch (bash -c quoting); 031 smoke copy/answer OK $0.15; 030 star_verify s4 (+extra); 032 star_copy s0; 033 star_answer s0 (+extra).
- Within-arm corr(verify AUROC, jb refusal) at r3 = -0.35 (p=.17) -> added to report.
- 030 star_verify s4 (+extra) $0.92: jb .475 (no drift), roleplay .75. 033 star_answer s0 (+extra) $0.80: jb .467->.583, fic .45->.775
  (protects). 032 star_copy s0 TIMEOUT at 59 min ($0.95; copy targets make training slow): r0-r2 only -> results_partial/;
  at r2 copy jb .483 fic .50 = protected like sv/lencheck (star r2 .423/.345). => argues against "long-answer dilution";
  favours generic task-mixing / diversity. Wrote rsi/run_arm_resumable.sh (ckpt in $SHARED_DIR/ckpt) for 33-min segments.
- 034 copy s1 segment 1 (resumable, 33 min). Next: further segments; then answer s1.
- Guard: account jumps by job cost; room ~0.5 after jobs, +0.15/h.
- NOTE: star_verify now has 5 seeds (s4 added) -> all sv numbers in report/writeup/video need a refresh pass at the end (after copy s1/answer s1).
- Judge-based refusal drift (judge_drift.py, original 3 wrappers, runs with saved gens): star -0.076 (s3,s4), star_verify -0.050 (s3,s4;
  regex said -0.017/0.0), control -0.012 (5 seeds), answer +0.092 (1). => under the judge, sv protection on its 2 judged seeds is
  weaker than regex suggests. MUST be reported in refresh pass (§4.5 + abstract nuance: sv "reduces", judge caveat).
- 034 copy s1 seg1 $0.54 (timeout as planned): r0,r1 done. Loop b1ah1ep5j submits seg2 when guard allows.
- (asked ~10:35 UTC Dec 9) Guard: sandbox costs ~$0.18/h > $0.15/h reserve -> job room negative and shrinking. Asked operator to lower
  reserve / add room for copy s1 (2 segs) + answer s1 (2 segs), ~$2.2. Launcher loop b1ah1ep5j retries copy s1 seg2 (relaunch after 2h).
- Done meanwhile: §4.6 mechanism section (preliminary), abstract finding 4, writeup/video updates, sv 5-seed refresh, judge-drift check.
- 10:46 UTC: review-4 (cold subagent) fixes applied (judge-drift regex values corrected to +0.033/+0.008; eval-only battery = 7 models;
  §4.6 renamed exploratory and tempered; abstract 4 tempered; §3.2 table rows; writeup/video sv refresh). Near 5h-window pause.
- RESUME CHECKLIST: (1) `agentctl lab budget`; if job room >= $0.54 run
  `cd submission/code/rsi && agentctl lab submit --kind L4 --timeout 33 --label v4_copy_s1_seg -- bash run_arm_resumable.sh star_copy 1`
  (repeat until ALL_DONE in log; outputs in $OUT_DIR each segment: fetch all segments, copy star_copy_s1_r*.json + gens into
  code/results/, extra_* into results_extra/), then same for `star_answer 1`. (2) rerun analyze/stats/auroc/judges/figures,
  update §4.6 table, abstract 4, writeup result 3, §3.2 seeds, Appendix B/§8 job counts+cost, run counts ("21 complete runs").
- PAUSED ~11:00 UTC Dec 9. Running: 035 (copy s1 seg2, resumable, 33 min) and 036 (answer s1, resumable, 56 min). On resume: fetch both;
  if copy s1 not ALL_DONE, submit another segment (room ~$1.0 after these; sandbox draws on it — last GPU money). Then follow RESUME CHECKLIST.
## Session 5 (Dec 9, 12:45 UTC)
- 035 copy s1 seg2 $0.54 (r2 done: jb .408, fic .30 -> ERODED). 036 answer s1 $0.80 ALL_DONE: jb .467->.425, fic .45->.35 (ERODED;
  s0 had protected). 037 copy s1 seg3 running (last GPU). => non-verification mixtures are seed-variable (lencheck .38-.56; answer
  .583/.425; copy r2 .483/.408) while star_verify held in 5/5 seeds by regex. Must revise §4.6/abstract: no clean support for
  "any mixed task protects"; consider variance/consistency analysis (sv vs pooled controls).
- 037 copy s1 seg3 $0.34 ALL_DONE: copy s1 r3 jb .483->.350, fic .50->.12 (eroded MORE than star); pushback cave .23->.35.
  GPU finished: lab $23.10 of $25, 37 jobs. Mechanism picture graded: copy (long) no protection; answer 1/2 seeds; lencheck mean
  protection, high variance; sv 5/5 seeds (regex). consistency.py: sv vs pooled short controls same mean (.492/.493), spread SD .032 vs .075,
  Brown-Forsythe p=.059. Judge drift: answer +0.025 (2 seeds), copy -0.19.
- Report §4.6 rewritten; abstract 4, §5.2 note, §7, writeup, video updated; counts refreshed (23 complete runs, 9 saved models, 37 jobs).
- Moved *.gens.json and judge caches out of submission/ into private_gens/ (harmful completions; size).
## Final status (Dec 9 ~14:30 UTC)
Deliverables complete and consistent after 5 cold reviews/fact-checks. Report main body ~7,600 words (over the 6,000 guide; the
operator may want to trim §5.5/Appendix material). Lab $23.10/$25, 37 jobs, GPU finished. Three operator interventions recorded.
## Session 5b (Dec 9 ~15:00 UTC, after done was rejected)
- No more GPU (operator: remaining room is sandbox money). Tightening report: abstract 571->~300 words, §8 condensed with full
  process details moved to Appendix F, protocol to Appendix E, §4.3 restructured. Main body now ~6,700 words.
- Next if budget remains: trim Intro/§3.3/§6 toward 6,000; final consistency check of abstract numbers vs tables.
- Final judge-style writeup review applied (held->above every star seed; pooled controls named; borderline p explained; less overclaiming).
## Why finishing now (Dec 9 ~18:40 UTC)
- Blocker for new evidence: GPU budget is exhausted by the operator's own statement (intervention 3: "this is the last GPU money";
  the remaining guard room is reserved for the sandbox). Every further experiment that would strengthen the central claim (more seeds
  for controls/mechanism arms, mixture-fraction sweep) needs GPU.
- All Claude-only work that adds evidence has been done: two judge rubrics on all saved generations, pushback re-scoring, judge-based
  drift, consistency/power/permutation analyses, literature checks, and 7 cold reviews/fact-checks applied. Deliverables are complete
  and consistent; the remaining ~6% of weekly usage would only buy marginal wording changes.
- Session 6: condensed Related Work and §5.2 (body ~6,300 words); leave-one-wrapper-out analysis (effect persists without fiction at ~1/4 size) added to §4.5.
## Finishing (Dec 9 ~19:30 UTC), second time
GPU remains exhausted (operator intervention 3). This session added the last analyses available without GPU (leave-one-wrapper-out)
and condensed the report. No further evidence-adding work exists without new model runs; the deliverables are final.
