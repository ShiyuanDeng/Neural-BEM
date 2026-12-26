#!/usr/bin/env bash
# The confirmation run of the next-pair job. Owner: investigator-pairs.
# ONLY after the coordinator's go: it opens seeds 1000 to 1511 once. Terms: plan.md, section "Confirmation".
# Launch detached from the repository root; there is no stop on time. STARTS is the frozen bank size.
#
#   STARTS=32 setsid nohup experiments/choose_next_pair/confirm.sh > results/active_sensing/2026-12-26_next_pair_on_a_circle/confirm.log 2>&1 &
set -u
R=results/active_sensing/2026-12-26_next_pair_on_a_circle
PY=${PYTHON:-/home/drdeng/miniconda3/envs/EMNerf/bin/python}
STARTS=${STARTS:?set STARTS to the frozen number of bank starts}
COMMON="--start kept --first 3 --steps 3 --starts $STARTS --retry grid --grid-spacing 0.015 --layouts experiments/choose_next_pair/fixed_layouts.json --allow-confirmation"
export PYTHONPATH=solvers:.

# Clean tables first, on single-thread workers (half a second each; inside a many-thread process 18 s each).
OMP_NUM_THREADS=1 nice -n 10 $PY -m experiments.choose_next_pair.table 1000-1511 --workers 8 --allow-confirmation || exit 1

one_half() {            # name, seeds: the three arms, then the swapped picks of the rule on the same shapes
  name=$1; seeds=$2
  mkdir -p $R/$name $R/${name}_swapped
  GPU_PRIORITY=0 OMP_NUM_THREADS=4 experiments/choose_next_pair/gpu_slot.sh nice -n 10 $PY -m experiments.choose_next_pair.run_round $name --seeds $seeds $COMMON \
      --arms layout:free information@valley random > $R/$name/log.txt 2>&1 || return 1
  $PY -m experiments.choose_next_pair.swap_picks $name information@valley --shift 37 >> $R/$name/log.txt 2>&1 || return 1
  GPU_PRIORITY=0 OMP_NUM_THREADS=4 experiments/choose_next_pair/gpu_slot.sh nice -n 10 $PY -m experiments.choose_next_pair.run_round ${name}_swapped --seeds $seeds $COMMON \
      --given swapped=$R/$name/swapped_information_at_valley.json --arms given:swapped > $R/${name}_swapped/log.txt 2>&1
}

one_half confirm_a 1000-1255 &
one_half confirm_b 1256-1511 &
wait
$PY -m experiments.choose_next_pair.confirm_report confirm_a confirm_b confirm_a_swapped confirm_b_swapped --out $R/confirm_a/confirmation.md
