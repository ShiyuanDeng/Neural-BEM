#!/bin/bash
# investigator-claude, 19 December 2026: plan 02 of assess_shape_encoding_ideas, the 46 arm slots of
# docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/plan.md.
# One fit at a time on the GPU. A slot whose record exists is skipped, so a restart never repeats a fit.
# DO NOT RELAUNCH while launch.pid names a live process. Do not stop a fit for time.
cd /home/drdeng/Neural_SDF_BEM_AD_organised || exit 1
RUN=2026-12-19
L=results/bem/truth_band_starts/$RUN
if [ -f $L/launch.pid ] && kill -0 "$(cat $L/launch.pid)" 2>/dev/null; then
  echo "already running, pid $(cat $L/launch.pid); not relaunched" >&2
  exit 1
fi
echo $$ > $L/launch.pid
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
P=/home/drdeng/miniconda3/envs/EMNerf/bin/python
D=experiments.comparison.check_truth_band_starts
echo "$(date -u +%FT%TZ) RUN START pid=$$ commit=$(git rev-parse HEAD)" >> $L/launch.state
$P -m $D --list > $L/slots.txt 2>> $L/launch.log
while read -r case arm; do
  if [ -f "$L/${case}__${arm}.json" ]; then
    echo "$(date -u +%FT%TZ) skip $case $arm: record exists" >> $L/launch.state
    continue
  fi
  echo "$(date -u +%FT%TZ) start $case $arm" >> $L/launch.state
  $P -m $D "$case" --arm "$arm" --run-date $RUN >> $L/launch.log 2>&1 < /dev/null
  echo "$(date -u +%FT%TZ) end $case $arm exit=$?" >> $L/launch.state
done < $L/slots.txt
echo "$(date -u +%FT%TZ) RUN DONE" >> $L/launch.state
