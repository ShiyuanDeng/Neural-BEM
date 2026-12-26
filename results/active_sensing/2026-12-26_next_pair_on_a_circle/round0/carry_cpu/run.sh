#!/bin/bash
# The carried-answer check on the CPU: 8 groups of 8 shapes (200-263), one thread each. Already running: do not relaunch.
cd /home/drdeng/Neural_SDF_BEM_AD_organised
seq 200 8 256 | xargs -P 8 -I{} sh -c 'env NEXT_PAIR_DEVICE=cpu OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=solvers:. nice -n 10 /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.choose_next_pair.carry run results/active_sensing/2026-12-26_next_pair_on_a_circle/round0 {} 8 kept > results/active_sensing/2026-12-26_next_pair_on_a_circle/round0/carry_cpu/{}.log 2>&1'
echo done > results/active_sensing/2026-12-26_next_pair_on_a_circle/round0/carry_cpu/done.txt
