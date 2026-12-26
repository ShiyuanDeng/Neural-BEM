#!/bin/bash
# Plan-by-refits with stand-ins drawn from the data, on the CPU: <name> in 4 groups of 4 shapes. Already running: do not relaunch.
cd /home/drdeng/Neural_SDF_BEM_AD_organised
name=$1
seq 0 4 12 | xargs -P 4 -I{} sh -c "env NEXT_PAIR_DEVICE=cpu OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=solvers:. nice -n 10 /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.choose_next_pair.plan posterior results/active_sensing/2026-12-26_next_pair_on_a_circle/round0 {} 4 $name > results/active_sensing/2026-12-26_next_pair_on_a_circle/round0/plan_cpu/${name}_{}.log 2>&1"
echo done > results/active_sensing/2026-12-26_next_pair_on_a_circle/round0/plan_cpu/done_$name.txt
