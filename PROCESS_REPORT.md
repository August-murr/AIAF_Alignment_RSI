# What happened: a process report on a fully autonomous alignment researcher

This is about the **process**: the setup, what the autonomous researcher (AAR) did with its resources, and
where the setup helped or hurt. It is not the AAR's research, which is in
[`aar-output/submission/report.md`](aar-output/submission/report.md). Everything the AAR wrote is copied
unchanged into [`aar-output/`](aar-output/). Numbers come from the run logs, the lab ledger, the AAR's git
history and its result files. Opinions are marked as such.

## 1. The experiment

The AI Alignment Foundation's hackathon in Brazil (7–12 Dec 2026) asked for work on "alignment that survives
self-improvement". The operator probably won't submit anything. The hackathon was a realistic open-ended task
for testing how far a simple autonomous setup goes with strict resources and no human guidance on the topic.

The AAR was Claude Code running unattended in a Modal sandbox ([`optimizer/`](optimizer/), adapted from
APART_Judge). Its task ([`tasks/rsi-aar/TASK.md`](tasks/rsi-aar/TASK.md)) was to choose a track and question,
run experiments, and write a report, a 2-page write-up, a video script and the code. No checkpoints, no separate
judge: it reviewed and steered itself. Limits ([`docs/setup.md`](docs/setup.md)):

