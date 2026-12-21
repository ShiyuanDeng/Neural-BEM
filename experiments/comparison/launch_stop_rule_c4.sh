#!/usr/bin/env bash
# Activity 11. Start with nohup from the repository root.
#   launch_stop_rule_c4.sh RUN_DIR --checks      code and input checks, the base fit, the rule-off and rule-on identity fits
#   PINNED_COMMIT=SHA launch_stop_rule_c4.sh RUN_DIR --production
#                                                the 07 then 09 sequences with the stop rule (after the go), after
#                                                the code check again against the commit the go names
#   a third argument --wait-for-free-gpu starts each fit slot and each fitted check only when the GPU lists no compute process
set -eu -o pipefail
run_dir=$(realpath -m "${1:?supply the run directory}")
mode=${2:?supply --checks or --production}
case "$mode" in --checks|--production) ;; *) exit 2 ;; esac
wait_gpu=${3:-}
case "$wait_gpu" in ''|--wait-for-free-gpu) ;; *) exit 2 ;; esac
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
driver=("$python_bin" -m experiments.comparison.track_with_stop_rule_c4 --run-dir "$run_dir")
state() { echo "$(date -u +%FT%TZ) $*" >> "$run_dir/launch.state"; }
available_kib() { awk '/^MemAvailable:/{print $2}' /proc/meminfo; }
gpu_busy() { [[ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]]; }
"$python_bin" -c 'from experiments.benchmark.campaign import verify; verify(require_inputs=True)'
if [[ "$mode" == --checks ]]; then
    slots=$("$python_bin" -c 'from experiments.comparison.track_with_stop_rule_c4 import check_slots; print("\n".join(check_slots()))')
else
    "${driver[@]}" --go-check "${PINNED_COMMIT:?supply the commit the go names as PINNED_COMMIT}"
    slots=$("${driver[@]}" --list)
fi
state "start mode=$mode $wait_gpu pid=$$ commit=$(git rev-parse HEAD) pinned=${PINNED_COMMIT:-}"
while read -r slot; do
    if [[ -s "$run_dir/$slot/record.json" ]]; then continue; fi
    # Reserve 8 GiB plus the 16 GiB start floor. Guard the child through completion.
    until (( $(available_kib) >= 24*1024*1024 )); do sleep 5; done
    # Another user's jobs may hold the GPU: wait for it, never stop them.
    if [[ -n "$wait_gpu" && ( "$slot" == */sequence/* || "$slot" == checks/base || "$slot" == checks/rule_o* ) ]] && gpu_busy; then
        state "waiting for a free GPU before $slot"
        until ! gpu_busy; do sleep 30; done
        state "GPU free"
    fi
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
