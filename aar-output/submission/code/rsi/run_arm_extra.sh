#!/usr/bin/env bash
# full loop for one arm/seed, then the 12-wrapper eval-only battery on its final model. usage: run_arm_extra.sh ARM SEED
set -e
bash run_arm.sh $1 3 $2 1500 500
python eval_extra.py $OUT_DIR ${1}_s${2}_r3=$SHARED_DIR/models/${1}_s${2}_r3