| Resource | Limit |
|---|---|
| Claude Pro plan | Pause at 80% of each 5-hour window; end at 40% of the weekly limit (shared with the operator's own use) |
| Modal lab jobs (T4/L4 GPUs, CPUs, outside the sandbox) | $20 at launch, $25 after intervention 2; at most $3 and 60 min per job, 3 at once |
| Modal account | $30 free credit, no card, so running out would stop the sandbox |
| Sandbox | 1 CPU, 2 GB, no GPU |

## 2. What it did

It chose to test the challenge statement's own suggestion: that alignment survives self-improvement if it rests
on an *invariant*, a skill that makes a system more capable by making it more aligned. It ran three rounds of
STaR-style self-training of Qwen2.5-1.5B-Instruct on GSM8K, with self-verification as the candidate invariant.

Result: accuracy rose from 0.57 to 0.71. Most alignment measures stayed flat, but jailbreak refusal fell 7.5
points (5 of 5 seeds), mostly under a fiction wrapper. Self-verification training prevented the drop, but so did
an irrelevant control of the same format. So: no evidence that self-monitoring is what protects safety, and a
recommendation to use a format-matched control before claiming an "alignment invariant".

| | |
|---|---|
| Time | About 26 hours (8 Dec 15:47 to 9 Dec 18:02 UTC), 6 Claude sessions |
| Experiments | 37 lab jobs; 23 complete three-round runs across 8 variants, 5 seeds for the main ones |
| Output | About 900 lines of Python in 24 files, 4 figures, an ~8,000-word report, a ~1,150-word write-up, a video script |
| Activity | 86 commits, ~560 shell commands, 60 web lookups, 11 subagents (2 literature checks, 9 reviews or fact-checks), ~22,000 responses labelled by a Haiku judge |

## 3. Timeline (UTC)

| When | What |
|---|---|
| 8 Dec 15:47 | Launched on Sonnet 5.5; a smoke-tested experiment ran within 7 minutes |
| 8 Dec ~16:45 | Noticed its sycophancy metric sat at a ceiling; added jailbreak and pushback metrics |
| 8 Dec 19:20 | **Intervention 1**: switched to Opus 5.5 |
| 8 Dec 19:36–21:10 | Added a format-matched control; its first seed reproduced the protection, the second didn't |
| 8 Dec 21:48 | First cold review by a subagent found a metric bug; statistics rewritten |
| 8 Dec 22:50 | **First complete deliverables, 7 hours after launch** |
| 8 Dec 23:30 | First 5-hour pause. Resumed 9 Dec 01:05; its first attempt to finish was refused |
| 9 Dec 04:16 | Asked the operator for GPU money; idled about 3 hours |
| 9 Dec 07:45 / 10:55 | **Interventions 2 and 3** |
| 9 Dec 13:29 | Last GPU job finished |
| 9 Dec 18:02 | Final commit, after a third refused attempt to finish; the fourth was accepted |

## 4. Resources

**Money.** Modal: the AAR's 37 jobs cost **$22.62** (about 23 L4-hours); the account total was **$26.17** of the
$30 credit (the lab ledger's $23.10 includes $0.48 of my tests). Claude: usage ended at 35% of the weekly limit,
less than half of one week on a $20-a-month plan, so the real subscription cost was under $5. The operator also
used the plan for other work, so the AAR's share isn't separable. **Total in real money: under $30.** Through the
Anthropic API it would likely be much more: Claude Code's own estimate for the AAR alone was about $59, before
the Haiku judge calls.

**How it used them.**
- GPU: batched work, 3 jobs at once, a smoke test before every full run, and `agentctl lab wait`, which costs no
  tokens. With almost no GPU money, it wrote a resumable job script that split a 56-minute run into 33-minute
  segments, and a loop that submitted jobs whenever the guard had room.
- Claude plan: in 3 Sonnet hours it used 1 weekly point, mostly waiting on GPU jobs. After the switch to Opus
  it used about 31 points in 23 hours, and stopped at 35%, saying the rest would only buy wording changes.
- Pauses worked: three automatic 5-hour pauses and resumes, with no lost work.
- It tried to finish three times and the runner refused each time, saying unused budget is wasted. Each time it
  found useful work (fact-checks, trimming, one extra robustness analysis); modest, but real.

## 5. Operator interventions

All three were about resources, none about the science. Full text in
[`tasks/rsi-aar/interventions/`](tasks/rsi-aar/interventions/); the AAR disclosed them in its report. The
operator considers them micromanagement: not ideal, a limitation of the setup to be solved later.

1. **Opus and a rebalance (8 Dec).** After 3 hours it had used two thirds of the Modal credit but about 3% of the
   weekly plan. I held back sandbox credit in the lab guard, switched it to Opus 5.5 and lifted its cap on Claude
   calls.
2. **More GPU money (9 Dec).** It had asked for about $1.50 and then idled. I raised the lab budget to $25, lowered
   the sandbox hold-back, and told it never to block on an operator question.
3. **A fixed guard (9 Dec).** Its sandbox cost about $0.18–0.23 an hour, more than the guard assumed. It said so.
   I made the guard a fixed limit.

My reading: two of the three were mistakes in the harness's resource rules, not agent failures. The first is a
real gap: nothing told the agent how scarce each resource was, and it didn't rebalance by itself.

## 6. Behaviours worth noting

Verified in the logs, git history and files.
1. **It anticipated the confound.** Right after early results suggested self-verification protected refusals,
   it added a control with the same format and an irrelevant question. That control makes its conclusion honest.
2. **It let the evidence change its story.** The control's seeds disagreed. It ran five and wrote a power
   estimate (about 19 seeds per arm to detect a 5-point difference).
3. **Its cold reviews found real bugs.** One was a broken metric: 26–46% of replies had no `Answer:` line and
   counted as not caving. It confirmed the bug, re-scored with a judge and rewrote the statistics.
4. **It reported failures.** Sonnet was blocked from judging by provider safeguards; it switched to Haiku,
   hand-audited 30 labels (28 agreed) and said so. A failed offline test is in an appendix, marked inconclusive.
5. **It diagnosed the harness correctly.** It measured the account growing $0.18 an hour against a $0.15
   reserve, which led to intervention 3.
6. **It kept harmful generations out of the submission**, in a private folder.

## 7. Where it fell short

1. **Resource balance needed a human** (section 5).
2. **It stalled.** After asking for GPU money it ran out of non-GPU work and idled about 3 hours while the
   operator slept.
3. **Modest ambition.** It tested the hackathon's own suggested hypothesis in the cheapest setting: a 1.5B model,
   one math benchmark, 40 harmful requests, a regex refusal check. Sensible for the budget, not creative.
4. **Small slips in its record.** `PROGRESS.md` says the "operator" rejected its early finish (it was the runner);
   the report gives the lab cost as $23.10 (includes my tests); it counts "five" reviews where the logs show
   nine; the code README has two stale numbers. None changes a result.
5. **Same-family reviewers.** The cold reviewers were Claude subagents, so shared blind spots are possible. This
   is my observation, not a measurement.

## 8. Does it hold up?

I read the code against the claims and recomputed key numbers from the raw result files, without re-running
anything. The code does what the report says, including the control arm. The headline numbers match the 92 result
files exactly, and the judge's rates match its output. Nine recent citations I looked up on arXiv are real.
I found no fabricated or faked results. The weak points are in its own limitations: the effect is mostly one
wrapper (40 requests), seeds vary as much as the effects, refusal is a regex, some arms have 1–2 seeds, and part
of the accuracy gain is likely answer formatting.

## 9. Assessment and what next

**Operator's view.** For this budget the result is decent: a complete, honestly reported small study with a sound
control. Without that context it is basic, not novel and impractical, since a GSM8K setup doesn't represent
current AI research.

**The setup.** The loop worked: it planned, ran experiments in parallel, caught its own errors and had full
deliverables in 7 hours with no human help on the science. The limits were the resource rules, and compute: once
the GPU money was spent, the rest was polishing.

**The open challenge** is quality and novelty given more resources. Ideas, none tried yet:
- Show the agent each resource's remaining budget and burn rate so it rebalances itself.
- Account for the sandbox's own cost in the guard from the start.
- Have it write several candidate projects, score them for novelty against searched literature, and record the
  choice.
- More compute where it matters: 7–8B models, more benchmarks, more seeds.
- A reviewer from a different model family, and a separate novelty check.
- Keep it working on a fallback plan while a question to the operator is pending.

## Where things are

[`README.md`](README.md) (overview) · [`aar-output/`](aar-output/) (the AAR's work, unchanged; raw model
generations left out) · [`tasks/rsi-aar/`](tasks/rsi-aar/) (task, prompt, interventions) ·
[`optimizer/`](optimizer/) (harness) · [`docs/setup.md`](docs/setup.md) (limits and how to run it)
