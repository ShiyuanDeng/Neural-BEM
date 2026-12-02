#!/bin/bash
# Activity 44, the main run after both checks passed: every arm once on both sets, then the lock of each set.
# Detached, one line per step in main_run.log, a state file per fit arm, no time stop. The commands are the plan's.
cd /home/drdeng/Neural_SDF_BEM_AD_organised || exit 1
export PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/test_repaired_birth_blind
RUN=results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind
LOG=$RUN/main_run.log
WORKERS=10
step() {  # step <log file> <command...>
  local out=$1; shift
  echo "$(date -u +%H:%M:%S) start: $*" >> $LOG
  "$@" > "$out" 2>&1 || { echo "$(date -u +%H:%M:%S) MAIN RUN FAILED at: $*" >> $LOG; exit 1; }
  echo "$(date -u +%H:%M:%S) done:  $(tail -1 "$out" | cut -c1-120)" >> $LOG
}
echo "$(date -u +%H:%M:%S) main run starts, pid $$, $WORKERS workers per fit arm" >> $LOG
for S in discs ellipses; do
  ROOT=$RUN; [ "$S" = ellipses ] && ROOT=$RUN/ellipses
  for N in april october; do step $ROOT/$N.log $PY -B $E/pipeline.py --set $S run_networks --release $N; done
  step $ROOT/bim.log $PY -B $E/pipeline.py --set $S run_bim
  step $ROOT/fit.log $PY -B $E/pipeline.py --set $S run_fit --workers $WORKERS
  step $ROOT/repaired.log $PY -B $E/run_repaired.py --set $S --workers $WORKERS
  step $ROOT/selectors.log $PY -B $E/run_selectors.py --set $S
  step $ROOT/lock_outputs.log $PY -B $E/pipeline.py --set $S lock_outputs
done
echo "$(date -u +%H:%M:%S) MAIN RUN DONE" >> $LOG
