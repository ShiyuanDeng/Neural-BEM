#!/usr/bin/env bash
# E2 of choose_measurements_actively: Part A (labels), Part B (the rule) and Part C (refitted gaps), in order.
# It stops before the report, which reads the truth and is run by hand after the results are committed.
#
#   setsid nohup experiments/tell_missed_from_ambiguous/launch.sh 2026-12-24 14 --test-seeds >/dev/null 2>&1 &
#
# Everything after the workers goes to the label search. The test seeds need --test-seeds, which waits for
# investigator-fable's go. A development run names its folder: RUN=<throwaway folder> launch.sh ... --first-seed 0 ...
#
# State: <run>/launch.state and <run>/part_*.state.json. Log: <run>/launch.log. To stop: touch <run>/stop (no new fit
# or step starts; the running fits end first). A relaunch continues: fits with a record are not run again.
# There is no stop on time.
set -u
DATE=${1:?the run date, for example 2026-12-24}
WORKERS=${2:?the number of workers}
shift 2
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 1
CODE=experiments/tell_missed_from_ambiguous
RUN=${RUN:-results/active_sensing/${DATE}_tell_missed_from_ambiguous}
STATE=$RUN/launch.state
LOG=$RUN/launch.log
if [ -e "$RUN/launch.pid" ] && kill -0 "$(cat "$RUN/launch.pid")" 2>/dev/null; then
  echo "already running as process $(cat "$RUN/launch.pid"): do not relaunch" >&2
  exit 2
fi
case " $* " in *" --test-seeds "*)
  if [ -n "$(git status --porcelain -- $CODE/*.py $CODE/launch.sh solvers/bem_inverse)" ]; then
    echo "uncommitted changes in $CODE or solvers/bem_inverse: commit and push them before the test seeds" >&2
    exit 4
  fi ;;
esac
mkdir -p "$RUN"
echo $$ > "$RUN/launch.pid"
cp "$0" "$RUN/launch.sh"
printf '%s\n' 'cases/' 'rule/' 'gaps/' '*.partial' '*.state.json' 'launch.pid' '.gitignore' > "$RUN/.gitignore"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.tell_missed_from_ambiguous

step() {
  name=$1
  shift
  if [ -e "$RUN/stop" ]; then
    echo "stopped before $name $(date -u +%FT%TZ): the stop file exists" > "$STATE"
    exit 3
  fi
  echo "running $name since $(date -u +%FT%TZ), process $$, $WORKERS workers" > "$STATE"
  echo "=== $name starts $(date -u +%FT%TZ), commit $(git rev-parse HEAD): $*" >> "$LOG"
  began=$(date +%s)
  "$@" >> "$LOG" 2>&1
  code=$?
  echo "=== $name ends with exit $code after $(( $(date +%s) - began )) s, $(date -u +%FT%TZ)" >> "$LOG"
  if [ $code -eq 3 ]; then
    echo "stopped in $name $(date -u +%FT%TZ) by the stop file: a relaunch continues" > "$STATE"
    exit 3
  elif [ $code -ne 0 ]; then
    echo "failed at $name with exit $code, $(date -u +%FT%TZ): see launch.log" > "$STATE"
    exit $code
  fi
}

echo "=== launch $(date -u +%FT%TZ), commit $(git rev-parse HEAD), $WORKERS workers, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
step part_a  $PY -m $M.label run     --out "$RUN" --workers "$WORKERS" "$@"
step labels  $PY -m $M.label collect --out "$RUN"
step part_b  $PY -m $M.rule  run     --out "$RUN" --workers "$WORKERS"
step answers $PY -m $M.rule  answers --out "$RUN"
step part_c  $PY -m $M.gaps  run     --out "$RUN" --workers "$WORKERS"
step gaps    $PY -m $M.gaps  collect --out "$RUN"
echo "done $(date -u +%FT%TZ): commit labels.json, answers.json and gaps.json, then run the report by hand." > "$STATE"
