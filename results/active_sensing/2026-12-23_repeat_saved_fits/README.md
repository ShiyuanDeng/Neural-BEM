# Saved development fits repeated on the freeze 789c5e96c

23 December 2026. `run.py` repeats five long fits and 24 saved ones (four ordinary and four ended by a numerical failure, per layout).
`fits.json` has one line a fit, `compare.json` the comparison with the first records.

- 26 of the 26 fits with a first record and below the budget end in the same state and misfit, bit for bit.
- The five long fits also equal their runs on `a01453d8a` (`../2026-12-23_try_the_series_budget/`), with the same sums of series terms.
  Seed 1 MANY 1 and seed 2 MANY 173 meet the budget of 4,000,000 terms.
- None of the 12 numerical failures is parked by the check of errors kept inside a stage; each counts one failed solve, so unknown work.
