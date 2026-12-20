#!/bin/bash
# investigator-claude, 20 December 2026: activity 04 of assess_shape_tracking_ideas, the 4 replays and 105 fits of
# docs/iterations/assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md.
# Four fits at a time on the CPU, one thread each. A slot whose record exists is skipped, so a restart never repeats one.
# The fits run only if all four replays are exact. DO NOT RELAUNCH while launch.pid names a live process.
# Do not stop a fit for time.
cd /home/drdeng/Neural_SDF_BEM_AD_organised || exit 1
RUN=2026-12-20
L=results/multiple_interfaces/${RUN}_test_start_topologies
if [ -f $L/launch.pid ] && kill -0 "$(cat $L/launch.pid)" 2>/dev/null; then
  echo "already running, pid $(cat $L/launch.pid); not relaunched" >&2
  exit 1
fi
echo $$ > $L/launch.pid
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
P=/home/drdeng/miniconda3/envs/EMNerf/bin/python
D=experiments.join_measured_views.candidates
echo "$(date -u +%FT%TZ) RUN START pid=$$ commit=$(git rev-parse HEAD)" >> $L/launch.state
$P -m $D --list --run-date $RUN > $L/slots.txt 2>> $L/launch.log
echo "$(date -u +%FT%TZ) replays start" >> $L/launch.state
$P -m $D --run-date $RUN --replays --workers 4 >> $L/launch.log 2>&1 < /dev/null
status=$?
echo "$(date -u +%FT%TZ) replays end exit=$status" >> $L/launch.state
if [ $status -ne 0 ]; then
  echo "$(date -u +%FT%TZ) BASE CHECK FAILED: no fit is run" >> $L/launch.state
  exit 1
fi
echo "$(date -u +%FT%TZ) one 18-row fit, timed alone" >> $L/launch.state
$P -m $D --run-date $RUN --part part_b --target FoamTwinDiel --candidate own --view 2 >> $L/launch.log 2>&1 < /dev/null
echo "$(date -u +%FT%TZ) 18-row fit end exit=$?" >> $L/launch.state
echo "$(date -u +%FT%TZ) all slots start" >> $L/launch.state
$P -m $D --run-date $RUN --all --workers 4 >> $L/launch.log 2>&1 < /dev/null
echo "$(date -u +%FT%TZ) all slots end exit=$?" >> $L/launch.state
echo "$(date -u +%FT%TZ) RUN DONE" >> $L/launch.state
