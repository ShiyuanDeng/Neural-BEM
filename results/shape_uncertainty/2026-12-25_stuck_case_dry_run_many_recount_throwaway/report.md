# The refit of E2's stuck cases in the fixed family

Worded by `experiments/refit_stuck_cases/report.py` (SHA-256 80c2a061b1b9, commit e9f4fe163) from the numbers in `report.json` (pinned code 5f447bc72c94, commit e9f4fe163). All of it is descriptive. The tolerances are working ones (area error below 0.1, image error below 0.35); the user has not set them.

**A development run.** The lines of the readings are for the plan's 103 cases (87 MANY) and are printed only to test the report.

## The readings

- **2. Wrong returns at 20 starts:** 0. none. **Under the policy to 40:** 0. none.
- **2. Differing pairs at 20 starts:** 0. none. **Under the policy to 40:** 0. none.
- **1. A passing state in most cases:** any data pass at 20 starts in 4 of 5 MANY cases (the line is 44 of 87: not met).
- **3. Recovered at 20 starts:** 4 of 5 cases: low yield (a majority of 103 is 52; 10 or fewer is low yield).
- **3b. Wrong returns against recovered cases at 20 starts:** 0 against 4.
- **6. Control:** of 5 cases, 5 had an end that does not pass, 2 a candidate from such an end, 0 a differing candidate.
- **7. No candidate of A through the extension:** 1 of the 5 cases whose truth passes (from 10 of 93 on, the source's directed search is to be discussed): 12 MANY. Not recovered under the policy: 1 (no candidate through the extension: 1). Of these, the cold loop recovered none; the reference none; apart, the 9-number family 12 MANY.
- **4 and 5** are the paired counts and the bins below. No line says what does the work, and no threshold is read.

### Beside reading 1, at 20 starts

| Cases | Of | Any data pass | A candidate | Recovered |
|---|---|---|---|---|
| MANY | 5 | 4 | 4 | 4 |
| all | 5 | 4 | 4 | 4 |

## Part A: the refits of the stored ends

### Outcomes without the truth

Each pool settled on its own.

| Starts | Cases | Of | a differing pair | a candidate, no differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | flag: any data pass | flag: a candidate | flag: a differing pair | flag: a failed local check | More than one group | Returned but not trusted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MANY | 5 | 0 | 4 | 0 | 0 | 0 | 1 | 4 | 4 | 0 | 0 | 0 | 0 |
| 1 | all | 5 | 0 | 4 | 0 | 0 | 0 | 1 | 4 | 4 | 0 | 0 | 0 | 0 |
| 2 | MANY | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 2 | all | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 5 | MANY | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 5 | all | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 10 | MANY | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 10 | all | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 20 | MANY | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |
| 20 | all | 5 | 0 | 4 | 0 | 1 | 0 | 0 | 4 | 4 | 0 | 0 | 0 | 0 |

### Cases by the first tested budget with a candidate (0: none)

| Cases | Budgets |
|---|---|
| MANY | 0: 1, 1: 4 |
| all | 0: 1, 1: 4 |

### Recovery

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MANY | 5 | 4 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 1 | all | 5 | 4 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 2 | MANY | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 2 | all | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 5 | MANY | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 5 | all | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 10 | MANY | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 10 | all | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 20 | MANY | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 20 | all | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |

### The cases that went on past 20, with their own denominator

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | MANY | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 40 | all | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### All cases under the policy "stop at 20 with a candidate, else go on"

These are not full pools for every case.

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | MANY | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |
| 40 | all | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 4 |

### The work of the policy, the mean of a case

| Starts | Cases | Added factorisations | Added seconds | From scratch, factorisations | From scratch, seconds |
|---|---|---|---|---|---|
| 40 | MANY | 8,959 | 192 | 15,437 | 384 |
| 40 | all | 8,959 | 192 | 15,437 | 384 |

### Single attempts of the first 20 starts

| Method | candidate | stationary point above the limit | not checked | edge | no minimum | no allowed start | no stored state | starts |
|---|---|---|---|---|---|---|---|---|
| A from E2's end | 71 | 25 | 0 | 9 | 10 | 6 | 0 | 100 |
| A from the circle | 36 | 11 | 0 | 43 | 9 | 1 | 0 | 100 |
| smaller family from E2's end | 0 | 169 | 0 | 14 | 5 | 6 | 0 | 100 |
| A from E2's end, all 40 starts of the cases that went on | 0 | 54 | 0 | 6 | 17 | 1 | 0 | 40 |

## Part B: the methods, pair by pair

Main is family A from E2's end. The methods differ in many things at once, so no cause is named.

### Main against A from the circle

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MANY | a checked candidate | 1 | 5 | 2 | 2 | 0 | 1 |
| MANY | a checked candidate | 2 | 5 | 3 | 1 | 0 | 1 |
| MANY | a checked candidate | 5 | 5 | 4 | 0 | 0 | 1 |
| MANY | a checked candidate | 10 | 5 | 4 | 0 | 0 | 1 |
| MANY | a checked candidate | 20 | 5 | 4 | 0 | 0 | 1 |
| MANY | any valid pass | 1 | 5 | 2 | 2 | 0 | 1 |
| MANY | any valid pass | 2 | 5 | 3 | 1 | 0 | 1 |
| MANY | any valid pass | 5 | 5 | 4 | 0 | 0 | 1 |
| MANY | any valid pass | 10 | 5 | 4 | 0 | 0 | 1 |
| MANY | any valid pass | 20 | 5 | 4 | 0 | 0 | 1 |
| MANY | recovered | 1 | 5 | 2 | 2 | 0 | 1 |
| MANY | recovered | 2 | 5 | 3 | 1 | 0 | 1 |
| MANY | recovered | 5 | 5 | 4 | 0 | 0 | 1 |
| MANY | recovered | 10 | 5 | 4 | 0 | 0 | 1 |
| MANY | recovered | 20 | 5 | 4 | 0 | 0 | 1 |
| all | a checked candidate | 1 | 5 | 2 | 2 | 0 | 1 |
| all | a checked candidate | 2 | 5 | 3 | 1 | 0 | 1 |
| all | a checked candidate | 5 | 5 | 4 | 0 | 0 | 1 |
| all | a checked candidate | 10 | 5 | 4 | 0 | 0 | 1 |
| all | a checked candidate | 20 | 5 | 4 | 0 | 0 | 1 |
| all | any valid pass | 1 | 5 | 2 | 2 | 0 | 1 |
| all | any valid pass | 2 | 5 | 3 | 1 | 0 | 1 |
| all | any valid pass | 5 | 5 | 4 | 0 | 0 | 1 |
| all | any valid pass | 10 | 5 | 4 | 0 | 0 | 1 |
| all | any valid pass | 20 | 5 | 4 | 0 | 0 | 1 |
| all | recovered | 1 | 5 | 2 | 2 | 0 | 1 |
| all | recovered | 2 | 5 | 3 | 1 | 0 | 1 |
| all | recovered | 5 | 5 | 4 | 0 | 0 | 1 |
| all | recovered | 10 | 5 | 4 | 0 | 0 | 1 |
| all | recovered | 20 | 5 | 4 | 0 | 0 | 1 |

### The work of the two, the mean of a case: main | A from the circle

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MANY | 1 | 320 | 662 | 2.79 | 12.3 | 515 | 663 | 5.51 | 12.3 | 0 | 0 | 0 | 0 |
| MANY | 2 | 452 | 1,135 | 3.89 | 17.8 | 843 | 1,136 | 8.87 | 17.8 | 0 | 0 | 0 | 0 |
| MANY | 5 | 1,586 | 3,582 | 29.6 | 89.4 | 2,915 | 3,583 | 50.5 | 89.4 | 74 | 67 | 0 | 0 |
| MANY | 10 | 2,531 | 6,794 | 45.8 | 140 | 6,084 | 6,795 | 156 | 140 | 137 | 101 | 0 | 0 |
| MANY | 20 | 5,904 | 14,133 | 121 | 309 | 11,853 | 14,134 | 307 | 309 | 340 | 374 | 0 | 0 |
| all | 1 | 320 | 662 | 2.79 | 12.3 | 515 | 663 | 5.51 | 12.3 | 0 | 0 | 0 | 0 |
| all | 2 | 452 | 1,135 | 3.89 | 17.8 | 843 | 1,136 | 8.87 | 17.8 | 0 | 0 | 0 | 0 |
| all | 5 | 1,586 | 3,582 | 29.6 | 89.4 | 2,915 | 3,583 | 50.5 | 89.4 | 74 | 67 | 0 | 0 |
| all | 10 | 2,531 | 6,794 | 45.8 | 140 | 6,084 | 6,795 | 156 | 140 | 137 | 101 | 0 | 0 |
| all | 20 | 5,904 | 14,133 | 121 | 309 | 11,853 | 14,134 | 307 | 309 | 340 | 374 | 0 | 0 |

### Main against default again

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MANY | any valid pass | 1 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 2 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 5 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 10 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 20 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 1 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 2 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 5 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 10 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 20 | 5 | 0 | 4 | 0 | 1 |

### The work of the two, the mean of a case: main | default again

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MANY | 1 | 320 | 154 | 2.79 | 1.92 | 515 | 349 | 5.51 | 4.64 | 0 | 1 | 1 | 0 |
| MANY | 2 | 452 | 309 | 3.89 | 3.22 | 843 | 700 | 8.87 | 8.21 | 0 | 1 | 1 | 0 |
| MANY | 5 | 1,586 | 890 | 29.6 | 15.4 | 2,915 | 2,220 | 50.5 | 36.3 | 74 | 3 | 3 | 0 |
| MANY | 10 | 2,531 | 1,873 | 45.8 | 66.3 | 6,084 | 5,426 | 156 | 176 | 137 | 4 | 4 | 0 |
| MANY | 20 | 5,904 | 3,541 | 121 | 125 | 11,853 | 9,490 | 307 | 311 | 340 | 11 | 9 | 0 |
| all | 1 | 320 | 154 | 2.79 | 1.92 | 515 | 349 | 5.51 | 4.64 | 0 | 1 | 1 | 0 |
| all | 2 | 452 | 309 | 3.89 | 3.22 | 843 | 700 | 8.87 | 8.21 | 0 | 1 | 1 | 0 |
| all | 5 | 1,586 | 890 | 29.6 | 15.4 | 2,915 | 2,220 | 50.5 | 36.3 | 74 | 3 | 3 | 0 |
| all | 10 | 2,531 | 1,873 | 45.8 | 66.3 | 6,084 | 5,426 | 156 | 176 | 137 | 4 | 4 | 0 |
| all | 20 | 5,904 | 3,541 | 121 | 125 | 11,853 | 9,490 | 307 | 311 | 340 | 11 | 9 | 0 |

### Main against smaller family from E2's end

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MANY | a checked candidate | 1 | 5 | 0 | 4 | 0 | 1 |
| MANY | a checked candidate | 2 | 5 | 0 | 4 | 0 | 1 |
| MANY | a checked candidate | 5 | 5 | 0 | 4 | 0 | 1 |
| MANY | a checked candidate | 10 | 5 | 0 | 4 | 0 | 1 |
| MANY | a checked candidate | 20 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 1 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 2 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 5 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 10 | 5 | 0 | 4 | 0 | 1 |
| MANY | any valid pass | 20 | 5 | 0 | 4 | 0 | 1 |
| MANY | recovered | 1 | 5 | 0 | 4 | 0 | 1 |
| MANY | recovered | 2 | 5 | 0 | 4 | 0 | 1 |
| MANY | recovered | 5 | 5 | 0 | 4 | 0 | 1 |
| MANY | recovered | 10 | 5 | 0 | 4 | 0 | 1 |
| MANY | recovered | 20 | 5 | 0 | 4 | 0 | 1 |
| all | a checked candidate | 1 | 5 | 0 | 4 | 0 | 1 |
| all | a checked candidate | 2 | 5 | 0 | 4 | 0 | 1 |
| all | a checked candidate | 5 | 5 | 0 | 4 | 0 | 1 |
| all | a checked candidate | 10 | 5 | 0 | 4 | 0 | 1 |
| all | a checked candidate | 20 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 1 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 2 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 5 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 10 | 5 | 0 | 4 | 0 | 1 |
| all | any valid pass | 20 | 5 | 0 | 4 | 0 | 1 |
| all | recovered | 1 | 5 | 0 | 4 | 0 | 1 |
| all | recovered | 2 | 5 | 0 | 4 | 0 | 1 |
| all | recovered | 5 | 5 | 0 | 4 | 0 | 1 |
| all | recovered | 10 | 5 | 0 | 4 | 0 | 1 |
| all | recovered | 20 | 5 | 0 | 4 | 0 | 1 |

### The work of the two, the mean of a case: main | smaller family from E2's end

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MANY | 1 | 320 | 260 | 2.79 | 1.82 | 515 | 455 | 5.51 | 4.54 | 0 | 0 | 0 | 0 |
| MANY | 2 | 452 | 576 | 3.89 | 4.04 | 843 | 967 | 8.87 | 9.02 | 0 | 0 | 0 | 0 |
| MANY | 5 | 1,586 | 2,202 | 29.6 | 21.8 | 2,915 | 3,532 | 50.5 | 42.7 | 74 | 28 | 0 | 0 |
| MANY | 10 | 2,531 | 3,872 | 45.8 | 41.3 | 6,084 | 7,425 | 156 | 151 | 137 | 90 | 0 | 0 |
| MANY | 20 | 5,904 | 10,507 | 121 | 137 | 11,853 | 16,456 | 307 | 322 | 340 | 163 | 0 | 0 |
| all | 1 | 320 | 260 | 2.79 | 1.82 | 515 | 455 | 5.51 | 4.54 | 0 | 0 | 0 | 0 |
| all | 2 | 452 | 576 | 3.89 | 4.04 | 843 | 967 | 8.87 | 9.02 | 0 | 0 | 0 | 0 |
| all | 5 | 1,586 | 2,202 | 29.6 | 21.8 | 2,915 | 3,532 | 50.5 | 42.7 | 74 | 28 | 0 | 0 |
| all | 10 | 2,531 | 3,872 | 45.8 | 41.3 | 6,084 | 7,425 | 156 | 151 | 137 | 90 | 0 | 0 |
| all | 20 | 5,904 | 10,507 | 121 | 137 | 11,853 | 16,456 | 307 | 322 | 340 | 163 | 0 | 0 |

### Passing ends of the default method again

None.

## Part C: the family

### Reach and recovery against the gap, within each family, at 20 starts

Counts only: no distance threshold is read from them.

| Family | Cases | Gap over the radius | Of | A candidate | Recovered |
|---|---|---|---|---|---|
| A | MANY | below 3% | 2 | 2 | 2 |
| A | MANY | 3% to under 7% | 3 | 2 | 2 |
| A | all | below 3% | 2 | 2 | 2 |
| A | all | 3% to under 7% | 3 | 2 | 2 |
| smaller | MANY | 7% or more | 5 | 0 | 0 |
| smaller | all | 7% or more | 5 | 0 | 0 |

### What the references from the truth say of the tested starts

Reached: a settled candidate group within 0.1 standard deviations of the checked, recovered reference. Open: the reference is no such point, so nothing is said of the family.

| Family of the reference | Tested | reached | search miss | open |
|---|---|---|---|---|
| A | A from E2's end, 20 starts | 4 | 0 | 1 |
| A | A from E2's end, last pool | 4 | 0 | 1 |
| A | A from the circle, 20 starts | 4 | 0 | 1 |
| smaller | smaller family from E2's end, 20 starts | 0 | 0 | 5 |

### Search misses

None.

### A, then the 9-number family, from the lowest point above the limit

The truth lies in this family. Its successes are in no count of A.

| Pool that asks | Asked | The point is a minimum | A data pass | A checked candidate | Recovered |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 0 |
| 20 | 1 | 1 | 1 | 1 | 1 |
| 40 | 1 | 1 | 1 | 1 | 1 |

### Its cases

| Seed | Data | Asked by the pools of | S in A | The point | area_error of the point | S in the wider family | Outcome | A checked candidate | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 | MANY | 20 | 133 | a minimum above the limit | 0.0446 | 76.8 | candidate | yes | 0.00842 | 0.0916 | 1 | 0.998 |
| 12 | MANY | 40 | 133 | a minimum above the limit | 0.0446 | 76.8 | candidate | yes | 0.00842 | 0.0916 | 1 | 0.998 |

## Part D: the control

### Ends that do not pass, of the control cases

| Data | cases | with an end | with a candidate | with a differing candidate | with a passing state alone | ends |
|---|---|---|---|---|---|---|
| many | 3 | 3 | 1 | 0 | 0 | 28 |
| middle | 2 | 2 | 1 | 0 | 0 | 10 |
| all | 5 | 5 | 2 | 0 | 0 | 38 |

### Both sides of every differing candidate

None.

### Passing states that are no candidate

None.

## Every case

### One line a case; the errors are those of the return under the policy to 40

| Seed | Data | Truth passes | Both layouts | c2 over radius | Gap A | Gap smaller | 1 start | 20 starts | Policy | First budget | S | area_error | image_error | area_ratio | permittivity_ratio | Half-width of log area | Not trusted | Cold, 20 | Smaller, 20 | Reference says of main | Wider |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | MANY | yes | no | 0.1 | 0.0464 | 0.207 | recovered | recovered | recovered | 1 | 90.5 | 0.043 | 0.207 | 0.994 | 0.999 | 0.0184 |  | recovered | above the limit | reached |  |
| 4 | MANY | yes | no | 0.112 | 0.0268 | 0.123 | recovered | recovered | recovered | 1 | 101 | 0.0282 | 0.169 | 0.995 | 1 | 0.0179 |  | recovered | above the limit | reached |  |
| 8 | MANY | yes | no | 0.0882 | 0.0143 | 0.0799 | recovered | recovered | recovered | 1 | 83.3 | 0.0213 | 0.146 | 1 | 1 | 0.0146 |  | recovered | above the limit | reached |  |
| 9 | MANY | yes | no | 0.137 | 0.0378 | 0.121 | recovered | recovered | recovered | 1 | 84.6 | 0.031 | 0.175 | 1 | 0.995 | 0.0133 |  | recovered | above the limit | reached |  |
| 12 | MANY | yes | no | 0.138 | 0.0484 | 0.165 | nothing | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 20; recovered from 40 |

### Candidate groups that miss the tolerances, beside the returned ones

None.

### Passing states of cases without a candidate, and the lowest points above the limit

In the cold loop and the smaller family a point above the limit is provisional: it had no local check and is not called a minimum.

| Method | Seed | Data | Starts | What | End | Start | S | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A from E2's end | 12 | MANY | 20 | lowest point above the limit | start_0009 | cut | 133 | 0.0446 | 0.212 | 1.01 | 1 |
| A from E2's end | 12 | MANY | 40 | lowest point above the limit | start_0038 | nearest | 133 | 0.0446 | 0.212 | 1.01 | 1 |
| A from the circle | 12 | MANY | 20 | lowest point above the limit | start_0009 | circle | 133 | 0.0446 | 0.212 | 1.01 | 1 |
| smaller family from E2's end | 0 | MANY | 20 | lowest point above the limit | start_0000 | cut | 702 | 0.194 | 0.445 | 0.99 | 1.01 |
| smaller family from E2's end | 4 | MANY | 20 | lowest point above the limit | start_0005 | cut | 818 | 0.132 | 0.363 | 1.04 | 0.998 |
| smaller family from E2's end | 8 | MANY | 20 | lowest point above the limit | start_0003 | cut | 379 | 0.0967 | 0.313 | 0.979 | 1.01 |
| smaller family from E2's end | 9 | MANY | 20 | lowest point above the limit | start_0010 | cut | 545 | 0.123 | 0.352 | 0.999 | 1 |
| smaller family from E2's end | 12 | MANY | 20 | lowest point above the limit | start_0008 | nearest | 712 | 0.152 | 0.391 | 0.972 | 1 |

## Work and times

### Work done, each task once

| Part | Data | Records | Factorisations | Right-hand sides | Reciprocal | Failed calls | Unknown work | Lost counts | Core hours | Slowest, seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| main, first step: lines | MANY | 100 | 28,359 | 226,872 | 53,920 | 340 | 0 | 0 | 0.166 | 62 |
| main, extension: lines | MANY | 20 | 15,277 | 122,216 | 28,560 | 264 | 0 | 0 | 0.098 | 66.9 |
| main, first step: checks | MANY | 15 | 4,350 | 34,800 | 1,200 | 0 | 0 | 0 | 0.0107 | 2.81 |
| cold: lines | MANY | 100 | 69,504 | 556,032 | 134,400 | 374 | 0 | 0 | 0.427 | 155 |
| cold: checks | MANY | 12 | 3,480 | 27,840 | 960 | 0 | 0 | 0 | 0.00845 | 2.78 |
| small: lines | MANY | 100 | 52,535 | 420,280 | 100,960 | 163 | 0 | 0 | 0.19 | 205 |
| control: lines | MANY | 28 | 17,308 | 138,464 | 31,160 | 376 | 0 | 0 | 0.127 | 75.5 |
| control: lines | MIDDLE | 10 | 6,419 | 25,676 | 6,020 | 116 | 0 | 0 | 0.0429 | 58.8 |
| control: checks | MANY | 1 | 290 | 2,320 | 80 | 0 | 0 | 0 | 0.000583 | 2.1 |
| control: checks | MIDDLE | 1 | 290 | 1,160 | 40 | 0 | 0 | 0 | 0.000642 | 2.31 |
| default: fits | MANY | 100 | 17,705 | 141,640 | 56,144 | 11 | 9 | 0 | 0.174 | 226 |
| wider: point, refit and checks | MANY | 2 | 1,700 | 13,600 | 1,120 | 0 | 0 | 0 | 0.00341 | 6.16 |
| E2's own fits of starts 0 to 19 | MANY | 100 | 29,746 | 237,968 | 73,552 | 0 | 0 | 0 | 0.258 | 250 |
| E2's own fits of starts 0 to 39 | MANY | 200 | 52,776 | 422,208 | 139,192 | 0 | 0 | 0 | 0.376 | 250 |
| references from the truth, charged apart | MANY | 10 | 2,420 | 19,360 | 2,840 | 0 | 0 | 0 | 0.00521 |  |
| data checks of the simulated object, in no cost above | MANY | 5 | 50 | 400 | 0 | 0 | 0 | 0 | 0.000377 |  |

### Wall time of the parts

| Part | Began | Seconds | Workers | Ended |
|---|---|---|---|---|
| first_refits | 2026-12-25T22:43:27Z | 0.00163 | 4 | all ended |
| settle_first | 2026-12-25T22:43:28Z | 0.0138 | 4 | all ended |
| extension_refits | 2026-12-25T22:43:30Z | 0.00778 | 4 | all ended |
| settle_extension | 2026-12-25T22:43:31Z | 0.00909 | 4 | all ended |
| cold_refits | 2026-12-25T22:43:32Z | 0.00175 | 4 | all ended |
| default_again | 2026-12-25T22:43:33Z | 0.00168 | 4 | all ended |
| small_refits | 2026-12-25T22:43:34Z | 0.00175 | 4 | all ended |
| settle_arms | 2026-12-25T22:43:35Z | 0.0129 | 4 | all ended |
| control_refits | 2026-12-25T22:43:37Z | 0.0085 | 4 | all ended |
| settle_control | 2026-12-25T22:43:38Z | 0.0101 | 4 | all ended |
| wider | 2026-12-25T22:43:39Z | 0.0162 | 4 | all ended |
| tables | 2026-12-25T22:43:40Z | 0.274 | 1 | all ended |

