# Task rsi-aar: autonomous alignment research for the AI Alignment Hackathon in Brazil (Dec 2026)

Claude Code (Sonnet 5.5, Claude Pro plan) runs unattended in the optimizer's CPU sandbox and does a
research project for the hackathon, choosing the track and question itself. There are no
checkpoints and no external judge: it reviews and steers its own work. A human verifies everything
before anything is submitted.

| File | What |
|---|---|
| `TASK.md` | The task: deliverables, self-steering, resources and how to manage them, honesty and safety rules |
| `prompt.md` | The first message |
| `hackathon.md`, `challenge.md` | Text of the hackathon page and the organisers' problem statement (2026-12-08) |
| `build_seed.py` | Builds the starting repo in `.build/seed-rsi-aar/` |

## Resources and how they are enforced

| Resource | Limit | Enforced by |
|---|---|---|
| Claude plan | Pause at 80% of each 5-hour window; the run **ends** at 40% weekly | Runner (`./opt budget`, `--final-week`) |
| Lab: Modal GPU or CPU jobs (`agentctl lab`) | $20 in total ($25 after intervention 2), at most $3 and 60 min per job, 3 jobs at once, T4/L4/cpu only | Lab endpoint, ledger in the Modal Dict (`./opt lab`) |
| Agent sandbox | 1 CPU, 2 GiB, about $0.19 an hour while running | Modal Sandbox size |
| Modal account | $30 monthly credit, no card | Lab refuses jobs when Modal's real monthly charges (billing API) plus reservations would pass $27 |

## Run
```bash
python3 tasks/rsi-aar/build_seed.py --deadline 2026-12-10T23:00Z
cd optimizer
./opt budget --5h 80 --week 40
./opt lab --cap 20.5 --max-job 3 --max-timeout 60 --max-concurrent 3
./opt start rsi-aar --prompt-file ../tasks/rsi-aar/prompt.md --model claude-sonnet-5-5 \
    --seed ../.build/seed-rsi-aar --cpu 1 --memory 2048 --deadline 2026-12-10T23:00Z --final-week
```
Follow it: `./opt status rsi-aar`, `./opt logs rsi-aar -f`, `./opt lab`, Telegram. Get the work:
`./opt pull rsi-aar` (into `optimizer/pulled/rsi-aar`).

## Operator interventions

Every instruction sent to the AAR after launch is listed here. The full text is in `interventions/`;
the AAR's own `state/task.md` on the volume keeps a copy too.

| When (UTC) | What | Why |
|---|---|---|
| 2026-12-08 ~19:00 | Lab guard now holds back the sandbox's cost until the deadline; the agent was told its GPU money was about $5.50, not $9.51 | The plan was barely used, so the run could last until the deadline. The sandbox's running cost could then have used up the Modal credit before the end. |
| 2026-12-08 ~19:20 | Stopped and resumed: model switched from **Sonnet 5.5 to Opus 5.5**; the limit of "a few hundred `claude -p` calls" lifted; told to rebalance toward Claude-based work ([text](interventions/001-rebalance-and-opus.md)) | After 3 h it had used about 2/3 of the Modal credit but only about 3% of weekly plan usage, and it didn't rebalance by itself. |
| 2026-12-09 ~07:45 | Answered its question about the GPU guard (it had stopped to wait overnight): lab budget raised from $20.50 to **$25**; the sandbox hold-back lowered from $0.22/h to $0.15/h (about $3.50 of job room at once, rising $0.15/h); told to keep using the plan (18% of 40% weekly used) and not to block on operator questions ([text](interventions/002-more-gpu-and-keep-going.md)) | The guard grew only about as fast as the sandbox spent, so no GPU job could start, and $2.49 of the lab budget was stuck. The sandbox cost less than assumed, and about $10 of credit was left. The agent stopped for about 3 h waiting for an answer while the operator slept. |
| 2026-12-09 ~10:55 | Account guard made a fixed **$26.70**, no longer time-based (about $2.49 of job room, keeping $3.30 of credit for the sandbox); told it is the last GPU money and to start its queued jobs first ([text](interventions/003-fixed-gpu-guard.md)) | The sandbox really costs about $0.18–0.23/h while active, faster than the $0.15/h reserve, so the room went negative again with $4.13 of lab budget left. The run ends at the 40% weekly limit (about 15 points, 2–3 windows, left), long before the deadline, so reserving until the deadline was too strict. |

These interventions are micromanagement: not ideal, and a limitation of the current setup that should
be solved later. One way would be telling the agent the relative scarcity of each resource and having
it rebalance by itself. The AAR was asked to state them in its report.
