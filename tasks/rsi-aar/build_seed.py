#!/usr/bin/env python3
"""Starting repository of the task (./opt start --seed DIR).

  python3 tasks/rsi-aar/build_seed.py [--out .build/seed-rsi-aar] [--deadline 2026-12-10T23:00Z]
"""
import argparse
import shutil
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO / ".build/seed-rsi-aar"))
    ap.add_argument("--deadline", default="2026-12-10T23:00Z")
    a = ap.parse_args()
    out = Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    for d in ("submission/code", "submission/figures"):
        (out / d).mkdir(parents=True)
        (out / d / ".gitkeep").write_text("")
    deadline = datetime.fromisoformat(a.deadline.replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M UTC")
    task = (HERE / "TASK.md").read_text().replace("{{DEADLINE}}", deadline)
    assert "{{" not in task
    (out / "TASK.md").write_text(task)
    for f in ("hackathon.md", "challenge.md"):
        shutil.copy(HERE / f, out / f)
    (out / "PROGRESS.md").write_text("# Progress\n\nNothing yet. Start with TASK.md, hackathon.md and challenge.md.\n")
    (out / "setup.sh").write_text("#!/usr/bin/env bash\n# Run on every sandbox start. Put installs here.\nset -e\n")
    (out / "setup.sh").chmod(0o755)
    (out / ".gitignore").write_text("__pycache__/\n*.pyc\n.cache/\ndata/raw/\nlab_results/**/*.safetensors\n*.bin\n")
    print(f"seed in {out}, deadline {deadline}")


if __name__ == "__main__":
    main()
