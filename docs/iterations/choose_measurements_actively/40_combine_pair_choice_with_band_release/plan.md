# Combine pair choice with band release

30 December 2026 · Activity 40 · Investigation only

The user asks to combine the sensor rule with the earlier atlas and the
gradual release of frequency, shape and update bands. They chose a review
of saved evidence and a test design. No competing fits or default changes.
Activities 38 and 39 have separate owners.

## Questions and checks

1. Trace [the survey](../../../../experiments/shape_continuation/atlas_survey.py)
   through Git. Which policy used it, which parts were proposals, and which
   parts run today? Flag any ambiguity.
2. Trace the current pair rule and the three controls through the
   [inverse chain](../../../reference/inverse_information_chain.md). Compare
   what a controller can see with what a benchmark scorer can see.
3. Use saved runs to check feasibility and failure modes. Specify a measured
   decision for each action, a worked sequence, stops and a fair comparison
   that separates sensor choice from continuation.

## Scope and budget

Read repository history, source and saved summaries only. Zero new fits,
simulations or acquisitions. For the proposed test keep TG-002, one centred
start, real readings, recovered contrast, lowest-frequency band-1 warm-up,
modal Müller, slider and no localization. Mark any departure in older runs.

From the repository root, use these read-only commands and follow their
paths to the original records.

```sh
git log --follow --oneline -- experiments/shape_continuation/atlas_survey.py
git log --all --oneline --extended-regexp --regexp-ignore-case --grep='atlas|shape band|update band|release'
rg -in 'atlas|release|band|pair' experiments/shape_continuation solvers/bem_inverse docs/iterations/choose_measurements_actively
cat docs/reference/inverse_information_chain.md
```

Success means a traceable policy, explicit limits on transfer and a
reproducible comparison plan. Record findings, dates, measurements and
links in [results.md](results.md) here. No new raw output or figures.
