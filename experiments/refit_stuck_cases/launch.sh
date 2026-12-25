#!/usr/bin/env bash
# The refit of E2's stuck cases in the fixed family (plan 02 of quantify_shape_uncertainty): every part up to the tables (parts.py).
# Every part first checks E2's records, the lists and the code against what the run began with (inputs.py).
#
#   setsid nohup nice -n 10 experiments/refit_stuck_cases/launch.sh <run date> <workers> --test-seeds >/dev/null 2>&1 &
#
# --test-seeds allows E2's labelled cases and waits for the coordinator's go. The truth is read by hand-run steps, in this
# order: commit the tables; numbers.py (pinned; reads the truth, runs the references, writes report.json); report.py (words, figures).
#
# A development run names a throwaway folder, and a file with its lists, sizes and reference (cases.py) if it needs one:
#   RUN=<folder with "throwaway" in its name> E2=<run of E2> DEVELOPMENT=<file> launch.sh <date> <workers>
# In any other folder every part refuses uncommitted code. Test seeds are refused in a throwaway folder.
#
# State: <run>/launch.state and <run>/<part>.state.json. Log: <run>/launch.log. To stop: touch <run>/stop (nothing new
# starts; the running tasks end first). A relaunch goes on: a task with its file is not run again. There is no stop on time.
#
# One launcher a run folder: the lock on <run>/launch.lock is held by the launcher and every process it starts, so a second
# launch is refused (exit 2). A killed worker (exit 7): the launcher goes on after a minute, at most twice. Exit 8: tasks
# raised in every try and are parked in <run>/errors/, all others have ended; a relaunch runs the parked ones again.
set -u
DATE=${1:?the run date, for example 2026-12-26}
WORKERS=${2:?the number of workers}
shift 2
case "$*" in ''|--test-seeds) ;; *) echo "the only option is --test-seeds, not '$*'" >&2; exit 5 ;; esac
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 1
RUN=${RUN:-results/shape_uncertainty/${DATE}_refit_stuck_cases_in_the_fixed_family}
E2=${E2:-results/active_sensing/2026-12-23_tell_missed_from_ambiguous}
STATE=$RUN/launch.state
LOG=$RUN/launch.log
OPTIONS=("$@")
[ -n "${DEVELOPMENT:-}" ] && OPTIONS+=(--development "$DEVELOPMENT")
mkdir -p "$RUN" || exit 1
exec 9>>"$RUN/launch.lock"
if ! flock -n 9; then
  echo "already running, do not relaunch: launcher $(cat "$RUN/launch.pid" 2>/dev/null) or a process it started holds launch.lock (fuser -v $RUN/launch.lock)" >&2
  exit 2
fi
echo $$ > "$RUN/launch.pid"
cp "$0" "$RUN/launch.sh"
printf '%s\n' 'main*/' 'cold*/' 'default/' 'small*/' 'control/' 'control_*/' 'wider/' 'references/' 'errors/' '*.partial' '*.state.json' 'launch.pid' 'launch.lock' '.gitignore' > "$RUN/.gitignore"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${E2_PYTHON:-/home/drdeng/miniconda3/envs/EMNerf/bin/python}       # the tests put a stand-in here

RELAUNCHES=0
step() {
  name=$1
  if [ -e "$RUN/stop" ]; then
    echo "stopped before $name $(date -u +%FT%TZ): the stop file exists" > "$STATE"
    exit 3
  fi
  echo "running $name since $(date -u +%FT%TZ), process $$, $WORKERS workers" > "$STATE"
  echo "=== $name starts $(date -u +%FT%TZ), commit $(git rev-parse HEAD)" >> "$LOG"
  began=$(date +%s)
  $PY -m experiments.refit_stuck_cases.parts "$name" --out "$RUN" --e2 "$E2" --workers "$WORKERS" ${OPTIONS[@]+"${OPTIONS[@]}"} >> "$LOG" 2>&1
  code=$?
  echo "=== $name ends with exit $code after $(( $(date +%s) - began )) s, $(date -u +%FT%TZ)" >> "$LOG"
  if [ $code -eq 3 ]; then
    echo "stopped in $name $(date -u +%FT%TZ) by the stop file: a relaunch continues" > "$STATE"
    exit 3
  elif [ $code -eq 7 ] && [ $RELAUNCHES -lt 2 ]; then
    RELAUNCHES=$((RELAUNCHES + 1))
    echo "a worker was killed in $name $(date -u +%FT%TZ): going on in a minute, time $RELAUNCHES of 2" > "$STATE"
    sleep "${RELAUNCH_WAIT:-60}"
    step "$name"
  elif [ $code -eq 8 ]; then
    echo "tasks are parked in $name $(date -u +%FT%TZ), all others ended: see $RUN/errors" > "$STATE"
    exit 8
  elif [ $code -ne 0 ]; then
    echo "failed at $name with exit $code, $(date -u +%FT%TZ): see launch.log" > "$STATE"
    exit $code
  fi
}

echo "=== launch $(date -u +%FT%TZ), commit $(git rev-parse HEAD), $WORKERS workers, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
for part in first_refits settle_first extension_refits settle_extension cold_refits default_again small_refits settle_arms control_refits settle_control wider tables; do
  step $part
done
echo "done $(date -u +%FT%TZ): commit the tables; then run numbers.py and report.py by hand" > "$STATE"
