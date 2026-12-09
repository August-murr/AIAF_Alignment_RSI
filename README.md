# AIAF_Alignment_RSI

An autonomous alignment researcher (AAR) working on the
[AI Alignment Hackathon in Brazil](https://aialignmentfoundation.org/hackathons/brazil-alignment-2026),
"Alignment that survives self‑improvement" (December 7–12, 2026).

This is a test of autonomous alignment research: how far a simple setup gets with strict, limited
resources and no human guidance on the topic. Claude Code runs unattended and chooses its own track
and research question. It runs experiments, writes the report and reviews its own work. A human
verifies everything afterwards, and nothing is submitted without that review.

## The setup

| Part | What |
|---|---|
| **The AAR** | Claude Code (Sonnet 5.5) in a Modal CPU sandbox, run by `optimizer/`. It survives restarts, pauses for the Claude plan's usage windows, and messages the operator on Telegram. |
| **The task** | `tasks/rsi-aar/`: produce a research report, the hackathon's 2-page write-up, a 3-minute video script and the code. No checkpoints and no external judge; it judges and steers itself by the hackathon's criteria. |
| **The lab** | GPU (T4, L4) and CPU jobs on Modal that the AAR starts with `agentctl lab`, outside its own sandbox, under an enforced budget. |

### Resources and how they are enforced

| Resource | Limit | Enforced by |
|---|---|---|
| Claude Pro plan | Pause at 80% of each 5-hour window; the run **ends** at 40% weekly usage (shared with the operator's own use) | The runner reads Claude Code's usage reports (`./opt budget`, `--final-week`) |
| Modal lab jobs | $20 ($25 after intervention 2), at most $3 and 60 min per job, 3 at once, T4/L4/cpu only | The lab endpoint on Modal, with a ledger the AAR can't write (`./opt lab`) |
| Modal account | $30 monthly credit, no card | New lab jobs are refused when Modal's real monthly charges (billing API) plus reservations would pass $27, so the AAR's sandbox keeps running |
| Wall clock | Wrap-up at 2026-12-10 23:00 UTC at the latest | Runner deadline |

The AAR never holds Modal credentials. Its lab requests go through the sandbox's root-owned runner.
Lab jobs run as an unprivileged user that can't reach the Modal API. This was tested: even a job that
installs `modal` itself gets `AuthError`.

## What the AAR is told

Read these to see exactly what it sees:

1. [`optimizer/runtime/SYSTEM.md`](optimizer/runtime/SYSTEM.md): appended to Claude Code's system
   prompt. It covers restarts, git, `PROGRESS.md`, `setup.sh`, Telegram (`agentctl say/ask`) and
   finishing.
2. [`tasks/rsi-aar/prompt.md`](tasks/rsi-aar/prompt.md): the first message.
3. [`tasks/rsi-aar/TASK.md`](tasks/rsi-aar/TASK.md): **the task itself**. It covers the deliverables,
   self-steering, resources and how to manage them, honesty and safety rules, and time. The copy in the
   AAR's repo has `{{DEADLINE}}` filled in by `build_seed.py`.
4. [`tasks/rsi-aar/hackathon.md`](tasks/rsi-aar/hackathon.md) and
   [`tasks/rsi-aar/challenge.md`](tasks/rsi-aar/challenge.md): text of the hackathon page and the
   organisers' problem statement, as of 2026-12-08.
5. Tool help it reads at the start: `agentctl lab help` and `agentctl budget`, in
   [`optimizer/runtime/agentctl`](optimizer/runtime/agentctl).
6. Messages the runner sends during the run, all in
   [`optimizer/runtime/runner.py`](optimizer/runtime/runner.py):
   - "continue" nudges;
   - pause and resume notes;
   - two budget warnings near the end of the weekly budget (`budget_warnings`);
   - the refusal of an early `agentctl done` (`refuse_early_done`);
   - the final message when the weekly budget is used up;
   - your Telegram messages.

## Running it

Everything runs from `optimizer/`. Secrets go in `optimizer/.env` (git-ignored; the template is
`optimizer/.env.example`). See [`tasks/rsi-aar/README.md`](tasks/rsi-aar/README.md) for the launch command.

| Command | What |
|---|---|
| `./opt status rsi-aar` | State, pauses, plan usage |
| `./opt logs rsi-aar [-f]` | What the AAR is doing |
| `./opt lab` | Lab jobs, spending, budget left (`./opt lab --log JOB` for a job's output) |
| `./opt pull rsi-aar` | Copy its work to `optimizer/pulled/rsi-aar/` |
| `./opt stop rsi-aar` | Stop it |
| `./opt budget --5h 80 --week 40` | Pause points |

The optimizer's design, tests and pitfalls: [`optimizer/README.md`](optimizer/README.md).

## What existed before the hackathon

- The optimizer was taken from [APART_Judge](https://github.com/August-murr/APART_Judge). Its core is
  persistence, usage scheduling and Telegram.
- Added during the hackathon week: the lab, the weekly end of a run, `agentctl budget`, the
  account guard, and the task.
- All research is done by the AAR during the week.

## Status

- Launched 2026-12-08 at about 15:50 UTC on Sonnet 5.5.
- Switched to Opus 5.5 at about 19:20 UTC, after the operator stepped in to rebalance resources: see
  [Operator interventions](tasks/rsi-aar/README.md#operator-interventions).
- 2026-12-09 at about 07:45 UTC: resumed after waiting overnight on a question to the operator. Lab budget
  raised to $25 and the agent told to keep using the plan (intervention 2).
