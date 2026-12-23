#!/usr/bin/env bash
# E1 of choose_measurements_actively: every truth-free step in order, then the masking test and the locked picks.
# It stops before the report, which reads the truth and is run by hand after picks.json is committed.
#
#   setsid nohup experiments/choose_measured_views/launch.sh 2026-12-23 8 >/dev/null 2>&1 &
#
# State: <run>/launch.state. Log: <run>/launch.log. To stop: touch <run>/stop (no new fit, search or step starts).
# A relaunch continues: fits and searches that have a record are not run again. There is no stop on time.
set -u
DATE=${1:?the run date, for example 2026-12-23}
WORKERS=${2:-8}
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 1
RUN=results/active_sensing/${DATE}_choose_measured_views
STATE=$RUN/launch.state
LOG=$RUN/launch.log
mkdir -p "$RUN"
if [ -e "$RUN/launch.pid" ] && kill -0 "$(cat "$RUN/launch.pid")" 2>/dev/null; then
  echo "already running as process $(cat "$RUN/launch.pid"): do not relaunch" >&2
  exit 2
fi
echo $$ > "$RUN/launch.pid"
cp "$0" "$RUN/launch.sh"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.choose_measured_views

step() {
  name=$1
  shift
  if [ -e "$RUN/stop" ]; then
    echo "stopped before $name $(date -u +%FT%TZ): the stop file exists" > "$STATE"
    exit 3
  fi
  echo "running $name since $(date -u +%FT%TZ), process $$, $WORKERS workers" > "$STATE"
  echo "=== $name starts $(date -u +%FT%TZ): $*" >> "$LOG"
  began=$(date +%s)
  "$@" >> "$LOG" 2>&1
  code=$?
  echo "=== $name ends with exit $code after $(( $(date +%s) - began )) s, $(date -u +%FT%TZ)" >> "$LOG"
  if [ $code -ne 0 ]; then
    echo "failed at $name with exit $code, $(date -u +%FT%TZ): see launch.log" > "$STATE"
    exit $code
  fi
}

echo "=== launch $(date -u +%FT%TZ), commit $(git rev-parse HEAD), $WORKERS workers, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
step base_check      $PY -m $M.tree     --run-date "$DATE" --base-check --workers "$WORKERS"
step tree            $PY -m $M.tree     --run-date "$DATE" --all --workers "$WORKERS"
step collect         $PY -m $M.tree     --run-date "$DATE" --collect
step scores          $PY -m $M.scores   --run-date "$DATE" --workers "$WORKERS"
step full_gap        $PY -m $M.full_gap --run-date "$DATE" --workers "$WORKERS"
step scores_masked   $PY -m $M.scores   --run-date "$DATE" --workers "$WORKERS" --masked
step full_gap_masked $PY -m $M.full_gap --run-date "$DATE" --workers "$WORKERS" --masked
step picks           $PY -m $M.picks    --run-date "$DATE"
echo "done $(date -u +%FT%TZ): picks locked. Commit picks.json, then run the report by hand." > "$STATE"
