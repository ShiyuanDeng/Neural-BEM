# The terms of the log series of 4,015 development fits, added up

23 December 2026, `series_cap.py` at `d89997924`, budget 8,000,000 terms, no cap on one series, 16 workers.
`series_cap.json` has the counts, `fits.csv.gz` one line a fit. The full records (`fits/`, `fits.json`) stay local.

- All 2,629 passing fits end in the same state and misfit as without a bound, bit for bit. So do the 1,383 others with a first record.
- Largest sum of a passing fit: FEW 744,554, MIDDLE 581,972, MANY 346,874. None is above 1 million.
- Largest sum of a fit that does not pass, without the three slow ones: 2,596,823.
- The three slow fits: seed 1 MANY 1 meets 8 million; seed 2 MANY 173 ends by itself at 7,585,027; seed 6 FEW 0 at 1,731,811.
- So a budget of 4,000,000 ends 2 of the 4,015 fits, and no passing one.

The first replay, `../2026-12-23_measure_the_longest_series/`, had a cap of 131,072 on one series and was stopped after its
passing fits; two of them met that cap and no longer passed. This run replaces it.
