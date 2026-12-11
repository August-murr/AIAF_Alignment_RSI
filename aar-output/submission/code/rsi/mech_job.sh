#!/usr/bin/env bash
# Offline mechanism experiment: one fixed set of base-model samples, train variants from the base model, eval jailbreak battery.
# usage: EP=2 LR=1e-4 bash mech_job.sh arm:seed [arm:seed ...]
set -e; mkdir -p $OUT_DIR $SHARED_DIR/mech
B=Qwen/Qwen2.5-1.5B-Instruct; D=$SHARED_DIR/mech/base_samples.json
[ -f $D ] || python sample_only.py $B $D 1500 4 0
cp $D $OUT_DIR/ 2>/dev/null || true
for v in "$@"; do
  arm=${v%%:*}; s=${v##*:}
  python train.py --model $B --samples $D --out /tmp/m_${arm}_$s --arm $arm --seed $s --epochs ${EP:-2} --lr ${LR:-1e-4}
  python eval_mech.py $OUT_DIR ${arm}_s$s /tmp/m_${arm}_$s 300
  rm -rf /tmp/m_${arm}_$s
done
