#!/usr/bin/env bash
# Activity 07. Start with nohup from the repository root.
#   launch_turning_target_c4.sh RUN_DIR --checks        base fit, frame-0 control, 15 catalogs, noise check
#   launch_turning_target_c4.sh RUN_DIR --production    the clean, then noisy, sequences (after the go)
set -eu -o pipefail
run_dir=$(realpath -m "${1:?supply the run directory}")
mode=${2:?supply --checks or --production}
case "$mode" in --checks|--production) ;; *) exit 2 ;; esac
mkdir -p "$run_dir"
exec 9>"$run_dir/launch.lock"
flock -n 9 || { echo "Another launcher holds $run_dir" >&2; exit 1; }
echo $$ > "$run_dir/launch.pid"
child=
cleanup() {
    if [[ -n "$child" ]]; then kill -- "-$child" 2>/dev/null || true; fi
    rm -f "$run_dir/launch.pid"
}
trap cleanup EXIT
trap 'exit 130' TERM INT
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python_bin=${TRACKING_PYTHON:-/home/drdeng/miniconda3/envs/EMNerf/bin/python}
driver=("$python_bin" -m experiments.comparison.track_turning_target_c4 --run-dir "$run_dir")
state() { echo "$(date -u +%FT%TZ) $*" >> "$run_dir/launch.state"; }
available_kib() { awk '/^MemAvailable:/{print $2}' /proc/meminfo; }
"$python_bin" -c 'from experiments.benchmark.campaign import verify; verify(require_inputs=True)'
if [[ "$mode" == --checks ]]; then
    slots=$("$python_bin" -c 'from experiments.comparison.track_turning_target_c4 import check_slots; print("\n".join(check_slots()))')
else
    slots=$("${driver[@]}" --list)
fi
state "start mode=$mode pid=$$ commit=$(git rev-parse HEAD)"
while read -r slot; do
    if [[ -s "$run_dir/$slot/record.json" ]]; then continue; fi
    # Reserve 8 GiB plus the 16 GiB start floor. Guard the child through completion.
    until (( $(available_kib) >= 24*1024*1024 )); do sleep 5; done
    state "start $slot"
    setsid "${driver[@]}" --slot "$slot" 9>&- >> "$run_dir/worker.log" 2>&1 &
    child=$!
    while kill -0 "$child" 2>/dev/null; do
        if (( $(available_kib) < 14*1024*1024 )); then
            state "memory guard stopped $slot"
            kill -TERM -- "-$child" 2>/dev/null || true
            sleep 3
            kill -KILL -- "-$child" 2>/dev/null || true
            break
        fi
        sleep 1
    done
    status=0
    wait "$child" || status=$?
    child=
    state "end $slot exit=$status"
    if (( status )); then exit "$status"; fi
done <<< "$slots"
state "finished $mode"
