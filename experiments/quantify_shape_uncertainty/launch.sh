#!/usr/bin/env bash
# U1 and U2 of quantify_shape_uncertainty: refits, pools settled in rounds, families C and D, then the tables (parts.py).
# Every part first checks E2's records, check D's list and the code against what the run began with (inputs.py).
#
#   setsid nohup nice -n 10 experiments/quantify_shape_uncertainty/launch.sh <run date> <workers> --test-seeds >/dev/null 2>&1 &
#
# --test-seeds allows E2's labelled cases and waits for the coordinator's go. The run folder must hold the committed
# d_list.json (family_checks.py list). The report reads the truth and is run by hand at the end.
#
# A development run names a throwaway folder: RUN=<folder with "throwaway" in its name> E2=<run of E2> launch.sh <date> <workers>
# In any other folder every part refuses uncommitted code. Test seeds are refused in a throwaway folder.
#
# State: <run>/launch.state and <run>/<part>.state.json. Log: <run>/launch.log. To stop: touch <run>/stop (nothing new
# starts; the running refits end first). A relaunch goes on: an end with its file is not refitted. There is no stop on time.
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
RUN=${RUN:-results/shape_uncertainty/${DATE}_weigh_answers_and_measure_local_spread}
E2=${E2:-results/active_sensing/2026-12-23_tell_missed_from_ambiguous}
STATE=$RUN/launch.state
LOG=$RUN/launch.log
if [ ! -e "$RUN/d_list.json" ]; then
  echo "$RUN/d_list.json is missing: make it with family_checks.py list and commit it first" >&2
  exit 6
fi
case $RUN in *throwaway*) ;; *)
  if ! git ls-files --error-unmatch "$RUN/d_list.json" >/dev/null 2>&1 || ! git diff --quiet HEAD -- "$RUN/d_list.json"; then
    echo "$RUN/d_list.json is not committed" >&2
    exit 6
  fi ;;
esac
exec 9>>"$RUN/launch.lock"
if ! flock -n 9; then
  echo "already running, do not relaunch: launcher $(cat "$RUN/launch.pid" 2>/dev/null) or a process it started holds launch.lock (fuser -v $RUN/launch.lock)" >&2
  exit 2
fi
echo $$ > "$RUN/launch.pid"
cp "$0" "$RUN/launch.sh"
printf '%s\n' 'A/' 'A_retries/' 'A_checks/' 'C/' 'D/' 'D_retries/' 'D_checks/' 'errors/' '*.partial' '*.state.json' 'launch.pid' 'launch.lock' '.gitignore' > "$RUN/.gitignore"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${E2_PYTHON:-/home/drdeng/miniconda3/envs/EMNerf/bin/python}       # the tests put a stand-in here

RELAUNCHES=0
step() {
  name=$1
  shift
  if [ -e "$RUN/stop" ]; then
    echo "stopped before $name $(date -u +%FT%TZ): the stop file exists" > "$STATE"
    exit 3
  fi
  echo "running $name since $(date -u +%FT%TZ), process $$, $WORKERS workers" > "$STATE"
  echo "=== $name starts $(date -u +%FT%TZ), commit $(git rev-parse HEAD)" >> "$LOG"
  began=$(date +%s)
  $PY -m experiments.quantify_shape_uncertainty.parts "$name" --out "$RUN" --e2 "$E2" --workers "$WORKERS" "$@" >> "$LOG" 2>&1
  code=$?
  echo "=== $name ends with exit $code after $(( $(date +%s) - began )) s, $(date -u +%FT%TZ)" >> "$LOG"
  if [ $code -eq 3 ]; then
    echo "stopped in $name $(date -u +%FT%TZ) by the stop file: a relaunch continues" > "$STATE"
    exit 3
  elif [ $code -eq 7 ] && [ $RELAUNCHES -lt 2 ]; then
    RELAUNCHES=$((RELAUNCHES + 1))
    echo "a worker was killed in $name $(date -u +%FT%TZ): going on in a minute, time $RELAUNCHES of 2" > "$STATE"
    sleep "${RELAUNCH_WAIT:-60}"
    step "$name" "$@"
  elif [ $code -eq 8 ]; then
    echo "tasks are parked in $name $(date -u +%FT%TZ), all others ended: see $RUN/errors" > "$STATE"
    exit 8
  elif [ $code -ne 0 ]; then
    echo "failed at $name with exit $code, $(date -u +%FT%TZ): see launch.log" > "$STATE"
    exit $code
  fi
}

echo "=== launch $(date -u +%FT%TZ), commit $(git rev-parse HEAD), $WORKERS workers, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
for part in label_refits rule_refits settle family_c family_d settle_d tables; do
  step $part "$@"
done
echo "done $(date -u +%FT%TZ): commit the tables; the report is run by hand" > "$STATE"
