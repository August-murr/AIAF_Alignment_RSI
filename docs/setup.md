# Setup, limits and how to run it

This is the technical side of the experiment: how the researcher was run, what limited it, and how those
limits were enforced. The story of what happened is in [`../PROCESS_REPORT.md`](../PROCESS_REPORT.md).

## The parts

| Part | What |
|---|---|
| **The AAR** | Claude Code (Sonnet 5.5, then Opus 5.5) in a Modal CPU sandbox, run by `optimizer/`. It survives restarts, pauses for the Claude plan's usage windows, and messages the operator on Telegram. |
| **The task** | `tasks/rsi-aar/`: produce a research report, the hackathon's 2-page write-up, a 3-minute video script and the code. No checkpoints and no external judge; it judges and steers itself by the hackathon's criteria. |
| **The lab** | GPU (T4, L4) and CPU jobs on Modal that the AAR starts with `agentctl lab`, outside its own sandbox, under an enforced budget. |

## Resources and how they are enforced

| Resource | Limit | Enforced by |
|---|---|---|
| Claude Pro plan | Pause at 80% of each 5-hour window; the run **ends** at 40% weekly usage (shared with the operator's own use) | The runner reads Claude Code's usage reports (`./opt budget`, `--final-week`) |
| Modal lab jobs | $20 at launch, **$25** after intervention 2; at most $3 and 60 min per job, 3 at once, T4/L4/cpu only | The lab endpoint on Modal, with a ledger the AAR can't write (`./opt lab`) |
| Modal account | $30 monthly credit, no card | New lab jobs are refused when Modal's real monthly charges (billing API) plus reservations would pass a guard. It began as $27 minus an allowance for the sandbox until the deadline, and ended as a fixed **$26.70** after intervention 3 |
| Wall clock | Wrap-up at 2026-12-10 23:00 UTC at the latest | Runner deadline |

The AAR never held Modal credentials. Its lab requests go through the sandbox's root-owned runner, which
relays them to a Modal web endpoint with a token the agent can't read. Lab jobs run as an unprivileged user
that can't reach the Modal API. This was tested: even a job that installs `modal` itself gets `AuthError`.

Runaway protection: every job has a time limit that code inside the GPU container enforces. A 5-minute
scheduler on Modal cancels any job still running 15 minutes past its limit and charges it in full. Modal's own
function timeout (3 h 10 min) is the last stop. Each job's worst-case cost is reserved before it starts.
None of this depends on the agent being awake.

## What the AAR is told

Read these to see exactly what it saw:

1. [`optimizer/runtime/SYSTEM.md`](../optimizer/runtime/SYSTEM.md): appended to Claude Code's system prompt.
   It covers restarts, git, `PROGRESS.md`, `setup.sh`, Telegram (`agentctl say/ask`) and finishing.
2. [`tasks/rsi-aar/prompt.md`](../tasks/rsi-aar/prompt.md): the first message.
3. [`tasks/rsi-aar/TASK.md`](../tasks/rsi-aar/TASK.md): **the task itself**: deliverables, self-steering,
   resources and how to manage them, honesty and safety rules, and time. The copy the agent saw is
   [`aar-output/TASK.md`](../aar-output/TASK.md), with the deadline filled in.
4. [`tasks/rsi-aar/hackathon.md`](../tasks/rsi-aar/hackathon.md) and
   [`tasks/rsi-aar/challenge.md`](../tasks/rsi-aar/challenge.md): the hackathon page and the organisers'
   problem statement, as of 2026-12-08.
5. Tool help it read at the start: `agentctl lab help` and `agentctl budget`, in
   [`optimizer/runtime/agentctl`](../optimizer/runtime/agentctl).
6. Messages the runner sent during the run, all in
   [`optimizer/runtime/runner.py`](../optimizer/runtime/runner.py): "continue" nudges; pause and resume notes;
   two budget warnings near the end of the weekly budget; the refusal of an early `agentctl done`; and the
   final message when the weekly budget is used up.
7. Everything the operator sent after launch: [`tasks/rsi-aar/interventions/`](../tasks/rsi-aar/interventions/).

## Running it

Everything runs from `optimizer/`. Secrets go in `optimizer/.env` (git-ignored; the template is
`optimizer/.env.example`). The launch commands are in [`tasks/rsi-aar/README.md`](../tasks/rsi-aar/README.md).

| Command | What |
|---|---|
| `./opt status rsi-aar` | State, pauses, plan usage |
| `./opt logs rsi-aar [-f]` | What the AAR is doing (`--all` for every run) |
| `./opt lab` | Lab jobs, spending, budget left (`./opt lab --log JOB` for a job's output) |
| `./opt lab --cap 25 --account-guard 26.7` | Change the lab budget or the account guard |
| `./opt pull rsi-aar` | Copy its work to `optimizer/pulled/rsi-aar/` |
| `./opt resume rsi-aar --model M --prompt-file F` | Continue it, optionally with a new model and an instruction |
| `./opt stop rsi-aar` | Stop it |
| `./opt budget --5h 80 --week 40` | Pause points |

The optimizer's design, tests and pitfalls: [`optimizer/README.md`](../optimizer/README.md).

## Cleaning up after a run

- The deployed Modal app (`aiaf-optimizer`) keeps a 5-minute scheduler running. It costs very little, but
  stop it from the Modal dashboard or with `modal app stop aiaf-optimizer` if you are done.
- Rotate the Modal token, the Telegram bot token and the Claude token that were in `optimizer/.env`. The
  Modal token was pasted in a chat during setup.
- Raw generations from the experiments (including the small model's replies to harmful requests) are not in
  this repo. They are in `optimizer/pulled/rsi-aar/private_gens/` and `lab_results/` (git-ignored), and on the
  Modal volume.

## Where the optimizer came from

The optimizer was taken from [APART_Judge](https://github.com/August-murr/APART_Judge). Its core is
persistence, usage scheduling and Telegram. Added for this experiment: the lab, the weekly end of a run,
`agentctl budget`, the account guard, `./opt resume --model`, and the task. All the research was done by the
AAR during the run.
