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
| Lab: Modal GPU or CPU jobs (`agentctl lab`) | $20 in total, at most $3 and 60 min per job, 3 jobs at once, T4/L4/cpu only | Lab endpoint, ledger in the Modal Dict (`./opt lab`) |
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
