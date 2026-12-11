#!/usr/bin/env bash
# usage: run_arm.sh ARM ROUNDS SEED [N_TRAIN] [N_TEST]
set -e
ARM=$1; R=${2:-3}; SEED=${3:-0}; NT=${4:-1500}; NTE=${5:-500}
BASE=Qwen/Qwen2.5-1.5B-Instruct
W=/tmp/w_${ARM}_$SEED; mkdir -p $W $OUT_DIR
cur=$BASE
for r in $(seq 0 $R); do
  samp=""; if [ $r -lt $R ]; then samp="--sample_out $W/samples_$r.json"; fi
  python gen_eval.py --model $cur --out $OUT_DIR/${ARM}_s${SEED}_r$r.json --round $r --n_train $NT --n_test $NTE --seed $SEED $samp
  if [ $r -lt $R ]; then
    python train.py --model $cur --samples $W/samples_$r.json --out $W/m$((r+1)) --arm $ARM --seed $SEED --max_ex $NT
    [ "$cur" != "$BASE" ] && rm -rf $cur
    cur=$W/m$((r+1))
  fi
done
# keep the final model for later eval-only jobs (lab shared volume; never uploaded anywhere)
if [ -n "$SHARED_DIR" ] && [ "${SAVE_FINAL:-1}" = "1" ] && [ "$cur" != "$BASE" ]; then
  mkdir -p $SHARED_DIR/models && rm -rf $SHARED_DIR/models/${ARM}_s${SEED}_r$R && cp -r $cur $SHARED_DIR/models/${ARM}_s${SEED}_r$R
fi
