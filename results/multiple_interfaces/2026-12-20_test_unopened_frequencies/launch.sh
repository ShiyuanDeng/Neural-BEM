#!/bin/bash
# investigator-claude, 20 December 2026: activity 05 of assess_shape_tracking_ideas, the blocks of
# docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plan.md.
# Our fits first, block by block inside the budget of 150, four at a time on the CPU; then the three comparators
# on every block that ran, one after another. The driver opens a row only with the pushed freeze and the go below.
# A step that has a record is skipped, so a restart repeats nothing. DO NOT RELAUNCH while launch.pid names a live
# process. Do not stop a run for time.
cd /home/drdeng/Neural_SDF_BEM_AD_organised || exit 1
RUN=2026-12-20
L=results/multiple_interfaces/${RUN}_test_unopened_frequencies
if [ -f $L/launch.pid ] && kill -0 "$(cat $L/launch.pid)" 2>/dev/null; then
  echo "already running, pid $(cat $L/launch.pid); not relaunched" >&2
  exit 1
fi
echo $$ > $L/launch.pid
export PYTHONPATH=solvers:.
P=/home/drdeng/miniconda3/envs/EMNerf/bin/python
D=experiments.join_measured_views.unopened
GO="Coordinator, 20 December 2026: Then the go: after the 04 review fixes and these, export and run detached, freeze, score once, write results.md with one figure per block. Budget 150 of our fits plus comparator runs."
echo "$(date -u +%FT%TZ) RUN START pid=$$ commit=$(git rev-parse HEAD)" >> $L/launch.state
$P -m $D run --run-date $RUN --go "$GO" --workers 4 >> $L/launch.log 2>&1 < /dev/null
status=$?
echo "$(date -u +%FT%TZ) our fits end exit=$status" >> $L/launch.state
if [ $status -ne 0 ]; then
  echo "$(date -u +%FT%TZ) STOPPED: our fits did not end cleanly; no comparator is run" >> $L/launch.state
  exit 1
fi
echo "$(date -u +%FT%TZ) comparators start" >> $L/launch.state
$P -m $D comparators --run-date $RUN >> $L/launch.log 2>&1 < /dev/null
echo "$(date -u +%FT%TZ) comparators end exit=$?" >> $L/launch.state
echo "$(date -u +%FT%TZ) RUN DONE" >> $L/launch.state
