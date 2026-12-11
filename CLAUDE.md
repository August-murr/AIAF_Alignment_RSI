# Notes for Claude Code sessions

- `optimizer/` is copied from APART_Judge's optimizer (long-running Claude Code tasks on Modal) and
  adapted here. Read `optimizer/README.md` before changing it. Changes made in this repo:
  - Modal objects are prefixed `aiaf-optimizer`.
  - The APART judge files are no longer in the image.
  - The lab: `control/lab.py`, `lab_worker.py`, the lab functions in `cloud.py`, the `/lab/*`
    endpoints in `web.py`, `agentctl lab` and `./opt lab`.
  - `--final-week` ends a task at the weekly pause point instead of sleeping until the reset.
  - `agentctl budget` shows usage.
- Secrets live in `optimizer/.env` (git-ignored). Never print them, pass them on a command line, or commit them.
- The task is in `tasks/rsi-aar/`. Nothing is submitted to the hackathon without the user's own review.
- `aar-output/` is a verbatim copy of what the autonomous researcher produced. Don't edit, move or reformat anything in it. Our own writing goes in `README.md`, `PROCESS_REPORT.md` and `docs/`.
- `tasks/rsi-aar/README.md` and `interventions/` record every message the operator sent to the AAR after launch.
