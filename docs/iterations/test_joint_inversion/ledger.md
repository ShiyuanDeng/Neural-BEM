# Test joint inversion on TG-002

Investigator-placement owns local checks, paired runs, splits and evaluation.
The coordinator owns [01, supplied examples](01_check_supplied_examples/plan.md).
Use only TG-002, one centred start. No grids, restarts or external sets.
The package's independent cohorts are outside this scope.

[Smoke](smoke.json) has eight seen objects. [Reserve](reserve.json) has two
other TG-002 objects. Keep them out of development. All repeats of a
shape stay together. These ten historic objects cannot support a fresh
population claim. Seed 2027010101 assigned opaque IDs. Only the evaluator
and simulator open the manifests. Treat the earlier 0.1036 and 0.0942 area
errors and 8,722 versus estimated 3,500 factors as historical claims only.

| Batch | Parent | Split and comparison | Gain in shape loss | Time ratio | Added failures | Decision and next |
| --- | --- | --- | --- | --- | --- | --- |
| [R00 local](02_check_local_solver/results.md) | 01 | First three smoke cases, one circle fit | — | — | One crossing | Revise the checkpoint assertion in 03 |
| [R00 fallback](03_check_invalid_endpoint/results.md) | 02 | Same saved trace, 2.29 s wall | — | — | Invalid endpoint kept | Keep fallback, charge 4 links. R01 main cap next, about 75 s |
