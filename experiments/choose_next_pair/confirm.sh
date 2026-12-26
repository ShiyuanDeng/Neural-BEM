#!/usr/bin/env bash
# The confirmation run of the next-pair job. Owner: investigator-pairs.
# ONLY after the coordinator's go: with its defaults it opens seeds 1000 to 1511 once. Terms: plan.md, section "Confirmation".
# Launch detached from the repository root; there is no stop on time.
#
#   setsid nohup experiments/choose_next_pair/confirm.sh > results/active_sensing/2026-12-26_next_pair_on_a_circle/confirm.log 2>&1 &
#
# A dry run of the same commands on development shapes: PREFIX=dry_confirm SEEDS_A=392-455 SEEDS_B=456-519 PRIORITY=1 confirm.sh
set -u
R=results/active_sensing/2026-12-26_next_pair_on_a_circle
PY=${PYTHON:-/home/drdeng/miniconda3/envs/EMNerf/bin/python}
PREFIX=${PREFIX:-confirm}
SEEDS_A=${SEEDS_A:-1000-1255}
SEEDS_B=${SEEDS_B:-1256-1511}
PRIORITY=${PRIORITY:-0}
# Frozen search: 32 bank starts at a shape's first fit, then 16 and the carried answer; when no state passes, 32 starts round
# the best end with all numbers free, then the grid of 280 circle starts.
COMMON="--start kept --first 3 --steps 3 --starts 32 --later-starts 16 --retry both --grid-spacing 0.015 --layouts experiments/choose_next_pair/fixed_layouts.json --allow-confirmation"
export PYTHONPATH=solvers:.

# Clean tables first, on single-thread workers (half a second each; inside a many-thread process 18 s each).
OMP_NUM_THREADS=1 nice -n 10 $PY -m experiments.choose_next_pair.table $SEEDS_A,$SEEDS_B --workers 8 --allow-confirmation || exit 1

one_half() {            # name, seeds: the three arms, then the swapped picks of the rule on the same shapes
  name=$1; seeds=$2
  mkdir -p $R/$name $R/${name}_swapped
  GPU_PRIORITY=$PRIORITY OMP_NUM_THREADS=4 experiments/choose_next_pair/gpu_slot.sh nice -n 10 $PY -m experiments.choose_next_pair.run_round $name --seeds $seeds $COMMON \
      --arms layout:free information@valley random > $R/$name/log.txt 2>&1 || return 1
  $PY -m experiments.choose_next_pair.swap_picks $name information@valley --shift 37 >> $R/$name/log.txt 2>&1 || return 1
  GPU_PRIORITY=$PRIORITY OMP_NUM_THREADS=4 experiments/choose_next_pair/gpu_slot.sh nice -n 10 $PY -m experiments.choose_next_pair.run_round ${name}_swapped --seeds $seeds $COMMON \
      --given swapped=$R/$name/swapped_information_at_valley.json --arms given:swapped > $R/${name}_swapped/log.txt 2>&1
}

one_half ${PREFIX}_a $SEEDS_A &
one_half ${PREFIX}_b $SEEDS_B &
wait
$PY -m experiments.choose_next_pair.confirm_report ${PREFIX}_a ${PREFIX}_b ${PREFIX}_a_swapped ${PREFIX}_b_swapped --out $R/${PREFIX}_a/confirmation.md
date -u
