#!/usr/bin/env bash
# E2 of choose_measurements_actively: Part A (labels), Part B (the rule) and Part C (permittivity gaps).
# The parts start by their own commands. Part A stops after the labels; Parts B and C wait for their own go.
#
#   setsid nohup nice -n 10 experiments/tell_missed_from_ambiguous/launch.sh 2026-12-24 14 a --test-seeds >/dev/null 2>&1 &
#   setsid nohup nice -n 10 experiments/tell_missed_from_ambiguous/launch.sh 2026-12-24 14 bc >/dev/null 2>&1 &
#
# The third word is a, b, c or bc. Everything after it goes to the label search (part a only). The test seeds need
# --test-seeds, which waits for investigator-fable's go. The report reads the truth and is run by hand at the end.
#
# A development run names a throwaway folder, which Git ignores: RUN=<folder> launch.sh ... a --first-seed 0 ...
# In any other folder every part refuses uncommitted code, and b, c and bc refuse to start until labels.json and
# fits.csv.gz of the run are committed. label.py refuses test seeds in a throwaway folder.
#
# State: <run>/launch.state and <run>/part_*.state.json. Log: <run>/launch.log. To stop: touch <run>/stop (no new fit
# or step starts; the running fits end first). A relaunch continues: fits with a record are not run again.
# There is no stop on time.
#
# One launcher per run folder: a lock on <run>/launch.lock is held by the launcher and by every process it starts, so a
# second launch is refused (exit 2) while any of them lives. If a worker process is killed (exit 7 of a part), the
# launcher waits a minute and goes on by itself, at most twice in one launch. Exit 8: some fits raised in every try and
# are parked in <run>/errors/, and all others have ended; a relaunch runs the parked ones again.
set -u
DATE=${1:?the run date, for example 2026-12-24}
WORKERS=${2:?the number of workers}
PARTS=${3:?the parts to run: a, b, c or bc}
shift 3
case $PARTS in a|b|c|bc) ;; *) echo "the parts are a, b, c or bc, not '$PARTS'" >&2; exit 5 ;; esac
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 1
CODE=experiments/tell_missed_from_ambiguous
RUN=${RUN:-results/active_sensing/${DATE}_tell_missed_from_ambiguous}
STATE=$RUN/launch.state
LOG=$RUN/launch.log
DEVELOPMENT=no
git check-ignore -q "$RUN/labels.json" && DEVELOPMENT=yes
case " $* " in *" --test-seeds "*) DEVELOPMENT=no ;; esac
if [ $DEVELOPMENT = no ] && [ -n "$(git status --porcelain -- $CODE/*.py $CODE/launch.sh solvers/bem_inverse)" ]; then
  echo "uncommitted changes in $CODE or solvers/bem_inverse: commit and push them first" >&2
  exit 4
fi
if [ $DEVELOPMENT = no ] && [ "$PARTS" != a ]; then
  for file in "$RUN/labels.json" "$RUN/fits.csv.gz"; do
    if ! git ls-files --error-unmatch "$file" >/dev/null 2>&1 || ! git diff --quiet HEAD -- "$file"; then
      echo "$file is not committed: commit and push the labels before Parts B and C" >&2
      exit 6
    fi
  done
fi
mkdir -p "$RUN"
exec 9>>"$RUN/launch.lock"
if ! flock -n 9; then
  echo "already running, do not relaunch: launcher $(cat "$RUN/launch.pid" 2>/dev/null) or a process it started holds launch.lock (fuser -v $RUN/launch.lock)" >&2
  exit 2
fi
echo $$ > "$RUN/launch.pid"
cp "$0" "$RUN/launch.sh"
printf '%s\n' 'cases/' 'rule/' 'gaps/' '*.partial' '*.state.json' 'launch.pid' 'launch.lock' '.gitignore' > "$RUN/.gitignore"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${E2_PYTHON:-/home/drdeng/miniconda3/envs/EMNerf/bin/python}       # the tests put a stand-in here
M=experiments.tell_missed_from_ambiguous

RELAUNCHES=0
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
  elif [ $code -eq 7 ] && [ $RELAUNCHES -lt 2 ]; then
    RELAUNCHES=$((RELAUNCHES + 1))
    echo "a worker was killed in $name $(date -u +%FT%TZ): going on in a minute, time $RELAUNCHES of 2" > "$STATE"
    sleep "${RELAUNCH_WAIT:-60}"
    step "$name" "$@"
  elif [ $code -eq 8 ]; then
    echo "fits are parked in $name $(date -u +%FT%TZ), all others ended: $(ls "$RUN/errors" | grep "^${name}_" | grep -v resolved | tr '\n' ' ')" > "$STATE"
    exit 8
  elif [ $code -ne 0 ]; then
    echo "failed at $name with exit $code, $(date -u +%FT%TZ): see launch.log" > "$STATE"
    exit $code
  fi
}

echo "=== launch $(date -u +%FT%TZ), commit $(git rev-parse HEAD), parts $PARTS, $WORKERS workers, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
if [ "$PARTS" = a ]; then
  step part_a $PY -m $M.label run     --out "$RUN" --workers "$WORKERS" "$@"
  step labels $PY -m $M.label collect --out "$RUN"
  echo "Part A done $(date -u +%FT%TZ): commit labels.json and fits.csv.gz; Parts B and C wait for their own go" > "$STATE"
  exit 0
fi
case $PARTS in *b*)
  step part_b  $PY -m $M.rule run     --out "$RUN" --workers "$WORKERS"
  step answers $PY -m $M.rule answers --out "$RUN" ;;
esac
case $PARTS in *c*)
  step part_c $PY -m $M.gaps run     --out "$RUN" --workers "$WORKERS"
  step gaps   $PY -m $M.gaps collect --out "$RUN" ;;
esac
echo "done with parts $PARTS $(date -u +%FT%TZ): commit their results; the report is run by hand after both" > "$STATE"
