#!/usr/bin/env bash
# investigator-fits' jobs for one slot of the card, in the order that decides most (26 December, 04:15 UTC).
# Each part skips what is on disk, so a relaunch goes on. Start it under gpu_slot.sh.
R=results/active_sensing/2026-12-26_next_pair_on_a_circle/round0
P="env PYTHONPATH=solvers:. OMP_NUM_THREADS=2 /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.choose_next_pair"
FEW=close6_f2,close8_f2,close6_f4,close8_f4,close3_f04,close4_f04,close6_f04,close3_f34,close4_f34,close6_f34
$P.poorer run $R 0 16 32 $FEW,kept4_5        # counts of separate minima where the data are few but enough
$P.expected run $R 0 16 6 kept4_5            # the fair ceiling at the fifth pair
$P.poorer run $R 16 16 32 $FEW
$P.poorer run $R 0 32 32 main_2,one_pair_5,mirrored_5,three_near_5
