#!/bin/bash
# The six-arm warm-refit comparison on the CPU: 24 groups of 8 shapes, 12 at a time, one thread each. Already running: do not relaunch.
cd /home/drdeng/Neural_SDF_BEM_AD_organised
for first in $(seq 0 8 56) $(seq 200 8 256) $(seq 300 8 356); do echo $first; done | xargs -P 12 -I{} sh -c 'env NEXT_PAIR_DEVICE=cpu OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=solvers:. nice -n 10 /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.choose_next_pair.warm run results/active_sensing/2026-12-26_next_pair_on_a_circle/round0 {} 8 kept > results/active_sensing/2026-12-26_next_pair_on_a_circle/round0/warm6_cpu/{}.log 2>&1'
echo done > results/active_sensing/2026-12-26_next_pair_on_a_circle/round0/warm6_cpu/done.txt
