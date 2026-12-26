#!/usr/bin/env bash
# investigator-fits' jobs for one slot of the card. Start it under gpu_slot.sh.
# It runs the lines of <run>/fits_todo.txt from the top, one at a time, until none is left; each line is the part of a
# command after "python -m experiments.choose_next_pair." (for example: poorer run <run> 0 16 32 main_2).
# Lines may be added or reordered while it runs. What was started is listed in <run>/fits_done.txt.
# Every part skips what is on disk, so a line can be given again.
R=results/active_sensing/2026-12-26_next_pair_on_a_circle/round0
TODO=$R/fits_todo.txt
while true; do
  line=$(flock "$TODO.lock" sh -c "head -1 '$TODO'; sed -i 1d '$TODO'")
  [ -z "$line" ] && break
  echo "$(date -u +%H:%M:%S) $line" >> "$R/fits_done.txt"
  env PYTHONPATH=solvers:. OMP_NUM_THREADS=2 /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.choose_next_pair.$line
done
