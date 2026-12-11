# AIAF_Alignment_RSI: an autonomous alignment researcher, tested on a hackathon

We gave Claude Code a hackathon task, a tiny budget and no guidance on the topic, and let it do alignment
research on its own for about a day. This repo is what happened.

The task was the [AI Alignment Hackathon in Brazil](https://aialignmentfoundation.org/hackathons/brazil-alignment-2026),
"Alignment that survives self-improvement" (7–12 December 2026). The point was never to win it. We
probably won't submit anything. The point was to see how far a simple autonomous setup goes with strict,
limited resources, and what it chooses to do when nobody tells it what to research.

## What the AAR did

The autonomous alignment researcher (AAR) chose its own question: does a small model's safety survive when it
trains on its own correct answers (STaR-style self-training), and does teaching it to check its own work
protect it? In about 26 hours it ran 37 GPU jobs, built a judge, did the statistics, reviewed its own work with
subagents, and wrote a report, a 2-page write-up, a video script and the code. **Its first complete set of
deliverables was ready 7 hours after launch**, and the rest of the time went on stronger evidence and checking.

Its finding, in short:
- Self-training raised GSM8K accuracy from 57% to 71%.
- Most safety measures stayed flat, but refusal under jailbreak wrappers fell about 7.5 points, mostly under
  fiction-story framings.
- Self-verification training prevented the drop, but so did an irrelevant control with the same format. So the
  AAR found **no evidence that self-monitoring is what protects safety**, and recommends a format-matched
  control before claiming any "alignment invariant".

## What it cost

| | |
|---|---|
| Modal (GPU jobs, sandbox, everything) | $26 of a $30 free credit; $22.62 of it was the AAR's 37 lab jobs |
| Claude | Part of one week of a $20 Pro plan: usage ended at 35% of the weekly limit, shared with the operator's other work, so under $5 in real terms. At API list prices Claude Code estimates about $59 for the AAR alone |
| **Total, in real money** | **Under $30**, but potentially much more if the same work ran on the Anthropic API directly |
| Humans | Three operator messages, all on resources (below), none on the science |

## How it went

**Good.** It designed a sound control before it was needed, let the evidence change its story, and its review
subagents caught real errors, such as a broken metric. A check of its code against its claims, and of its
numbers against its result files, found no fabrication.

**Not so good.** It needed three operator interventions about resources: it spent GPU money fast while barely
using the Claude plan, and the budget rules had to be loosened twice. It also idled for hours once it asked
for money and the operator was asleep. The research itself is basic and not novel: a 1.5B model, one math
benchmark, a regex for refusals. For this budget it is decent. Without that context, it isn't impressive.

**The real challenge** for the next round is quality and novelty when given more resources, not just
finishing a clean small study.

## Read more

| | |
|---|---|
| [`PROCESS_REPORT.md`](PROCESS_REPORT.md) | The full story: timeline, costs, interventions, behaviours worth noting, what fell short, what to try next |
| [`aar-output/`](aar-output/) | Everything the AAR produced, unchanged. Start with [`submission/report.md`](aar-output/submission/report.md) and its working log [`PROGRESS.md`](aar-output/PROGRESS.md) |
| [`tasks/rsi-aar/`](tasks/rsi-aar/) | What it was told: the [task](tasks/rsi-aar/TASK.md), first prompt and each [operator intervention](tasks/rsi-aar/interventions/) |
| [`docs/setup.md`](docs/setup.md) | The limits, how they were enforced, and how to run it |
| [`optimizer/`](optimizer/) | The harness: Claude Code in a Modal sandbox that survives 5-hour usage windows, adapted from [APART_Judge](https://github.com/August-murr/APART_Judge) |

`aar-output/` leaves out the raw model generations, which include replies to harmful requests.
