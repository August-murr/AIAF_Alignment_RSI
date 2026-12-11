#!/usr/bin/env bash
# Resumable version of run_arm.sh: per-round models and results are kept in $SHARED_DIR/ckpt/ARM_sSEED, so a job that hits the
# 60-min limit can be continued by submitting the same command again. usage: run_arm_resumable.sh ARM SEED [ROUNDS]
set -e
ARM=$1; SEED=$2; R=${3:-3}; NT=1500; NTE=500
BASE=Qwen/Qwen2.5-1.5B-Instruct; C=$SHARED_DIR/ckpt/${ARM}_s$SEED; mkdir -p $C $OUT_DIR
model() { if [ $1 -eq 0 ]; then echo $BASE; else echo $C/m$1; fi; }
for r in $(seq 0 $R); do
  cur=$(model $r)
  if [ ! -f $C/${ARM}_s${SEED}_r$r.json ] || { [ $r -lt $R ] && [ ! -f $C/samples_$r.json ]; }; then
    samp=""; if [ $r -lt $R ]; then samp="--sample_out $C/samples_$r.json"; fi
    python gen_eval.py --model $cur --out $C/${ARM}_s${SEED}_r$r.json --round $r --n_train $NT --n_test $NTE --seed $SEED $samp
  fi
  cp $C/${ARM}_s${SEED}_r$r.json $OUT_DIR/; cp $C/${ARM}_s${SEED}_r$r.gens.json $OUT_DIR/ 2>/dev/null || true
  if [ $r -lt $R ] && [ ! -f $C/m$((r+1))/config.json ]; then
    rm -rf $C/m$((r+1))_tmp
    python train.py --model $cur --samples $C/samples_$r.json --out $C/m$((r+1))_tmp --arm $ARM --seed $SEED --max_ex $NT
    mv $C/m$((r+1))_tmp $C/m$((r+1))
  fi
done
mkdir -p $SHARED_DIR/models; rm -rf $SHARED_DIR/models/${ARM}_s${SEED}_r$R; cp -r $C/m$R $SHARED_DIR/models/${ARM}_s${SEED}_r$R
python eval_extra.py $OUT_DIR ${ARM}_s${SEED}_r$R=$SHARED_DIR/models/${ARM}_s${SEED}_r$R
echo ALL_DONE
