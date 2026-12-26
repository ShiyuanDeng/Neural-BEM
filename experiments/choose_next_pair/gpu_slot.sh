#!/usr/bin/env bash
# One queue for the GPU: at most two fitting jobs on the card at once. Owner: investigator-fits (the coordinator's word).
#
#   GPU_PRIORITY=<number> experiments/choose_next_pair/gpu_slot.sh <command ...>
#
# The command waits until it is first in the queue and one of the two slots is free, then runs holding that slot.
# A lower number goes first (default 5); equal numbers go in the order they came. The queue is the folder
# <run>/gpu_queue: one ticket a waiting job; a ticket whose process has died is removed by the others.
# A slot is the lock on <run>/gpu_slot_<n>.lock, held by this shell and by the command it starts.
# CPU jobs (NEXT_PAIR_DEVICE=cpu) do not use it. There is no stop on time.
set -u
DIR=${GPU_QUEUE_DIR:-results/active_sensing/2026-12-26_next_pair_on_a_circle}
QUEUE=$DIR/gpu_queue
mkdir -p "$QUEUE"
TICKET=$(printf '%02d_%s_%d' "${GPU_PRIORITY:-5}" "$(date +%s%N)" "$$")
printf '%s\n' "$*" > "$QUEUE/$TICKET"
trap 'rm -f "$QUEUE/$TICKET"' EXIT
while true; do
  for other in "$QUEUE"/*; do                       # drop the tickets of dead waiters
    pid=${other##*_}
    [ -e "$other" ] && ! kill -0 "$pid" 2>/dev/null && rm -f "$other"
  done
  first=$(ls "$QUEUE" | sort | head -1)
  if [ "$first" = "$TICKET" ]; then
    for n in 1 2; do
      exec {slot}>>"$DIR/gpu_slot_$n.lock"
      if flock -n "$slot"; then
        rm -f "$QUEUE/$TICKET"
        echo "$(date -u +%H:%M:%S) slot $n: $*" >> "$DIR/gpu_queue.log"
        "$@"
        status=$?
        echo "$(date -u +%H:%M:%S) slot $n free (exit $status): $*" >> "$DIR/gpu_queue.log"
        exit $status
      fi
      exec {slot}>&-
    done
  fi
  sleep 5
done
