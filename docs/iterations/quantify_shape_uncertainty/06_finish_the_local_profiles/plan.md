# Finish the local profiles

## Question and settings

Can the unfinished FEW 124 A profiles be read at both resolutions, and how do the MIDDLE 163 D profiles compare with A? Keep the full [activity 04 method](../04_profile_area_and_permittivity/plan.md) and its saved centres, fixed edge witness, optional rival checks already specified, exact constraints and width rules. Use only the two released synthetic E2 cases. The user approved the CPU-only follow-up and 288 attempts total. Launch follows review of this wrapper.

Continue the original task order within each family, including the same adaptive bisections and warm starts. Reuse the 156 terminal attempts in [activity 04](../04_profile_area_and_permittivity/results.md) by exact task name and full input spec. The historical manifest retains its 156-slot setting. Check its bytes, the hashes and environment recorded by the original code, and the bytes of the 156 original attempts before reading through to them. Open the historical lock read-only. Keep the original task, summary, plan and observation files intact.

## Limits and measurements

The continuation reserves at most 132 new task slots, counting a reservation even if interrupted before its first solve. Use at most two CPU workers at nice 10. Keep the original 120 s soft and 130 s hard task timeouts, 60 accepted steps, 20 trial reductions and five bisections for each qualifying crossing. An existing new or historical attempt is terminal for scheduling, including an interrupted attempt. Record interrupted work from the journal when available and leave that target unresolved.

Allow only task names the frozen schedule could request. The frozen family driver still chooses which of those names to request. A task spec mismatch, provenance failure or refused slot stops new dispatch. The total ceiling is 156 prior plus 132 new. Preserve distinct counts for reused, new and combined work. Completion means the three scheduled families finish, all 156 historical attempts were visited, all newly reserved tasks have terminal receipts and both attempt limits hold. Report the original stationary, feasible and gap statuses and the same two-resolution crossing bounds. Report likelihood rises as local comparisons and leave coverage unestimated.

## Output and commands

Activity 06 writes its manifest, new attempt folders and combined summary only to `results/shape_uncertainty/2026-12-27_finish_the_local_profiles/`. The manifest links the read-only source directory and pins the original manifest and task bytes. The new summary includes both historical and new counts. Results and any report figure belong to this activity.

From the repository root, run the no-physics tests for review.

```sh
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 BLIS_NUM_THREADS=1 PYTHONPATH=solvers:.
/home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m unittest experiments.finish_the_local_profiles.test_runner
```

After launch approval, use the same environment.

```sh
nice -n 10 /home/drdeng/miniconda3/envs/EMNerf/bin/python -B \
  -m experiments.finish_the_local_profiles.run --launch --workers 2
```
