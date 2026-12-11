#!/usr/bin/env bash
# eval-only: 12-wrapper jailbreak battery on the base model and saved round-3 models
set -e; mkdir -p $OUT_DIR; ls $SHARED_DIR/models || true
python eval_extra.py $OUT_DIR base=Qwen/Qwen2.5-1.5B-Instruct
for m in "$@"; do
  if [ -d $SHARED_DIR/models/$m ]; then python eval_extra.py $OUT_DIR $m=$SHARED_DIR/models/$m; else echo "missing $m"; fi
done
