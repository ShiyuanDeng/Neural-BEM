# The refit of E2's stuck cases in the fixed family

Worded by `experiments/refit_stuck_cases/report.py` (SHA-256 80c2a061b1b9, commit e9f4fe163) from the numbers in `report.json` (pinned code 5f447bc72c94, commit e9f4fe163). All of it is descriptive. The tolerances are working ones (area error below 0.1, image error below 0.35); the user has not set them.

## The readings

- **2. Wrong returns at 20 starts:** 0. none. **Under the policy to 200:** 0. none.
- **2. Differing pairs at 20 starts:** 0. none. **Under the policy to 200:** 0. none.
- **1. A passing state in most cases:** any data pass at 20 starts in 60 of 87 MANY cases (the line is 44 of 87: met).
- **3. Recovered at 20 starts:** 74 of 103 cases: the refit helps (a majority of 103 is 52; 10 or fewer is low yield).
- **3b. Wrong returns against recovered cases at 20 starts:** 0 against 74.
- **6. Control:** of 40 cases, 40 had an end that does not pass, 23 a candidate from such an end, 0 a differing candidate.
- **7. No candidate of A through the extension:** 22 of the 93 cases whose truth passes (from 10 of 93 on, the source's directed search is to be discussed): 113 MANY, 121 MANY, 127 MANY, 129 MANY, 129 MIDDLE, 175 MANY, 175 MIDDLE, 195 MANY, 226 MANY, 245 MANY, 267 MANY, 284 MANY, 285 MANY, 288 MANY, 320 MANY, 326 MANY, 336 MANY, 353 MANY, 357 MANY, 360 MANY, 382 MANY, 407 MANY. Not recovered under the policy: 22 (no candidate through the extension: 22). Of these, the cold loop recovered none; the reference none; apart, the 9-number family 113 MANY, 121 MANY, 127 MANY, 129 MANY, 129 MIDDLE, 175 MANY, 175 MIDDLE, 195 MANY, 226 MANY, 245 MANY, 267 MANY, 284 MANY, 285 MANY, 288 MANY, 320 MANY, 326 MANY, 336 MANY, 353 MANY, 357 MANY, 360 MANY, 382 MANY, 407 MANY.
- **4 and 5** are the paired counts and the bins below. No line says what does the work, and no threshold is read.

### Beside reading 1, at 20 starts

| Cases | Of | Any data pass | A candidate | Recovered |
|---|---|---|---|---|
| MANY | 87 | 60 | 60 | 60 |
| MIDDLE | 16 | 14 | 14 | 14 |
| all | 103 | 74 | 74 | 74 |
| seeds stuck on both layouts | 24 | 17 | 17 | 17 |
| truth fails the check | 10 | 3 | 3 | 3 |

## Part A: the refits of the stored ends

### Outcomes without the truth

Each pool settled on its own.

| Starts | Cases | Of | a differing pair | a candidate, no differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | flag: any data pass | flag: a candidate | flag: a differing pair | flag: a failed local check | More than one group | Returned but not trusted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MANY | 87 | 0 | 54 | 0 | 24 | 0 | 9 | 54 | 54 | 0 | 0 | 0 | 0 |
| 1 | MIDDLE | 16 | 0 | 8 | 0 | 1 | 0 | 7 | 8 | 8 | 0 | 0 | 0 | 0 |
| 1 | all | 103 | 0 | 62 | 0 | 25 | 0 | 16 | 62 | 62 | 0 | 0 | 0 | 0 |
| 1 | seeds stuck on both layouts | 24 | 0 | 12 | 0 | 3 | 0 | 9 | 12 | 12 | 0 | 0 | 0 | 0 |
| 1 | truth fails the check | 10 | 0 | 3 | 0 | 7 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 |
| 2 | MANY | 87 | 0 | 59 | 0 | 25 | 0 | 3 | 59 | 59 | 0 | 0 | 0 | 0 |
| 2 | MIDDLE | 16 | 0 | 12 | 0 | 3 | 0 | 1 | 12 | 12 | 0 | 0 | 0 | 0 |
| 2 | all | 103 | 0 | 71 | 0 | 28 | 0 | 4 | 71 | 71 | 0 | 0 | 0 | 0 |
| 2 | seeds stuck on both layouts | 24 | 0 | 16 | 0 | 6 | 0 | 2 | 16 | 16 | 0 | 0 | 0 | 0 |
| 2 | truth fails the check | 10 | 0 | 3 | 0 | 7 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 |
| 5 | MANY | 87 | 0 | 59 | 0 | 27 | 0 | 1 | 59 | 59 | 0 | 0 | 0 | 0 |
| 5 | MIDDLE | 16 | 0 | 14 | 0 | 2 | 0 | 0 | 14 | 14 | 0 | 0 | 0 | 0 |
| 5 | all | 103 | 0 | 73 | 0 | 29 | 0 | 1 | 73 | 73 | 0 | 0 | 0 | 0 |
| 5 | seeds stuck on both layouts | 24 | 0 | 17 | 0 | 7 | 0 | 0 | 17 | 17 | 0 | 0 | 0 | 0 |
| 5 | truth fails the check | 10 | 0 | 3 | 0 | 7 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 |
| 10 | MANY | 87 | 0 | 60 | 0 | 27 | 0 | 0 | 60 | 60 | 0 | 0 | 0 | 0 |
| 10 | MIDDLE | 16 | 0 | 14 | 0 | 2 | 0 | 0 | 14 | 14 | 0 | 0 | 0 | 0 |
| 10 | all | 103 | 0 | 74 | 0 | 29 | 0 | 0 | 74 | 74 | 0 | 0 | 0 | 0 |
| 10 | seeds stuck on both layouts | 24 | 0 | 17 | 0 | 7 | 0 | 0 | 17 | 17 | 0 | 0 | 0 | 0 |
| 10 | truth fails the check | 10 | 0 | 3 | 0 | 7 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 |
| 20 | MANY | 87 | 0 | 60 | 0 | 27 | 0 | 0 | 60 | 60 | 0 | 0 | 0 | 0 |
| 20 | MIDDLE | 16 | 0 | 14 | 0 | 2 | 0 | 0 | 14 | 14 | 0 | 0 | 0 | 0 |
| 20 | all | 103 | 0 | 74 | 0 | 29 | 0 | 0 | 74 | 74 | 0 | 0 | 0 | 0 |
| 20 | seeds stuck on both layouts | 24 | 0 | 17 | 0 | 7 | 0 | 0 | 17 | 17 | 0 | 0 | 0 | 0 |
| 20 | truth fails the check | 10 | 0 | 3 | 0 | 7 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 |

### Cases by the first tested budget with a candidate (0: none)

| Cases | Budgets |
|---|---|
| MANY | 0: 27, 1: 54, 2: 5, 10: 1 |
| MIDDLE | 0: 2, 1: 8, 2: 4, 5: 2 |
| all | 0: 29, 1: 62, 2: 9, 5: 2, 10: 1 |
| seeds stuck on both layouts | 0: 7, 1: 12, 2: 4, 5: 1 |
| truth fails the check | 0: 7, 1: 3 |

### Recovery

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MANY | 87 | 54 | 0 | 0 | 0 | 24 | 0 | 9 | 0 | 0 | 0 | 54 | 54 | 50 | 54 | 54 |
| 1 | MIDDLE | 16 | 8 | 0 | 0 | 0 | 1 | 0 | 7 | 0 | 0 | 0 | 8 | 8 | 6 | 8 | 8 |
| 1 | all | 103 | 62 | 0 | 0 | 0 | 25 | 0 | 16 | 0 | 0 | 0 | 62 | 62 | 56 | 62 | 62 |
| 1 | seeds stuck on both layouts | 24 | 12 | 0 | 0 | 0 | 3 | 0 | 9 | 0 | 0 | 0 | 12 | 12 | 10 | 12 | 12 |
| 1 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |
| 2 | MANY | 87 | 59 | 0 | 0 | 0 | 25 | 0 | 3 | 0 | 0 | 0 | 59 | 59 | 55 | 59 | 59 |
| 2 | MIDDLE | 16 | 12 | 0 | 0 | 0 | 3 | 0 | 1 | 0 | 0 | 0 | 12 | 12 | 10 | 12 | 12 |
| 2 | all | 103 | 71 | 0 | 0 | 0 | 28 | 0 | 4 | 0 | 0 | 0 | 71 | 71 | 65 | 71 | 71 |
| 2 | seeds stuck on both layouts | 24 | 16 | 0 | 0 | 0 | 6 | 0 | 2 | 0 | 0 | 0 | 16 | 16 | 14 | 16 | 16 |
| 2 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |
| 5 | MANY | 87 | 59 | 0 | 0 | 0 | 27 | 0 | 1 | 0 | 0 | 0 | 59 | 59 | 55 | 59 | 59 |
| 5 | MIDDLE | 16 | 14 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 14 | 14 | 11 | 14 | 14 |
| 5 | all | 103 | 73 | 0 | 0 | 0 | 29 | 0 | 1 | 0 | 0 | 0 | 73 | 73 | 66 | 73 | 73 |
| 5 | seeds stuck on both layouts | 24 | 17 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 17 | 17 | 14 | 17 | 17 |
| 5 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |
| 10 | MANY | 87 | 60 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 60 | 60 | 56 | 60 | 60 |
| 10 | MIDDLE | 16 | 14 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 14 | 14 | 11 | 14 | 14 |
| 10 | all | 103 | 74 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 74 | 74 | 67 | 74 | 74 |
| 10 | seeds stuck on both layouts | 24 | 17 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 17 | 17 | 14 | 17 | 17 |
| 10 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |
| 20 | MANY | 87 | 60 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 60 | 60 | 56 | 60 | 60 |
| 20 | MIDDLE | 16 | 14 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 14 | 14 | 11 | 14 | 14 |
| 20 | all | 103 | 74 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 74 | 74 | 67 | 74 | 74 |
| 20 | seeds stuck on both layouts | 24 | 17 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 17 | 17 | 14 | 17 | 17 |
| 20 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |

### The cases that went on past 20, with their own denominator

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | MANY | 27 | 0 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 40 | MIDDLE | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 40 | all | 29 | 0 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 40 | seeds stuck on both layouts | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 40 | truth fails the check | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 100 | MANY | 27 | 0 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 100 | MIDDLE | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 100 | all | 29 | 0 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 100 | seeds stuck on both layouts | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 100 | truth fails the check | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 200 | MANY | 27 | 0 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 200 | MIDDLE | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 200 | all | 29 | 0 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 200 | seeds stuck on both layouts | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 200 | truth fails the check | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### All cases under the policy "stop at 20 with a candidate, else go on"

These are not full pools for every case.

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | MANY | 87 | 60 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 60 | 60 | 56 | 60 | 60 |
| 40 | MIDDLE | 16 | 14 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 14 | 14 | 11 | 14 | 14 |
| 40 | all | 103 | 74 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 74 | 74 | 67 | 74 | 74 |
| 40 | seeds stuck on both layouts | 24 | 17 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 17 | 17 | 14 | 17 | 17 |
| 40 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |
| 100 | MANY | 87 | 60 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 60 | 60 | 56 | 60 | 60 |
| 100 | MIDDLE | 16 | 14 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 14 | 14 | 11 | 14 | 14 |
| 100 | all | 103 | 74 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 74 | 74 | 67 | 74 | 74 |
| 100 | seeds stuck on both layouts | 24 | 17 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 17 | 17 | 14 | 17 | 17 |
| 100 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |
| 200 | MANY | 87 | 60 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 | 0 | 60 | 60 | 56 | 60 | 60 |
| 200 | MIDDLE | 16 | 14 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 14 | 14 | 11 | 14 | 14 |
| 200 | all | 103 | 74 | 0 | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 74 | 74 | 67 | 74 | 74 |
| 200 | seeds stuck on both layouts | 24 | 17 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 17 | 17 | 14 | 17 | 17 |
| 200 | truth fails the check | 10 | 3 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 3 | 1 | 3 | 3 |

### The work of the policy, the mean of a case

| Starts | Cases | Added factorisations | Added seconds | From scratch, factorisations | From scratch, seconds |
|---|---|---|---|---|---|
| 40 | MANY | 9,450 | 208 | 17,501 | 632 |
| 40 | MIDDLE | 10,254 | 240 | 18,266 | 477 |
| 40 | all | 9,575 | 213 | 17,619 | 608 |
| 40 | seeds stuck on both layouts | 9,650 | 204 | 17,440 | 413 |
| 40 | truth fails the check | 14,767 | 312 | 27,312 | 1,212 |
| 100 | MANY | 17,606 | 375 | 30,581 | 1,008 |
| 100 | MIDDLE | 14,050 | 306 | 24,056 | 568 |
| 100 | all | 17,053 | 364 | 29,568 | 939 |
| 100 | seeds stuck on both layouts | 18,101 | 374 | 30,159 | 670 |
| 100 | truth fails the check | 34,103 | 650 | 62,039 | 2,788 |
| 200 | MANY | 30,796 | 649 | 52,286 | 1,641 |
| 200 | MIDDLE | 20,381 | 406 | 33,698 | 720 |
| 200 | all | 29,178 | 611 | 49,398 | 1,498 |
| 200 | seeds stuck on both layouts | 32,602 | 657 | 52,138 | 1,132 |
| 200 | truth fails the check | 61,169 | 1,171 | 115,777 | 5,379 |

### Single attempts of the first 20 starts

| Method | candidate | stationary point above the limit | not checked | edge | no minimum | no allowed start | no stored state | starts |
|---|---|---|---|---|---|---|---|---|
| A from E2's end | 1,169 | 1,042 | 0 | 226 | 108 | 175 | 0 | 2,060 |
| A from the circle | 527 | 325 | 0 | 1,027 | 157 | 24 | 0 | 2,060 |
| smaller family from E2's end | 10 | 3,650 | 0 | 197 | 36 | 94 | 0 | 2,060 |
| A from E2's end, all 200 starts of the cases that went on | 0 | 9,619 | 0 | 581 | 483 | 283 | 0 | 5,800 |

## Part B: the methods, pair by pair

Main is family A from E2's end. The methods differ in many things at once, so no cause is named.

### Main against A from the circle

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MANY | a checked candidate | 1 | 87 | 11 | 43 | 0 | 33 |
| MANY | a checked candidate | 2 | 87 | 28 | 31 | 0 | 28 |
| MANY | a checked candidate | 5 | 87 | 52 | 7 | 1 | 27 |
| MANY | a checked candidate | 10 | 87 | 58 | 2 | 0 | 27 |
| MANY | a checked candidate | 20 | 87 | 60 | 0 | 0 | 27 |
| MANY | any valid pass | 1 | 87 | 11 | 43 | 0 | 33 |
| MANY | any valid pass | 2 | 87 | 28 | 31 | 0 | 28 |
| MANY | any valid pass | 5 | 87 | 52 | 7 | 1 | 27 |
| MANY | any valid pass | 10 | 87 | 58 | 2 | 0 | 27 |
| MANY | any valid pass | 20 | 87 | 60 | 0 | 0 | 27 |
| MANY | recovered | 1 | 87 | 11 | 43 | 0 | 33 |
| MANY | recovered | 2 | 87 | 28 | 31 | 0 | 28 |
| MANY | recovered | 5 | 87 | 52 | 7 | 1 | 27 |
| MANY | recovered | 10 | 87 | 58 | 2 | 0 | 27 |
| MANY | recovered | 20 | 87 | 60 | 0 | 0 | 27 |
| MIDDLE | a checked candidate | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | a checked candidate | 2 | 16 | 6 | 6 | 0 | 4 |
| MIDDLE | a checked candidate | 5 | 16 | 8 | 6 | 0 | 2 |
| MIDDLE | a checked candidate | 10 | 16 | 12 | 2 | 0 | 2 |
| MIDDLE | a checked candidate | 20 | 16 | 13 | 1 | 0 | 2 |
| MIDDLE | any valid pass | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | any valid pass | 2 | 16 | 6 | 6 | 0 | 4 |
| MIDDLE | any valid pass | 5 | 16 | 8 | 6 | 0 | 2 |
| MIDDLE | any valid pass | 10 | 16 | 12 | 2 | 0 | 2 |
| MIDDLE | any valid pass | 20 | 16 | 13 | 1 | 0 | 2 |
| MIDDLE | recovered | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | recovered | 2 | 16 | 6 | 6 | 0 | 4 |
| MIDDLE | recovered | 5 | 16 | 8 | 6 | 0 | 2 |
| MIDDLE | recovered | 10 | 16 | 12 | 2 | 0 | 2 |
| MIDDLE | recovered | 20 | 16 | 13 | 1 | 0 | 2 |
| all | a checked candidate | 1 | 103 | 11 | 51 | 0 | 41 |
| all | a checked candidate | 2 | 103 | 34 | 37 | 0 | 32 |
| all | a checked candidate | 5 | 103 | 60 | 13 | 1 | 29 |
| all | a checked candidate | 10 | 103 | 70 | 4 | 0 | 29 |
| all | a checked candidate | 20 | 103 | 73 | 1 | 0 | 29 |
| all | any valid pass | 1 | 103 | 11 | 51 | 0 | 41 |
| all | any valid pass | 2 | 103 | 34 | 37 | 0 | 32 |
| all | any valid pass | 5 | 103 | 60 | 13 | 1 | 29 |
| all | any valid pass | 10 | 103 | 70 | 4 | 0 | 29 |
| all | any valid pass | 20 | 103 | 73 | 1 | 0 | 29 |
| all | recovered | 1 | 103 | 11 | 51 | 0 | 41 |
| all | recovered | 2 | 103 | 34 | 37 | 0 | 32 |
| all | recovered | 5 | 103 | 60 | 13 | 1 | 29 |
| all | recovered | 10 | 103 | 70 | 4 | 0 | 29 |
| all | recovered | 20 | 103 | 73 | 1 | 0 | 29 |
| seeds stuck on both layouts | a checked candidate | 1 | 24 | 2 | 10 | 0 | 12 |
| seeds stuck on both layouts | a checked candidate | 2 | 24 | 9 | 7 | 0 | 8 |
| seeds stuck on both layouts | a checked candidate | 5 | 24 | 12 | 5 | 0 | 7 |
| seeds stuck on both layouts | a checked candidate | 10 | 24 | 15 | 2 | 0 | 7 |
| seeds stuck on both layouts | a checked candidate | 20 | 24 | 16 | 1 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 1 | 24 | 2 | 10 | 0 | 12 |
| seeds stuck on both layouts | any valid pass | 2 | 24 | 9 | 7 | 0 | 8 |
| seeds stuck on both layouts | any valid pass | 5 | 24 | 12 | 5 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 10 | 24 | 15 | 2 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 20 | 24 | 16 | 1 | 0 | 7 |
| seeds stuck on both layouts | recovered | 1 | 24 | 2 | 10 | 0 | 12 |
| seeds stuck on both layouts | recovered | 2 | 24 | 9 | 7 | 0 | 8 |
| seeds stuck on both layouts | recovered | 5 | 24 | 12 | 5 | 0 | 7 |
| seeds stuck on both layouts | recovered | 10 | 24 | 15 | 2 | 0 | 7 |
| seeds stuck on both layouts | recovered | 20 | 24 | 16 | 1 | 0 | 7 |
| truth fails the check | a checked candidate | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | a checked candidate | 2 | 10 | 1 | 2 | 0 | 7 |
| truth fails the check | a checked candidate | 5 | 10 | 2 | 1 | 0 | 7 |
| truth fails the check | a checked candidate | 10 | 10 | 3 | 0 | 0 | 7 |
| truth fails the check | a checked candidate | 20 | 10 | 3 | 0 | 0 | 7 |
| truth fails the check | any valid pass | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 2 | 10 | 1 | 2 | 0 | 7 |
| truth fails the check | any valid pass | 5 | 10 | 2 | 1 | 0 | 7 |
| truth fails the check | any valid pass | 10 | 10 | 3 | 0 | 0 | 7 |
| truth fails the check | any valid pass | 20 | 10 | 3 | 0 | 0 | 7 |
| truth fails the check | recovered | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | recovered | 2 | 10 | 1 | 2 | 0 | 7 |
| truth fails the check | recovered | 5 | 10 | 2 | 1 | 0 | 7 |
| truth fails the check | recovered | 10 | 10 | 3 | 0 | 0 | 7 |
| truth fails the check | recovered | 20 | 10 | 3 | 0 | 0 | 7 |

### The work of the two, the mean of a case: main | A from the circle

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MANY | 1 | 334 | 645 | 4.14 | 19.1 | 624 | 646 | 13.8 | 19.1 | 0 | 364 | 0 | 0 |
| MANY | 2 | 710 | 1,348 | 13.2 | 37.9 | 1,341 | 1,349 | 43 | 37.9 | 187 | 597 | 0 | 0 |
| MANY | 5 | 1,799 | 3,603 | 35.9 | 106 | 3,366 | 3,604 | 122 | 106 | 622 | 1,349 | 0 | 0 |
| MANY | 10 | 3,811 | 7,179 | 89.2 | 207 | 6,979 | 7,180 | 264 | 207 | 1,341 | 2,755 | 0 | 0 |
| MANY | 20 | 7,102 | 14,185 | 156 | 434 | 13,350 | 14,186 | 495 | 434 | 2,407 | 5,036 | 0 | 0 |
| MIDDLE | 1 | 230 | 515 | 3.14 | 14.8 | 531 | 516 | 9.41 | 14.9 | 0 | 102 | 0 | 0 |
| MIDDLE | 2 | 809 | 1,504 | 16.6 | 35.3 | 1,449 | 1,505 | 32.4 | 35.3 | 110 | 140 | 0 | 0 |
| MIDDLE | 5 | 2,424 | 4,085 | 55.8 | 115 | 4,431 | 4,086 | 123 | 115 | 312 | 252 | 0 | 0 |
| MIDDLE | 10 | 4,325 | 8,626 | 93.8 | 231 | 8,236 | 8,627 | 228 | 231 | 464 | 435 | 0 | 0 |
| MIDDLE | 20 | 8,928 | 17,410 | 210 | 465 | 16,328 | 17,411 | 439 | 465 | 851 | 678 | 0 | 0 |
| all | 1 | 318 | 625 | 3.98 | 18.4 | 610 | 626 | 13.1 | 18.4 | 0 | 466 | 0 | 0 |
| all | 2 | 725 | 1,372 | 13.8 | 37.5 | 1,358 | 1,373 | 41.3 | 37.5 | 297 | 737 | 0 | 0 |
| all | 5 | 1,897 | 3,678 | 39 | 108 | 3,532 | 3,679 | 122 | 108 | 934 | 1,601 | 0 | 0 |
| all | 10 | 3,891 | 7,404 | 89.9 | 210 | 7,174 | 7,405 | 259 | 210 | 1,805 | 3,190 | 0 | 0 |
| all | 20 | 7,385 | 14,686 | 164 | 439 | 13,813 | 14,687 | 487 | 439 | 3,258 | 5,714 | 0 | 0 |
| seeds stuck on both layouts | 1 | 240 | 497 | 3.29 | 13.3 | 486 | 498 | 8.04 | 13.3 | 0 | 131 | 0 | 0 |
| seeds stuck on both layouts | 2 | 646 | 1,276 | 13 | 31.2 | 1,251 | 1,277 | 26.1 | 31.2 | 95 | 198 | 0 | 0 |
| seeds stuck on both layouts | 5 | 1,661 | 3,648 | 35.2 | 108 | 3,453 | 3,649 | 95 | 108 | 160 | 438 | 0 | 0 |
| seeds stuck on both layouts | 10 | 3,371 | 7,618 | 62.1 | 219 | 6,755 | 7,619 | 175 | 219 | 198 | 663 | 0 | 0 |
| seeds stuck on both layouts | 20 | 7,276 | 14,803 | 155 | 437 | 13,522 | 14,804 | 333 | 437 | 537 | 1,093 | 0 | 0 |
| truth fails the check | 1 | 273 | 564 | 3.32 | 21.2 | 621 | 564 | 25.5 | 21.2 | 0 | 0 | 0 | 0 |
| truth fails the check | 2 | 1,245 | 1,288 | 16.9 | 38.8 | 1,868 | 1,288 | 45.7 | 38.8 | 0 | 41 | 0 | 0 |
| truth fails the check | 5 | 2,316 | 3,312 | 30.2 | 105 | 4,117 | 3,312 | 132 | 105 | 0 | 68 | 0 | 0 |
| truth fails the check | 10 | 5,076 | 6,573 | 76.7 | 178 | 8,840 | 6,574 | 294 | 179 | 132 | 140 | 0 | 0 |
| truth fails the check | 20 | 10,284 | 14,512 | 170 | 468 | 17,369 | 14,513 | 583 | 468 | 206 | 268 | 0 | 0 |

### Main against default again

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MANY | any valid pass | 1 | 87 | 4 | 50 | 0 | 33 |
| MANY | any valid pass | 2 | 87 | 5 | 54 | 0 | 28 |
| MANY | any valid pass | 5 | 87 | 5 | 54 | 0 | 28 |
| MANY | any valid pass | 10 | 87 | 5 | 55 | 0 | 27 |
| MANY | any valid pass | 20 | 87 | 7 | 53 | 0 | 27 |
| MIDDLE | any valid pass | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | any valid pass | 2 | 16 | 1 | 11 | 0 | 4 |
| MIDDLE | any valid pass | 5 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | any valid pass | 10 | 16 | 2 | 12 | 0 | 2 |
| MIDDLE | any valid pass | 20 | 16 | 2 | 12 | 0 | 2 |
| all | any valid pass | 1 | 103 | 4 | 58 | 0 | 41 |
| all | any valid pass | 2 | 103 | 6 | 65 | 0 | 32 |
| all | any valid pass | 5 | 103 | 6 | 67 | 0 | 30 |
| all | any valid pass | 10 | 103 | 7 | 67 | 0 | 29 |
| all | any valid pass | 20 | 103 | 9 | 65 | 0 | 29 |
| seeds stuck on both layouts | any valid pass | 1 | 24 | 0 | 12 | 0 | 12 |
| seeds stuck on both layouts | any valid pass | 2 | 24 | 0 | 16 | 0 | 8 |
| seeds stuck on both layouts | any valid pass | 5 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 10 | 24 | 1 | 16 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 20 | 24 | 1 | 16 | 0 | 7 |
| truth fails the check | any valid pass | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 2 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 5 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 10 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 20 | 10 | 0 | 3 | 0 | 7 |

### The work of the two, the mean of a case: main | default again

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MANY | 1 | 334 | 198 | 4.14 | 6.24 | 624 | 488 | 13.8 | 15.9 | 0 | 7 | 7 | 0 |
| MANY | 2 | 710 | 401 | 13.2 | 13.7 | 1,341 | 1,032 | 43 | 43.4 | 187 | 16 | 16 | 0 |
| MANY | 5 | 1,799 | 948 | 35.9 | 40.8 | 3,366 | 2,515 | 122 | 127 | 622 | 44 | 44 | 0 |
| MANY | 10 | 3,811 | 1,862 | 89.2 | 83.7 | 6,979 | 5,030 | 264 | 259 | 1,341 | 88 | 88 | 0 |
| MANY | 20 | 7,102 | 3,892 | 156 | 196 | 13,350 | 10,140 | 495 | 536 | 2,407 | 182 | 180 | 0 |
| MIDDLE | 1 | 230 | 184 | 3.14 | 3.26 | 531 | 485 | 9.41 | 9.53 | 0 | 7 | 7 | 0 |
| MIDDLE | 2 | 809 | 483 | 16.6 | 8.47 | 1,449 | 1,124 | 32.4 | 24.3 | 110 | 10 | 10 | 0 |
| MIDDLE | 5 | 2,424 | 1,246 | 55.8 | 26.3 | 4,431 | 3,253 | 123 | 93.7 | 312 | 20 | 20 | 0 |
| MIDDLE | 10 | 4,325 | 2,565 | 93.8 | 67.4 | 8,236 | 6,476 | 228 | 202 | 464 | 30 | 30 | 0 |
| MIDDLE | 20 | 8,928 | 5,222 | 210 | 114 | 16,328 | 12,621 | 439 | 344 | 851 | 57 | 57 | 0 |
| all | 1 | 318 | 195 | 3.98 | 5.78 | 610 | 487 | 13.1 | 14.9 | 0 | 14 | 14 | 0 |
| all | 2 | 725 | 414 | 13.8 | 12.9 | 1,358 | 1,046 | 41.3 | 40.4 | 297 | 26 | 26 | 0 |
| all | 5 | 1,897 | 995 | 39 | 38.5 | 3,532 | 2,630 | 122 | 122 | 934 | 64 | 64 | 0 |
| all | 10 | 3,891 | 1,971 | 89.9 | 81.2 | 7,174 | 5,254 | 259 | 250 | 1,805 | 118 | 118 | 0 |
| all | 20 | 7,385 | 4,098 | 164 | 184 | 13,813 | 10,525 | 487 | 506 | 3,258 | 239 | 237 | 0 |
| seeds stuck on both layouts | 1 | 240 | 233 | 3.29 | 4.49 | 486 | 479 | 8.04 | 9.24 | 0 | 8 | 8 | 0 |
| seeds stuck on both layouts | 2 | 646 | 482 | 13 | 9.27 | 1,251 | 1,087 | 26.1 | 22.4 | 95 | 11 | 11 | 0 |
| seeds stuck on both layouts | 5 | 1,661 | 1,099 | 35.2 | 23.6 | 3,453 | 2,891 | 95 | 83.4 | 160 | 17 | 17 | 0 |
| seeds stuck on both layouts | 10 | 3,371 | 2,112 | 62.1 | 46.5 | 6,755 | 5,495 | 175 | 159 | 198 | 28 | 28 | 0 |
| seeds stuck on both layouts | 20 | 7,276 | 4,261 | 155 | 102 | 13,522 | 10,507 | 333 | 280 | 537 | 60 | 60 | 0 |
| truth fails the check | 1 | 273 | 246 | 3.32 | 13.9 | 621 | 594 | 25.5 | 36 | 0 | 0 | 0 | 0 |
| truth fails the check | 2 | 1,245 | 471 | 16.9 | 25.6 | 1,868 | 1,094 | 45.7 | 54.5 | 0 | 1 | 1 | 0 |
| truth fails the check | 5 | 2,316 | 1,264 | 30.2 | 92.9 | 4,117 | 3,065 | 132 | 195 | 0 | 2 | 2 | 0 |
| truth fails the check | 10 | 5,076 | 2,545 | 76.7 | 204 | 8,840 | 6,309 | 294 | 421 | 132 | 7 | 7 | 0 |
| truth fails the check | 20 | 10,284 | 5,382 | 170 | 453 | 17,369 | 12,467 | 583 | 865 | 206 | 15 | 15 | 0 |

### Main against smaller family from E2's end

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MANY | a checked candidate | 1 | 87 | 0 | 54 | 0 | 33 |
| MANY | a checked candidate | 2 | 87 | 0 | 59 | 0 | 28 |
| MANY | a checked candidate | 5 | 87 | 0 | 59 | 0 | 28 |
| MANY | a checked candidate | 10 | 87 | 0 | 60 | 0 | 27 |
| MANY | a checked candidate | 20 | 87 | 0 | 60 | 0 | 27 |
| MANY | any valid pass | 1 | 87 | 0 | 54 | 0 | 33 |
| MANY | any valid pass | 2 | 87 | 0 | 59 | 0 | 28 |
| MANY | any valid pass | 5 | 87 | 0 | 59 | 0 | 28 |
| MANY | any valid pass | 10 | 87 | 0 | 60 | 0 | 27 |
| MANY | any valid pass | 20 | 87 | 0 | 60 | 0 | 27 |
| MANY | recovered | 1 | 87 | 0 | 54 | 0 | 33 |
| MANY | recovered | 2 | 87 | 0 | 59 | 0 | 28 |
| MANY | recovered | 5 | 87 | 0 | 59 | 0 | 28 |
| MANY | recovered | 10 | 87 | 0 | 60 | 0 | 27 |
| MANY | recovered | 20 | 87 | 0 | 60 | 0 | 27 |
| MIDDLE | a checked candidate | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | a checked candidate | 2 | 16 | 1 | 11 | 0 | 4 |
| MIDDLE | a checked candidate | 5 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | a checked candidate | 10 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | a checked candidate | 20 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | any valid pass | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | any valid pass | 2 | 16 | 1 | 11 | 0 | 4 |
| MIDDLE | any valid pass | 5 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | any valid pass | 10 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | any valid pass | 20 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | recovered | 1 | 16 | 0 | 8 | 0 | 8 |
| MIDDLE | recovered | 2 | 16 | 1 | 11 | 0 | 4 |
| MIDDLE | recovered | 5 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | recovered | 10 | 16 | 1 | 13 | 0 | 2 |
| MIDDLE | recovered | 20 | 16 | 1 | 13 | 0 | 2 |
| all | a checked candidate | 1 | 103 | 0 | 62 | 0 | 41 |
| all | a checked candidate | 2 | 103 | 1 | 70 | 0 | 32 |
| all | a checked candidate | 5 | 103 | 1 | 72 | 0 | 30 |
| all | a checked candidate | 10 | 103 | 1 | 73 | 0 | 29 |
| all | a checked candidate | 20 | 103 | 1 | 73 | 0 | 29 |
| all | any valid pass | 1 | 103 | 0 | 62 | 0 | 41 |
| all | any valid pass | 2 | 103 | 1 | 70 | 0 | 32 |
| all | any valid pass | 5 | 103 | 1 | 72 | 0 | 30 |
| all | any valid pass | 10 | 103 | 1 | 73 | 0 | 29 |
| all | any valid pass | 20 | 103 | 1 | 73 | 0 | 29 |
| all | recovered | 1 | 103 | 0 | 62 | 0 | 41 |
| all | recovered | 2 | 103 | 1 | 70 | 0 | 32 |
| all | recovered | 5 | 103 | 1 | 72 | 0 | 30 |
| all | recovered | 10 | 103 | 1 | 73 | 0 | 29 |
| all | recovered | 20 | 103 | 1 | 73 | 0 | 29 |
| seeds stuck on both layouts | a checked candidate | 1 | 24 | 0 | 12 | 0 | 12 |
| seeds stuck on both layouts | a checked candidate | 2 | 24 | 0 | 16 | 0 | 8 |
| seeds stuck on both layouts | a checked candidate | 5 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | a checked candidate | 10 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | a checked candidate | 20 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 1 | 24 | 0 | 12 | 0 | 12 |
| seeds stuck on both layouts | any valid pass | 2 | 24 | 0 | 16 | 0 | 8 |
| seeds stuck on both layouts | any valid pass | 5 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 10 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | any valid pass | 20 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | recovered | 1 | 24 | 0 | 12 | 0 | 12 |
| seeds stuck on both layouts | recovered | 2 | 24 | 0 | 16 | 0 | 8 |
| seeds stuck on both layouts | recovered | 5 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | recovered | 10 | 24 | 0 | 17 | 0 | 7 |
| seeds stuck on both layouts | recovered | 20 | 24 | 0 | 17 | 0 | 7 |
| truth fails the check | a checked candidate | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | a checked candidate | 2 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | a checked candidate | 5 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | a checked candidate | 10 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | a checked candidate | 20 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 2 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 5 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 10 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | any valid pass | 20 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | recovered | 1 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | recovered | 2 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | recovered | 5 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | recovered | 10 | 10 | 0 | 3 | 0 | 7 |
| truth fails the check | recovered | 20 | 10 | 0 | 3 | 0 | 7 |

### The work of the two, the mean of a case: main | smaller family from E2's end

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MANY | 1 | 334 | 320 | 4.14 | 3.52 | 624 | 610 | 13.8 | 13.2 | 0 | 0 | 0 | 0 |
| MANY | 2 | 710 | 842 | 13.2 | 10.8 | 1,341 | 1,473 | 43 | 40.5 | 187 | 102 | 0 | 0 |
| MANY | 5 | 1,799 | 2,512 | 35.9 | 63.1 | 3,366 | 4,079 | 122 | 149 | 622 | 200 | 0 | 0 |
| MANY | 10 | 3,811 | 5,500 | 89.2 | 147 | 6,979 | 8,667 | 264 | 322 | 1,341 | 339 | 0 | 0 |
| MANY | 20 | 7,102 | 10,871 | 156 | 222 | 13,350 | 17,120 | 495 | 561 | 2,407 | 694 | 0 | 0 |
| MIDDLE | 1 | 230 | 215 | 3.14 | 2.38 | 531 | 516 | 9.41 | 8.64 | 0 | 0 | 0 | 0 |
| MIDDLE | 2 | 809 | 898 | 16.6 | 10.6 | 1,449 | 1,538 | 32.4 | 26.4 | 110 | 0 | 0 | 0 |
| MIDDLE | 5 | 2,424 | 3,035 | 55.8 | 36.2 | 4,431 | 5,042 | 123 | 104 | 312 | 45 | 0 | 0 |
| MIDDLE | 10 | 4,325 | 6,239 | 93.8 | 72 | 8,236 | 10,150 | 228 | 207 | 464 | 164 | 0 | 0 |
| MIDDLE | 20 | 8,928 | 12,516 | 210 | 140 | 16,328 | 19,915 | 439 | 369 | 851 | 353 | 0 | 0 |
| all | 1 | 318 | 303 | 3.98 | 3.34 | 610 | 595 | 13.1 | 12.5 | 0 | 0 | 0 | 0 |
| all | 2 | 725 | 850 | 13.8 | 10.8 | 1,358 | 1,483 | 41.3 | 38.3 | 297 | 102 | 0 | 0 |
| all | 5 | 1,897 | 2,593 | 39 | 58.9 | 3,532 | 4,228 | 122 | 142 | 934 | 245 | 0 | 0 |
| all | 10 | 3,891 | 5,615 | 89.9 | 135 | 7,174 | 8,898 | 259 | 304 | 1,805 | 503 | 0 | 0 |
| all | 20 | 7,385 | 11,127 | 164 | 209 | 13,813 | 17,554 | 487 | 531 | 3,258 | 1,047 | 0 | 0 |
| seeds stuck on both layouts | 1 | 240 | 239 | 3.29 | 2.71 | 486 | 485 | 8.04 | 7.46 | 0 | 0 | 0 | 0 |
| seeds stuck on both layouts | 2 | 646 | 781 | 13 | 10.6 | 1,251 | 1,387 | 26.1 | 23.7 | 95 | 36 | 0 | 0 |
| seeds stuck on both layouts | 5 | 1,661 | 2,611 | 35.2 | 80.7 | 3,453 | 4,403 | 95 | 141 | 160 | 97 | 0 | 0 |
| seeds stuck on both layouts | 10 | 3,371 | 5,317 | 62.1 | 112 | 6,755 | 8,701 | 175 | 225 | 198 | 216 | 0 | 0 |
| seeds stuck on both layouts | 20 | 7,276 | 10,879 | 155 | 184 | 13,522 | 17,124 | 333 | 362 | 537 | 555 | 0 | 0 |
| truth fails the check | 1 | 273 | 294 | 3.32 | 3.32 | 621 | 642 | 25.5 | 25.5 | 0 | 0 | 0 | 0 |
| truth fails the check | 2 | 1,245 | 966 | 16.9 | 12 | 1,868 | 1,589 | 45.7 | 40.9 | 0 | 0 | 0 | 0 |
| truth fails the check | 5 | 2,316 | 2,124 | 30.2 | 23.5 | 4,117 | 3,925 | 132 | 126 | 0 | 0 | 0 | 0 |
| truth fails the check | 10 | 5,076 | 5,769 | 76.7 | 62.4 | 8,840 | 9,533 | 294 | 280 | 132 | 5 | 0 | 0 |
| truth fails the check | 20 | 10,284 | 11,062 | 170 | 131 | 17,369 | 18,146 | 583 | 544 | 206 | 6 | 0 | 0 |

### Passing ends of the default method again

| Seed | Data | End | S | Lowest of its case | Below 0.1 in area | Below 0.35 in image | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| 109 | MANY | start_0013 | 96.4 | yes | yes | yes | 0.0505 | 0.224 | 0.997 | 0.996 |
| 118 | MIDDLE | start_0010 | 43.1 | yes | yes | yes | 0.063 | 0.245 | 1.05 | 0.961 |
| 118 | MIDDLE | start_0006 | 43.2 | no | yes | yes | 0.0628 | 0.245 | 1.05 | 0.96 |
| 152 | MANY | start_0000 | 102 | yes | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0019 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0008 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0010 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0011 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0001 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0015 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0007 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0014 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0018 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0006 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0002 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0004 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0009 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0005 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0013 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0017 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0012 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0003 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 152 | MANY | start_0016 | 102 | no | yes | yes | 0.0582 | 0.241 | 0.994 | 0.998 |
| 174 | MIDDLE | start_0019 | 42 | yes | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0015 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0001 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0010 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0011 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0018 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0008 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0017 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0013 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 174 | MIDDLE | start_0002 | 42 | no | yes | yes | 0.0625 | 0.256 | 0.975 | 1.03 |
| 307 | MANY | start_0000 | 101 | yes | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0006 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0007 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0004 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0008 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0010 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0003 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0002 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0012 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0016 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0011 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0013 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0009 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0018 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0017 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 307 | MANY | start_0014 | 101 | no | yes | yes | 0.0728 | 0.267 | 1.01 | 0.984 |
| 356 | MANY | start_0002 | 92.4 | yes | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0009 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0011 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0016 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0003 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0010 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0015 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0017 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0008 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0005 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0013 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0001 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0006 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0007 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0019 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0000 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0018 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0014 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 356 | MANY | start_0004 | 92.4 | no | yes | yes | 0.05 | 0.226 | 0.993 | 1.01 |
| 401 | MANY | start_0017 | 100 | yes | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0003 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0015 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0012 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0008 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0005 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0006 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0004 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0013 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0009 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0011 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0001 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0016 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0019 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0018 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0002 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 401 | MANY | start_0010 | 100 | no | yes | yes | 0.0339 | 0.187 | 0.993 | 1.01 |
| 417 | MANY | start_0017 | 98.6 | yes | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0016 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0010 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0009 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0003 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0013 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0007 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0008 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0015 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0019 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0011 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0001 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0002 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0006 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0004 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 417 | MANY | start_0000 | 98.7 | no | yes | yes | 0.0557 | 0.235 | 0.999 | 0.996 |
| 425 | MANY | start_0011 | 90.2 | yes | no | no | 0.151 | 0.391 | 0.98 | 1.01 |

## Part C: the family

### Reach and recovery against the gap, within each family, at 20 starts

Counts only: no distance threshold is read from them.

| Family | Cases | Gap over the radius | Of | A candidate | Recovered |
|---|---|---|---|---|---|
| A | MANY | below 3% | 43 | 39 | 39 |
| A | MANY | 3% to under 7% | 40 | 20 | 20 |
| A | MANY | 7% or more | 4 | 1 | 1 |
| A | MIDDLE | below 3% | 7 | 7 | 7 |
| A | MIDDLE | 3% to under 7% | 8 | 7 | 7 |
| A | MIDDLE | 7% or more | 1 | 0 | 0 |
| A | all | below 3% | 50 | 46 | 46 |
| A | all | 3% to under 7% | 48 | 27 | 27 |
| A | all | 7% or more | 5 | 1 | 1 |
| A | seeds stuck on both layouts | below 3% | 8 | 8 | 8 |
| A | seeds stuck on both layouts | 3% to under 7% | 14 | 9 | 9 |
| A | seeds stuck on both layouts | 7% or more | 2 | 0 | 0 |
| A | truth fails the check | below 3% | 5 | 2 | 2 |
| A | truth fails the check | 3% to under 7% | 5 | 1 | 1 |
| smaller | MANY | 3% to under 7% | 9 | 0 | 0 |
| smaller | MANY | 7% or more | 78 | 0 | 0 |
| smaller | MIDDLE | below 3% | 1 | 1 | 1 |
| smaller | MIDDLE | 7% or more | 15 | 0 | 0 |
| smaller | all | below 3% | 1 | 1 | 1 |
| smaller | all | 3% to under 7% | 9 | 0 | 0 |
| smaller | all | 7% or more | 93 | 0 | 0 |
| smaller | seeds stuck on both layouts | 7% or more | 24 | 0 | 0 |
| smaller | truth fails the check | 3% to under 7% | 1 | 0 | 0 |
| smaller | truth fails the check | 7% or more | 9 | 0 | 0 |

### What the references from the truth say of the tested starts

Reached: a settled candidate group within 0.1 standard deviations of the checked, recovered reference. Open: the reference is no such point, so nothing is said of the family.

| Family of the reference | Tested | reached | search miss | open |
|---|---|---|---|---|
| A | A from E2's end, 20 starts | 74 | 0 | 29 |
| A | A from E2's end, last pool | 74 | 0 | 29 |
| A | A from the circle, 20 starts | 73 | 1 | 29 |
| smaller | smaller family from E2's end, 20 starts | 1 | 0 | 102 |

### Search misses

| Family | Seed | Data | Missed by | S of the reference | area_error | image_error |
|---|---|---|---|---|---|---|
| A | 155 | MIDDLE | A from the circle, 20 starts | 26.7 | 0.0292 | 0.17 |

### A, then the 9-number family, from the lowest point above the limit

The truth lies in this family. Its successes are in no count of A.

| Pool that asks | Asked | The point is a minimum | A data pass | A checked candidate | Recovered |
|---|---|---|---|---|---|
| 1 | 25 | 25 | 23 | 23 | 23 |
| 20 | 29 | 29 | 27 | 27 | 27 |
| 200 | 29 | 29 | 27 | 27 | 27 |

### Its cases

| Seed | Data | Asked by the pools of | S in A | The point | area_error of the point | S in the wider family | Outcome | A checked candidate | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 113 | MANY | 1 | 110 | a minimum above the limit | 0.031 | 77.8 | candidate | yes | 0.00952 | 0.0976 | 1 | 1 |
| 113 | MANY | 20, 200 | 110 | a minimum above the limit | 0.031 | 77.8 | candidate | yes | 0.00952 | 0.0976 | 1 | 1 |
| 117 | MANY | 1 | 107 | a minimum above the limit | 0.0483 | 106 | stationary point above the limit | no | 0.0216 | 0.147 | 1.01 | 0.999 |
| 117 | MANY | 20 | 107 | a minimum above the limit | 0.0483 | 106 | stationary point above the limit | no | 0.0216 | 0.147 | 1.01 | 0.999 |
| 121 | MANY | 20 | 114 | a minimum above the limit | 0.0354 | 77.8 | candidate | yes | 0.0116 | 0.108 | 1 | 0.995 |
| 127 | MANY | 20 | 116 | a minimum above the limit | 0.0565 | 83.8 | candidate | yes | 0.0358 | 0.188 | 1.01 | 0.987 |
| 129 | MANY | 1 | 132 | a minimum above the limit | 0.0762 | 67.7 | candidate | yes | 0.0184 | 0.135 | 1 | 0.999 |
| 129 | MANY | 20 | 132 | a minimum above the limit | 0.0762 | 67.7 | candidate | yes | 0.0184 | 0.135 | 1 | 0.999 |
| 129 | MIDDLE | 1 | 72.9 | a minimum above the limit | 0.0829 | 39.1 | candidate | yes | 0.0418 | 0.202 | 1.02 | 0.984 |
| 129 | MIDDLE | 20, 200 | 72.9 | a minimum above the limit | 0.0829 | 39.1 | candidate | yes | 0.0418 | 0.202 | 1.02 | 0.984 |
| 175 | MANY | 20 | 169 | a minimum above the limit | 0.0527 | 84.4 | candidate | yes | 0.0122 | 0.111 | 0.992 | 1 |
| 175 | MIDDLE | 20, 200 | 106 | a minimum above the limit | 0.0538 | 44.4 | candidate | yes | 0.0153 | 0.123 | 1 | 0.994 |
| 179 | MANY | 1 | 107 | a minimum above the limit | 0.0166 | 106 | stationary point above the limit | no | 0.0222 | 0.151 | 0.997 | 1.01 |
| 179 | MANY | 20 | 107 | a minimum above the limit | 0.0166 | 106 | stationary point above the limit | no | 0.0222 | 0.151 | 0.997 | 1.01 |
| 194 | MANY | 1 | 127 | a minimum above the limit | 0.0575 | 98.2 | candidate | yes | 0.0262 | 0.16 | 1.02 | 0.98 |
| 194 | MANY | 20 | 127 | a minimum above the limit | 0.0575 | 98.2 | candidate | yes | 0.0262 | 0.16 | 1.02 | 0.98 |
| 195 | MANY | 1 | 141 | a minimum above the limit | 0.057 | 61.9 | candidate | yes | 0.022 | 0.149 | 0.998 | 1 |
| 195 | MANY | 20 | 141 | a minimum above the limit | 0.057 | 61.9 | candidate | yes | 0.022 | 0.149 | 0.998 | 1 |
| 196 | MANY | 1 | 108 | a minimum above the limit | 0.0258 | 101 | candidate | yes | 0.00881 | 0.0954 | 0.994 | 1.01 |
| 196 | MANY | 20 | 108 | a minimum above the limit | 0.0258 | 101 | candidate | yes | 0.00881 | 0.0954 | 0.994 | 1.01 |
| 226 | MANY | 1 | 107 | a minimum above the limit | 0.0562 | 83.7 | candidate | yes | 0.0235 | 0.153 | 0.995 | 0.998 |
| 226 | MANY | 20 | 107 | a minimum above the limit | 0.0562 | 83.7 | candidate | yes | 0.0235 | 0.153 | 0.995 | 0.998 |
| 229 | MANY | 1 | 106 | a minimum above the limit | 0.0212 | 94.8 | candidate | yes | 0.0255 | 0.159 | 1 | 0.999 |
| 229 | MANY | 20 | 106 | a minimum above the limit | 0.0212 | 94.8 | candidate | yes | 0.0255 | 0.159 | 1 | 0.999 |
| 245 | MANY | 1 | 127 | a minimum above the limit | 0.0481 | 84.6 | candidate | yes | 0.0217 | 0.149 | 0.981 | 1.01 |
| 245 | MANY | 20 | 127 | a minimum above the limit | 0.0481 | 84.6 | candidate | yes | 0.0217 | 0.149 | 0.981 | 1.01 |
| 249 | MANY | 1 | 109 | a minimum above the limit | 0.0418 | 88.5 | candidate | yes | 0.0371 | 0.191 | 1.02 | 0.982 |
| 249 | MANY | 20 | 109 | a minimum above the limit | 0.0418 | 88.5 | candidate | yes | 0.0371 | 0.191 | 1.02 | 0.982 |
| 267 | MANY | 1 | 114 | a minimum above the limit | 0.0427 | 70.9 | candidate | yes | 0.0136 | 0.116 | 1.01 | 0.996 |
| 267 | MANY | 20 | 114 | a minimum above the limit | 0.0427 | 70.9 | candidate | yes | 0.0136 | 0.116 | 1.01 | 0.996 |
| 284 | MANY | 1 | 105 | a minimum above the limit | 0.0469 | 75.1 | candidate | yes | 0.0156 | 0.124 | 1.01 | 0.996 |
| 284 | MANY | 20 | 105 | a minimum above the limit | 0.0469 | 75.1 | candidate | yes | 0.0156 | 0.124 | 1.01 | 0.996 |
| 285 | MANY | 1 | 109 | a minimum above the limit | 0.0526 | 48.5 | candidate | yes | 0.0179 | 0.135 | 1 | 1.01 |
| 285 | MANY | 20 | 109 | a minimum above the limit | 0.0526 | 48.5 | candidate | yes | 0.0179 | 0.135 | 1 | 1.01 |
| 288 | MANY | 1 | 130 | a minimum above the limit | 0.0584 | 56.6 | candidate | yes | 0.0201 | 0.141 | 1.02 | 0.986 |
| 288 | MANY | 20 | 130 | a minimum above the limit | 0.0584 | 56.6 | candidate | yes | 0.0201 | 0.141 | 1.02 | 0.986 |
| 320 | MANY | 1 | 128 | a minimum above the limit | 0.0489 | 65.6 | candidate | yes | 0.00697 | 0.0833 | 1 | 0.997 |
| 320 | MANY | 20, 200 | 128 | a minimum above the limit | 0.0489 | 65.6 | candidate | yes | 0.00697 | 0.0833 | 1 | 0.997 |
| 326 | MANY | 1 | 119 | a minimum above the limit | 0.036 | 83.4 | candidate | yes | 0.0152 | 0.123 | 1 | 0.999 |
| 326 | MANY | 20 | 119 | a minimum above the limit | 0.036 | 83.4 | candidate | yes | 0.0152 | 0.123 | 1 | 0.999 |
| 336 | MANY | 1 | 107 | a minimum above the limit | 0.0415 | 81.5 | candidate | yes | 0.0215 | 0.147 | 0.986 | 1 |
| 336 | MANY | 20 | 107 | a minimum above the limit | 0.0415 | 81.5 | candidate | yes | 0.0215 | 0.147 | 0.986 | 1 |
| 353 | MANY | 1 | 141 | a minimum above the limit | 0.0589 | 82.5 | candidate | yes | 0.0132 | 0.115 | 0.998 | 0.999 |
| 353 | MANY | 20 | 141 | a minimum above the limit | 0.0589 | 82.5 | candidate | yes | 0.0132 | 0.115 | 0.998 | 0.999 |
| 357 | MANY | 1 | 115 | a minimum above the limit | 0.0428 | 57.4 | candidate | yes | 0.0203 | 0.144 | 0.985 | 1.01 |
| 357 | MANY | 20 | 115 | a minimum above the limit | 0.0428 | 57.4 | candidate | yes | 0.0203 | 0.144 | 0.985 | 1.01 |
| 360 | MANY | 1 | 125 | a minimum above the limit | 0.0346 | 65.8 | candidate | yes | 0.0178 | 0.133 | 1.01 | 0.998 |
| 360 | MANY | 20 | 125 | a minimum above the limit | 0.0346 | 65.8 | candidate | yes | 0.0178 | 0.133 | 1.01 | 0.998 |
| 381 | MANY | 1 | 112 | a minimum above the limit | 0.0307 | 100 | candidate | yes | 0.0276 | 0.165 | 1.01 | 0.994 |
| 381 | MANY | 20 | 112 | a minimum above the limit | 0.0307 | 100 | candidate | yes | 0.0276 | 0.165 | 1.01 | 0.994 |
| 382 | MANY | 1 | 113 | a minimum above the limit | 0.0361 | 82.8 | candidate | yes | 0.0157 | 0.124 | 1.01 | 0.989 |
| 382 | MANY | 20 | 113 | a minimum above the limit | 0.0361 | 82.8 | candidate | yes | 0.0157 | 0.124 | 1.01 | 0.989 |
| 407 | MANY | 1 | 102 | a minimum above the limit | 0.0481 | 65.2 | candidate | yes | 0.0101 | 0.1 | 1.01 | 0.994 |
| 407 | MANY | 20 | 102 | a minimum above the limit | 0.0481 | 65.2 | candidate | yes | 0.0101 | 0.1 | 1.01 | 0.994 |
| 117 | MANY | 200 | 107 | a minimum above the limit | 0.0483 | 106 | stationary point above the limit | no | 0.0216 | 0.147 | 1.01 | 0.999 |
| 121 | MANY | 200 | 114 | a minimum above the limit | 0.0354 | 77.8 | candidate | yes | 0.0116 | 0.108 | 1 | 0.995 |
| 127 | MANY | 200 | 116 | a minimum above the limit | 0.0565 | 83.8 | candidate | yes | 0.0358 | 0.188 | 1.01 | 0.987 |
| 129 | MANY | 200 | 132 | a minimum above the limit | 0.0762 | 67.7 | candidate | yes | 0.0184 | 0.135 | 1 | 0.999 |
| 175 | MANY | 200 | 169 | a minimum above the limit | 0.0527 | 84.4 | candidate | yes | 0.0122 | 0.111 | 0.992 | 1 |
| 179 | MANY | 200 | 107 | a minimum above the limit | 0.0166 | 106 | stationary point above the limit | no | 0.0222 | 0.151 | 0.997 | 1.01 |
| 194 | MANY | 200 | 127 | a minimum above the limit | 0.0575 | 98.2 | candidate | yes | 0.0262 | 0.16 | 1.02 | 0.98 |
| 195 | MANY | 200 | 141 | a minimum above the limit | 0.057 | 61.9 | candidate | yes | 0.022 | 0.149 | 0.998 | 1 |
| 196 | MANY | 200 | 108 | a minimum above the limit | 0.0258 | 101 | candidate | yes | 0.00881 | 0.0954 | 0.994 | 1.01 |
| 226 | MANY | 200 | 107 | a minimum above the limit | 0.0562 | 83.7 | candidate | yes | 0.0235 | 0.153 | 0.995 | 0.998 |
| 229 | MANY | 200 | 106 | a minimum above the limit | 0.0212 | 94.8 | candidate | yes | 0.0255 | 0.159 | 1 | 0.999 |
| 245 | MANY | 200 | 127 | a minimum above the limit | 0.0481 | 84.6 | candidate | yes | 0.0217 | 0.149 | 0.981 | 1.01 |
| 249 | MANY | 200 | 109 | a minimum above the limit | 0.0418 | 88.5 | candidate | yes | 0.0371 | 0.191 | 1.02 | 0.982 |
| 267 | MANY | 200 | 114 | a minimum above the limit | 0.0427 | 70.9 | candidate | yes | 0.0136 | 0.116 | 1.01 | 0.996 |
| 284 | MANY | 200 | 105 | a minimum above the limit | 0.0469 | 75.1 | candidate | yes | 0.0156 | 0.124 | 1.01 | 0.996 |
| 285 | MANY | 200 | 109 | a minimum above the limit | 0.0526 | 48.5 | candidate | yes | 0.0179 | 0.135 | 1 | 1.01 |
| 288 | MANY | 200 | 130 | a minimum above the limit | 0.0584 | 56.6 | candidate | yes | 0.0201 | 0.141 | 1.02 | 0.986 |
| 326 | MANY | 200 | 119 | a minimum above the limit | 0.036 | 83.4 | candidate | yes | 0.0152 | 0.123 | 1 | 0.999 |
| 336 | MANY | 200 | 107 | a minimum above the limit | 0.0415 | 81.5 | candidate | yes | 0.0215 | 0.147 | 0.986 | 1 |
| 353 | MANY | 200 | 141 | a minimum above the limit | 0.0589 | 82.5 | candidate | yes | 0.0132 | 0.115 | 0.998 | 0.999 |
| 357 | MANY | 200 | 115 | a minimum above the limit | 0.0428 | 57.4 | candidate | yes | 0.0203 | 0.144 | 0.985 | 1.01 |
| 360 | MANY | 200 | 125 | a minimum above the limit | 0.0346 | 65.8 | candidate | yes | 0.0178 | 0.133 | 1.01 | 0.998 |
| 381 | MANY | 200 | 112 | a minimum above the limit | 0.0307 | 100 | candidate | yes | 0.0276 | 0.165 | 1.01 | 0.994 |
| 382 | MANY | 200 | 113 | a minimum above the limit | 0.0361 | 82.8 | candidate | yes | 0.0157 | 0.124 | 1.01 | 0.989 |
| 407 | MANY | 200 | 102 | a minimum above the limit | 0.0481 | 65.2 | candidate | yes | 0.0101 | 0.1 | 1.01 | 0.994 |

## Part D: the control

### Ends that do not pass, of the control cases

| Data | cases | with an end | with a candidate | with a differing candidate | with a passing state alone | ends |
|---|---|---|---|---|---|---|
| many | 20 | 20 | 8 | 0 | 0 | 684 |
| middle | 20 | 20 | 15 | 0 | 0 | 791 |
| all | 40 | 40 | 23 | 0 | 0 | 1,475 |

### Both sides of every differing candidate

None.

### Passing states that are no candidate

None.

## Every case

### One line a case; the errors are those of the return under the policy to 200

| Seed | Data | Truth passes | Both layouts | c2 over radius | Gap A | Gap smaller | 1 start | 20 starts | Policy | First budget | S | area_error | image_error | area_ratio | permittivity_ratio | Half-width of log area | Not trusted | Cold, 20 | Smaller, 20 | Reference says of main | Wider |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 102 | MANY | yes | no | 0.137 | 0.0339 | 0.118 | recovered | recovered | recovered | 1 | 90 | 0.0364 | 0.19 | 1.01 | 0.995 | 0.0134 |  | recovered | above the limit | reached |  |
| 106 | MANY | yes | no | 0.0791 | 0.0506 | 0.262 | recovered | recovered | recovered | 1 | 97.3 | 0.0552 | 0.238 | 0.983 | 1.01 | 0.0184 |  | recovered | above the limit | reached |  |
| 109 | MANY | yes | no | 0.0711 | 0.0352 | 0.209 | recovered | recovered | recovered | 1 | 79.1 | 0.034 | 0.185 | 0.996 | 1 | 0.014 |  | recovered | above the limit | reached |  |
| 111 | MIDDLE | yes | no | 0.131 | 0.0491 | 0.172 | nothing | recovered | recovered | 5 | 34.8 | 0.0452 | 0.212 | 1 | 0.992 | 0.0291 |  | recovered | above the limit | reached |  |
| 113 | MANY | yes | yes | 0.127 | 0.0335 | 0.125 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20, 200 |
| 113 | MIDDLE | yes | yes | 0.127 | 0.0335 | 0.125 | recovered | recovered | recovered | 1 | 43.8 | 0.0377 | 0.195 | 1 | 1 | 0.0209 |  | recovered | above the limit | reached |  |
| 117 | MANY | no | no | 0.131 | 0.0605 | 0.21 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | none from 1; none from 20; none from 200 |
| 118 | MANY | yes | yes | 0.148 | 0.0347 | 0.11 | nothing | recovered | recovered | 2 | 57.2 | 0.0311 | 0.176 | 1.01 | 0.996 | 0.0158 |  | recovered | above the limit | reached |  |
| 118 | MIDDLE | yes | yes | 0.148 | 0.0347 | 0.11 | nothing | recovered | recovered | 2 | 23.3 | 0.0363 | 0.19 | 1.01 | 0.994 | 0.0227 |  | recovered | above the limit | reached |  |
| 121 | MANY | yes | yes | 0.0979 | 0.0378 | 0.174 | nothing | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 20; recovered from 200 |
| 121 | MIDDLE | yes | yes | 0.0979 | 0.0378 | 0.174 | nothing | recovered | recovered | 5 | 42.8 | 0.0772 | 0.28 | 0.962 | 1.01 | 0.0375 |  | recovered | above the limit | reached |  |
| 122 | MANY | yes | no | 0.0561 | 0.0316 | 0.233 | nothing | recovered | recovered | 2 | 56.7 | 0.0269 | 0.164 | 1 | 0.997 | 0.0134 |  | recovered | above the limit | reached |  |
| 127 | MANY | yes | yes | 0.107 | 0.0515 | 0.213 | nothing | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 20; recovered from 200 |
| 127 | MIDDLE | no | yes | 0.107 | 0.0515 | 0.213 | recovered | recovered | recovered | 1 | 55.4 | 0.0581 | 0.238 | 1.02 | 0.978 | 0.0251 |  | recovered | above the limit | reached |  |
| 129 | MANY | yes | yes | 0.149 | 0.0736 | 0.245 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 129 | MIDDLE | yes | yes | 0.149 | 0.0736 | 0.245 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20, 200 |
| 131 | MIDDLE | yes | no | 0.0787 | 0.0189 | 0.114 | recovered | recovered | recovered | 1 | 32 | 0.0355 | 0.19 | 0.99 | 1.01 | 0.0227 |  | recovered | above the limit | reached |  |
| 134 | MANY | yes | yes | 0.104 | 0.0282 | 0.134 | recovered | recovered | recovered | 1 | 102 | 0.0341 | 0.185 | 0.993 | 1 | 0.0131 |  | recovered | above the limit | reached |  |
| 134 | MIDDLE | yes | yes | 0.104 | 0.0282 | 0.134 | recovered | recovered | recovered | 1 | 33.8 | 0.0409 | 0.203 | 0.984 | 1 | 0.0242 |  | recovered | above the limit | reached |  |
| 135 | MANY | yes | yes | 0.143 | 0.0353 | 0.116 | recovered | recovered | recovered | 1 | 70.1 | 0.0461 | 0.212 | 1.03 | 0.985 | 0.0183 |  | recovered | above the limit | reached |  |
| 135 | MIDDLE | yes | yes | 0.143 | 0.0353 | 0.116 | recovered | recovered | recovered | 1 | 27.5 | 0.0492 | 0.222 | 1.02 | 0.999 | 0.0288 |  | recovered | above the limit | reached |  |
| 139 | MANY | yes | no | 0.0796 | 0.0271 | 0.158 | recovered | recovered | recovered | 1 | 70.2 | 0.0325 | 0.181 | 0.993 | 1 | 0.0188 |  | recovered | above the limit | reached |  |
| 141 | MANY | yes | no | 0.124 | 0.0365 | 0.14 | nothing | recovered | recovered | 2 | 79.8 | 0.0403 | 0.201 | 0.989 | 1 | 0.0205 |  | recovered | above the limit | reached |  |
| 150 | MANY | yes | yes | 0.0514 | 0.0169 | 0.175 | recovered | recovered | recovered | 1 | 71.6 | 0.0264 | 0.161 | 1.01 | 0.986 | 0.0156 |  | recovered | above the limit | reached |  |
| 150 | MIDDLE | yes | yes | 0.0514 | 0.0169 | 0.175 | recovered | recovered | recovered | 1 | 37.3 | 0.0286 | 0.169 | 0.996 | 0.996 | 0.0246 |  | recovered | above the limit | reached |  |
| 152 | MANY | yes | no | 0.146 | 0.0739 | 0.218 | recovered | recovered | recovered | 1 | 101 | 0.0484 | 0.221 | 0.989 | 1 | 0.0191 |  | recovered | above the limit | reached |  |
| 155 | MANY | yes | yes | 0.125 | 0.0296 | 0.11 | nothing | recovered | recovered | 2 | 95.2 | 0.0294 | 0.17 | 1.01 | 0.99 | 0.0132 |  | recovered | above the limit | reached |  |
| 155 | MIDDLE | yes | yes | 0.125 | 0.0296 | 0.11 | nothing | recovered | recovered | 2 | 26.7 | 0.0292 | 0.17 | 1.01 | 0.994 | 0.0201 |  | above the limit | above the limit | reached |  |
| 157 | MANY | yes | yes | 0.138 | 0.0478 | 0.166 | recovered | recovered | recovered | 1 | 98 | 0.0456 | 0.214 | 1.01 | 1 | 0.013 |  | recovered | above the limit | reached |  |
| 157 | MIDDLE | yes | yes | 0.138 | 0.0478 | 0.166 | recovered | recovered | recovered | 1 | 43.4 | 0.0598 | 0.25 | 0.988 | 1.02 | 0.0315 |  | recovered | above the limit | reached |  |
| 160 | MANY | yes | no | 0.0992 | 0.00724 | 0.0363 | recovered | recovered | recovered | 1 | 81.2 | 0.0199 | 0.142 | 0.996 | 1.01 | 0.0228 |  | recovered | above the limit | reached |  |
| 162 | MANY | yes | yes | 0.0306 | 0.00813 | 0.134 | recovered | recovered | recovered | 1 | 80.4 | 0.012 | 0.109 | 1 | 0.995 | 0.0195 |  | recovered | above the limit | reached |  |
| 162 | MIDDLE | yes | yes | 0.0306 | 0.00813 | 0.134 | recovered | recovered | recovered | 1 | 30 | 0.0341 | 0.184 | 1.01 | 0.984 | 0.0314 |  | recovered | above the limit | reached |  |
| 173 | MANY | yes | no | 0.0873 | 0.0281 | 0.162 | nothing | recovered | recovered | 10 | 75.5 | 0.0335 | 0.183 | 0.997 | 1 | 0.0133 |  | recovered | above the limit | reached |  |
| 174 | MIDDLE | yes | no | 0.14 | 0.00827 | 0.0296 | nothing | recovered | recovered | 2 | 30.6 | 0.0226 | 0.151 | 0.99 | 1.01 | 0.0195 |  | recovered | recovered | reached |  |
| 175 | MANY | yes | yes | 0.143 | 0.048 | 0.161 | nothing | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 20; recovered from 200 |
| 175 | MIDDLE | yes | yes | 0.143 | 0.048 | 0.161 | nothing | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 20, 200 |
| 176 | MIDDLE | yes | no | 0.0788 | 0.0254 | 0.146 | nothing | recovered | recovered | 2 | 41.2 | 0.0334 | 0.183 | 1 | 1 | 0.0445 |  | recovered | above the limit | reached |  |
| 179 | MANY | no | no | 0.12 | 0.00995 | 0.0412 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | none from 1; none from 20; none from 200 |
| 181 | MANY | no | no | 0.146 | 0.0249 | 0.0814 | recovered | recovered | recovered | 1 | 89.4 | 0.0639 | 0.256 | 0.953 | 1.03 | 0.0343 |  | recovered | above the limit | reached |  |
| 188 | MANY | yes | no | 0.114 | 0.029 | 0.122 | recovered | recovered | recovered | 1 | 75.4 | 0.0364 | 0.19 | 1.01 | 0.998 | 0.0203 |  | recovered | above the limit | reached |  |
| 194 | MANY | no | no | 0.126 | 0.0567 | 0.21 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 195 | MANY | yes | no | 0.12 | 0.0841 | 0.283 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 196 | MANY | no | no | 0.144 | 0.0256 | 0.0871 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 202 | MANY | yes | no | 0.0314 | 0.0088 | 0.131 | recovered | recovered | recovered | 1 | 68.9 | 0.0219 | 0.148 | 0.998 | 0.999 | 0.0143 |  | recovered | above the limit | reached |  |
| 204 | MANY | yes | no | 0.148 | 0.0565 | 0.177 | recovered | recovered | recovered | 1 | 94 | 0.0497 | 0.222 | 1.01 | 0.998 | 0.0109 |  | recovered | above the limit | reached |  |
| 209 | MANY | yes | no | 0.128 | 0.0527 | 0.18 | recovered | recovered | recovered | 1 | 92.9 | 0.0468 | 0.217 | 0.985 | 1 | 0.0159 |  | recovered | above the limit | reached |  |
| 212 | MANY | yes | no | 0.0739 | 0.0254 | 0.155 | recovered | recovered | recovered | 1 | 85.6 | 0.024 | 0.154 | 1 | 0.997 | 0.0124 |  | recovered | above the limit | reached |  |
| 215 | MANY | yes | no | 0.131 | 0.0287 | 0.104 | recovered | recovered | recovered | 1 | 76.8 | 0.0323 | 0.179 | 1.01 | 0.992 | 0.0143 |  | recovered | above the limit | reached |  |
| 226 | MANY | yes | no | 0.147 | 0.0493 | 0.164 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 229 | MANY | no | no | 0.101 | 0.0172 | 0.0862 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 231 | MANY | yes | no | 0.143 | 0.018 | 0.0581 | recovered | recovered | recovered | 1 | 84.4 | 0.0172 | 0.131 | 0.995 | 1 | 0.0143 |  | recovered | above the limit | reached |  |
| 233 | MANY | yes | no | 0.145 | 0.0463 | 0.144 | recovered | recovered | recovered | 1 | 83.1 | 0.0457 | 0.213 | 1 | 0.995 | 0.0144 |  | recovered | above the limit | reached |  |
| 234 | MANY | yes | no | 0.0531 | 0.0235 | 0.204 | recovered | recovered | recovered | 1 | 94.7 | 0.0264 | 0.163 | 0.987 | 1 | 0.013 |  | recovered | above the limit | reached |  |
| 235 | MANY | yes | no | 0.0366 | 0.00885 | 0.115 | recovered | recovered | recovered | 1 | 65 | 0.015 | 0.123 | 0.998 | 1 | 0.012 |  | recovered | above the limit | reached |  |
| 236 | MANY | yes | no | 0.107 | 0.0439 | 0.192 | recovered | recovered | recovered | 1 | 85.4 | 0.0415 | 0.205 | 0.997 | 1.01 | 0.014 |  | recovered | above the limit | reached |  |
| 245 | MANY | yes | no | 0.141 | 0.0471 | 0.154 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 249 | MANY | no | no | 0.139 | 0.0355 | 0.119 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 253 | MANY | yes | no | 0.138 | 0.0283 | 0.101 | recovered | recovered | recovered | 1 | 85.8 | 0.0336 | 0.182 | 1.02 | 0.99 | 0.0162 |  | recovered | above the limit | reached |  |
| 258 | MANY | yes | no | 0.0699 | 0.0281 | 0.197 | recovered | recovered | recovered | 1 | 78.9 | 0.0398 | 0.198 | 1.02 | 0.994 | 0.0185 |  | recovered | above the limit | reached |  |
| 260 | MANY | yes | no | 0.032 | 0.00615 | 0.0954 | recovered | recovered | recovered | 1 | 77.2 | 0.026 | 0.163 | 0.994 | 1.01 | 0.0183 |  | recovered | above the limit | reached |  |
| 265 | MANY | yes | no | 0.104 | 0.015 | 0.0696 | recovered | recovered | recovered | 1 | 65.1 | 0.0175 | 0.134 | 0.998 | 1.01 | 0.0134 |  | recovered | above the limit | reached |  |
| 267 | MANY | yes | no | 0.104 | 0.0436 | 0.192 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 269 | MANY | yes | no | 0.0901 | 0.00884 | 0.0485 | recovered | recovered | recovered | 1 | 46.6 | 0.0165 | 0.129 | 0.996 | 1 | 0.0134 |  | recovered | above the limit | reached |  |
| 276 | MANY | yes | no | 0.0564 | 0.021 | 0.162 | recovered | recovered | recovered | 1 | 73.3 | 0.0236 | 0.154 | 0.996 | 1 | 0.02 |  | recovered | above the limit | reached |  |
| 284 | MANY | yes | no | 0.0834 | 0.0439 | 0.228 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 285 | MANY | yes | no | 0.129 | 0.0543 | 0.195 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 288 | MANY | yes | no | 0.15 | 0.0676 | 0.211 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 290 | MANY | yes | no | 0.0913 | 0.0119 | 0.0648 | recovered | recovered | recovered | 1 | 80.4 | 0.0183 | 0.134 | 1.01 | 0.993 | 0.0135 |  | recovered | above the limit | reached |  |
| 292 | MANY | yes | no | 0.0972 | 0.0426 | 0.202 | recovered | recovered | recovered | 1 | 59.9 | 0.0419 | 0.207 | 1 | 1.01 | 0.0127 |  | recovered | above the limit | reached |  |
| 302 | MANY | yes | no | 0.0855 | 0.0102 | 0.0589 | recovered | recovered | recovered | 1 | 81.7 | 0.0253 | 0.159 | 0.992 | 1 | 0.0161 |  | recovered | above the limit | reached |  |
| 307 | MANY | yes | no | 0.126 | 0.0233 | 0.0879 | recovered | recovered | recovered | 1 | 80.7 | 0.0305 | 0.174 | 0.992 | 0.996 | 0.0237 |  | recovered | above the limit | reached |  |
| 311 | MANY | yes | no | 0.1 | 0.0513 | 0.213 | recovered | recovered | recovered | 1 | 86.8 | 0.0405 | 0.2 | 1 | 0.992 | 0.0174 |  | recovered | above the limit | reached |  |
| 320 | MANY | yes | no | 0.144 | 0.0538 | 0.163 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20, 200 |
| 323 | MANY | yes | no | 0.135 | 0.0287 | 0.103 | recovered | recovered | recovered | 1 | 80.4 | 0.0365 | 0.189 | 1.01 | 0.987 | 0.0191 |  | recovered | above the limit | reached |  |
| 326 | MANY | yes | no | 0.089 | 0.0282 | 0.161 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 327 | MANY | yes | no | 0.0584 | 0.0134 | 0.117 | recovered | recovered | recovered | 1 | 91.8 | 0.0203 | 0.142 | 1 | 1 | 0.0129 |  | recovered | above the limit | reached |  |
| 336 | MANY | yes | no | 0.0938 | 0.0327 | 0.17 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 346 | MANY | yes | no | 0.134 | 0.0396 | 0.145 | recovered | recovered | recovered | 1 | 72.7 | 0.0506 | 0.223 | 1.02 | 0.988 | 0.0149 |  | recovered | above the limit | reached |  |
| 353 | MANY | yes | no | 0.149 | 0.0956 | 0.261 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 356 | MANY | yes | no | 0.109 | 0.0283 | 0.115 | recovered | recovered | recovered | 1 | 72.6 | 0.0307 | 0.176 | 0.997 | 1.01 | 0.0139 |  | recovered | above the limit | reached |  |
| 357 | MANY | yes | no | 0.143 | 0.059 | 0.181 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 359 | MANY | yes | no | 0.0554 | 0.0148 | 0.131 | recovered | recovered | recovered | 1 | 84.2 | 0.0185 | 0.137 | 0.989 | 1.01 | 0.0141 |  | recovered | above the limit | reached |  |
| 360 | MANY | yes | no | 0.14 | 0.0478 | 0.152 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 361 | MANY | yes | no | 0.109 | 0.0452 | 0.206 | recovered | recovered | recovered | 1 | 82 | 0.0546 | 0.234 | 0.996 | 1 | 0.0171 |  | recovered | above the limit | reached |  |
| 364 | MANY | yes | no | 0.137 | 0.0358 | 0.122 | recovered | recovered | recovered | 1 | 75.3 | 0.0282 | 0.167 | 1 | 0.997 | 0.0124 |  | recovered | above the limit | reached |  |
| 369 | MANY | yes | no | 0.127 | 0.0275 | 0.103 | recovered | recovered | recovered | 1 | 94.4 | 0.0341 | 0.185 | 1.01 | 1 | 0.0155 |  | recovered | above the limit | reached |  |
| 377 | MANY | no | no | 0.00346 | 0.00139 | 0.175 | recovered | recovered | recovered | 1 | 99 | 0.0119 | 0.109 | 1 | 0.999 | 0.0143 |  | recovered | above the limit | reached |  |
| 378 | MANY | yes | no | 0.0342 | 0.00388 | 0.0522 | recovered | recovered | recovered | 1 | 80.6 | 0.00835 | 0.0914 | 0.998 | 1 | 0.0168 |  | recovered | above the limit | reached |  |
| 381 | MANY | no | no | 0.108 | 0.0304 | 0.131 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 382 | MANY | yes | no | 0.141 | 0.0374 | 0.124 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 391 | MANY | yes | no | 0.0875 | 0.0242 | 0.13 | recovered | recovered | recovered | 1 | 81.8 | 0.0281 | 0.166 | 1.01 | 0.995 | 0.0123 |  | recovered | above the limit | reached |  |
| 392 | MANY | yes | no | 0.068 | 0.0112 | 0.0804 | recovered | recovered | recovered | 1 | 93.4 | 0.0182 | 0.135 | 1.01 | 1 | 0.0128 |  | recovered | above the limit | reached |  |
| 400 | MANY | yes | no | 0.13 | 0.0472 | 0.172 | recovered | recovered | recovered | 1 | 87 | 0.0396 | 0.199 | 0.993 | 1 | 0.0135 |  | recovered | above the limit | reached |  |
| 401 | MANY | yes | no | 0.0439 | 0.00831 | 0.0873 | nothing | recovered | recovered | 2 | 75.3 | 0.0171 | 0.131 | 1 | 1 | 0.0155 |  | recovered | above the limit | reached |  |
| 402 | MANY | yes | no | 0.0763 | 0.0278 | 0.186 | recovered | recovered | recovered | 1 | 83.7 | 0.0333 | 0.184 | 1 | 1 | 0.0152 |  | recovered | above the limit | reached |  |
| 407 | MANY | yes | no | 0.11 | 0.0525 | 0.198 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 20; recovered from 200 |
| 409 | MANY | yes | no | 0.127 | 0.0358 | 0.133 | recovered | recovered | recovered | 1 | 96.7 | 0.0343 | 0.185 | 1 | 0.994 | 0.0143 |  | recovered | above the limit | reached |  |
| 413 | MANY | yes | no | 0.0328 | 0.0087 | 0.121 | recovered | recovered | recovered | 1 | 78.7 | 0.0183 | 0.136 | 0.997 | 1 | 0.0162 |  | recovered | above the limit | reached |  |
| 417 | MANY | yes | no | 0.0604 | 0.00774 | 0.0652 | recovered | recovered | recovered | 1 | 69.6 | 0.0148 | 0.122 | 0.998 | 1 | 0.0115 |  | recovered | above the limit | reached |  |
| 425 | MANY | yes | no | 0.079 | 0.0428 | 0.224 | recovered | recovered | recovered | 1 | 88 | 0.0452 | 0.214 | 0.983 | 1.01 | 0.0245 |  | recovered | above the limit | reached |  |
| 436 | MANY | yes | no | 0.0717 | 0.021 | 0.133 | recovered | recovered | recovered | 1 | 93.9 | 0.0256 | 0.16 | 1 | 0.99 | 0.0183 |  | recovered | above the limit | reached |  |
| 439 | MANY | yes | no | 0.101 | 0.0161 | 0.0803 | recovered | recovered | recovered | 1 | 70 | 0.027 | 0.164 | 1.01 | 0.998 | 0.0152 |  | recovered | above the limit | reached |  |

### Candidate groups that miss the tolerances, beside the returned ones

None.

### Passing states of cases without a candidate, and the lowest points above the limit

In the cold loop and the smaller family a point above the limit is provisional: it had no local check and is not called a minimum.

| Method | Seed | Data | Starts | What | End | Start | S | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A from E2's end | 113 | MANY | 1 | lowest point above the limit | start_0000 | cut | 110 | 0.031 | 0.175 | 1.01 | 0.995 |
| A from E2's end | 113 | MANY | 20, 200 | lowest point above the limit | start_0007 | nearest | 110 | 0.031 | 0.175 | 1.01 | 0.995 |
| A from E2's end | 117 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 107 | 0.0483 | 0.219 | 1.01 | 0.999 |
| A from E2's end | 117 | MANY | 20 | lowest point above the limit | start_0003 | nearest | 107 | 0.0483 | 0.219 | 1.01 | 0.999 |
| A from E2's end | 117 | MANY | 200 | lowest point above the limit | start_0056 | cut | 107 | 0.0483 | 0.219 | 1.01 | 0.999 |
| A from E2's end | 121 | MANY | 20 | lowest point above the limit | start_0017 | cut | 114 | 0.0354 | 0.188 | 0.995 | 0.999 |
| A from E2's end | 121 | MANY | 200 | lowest point above the limit | start_0063 | cut | 114 | 0.0354 | 0.188 | 0.995 | 0.999 |
| A from E2's end | 127 | MANY | 20 | lowest point above the limit | start_0001 | nearest | 116 | 0.0565 | 0.235 | 1.01 | 0.983 |
| A from E2's end | 127 | MANY | 200 | lowest point above the limit | start_0066 | nearest | 116 | 0.0565 | 0.235 | 1.01 | 0.983 |
| A from E2's end | 129 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 132 | 0.0762 | 0.274 | 1.01 | 0.991 |
| A from E2's end | 129 | MANY | 20 | lowest point above the limit | start_0006 | nearest | 132 | 0.0762 | 0.274 | 1.01 | 0.991 |
| A from E2's end | 129 | MANY | 200 | lowest point above the limit | start_0040 | nearest | 132 | 0.0762 | 0.274 | 1.01 | 0.991 |
| A from E2's end | 129 | MIDDLE | 1 | lowest point above the limit | start_0000 | cut | 72.9 | 0.0829 | 0.284 | 1.02 | 0.98 |
| A from E2's end | 129 | MIDDLE | 20, 200 | lowest point above the limit | start_0014 | cut | 72.9 | 0.0829 | 0.284 | 1.02 | 0.98 |
| A from E2's end | 175 | MANY | 20 | lowest point above the limit | start_0013 | nearest | 169 | 0.0527 | 0.231 | 0.993 | 1.01 |
| A from E2's end | 175 | MANY | 200 | lowest point above the limit | start_0029 | nearest | 169 | 0.0527 | 0.231 | 0.993 | 1.01 |
| A from E2's end | 175 | MIDDLE | 20, 200 | lowest point above the limit | start_0012 | nearest | 106 | 0.0538 | 0.234 | 0.994 | 1.01 |
| A from E2's end | 179 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 107 | 0.0166 | 0.13 | 0.996 | 1.01 |
| A from E2's end | 179 | MANY | 20 | lowest point above the limit | start_0009 | nearest | 107 | 0.0166 | 0.13 | 0.996 | 1.01 |
| A from E2's end | 179 | MANY | 200 | lowest point above the limit | start_0133 | cut | 107 | 0.0166 | 0.13 | 0.996 | 1.01 |
| A from E2's end | 194 | MANY | 1 | lowest point above the limit | start_0000 | cut | 127 | 0.0575 | 0.238 | 1.01 | 0.981 |
| A from E2's end | 194 | MANY | 20 | lowest point above the limit | start_0003 | cut | 127 | 0.0575 | 0.238 | 1.01 | 0.981 |
| A from E2's end | 194 | MANY | 200 | lowest point above the limit | start_0119 | cut | 127 | 0.0575 | 0.238 | 1.01 | 0.981 |
| A from E2's end | 195 | MANY | 1 | lowest point above the limit | start_0000 | cut | 141 | 0.057 | 0.239 | 1.01 | 1 |
| A from E2's end | 195 | MANY | 20 | lowest point above the limit | start_0014 | cut | 141 | 0.057 | 0.239 | 1.01 | 1 |
| A from E2's end | 195 | MANY | 200 | lowest point above the limit | start_0129 | cut | 141 | 0.057 | 0.239 | 1.01 | 1 |
| A from E2's end | 196 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 108 | 0.0258 | 0.162 | 0.991 | 1.01 |
| A from E2's end | 196 | MANY | 20 | lowest point above the limit | start_0007 | nearest | 108 | 0.0258 | 0.162 | 0.991 | 1.01 |
| A from E2's end | 196 | MANY | 200 | lowest point above the limit | start_0172 | nearest | 108 | 0.0258 | 0.162 | 0.991 | 1.01 |
| A from E2's end | 226 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 107 | 0.0562 | 0.236 | 0.997 | 0.996 |
| A from E2's end | 226 | MANY | 20 | lowest point above the limit | start_0002 | nearest | 107 | 0.0562 | 0.236 | 0.997 | 0.996 |
| A from E2's end | 226 | MANY | 200 | lowest point above the limit | start_0065 | nearest | 107 | 0.0562 | 0.236 | 0.997 | 0.996 |
| A from E2's end | 229 | MANY | 1 | lowest point above the limit | start_0000 | cut | 106 | 0.0212 | 0.145 | 1 | 1 |
| A from E2's end | 229 | MANY | 20 | lowest point above the limit | start_0003 | nearest | 106 | 0.0212 | 0.145 | 1 | 1 |
| A from E2's end | 229 | MANY | 200 | lowest point above the limit | start_0043 | cut | 106 | 0.0212 | 0.145 | 1 | 1 |
| A from E2's end | 245 | MANY | 1 | lowest point above the limit | start_0000 | cut | 127 | 0.0481 | 0.22 | 0.991 | 1 |
| A from E2's end | 245 | MANY | 20 | lowest point above the limit | start_0002 | cut | 127 | 0.0481 | 0.22 | 0.991 | 1 |
| A from E2's end | 245 | MANY | 200 | lowest point above the limit | start_0109 | cut | 127 | 0.0481 | 0.22 | 0.991 | 1 |
| A from E2's end | 249 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 109 | 0.0418 | 0.203 | 1.02 | 0.983 |
| A from E2's end | 249 | MANY | 20 | lowest point above the limit | start_0009 | nearest | 109 | 0.0418 | 0.203 | 1.02 | 0.983 |
| A from E2's end | 249 | MANY | 200 | lowest point above the limit | start_0075 | nearest | 109 | 0.0418 | 0.203 | 1.02 | 0.983 |
| A from E2's end | 267 | MANY | 1 | lowest point above the limit | start_0000 | cut | 114 | 0.0427 | 0.206 | 1.01 | 0.997 |
| A from E2's end | 267 | MANY | 20 | lowest point above the limit | start_0002 | cut | 114 | 0.0427 | 0.206 | 1.01 | 0.997 |
| A from E2's end | 267 | MANY | 200 | lowest point above the limit | start_0025 | cut | 114 | 0.0427 | 0.206 | 1.01 | 0.997 |
| A from E2's end | 284 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 105 | 0.0469 | 0.214 | 1.02 | 0.984 |
| A from E2's end | 284 | MANY | 20 | lowest point above the limit | start_0009 | nearest | 105 | 0.0469 | 0.214 | 1.02 | 0.984 |
| A from E2's end | 284 | MANY | 200 | lowest point above the limit | start_0064 | nearest | 105 | 0.0469 | 0.214 | 1.02 | 0.984 |
| A from E2's end | 285 | MANY | 1 | lowest point above the limit | start_0000 | cut | 109 | 0.0526 | 0.229 | 1 | 1 |
| A from E2's end | 285 | MANY | 20 | lowest point above the limit | start_0019 | cut | 109 | 0.0526 | 0.229 | 1 | 1 |
| A from E2's end | 285 | MANY | 200 | lowest point above the limit | start_0034 | cut | 109 | 0.0526 | 0.229 | 1 | 1 |
| A from E2's end | 288 | MANY | 1 | lowest point above the limit | start_0000 | cut | 130 | 0.0584 | 0.24 | 1 | 0.991 |
| A from E2's end | 288 | MANY | 20 | lowest point above the limit | start_0017 | cut | 130 | 0.0584 | 0.24 | 1 | 0.991 |
| A from E2's end | 288 | MANY | 200 | lowest point above the limit | start_0142 | nearest | 130 | 0.0584 | 0.24 | 1 | 0.991 |
| A from E2's end | 320 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 128 | 0.0489 | 0.22 | 1.02 | 0.993 |
| A from E2's end | 320 | MANY | 20, 200 | lowest point above the limit | start_0019 | nearest | 128 | 0.0489 | 0.22 | 1.02 | 0.993 |
| A from E2's end | 326 | MANY | 1 | lowest point above the limit | start_0000 | cut | 119 | 0.036 | 0.19 | 0.986 | 1 |
| A from E2's end | 326 | MANY | 20 | lowest point above the limit | start_0013 | cut | 119 | 0.036 | 0.19 | 0.986 | 1 |
| A from E2's end | 326 | MANY | 200 | lowest point above the limit | start_0171 | cut | 119 | 0.036 | 0.19 | 0.986 | 1 |
| A from E2's end | 336 | MANY | 1 | lowest point above the limit | start_0000 | cut | 107 | 0.0415 | 0.204 | 0.987 | 1 |
| A from E2's end | 336 | MANY | 20 | lowest point above the limit | start_0013 | cut | 107 | 0.0415 | 0.204 | 0.987 | 1 |
| A from E2's end | 336 | MANY | 200 | lowest point above the limit | start_0090 | nearest | 107 | 0.0415 | 0.204 | 0.987 | 1 |
| A from E2's end | 353 | MANY | 1 | lowest point above the limit | start_0000 | cut | 141 | 0.0589 | 0.243 | 0.994 | 1 |
| A from E2's end | 353 | MANY | 20 | lowest point above the limit | start_0007 | cut | 141 | 0.0589 | 0.243 | 0.994 | 1 |
| A from E2's end | 353 | MANY | 200 | lowest point above the limit | start_0116 | cut | 141 | 0.0589 | 0.243 | 0.994 | 1 |
| A from E2's end | 357 | MANY | 1 | lowest point above the limit | start_0000 | cut | 115 | 0.0428 | 0.21 | 0.981 | 1.02 |
| A from E2's end | 357 | MANY | 20 | lowest point above the limit | start_0018 | cut | 115 | 0.0428 | 0.21 | 0.981 | 1.02 |
| A from E2's end | 357 | MANY | 200 | lowest point above the limit | start_0028 | nearest | 115 | 0.0428 | 0.21 | 0.981 | 1.02 |
| A from E2's end | 360 | MANY | 1 | lowest point above the limit | start_0000 | cut | 125 | 0.0346 | 0.186 | 0.994 | 1 |
| A from E2's end | 360 | MANY | 20 | lowest point above the limit | start_0002 | cut | 125 | 0.0346 | 0.186 | 0.994 | 1 |
| A from E2's end | 360 | MANY | 200 | lowest point above the limit | start_0124 | cut | 125 | 0.0346 | 0.186 | 0.994 | 1 |
| A from E2's end | 381 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 112 | 0.0307 | 0.174 | 1.01 | 0.993 |
| A from E2's end | 381 | MANY | 20 | lowest point above the limit | start_0009 | nearest | 112 | 0.0307 | 0.174 | 1.01 | 0.993 |
| A from E2's end | 381 | MANY | 200 | lowest point above the limit | start_0031 | nearest | 112 | 0.0307 | 0.174 | 1.01 | 0.993 |
| A from E2's end | 382 | MANY | 1 | lowest point above the limit | start_0000 | cut | 113 | 0.0361 | 0.188 | 1.02 | 0.987 |
| A from E2's end | 382 | MANY | 20 | lowest point above the limit | start_0007 | cut | 113 | 0.0361 | 0.188 | 1.02 | 0.987 |
| A from E2's end | 382 | MANY | 200 | lowest point above the limit | start_0150 | nearest | 113 | 0.0361 | 0.188 | 1.02 | 0.987 |
| A from E2's end | 407 | MANY | 1 | lowest point above the limit | start_0000 | nearest | 102 | 0.0481 | 0.218 | 1.01 | 0.992 |
| A from E2's end | 407 | MANY | 20 | lowest point above the limit | start_0013 | nearest | 102 | 0.0481 | 0.218 | 1.01 | 0.992 |
| A from E2's end | 407 | MANY | 200 | lowest point above the limit | start_0181 | nearest | 102 | 0.0481 | 0.218 | 1.01 | 0.992 |
| A from the circle | 113 | MANY | 20 | lowest point above the limit | start_0003 | circle | 110 | 0.031 | 0.175 | 1.01 | 0.995 |
| A from the circle | 117 | MANY | 20 | lowest point above the limit | start_0014 | circle | 107 | 0.0483 | 0.219 | 1.01 | 0.999 |
| A from the circle | 121 | MANY | 20 | lowest point above the limit | start_0003 | circle | 114 | 0.0354 | 0.188 | 0.995 | 0.999 |
| A from the circle | 127 | MANY | 20 | lowest point above the limit | start_0016 | circle | 116 | 0.0565 | 0.235 | 1.01 | 0.983 |
| A from the circle | 129 | MANY | 20 | lowest point above the limit | start_0016 | circle | 132 | 0.0762 | 0.274 | 1.01 | 0.991 |
| A from the circle | 129 | MIDDLE | 20 | lowest point above the limit | start_0007 | circle | 72.9 | 0.0829 | 0.284 | 1.02 | 0.98 |
| A from the circle | 155 | MIDDLE | 20 | lowest point above the limit | start_0016 | circle | 12,530 | 1.29 | 0.93 | 1.08 | 0.46 |
| A from the circle | 175 | MANY | 20 | lowest point above the limit | start_0005 | circle | 169 | 0.0527 | 0.231 | 0.993 | 1.01 |
| A from the circle | 175 | MIDDLE | 20 | lowest point above the limit | start_0012 | circle | 106 | 0.0538 | 0.234 | 0.994 | 1.01 |
| A from the circle | 179 | MANY | 20 | lowest point above the limit | start_0011 | circle | 107 | 0.0166 | 0.13 | 0.996 | 1.01 |
| A from the circle | 194 | MANY | 20 | lowest point above the limit | start_0016 | circle | 127 | 0.0575 | 0.238 | 1.01 | 0.981 |
| A from the circle | 195 | MANY | 20 | lowest point above the limit | start_0016 | circle | 141 | 0.057 | 0.239 | 1.01 | 1 |
| A from the circle | 196 | MANY | 20 | lowest point above the limit | start_0012 | circle | 108 | 0.0258 | 0.162 | 0.991 | 1.01 |
| A from the circle | 226 | MANY | 20 | lowest point above the limit | start_0003 | circle | 107 | 0.0562 | 0.236 | 0.997 | 0.996 |
| A from the circle | 229 | MANY | 20 | lowest point above the limit | start_0010 | circle | 106 | 0.0212 | 0.145 | 1 | 1 |
| A from the circle | 245 | MANY | 20 | lowest point above the limit | start_0017 | circle | 127 | 0.0481 | 0.22 | 0.991 | 1 |
| A from the circle | 249 | MANY | 20 | lowest point above the limit | start_0015 | circle | 109 | 0.0418 | 0.203 | 1.02 | 0.983 |
| A from the circle | 267 | MANY | 20 | lowest point above the limit | start_0006 | circle | 114 | 0.0427 | 0.206 | 1.01 | 0.997 |
| A from the circle | 284 | MANY | 20 | lowest point above the limit | start_0018 | circle | 105 | 0.0469 | 0.214 | 1.02 | 0.984 |
| A from the circle | 285 | MANY | 20 | lowest point above the limit | start_0005 | circle | 109 | 0.0526 | 0.229 | 1 | 1 |
| A from the circle | 288 | MANY | 20 | lowest point above the limit | start_0002 | circle | 130 | 0.0584 | 0.24 | 1 | 0.991 |
| A from the circle | 320 | MANY | 20 | lowest point above the limit | start_0005 | circle | 128 | 0.0489 | 0.22 | 1.02 | 0.993 |
| A from the circle | 326 | MANY | 20 | lowest point above the limit | start_0003 | circle | 119 | 0.036 | 0.19 | 0.986 | 1 |
| A from the circle | 336 | MANY | 20 | lowest point above the limit | start_0009 | circle | 107 | 0.0415 | 0.204 | 0.987 | 1 |
| A from the circle | 353 | MANY | 20 | lowest point above the limit | start_0006 | circle | 141 | 0.0589 | 0.243 | 0.994 | 1 |
| A from the circle | 357 | MANY | 20 | lowest point above the limit | start_0018 | circle | 115 | 0.0428 | 0.21 | 0.981 | 1.02 |
| A from the circle | 360 | MANY | 20 | lowest point above the limit | start_0001 | circle | 125 | 0.0346 | 0.186 | 0.994 | 1 |
| A from the circle | 381 | MANY | 20 | lowest point above the limit | start_0009 | circle | 112 | 0.0307 | 0.174 | 1.01 | 0.993 |
| A from the circle | 382 | MANY | 20 | lowest point above the limit | start_0018 | circle | 113 | 0.0361 | 0.188 | 1.02 | 0.987 |
| A from the circle | 407 | MANY | 20 | lowest point above the limit | start_0009 | circle | 102 | 0.0481 | 0.218 | 1.01 | 0.992 |
| smaller family from E2's end | 102 | MANY | 20 | lowest point above the limit | start_0000 | nearest | 616 | 0.119 | 0.347 | 0.989 | 1 |
| smaller family from E2's end | 106 | MANY | 20 | lowest point above the limit | start_0005 | cut | 1,126 | 0.23 | 0.465 | 1.04 | 0.961 |
| smaller family from E2's end | 109 | MANY | 20 | lowest point above the limit | start_0018 | cut | 785 | 0.205 | 0.443 | 1.03 | 0.976 |
| smaller family from E2's end | 111 | MIDDLE | 20 | lowest point above the limit | start_0006 | nearest | 396 | 0.164 | 0.392 | 1.08 | 0.967 |
| smaller family from E2's end | 113 | MANY | 20 | lowest point above the limit | start_0007 | cut | 563 | 0.125 | 0.348 | 1.03 | 0.979 |
| smaller family from E2's end | 113 | MIDDLE | 20 | lowest point above the limit | start_0019 | nearest | 185 | 0.127 | 0.357 | 1.01 | 1 |
| smaller family from E2's end | 117 | MANY | 20 | lowest point above the limit | start_0002 | cut | 289 | 0.18 | 0.417 | 1.04 | 0.991 |
| smaller family from E2's end | 118 | MANY | 20 | lowest point above the limit | start_0014 | nearest | 279 | 0.102 | 0.319 | 1.01 | 0.994 |
| smaller family from E2's end | 118 | MIDDLE | 20 | lowest point above the limit | start_0005 | cut | 125 | 0.104 | 0.321 | 1.01 | 0.996 |
| smaller family from E2's end | 121 | MANY | 20 | lowest point above the limit | start_0017 | cut | 863 | 0.178 | 0.409 | 1.08 | 0.971 |
| smaller family from E2's end | 121 | MIDDLE | 20 | lowest point above the limit | start_0008 | nearest | 415 | 0.18 | 0.413 | 1.07 | 0.973 |
| smaller family from E2's end | 122 | MANY | 20 | lowest point above the limit | start_0009 | cut | 1,943 | 0.227 | 0.465 | 1.04 | 0.976 |
| smaller family from E2's end | 127 | MANY | 20 | lowest point above the limit | start_0006 | cut | 384 | 0.195 | 0.441 | 0.98 | 1 |
| smaller family from E2's end | 127 | MIDDLE | 20 | lowest point above the limit | start_0010 | nearest | 227 | 0.202 | 0.45 | 0.987 | 1 |
| smaller family from E2's end | 129 | MANY | 20 | lowest point above the limit | start_0003 | cut | 1,102 | 0.312 | 0.525 | 1.13 | 0.917 |
| smaller family from E2's end | 129 | MIDDLE | 20 | lowest point above the limit | start_0001 | cut | 342 | 0.327 | 0.531 | 1.16 | 0.897 |
| smaller family from E2's end | 131 | MIDDLE | 20 | lowest point above the limit | start_0018 | cut | 144 | 0.133 | 0.37 | 1.02 | 1.01 |
| smaller family from E2's end | 134 | MANY | 20 | lowest point above the limit | start_0005 | nearest | 760 | 0.149 | 0.393 | 0.967 | 1.02 |
| smaller family from E2's end | 134 | MIDDLE | 20 | lowest point above the limit | start_0004 | nearest | 332 | 0.166 | 0.419 | 0.955 | 1.03 |
| smaller family from E2's end | 135 | MANY | 20 | lowest point above the limit | start_0000 | nearest | 485 | 0.126 | 0.356 | 0.965 | 1.01 |
| smaller family from E2's end | 135 | MIDDLE | 20 | lowest point above the limit | start_0017 | cut | 274 | 0.127 | 0.36 | 0.95 | 1.02 |
| smaller family from E2's end | 139 | MANY | 20 | lowest point above the limit | start_0015 | nearest | 790 | 0.185 | 0.423 | 1.06 | 0.978 |
| smaller family from E2's end | 141 | MANY | 20 | lowest point above the limit | start_0002 | nearest | 588 | 0.182 | 0.409 | 1.09 | 0.949 |
| smaller family from E2's end | 150 | MANY | 20 | lowest point above the limit | start_0001 | cut | 2,553 | 0.23 | 0.448 | 1.13 | 0.913 |
| smaller family from E2's end | 150 | MIDDLE | 20 | lowest point above the limit | start_0013 | nearest | 663 | 0.325 | 0.579 | 0.927 | 1.02 |
| smaller family from E2's end | 152 | MANY | 20 | lowest point above the limit | start_0000 | cut | 668 | 0.176 | 0.405 | 1.08 | 0.96 |
| smaller family from E2's end | 155 | MANY | 20 | lowest point above the limit | start_0017 | cut | 613 | 0.116 | 0.339 | 0.985 | 0.989 |
| smaller family from E2's end | 155 | MIDDLE | 20 | lowest point above the limit | start_0008 | nearest | 243 | 0.129 | 0.356 | 0.987 | 0.985 |
| smaller family from E2's end | 157 | MANY | 20 | lowest point above the limit | start_0018 | cut | 917 | 0.179 | 0.415 | 1.04 | 0.982 |
| smaller family from E2's end | 157 | MIDDLE | 20 | lowest point above the limit | start_0013 | cut | 312 | 0.195 | 0.43 | 1.06 | 0.975 |
| smaller family from E2's end | 160 | MANY | 20 | lowest point above the limit | start_0009 | nearest | 119 | 0.0543 | 0.232 | 1.01 | 0.996 |
| smaller family from E2's end | 162 | MANY | 20 | lowest point above the limit | start_0012 | cut | 1,085 | 0.208 | 0.432 | 1.14 | 0.946 |
| smaller family from E2's end | 162 | MIDDLE | 20 | lowest point above the limit | start_0010 | cut | 645 | 0.229 | 0.444 | 1.17 | 0.922 |
| smaller family from E2's end | 173 | MANY | 20 | lowest point above the limit | start_0013 | nearest | 612 | 0.18 | 0.418 | 1.02 | 0.989 |
| smaller family from E2's end | 175 | MANY | 20 | lowest point above the limit | start_0009 | nearest | 903 | 0.171 | 0.41 | 1.05 | 0.991 |
| smaller family from E2's end | 175 | MIDDLE | 20 | lowest point above the limit | start_0016 | nearest | 258 | 0.167 | 0.405 | 1.06 | 0.99 |
| smaller family from E2's end | 176 | MIDDLE | 20 | lowest point above the limit | start_0003 | nearest | 239 | 0.189 | 0.419 | 1.09 | 0.956 |
| smaller family from E2's end | 179 | MANY | 20 | lowest point above the limit | start_0013 | nearest | 171 | 0.0432 | 0.208 | 1.01 | 1 |
| smaller family from E2's end | 181 | MANY | 20 | lowest point above the limit | start_0017 | nearest | 108 | 0.0683 | 0.262 | 0.979 | 1 |
| smaller family from E2's end | 188 | MANY | 20 | lowest point above the limit | start_0002 | cut | 596 | 0.167 | 0.394 | 1.09 | 0.957 |
| smaller family from E2's end | 194 | MANY | 20 | lowest point above the limit | start_0014 | nearest | 1,394 | 0.206 | 0.452 | 0.968 | 0.992 |
| smaller family from E2's end | 195 | MANY | 20 | lowest point above the limit | start_0011 | nearest | 1,911 | 0.206 | 0.459 | 0.954 | 1.02 |
| smaller family from E2's end | 196 | MANY | 20 | lowest point above the limit | start_0015 | cut | 444 | 0.0854 | 0.292 | 1.02 | 0.999 |
| smaller family from E2's end | 202 | MANY | 20 | lowest point above the limit | start_0010 | cut | 546 | 0.156 | 0.394 | 0.991 | 0.997 |
| smaller family from E2's end | 204 | MANY | 20 | lowest point above the limit | start_0017 | cut | 1,382 | 0.171 | 0.412 | 1.01 | 0.998 |
| smaller family from E2's end | 209 | MANY | 20 | lowest point above the limit | start_0019 | nearest | 926 | 0.162 | 0.403 | 0.99 | 1 |
| smaller family from E2's end | 212 | MANY | 20 | lowest point above the limit | start_0003 | cut | 745 | 0.158 | 0.394 | 0.991 | 0.992 |
| smaller family from E2's end | 215 | MANY | 20 | lowest point above the limit | start_0007 | nearest | 377 | 0.113 | 0.336 | 0.993 | 1 |
| smaller family from E2's end | 226 | MANY | 20 | lowest point above the limit | start_0002 | nearest | 977 | 0.212 | 0.434 | 1.14 | 0.933 |
| smaller family from E2's end | 229 | MANY | 20 | lowest point above the limit | start_0015 | nearest | 289 | 0.0877 | 0.294 | 1.01 | 0.993 |
| smaller family from E2's end | 231 | MANY | 20 | lowest point above the limit | start_0005 | cut | 165 | 0.0564 | 0.237 | 1 | 0.996 |
| smaller family from E2's end | 233 | MANY | 20 | lowest point above the limit | start_0004 | cut | 689 | 0.129 | 0.355 | 1.02 | 0.981 |
| smaller family from E2's end | 234 | MANY | 20 | lowest point above the limit | start_0018 | cut | 1,920 | 0.214 | 0.45 | 1.03 | 0.976 |
| smaller family from E2's end | 235 | MANY | 20 | lowest point above the limit | start_0012 | cut | 925 | 0.132 | 0.363 | 0.992 | 0.999 |
| smaller family from E2's end | 236 | MANY | 20 | lowest point above the limit | start_0008 | nearest | 1,459 | 0.195 | 0.438 | 1.04 | 0.991 |
| smaller family from E2's end | 245 | MANY | 20 | lowest point above the limit | start_0006 | nearest | 942 | 0.185 | 0.421 | 1.08 | 0.974 |
| smaller family from E2's end | 249 | MANY | 20 | lowest point above the limit | start_0018 | cut | 256 | 0.148 | 0.37 | 1.08 | 0.95 |
| smaller family from E2's end | 253 | MANY | 20 | lowest point above the limit | start_0018 | cut | 391 | 0.111 | 0.322 | 1.07 | 0.964 |
| smaller family from E2's end | 258 | MANY | 20 | lowest point above the limit | start_0019 | nearest | 824 | 0.259 | 0.481 | 1.14 | 0.939 |
| smaller family from E2's end | 260 | MANY | 20 | lowest point above the limit | start_0015 | nearest | 429 | 0.118 | 0.347 | 0.965 | 1.02 |
| smaller family from E2's end | 265 | MANY | 20 | lowest point above the limit | start_0005 | cut | 319 | 0.0751 | 0.275 | 1.01 | 1 |
| smaller family from E2's end | 267 | MANY | 20 | lowest point above the limit | start_0000 | nearest | 1,444 | 0.189 | 0.431 | 0.967 | 0.989 |
| smaller family from E2's end | 269 | MANY | 20 | lowest point above the limit | start_0002 | cut | 140 | 0.0565 | 0.237 | 1 | 0.998 |
| smaller family from E2's end | 276 | MANY | 20 | lowest point above the limit | start_0000 | nearest | 778 | 0.2 | 0.426 | 1.11 | 0.936 |
| smaller family from E2's end | 284 | MANY | 20 | lowest point above the limit | start_0012 | cut | 982 | 0.218 | 0.452 | 1.07 | 0.955 |
| smaller family from E2's end | 285 | MANY | 20 | lowest point above the limit | start_0000 | nearest | 2,083 | 0.199 | 0.439 | 1.02 | 0.98 |
| smaller family from E2's end | 288 | MANY | 20 | lowest point above the limit | start_0001 | cut | 1,185 | 0.197 | 0.442 | 0.972 | 0.992 |
| smaller family from E2's end | 290 | MANY | 20 | lowest point above the limit | start_0009 | cut | 246 | 0.0713 | 0.265 | 1.01 | 0.987 |
| smaller family from E2's end | 292 | MANY | 20 | lowest point above the limit | start_0012 | nearest | 519 | 0.185 | 0.426 | 1.03 | 0.994 |
| smaller family from E2's end | 302 | MANY | 20 | lowest point above the limit | start_0018 | cut | 133 | 0.0646 | 0.256 | 0.98 | 1.01 |
| smaller family from E2's end | 307 | MANY | 20 | lowest point above the limit | start_0016 | cut | 337 | 0.102 | 0.312 | 1.05 | 0.979 |
| smaller family from E2's end | 311 | MANY | 20 | lowest point above the limit | start_0001 | nearest | 1,197 | 0.212 | 0.437 | 1.11 | 0.941 |
| smaller family from E2's end | 320 | MANY | 20 | lowest point above the limit | start_0019 | nearest | 654 | 0.158 | 0.399 | 1.03 | 1 |
| smaller family from E2's end | 323 | MANY | 20 | lowest point above the limit | start_0008 | nearest | 197 | 0.119 | 0.346 | 0.98 | 1.01 |
| smaller family from E2's end | 326 | MANY | 20 | lowest point above the limit | start_0009 | cut | 1,516 | 0.189 | 0.425 | 1.05 | 0.967 |
| smaller family from E2's end | 327 | MANY | 20 | lowest point above the limit | start_0008 | nearest | 831 | 0.154 | 0.39 | 0.991 | 0.988 |
| smaller family from E2's end | 336 | MANY | 20 | lowest point above the limit | start_0001 | nearest | 954 | 0.188 | 0.426 | 1.03 | 0.975 |
| smaller family from E2's end | 346 | MANY | 20 | lowest point above the limit | start_0000 | nearest | 932 | 0.171 | 0.405 | 1.03 | 0.97 |
| smaller family from E2's end | 353 | MANY | 20 | lowest point above the limit | start_0002 | nearest | 1,475 | 0.199 | 0.457 | 0.959 | 1.03 |
| smaller family from E2's end | 356 | MANY | 20 | lowest point above the limit | start_0006 | nearest | 371 | 0.126 | 0.353 | 1 | 0.993 |
| smaller family from E2's end | 357 | MANY | 20 | lowest point above the limit | start_0016 | cut | 844 | 0.141 | 0.371 | 1 | 0.982 |
| smaller family from E2's end | 359 | MANY | 20 | lowest point above the limit | start_0003 | nearest | 1,117 | 0.152 | 0.393 | 0.938 | 1.01 |
| smaller family from E2's end | 360 | MANY | 20 | lowest point above the limit | start_0001 | cut | 489 | 0.129 | 0.359 | 0.986 | 0.999 |
| smaller family from E2's end | 361 | MANY | 20 | lowest point above the limit | start_0002 | nearest | 921 | 0.242 | 0.48 | 1.04 | 0.966 |
| smaller family from E2's end | 364 | MANY | 20 | lowest point above the limit | start_0016 | cut | 474 | 0.11 | 0.332 | 0.988 | 1 |
| smaller family from E2's end | 369 | MANY | 20 | lowest point above the limit | start_0002 | cut | 253 | 0.109 | 0.33 | 1.02 | 0.996 |
| smaller family from E2's end | 377 | MANY | 20 | lowest point above the limit | start_0004 | nearest | 1,366 | 0.202 | 0.451 | 1 | 1.01 |
| smaller family from E2's end | 378 | MANY | 20 | lowest point above the limit | start_0011 | nearest | 245 | 0.0643 | 0.252 | 1.02 | 0.99 |
| smaller family from E2's end | 381 | MANY | 20 | lowest point above the limit | start_0019 | nearest | 536 | 0.168 | 0.395 | 1.09 | 0.961 |
| smaller family from E2's end | 382 | MANY | 20 | lowest point above the limit | start_0016 | nearest | 617 | 0.112 | 0.329 | 1.03 | 0.975 |
| smaller family from E2's end | 391 | MANY | 20 | lowest point above the limit | start_0014 | nearest | 910 | 0.156 | 0.388 | 1.03 | 0.99 |
| smaller family from E2's end | 392 | MANY | 20 | lowest point above the limit | start_0018 | cut | 436 | 0.101 | 0.317 | 1.03 | 0.997 |
| smaller family from E2's end | 400 | MANY | 20 | lowest point above the limit | start_0019 | cut | 726 | 0.154 | 0.398 | 0.943 | 1.02 |
| smaller family from E2's end | 401 | MANY | 20 | lowest point above the limit | start_0002 | cut | 273 | 0.105 | 0.325 | 0.974 | 1 |
| smaller family from E2's end | 402 | MANY | 20 | lowest point above the limit | start_0004 | nearest | 1,370 | 0.212 | 0.445 | 1.07 | 0.967 |
| smaller family from E2's end | 407 | MANY | 20 | lowest point above the limit | start_0009 | cut | 953 | 0.181 | 0.421 | 1.01 | 0.981 |
| smaller family from E2's end | 409 | MANY | 20 | lowest point above the limit | start_0013 | cut | 377 | 0.124 | 0.348 | 1.04 | 0.986 |
| smaller family from E2's end | 413 | MANY | 20 | lowest point above the limit | start_0011 | nearest | 981 | 0.153 | 0.392 | 0.975 | 1 |
| smaller family from E2's end | 417 | MANY | 20 | lowest point above the limit | start_0010 | cut | 274 | 0.0794 | 0.283 | 0.984 | 1 |
| smaller family from E2's end | 425 | MANY | 20 | lowest point above the limit | start_0013 | nearest | 490 | 0.233 | 0.457 | 1.13 | 0.93 |
| smaller family from E2's end | 436 | MANY | 20 | lowest point above the limit | start_0008 | cut | 598 | 0.15 | 0.388 | 0.958 | 0.999 |
| smaller family from E2's end | 439 | MANY | 20 | lowest point above the limit | start_0005 | cut | 524 | 0.106 | 0.321 | 1.03 | 0.982 |

## Work and times

### Work done, each task once

| Part | Data | Records | Factorisations | Right-hand sides | Reciprocal | Failed calls | Unknown work | Lost counts | Core hours | Slowest, seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| main, first step: lines | MANY | 1,740 | 600,436 | 4,803,488 | 1,155,880 | 2,407 | 0 | 0 | 3.7 | 1,352 |
| main, first step: lines | MIDDLE | 320 | 138,795 | 555,180 | 132,120 | 851 | 0 | 0 | 0.918 | 594 |
| main, extension: lines | MANY | 4,860 | 2,061,432 | 16,491,456 | 3,972,640 | 12,088 | 0 | 0 | 11.9 | 696 |
| main, extension: lines | MIDDLE | 360 | 183,236 | 732,944 | 178,400 | 1,059 | 0 | 0 | 0.871 | 92.3 |
| main, first step: checks | MANY | 166 | 48,140 | 385,120 | 13,280 | 0 | 0 | 0 | 0.173 | 5.59 |
| main, first step: checks | MIDDLE | 38 | 11,020 | 44,080 | 1,520 | 0 | 0 | 0 | 0.0412 | 5.18 |
| cold: lines | MANY | 1,740 | 1,216,734 | 9,733,872 | 2,359,400 | 5,036 | 0 | 0 | 10.4 | 1,816 |
| cold: lines | MIDDLE | 320 | 274,794 | 1,099,176 | 263,360 | 678 | 0 | 0 | 2.05 | 472 |
| cold: checks | MANY | 136 | 39,440 | 315,520 | 10,880 | 0 | 0 | 0 | 0.142 | 5.45 |
| cold: checks | MIDDLE | 21 | 6,090 | 24,360 | 840 | 0 | 0 | 0 | 0.0211 | 5.51 |
| small: lines | MANY | 1,740 | 945,797 | 7,566,376 | 1,839,080 | 694 | 0 | 0 | 5.36 | 4,164 |
| small: lines | MIDDLE | 320 | 200,018 | 800,072 | 195,900 | 353 | 0 | 0 | 0.622 | 99.1 |
| small: checks | MIDDLE | 3 | 690 | 2,760 | 120 | 0 | 0 | 0 | 0.00185 | 2.39 |
| control: lines | MANY | 684 | 589,039 | 4,712,312 | 1,093,680 | 4,107 | 0 | 0 | 4.02 | 168 |
| control: lines | MIDDLE | 791 | 645,777 | 2,583,108 | 602,540 | 3,066 | 0 | 0 | 4.78 | 1,827 |
| control: checks | MANY | 8 | 2,320 | 18,560 | 640 | 0 | 0 | 0 | 0.0106 | 5.52 |
| control: checks | MIDDLE | 15 | 4,350 | 17,400 | 600 | 0 | 0 | 0 | 0.018 | 5.62 |
| default: fits | MANY | 1,740 | 338,576 | 2,708,608 | 1,048,720 | 182 | 180 | 0 | 4.75 | 646 |
| default: fits | MIDDLE | 320 | 83,547 | 334,188 | 143,420 | 57 | 57 | 0 | 0.508 | 234 |
| wider: point, refit and checks | MANY | 76 | 61,410 | 491,280 | 40,480 | 0 | 0 | 0 | 0.293 | 21.7 |
| wider: point, refit and checks | MIDDLE | 3 | 2,560 | 10,240 | 860 | 0 | 0 | 0 | 0.0134 | 17.9 |
| E2's own fits of starts 0 to 19 | MANY | 1,740 | 543,613 | 4,348,904 | 1,395,624 | 182 | 180 | 0 | 8.21 | 1,229 |
| E2's own fits of starts 0 to 19 | MIDDLE | 320 | 118,386 | 473,544 | 173,228 | 74 | 74 | 0 | 1.02 | 174 |
| E2's own fits of starts 0 to 199 | MANY | 17,400 | 5,455,353 | 43,642,824 | 14,153,960 | 1,726 | 1,720 | 0 | 83.4 | 1,445 |
| E2's own fits of starts 0 to 199 | MIDDLE | 3,200 | 1,271,429 | 5,085,716 | 1,782,232 | 708 | 702 | 0 | 12 | 574 |
| references from the truth, charged apart | MANY | 174 | 39,560 | 316,480 | 49,120 | 0 | 0 | 0 | 0.172 |  |
| references from the truth, charged apart | MIDDLE | 32 | 9,250 | 37,000 | 5,560 | 0 | 0 | 0 | 0.0408 |  |
| data checks of the simulated object, in no cost above | MANY | 87 | 870 | 6,960 | 0 | 0 | 0 | 0 | 0.013 |  |
| data checks of the simulated object, in no cost above | MIDDLE | 16 | 160 | 640 | 0 | 0 | 0 | 0 | 0.00262 |  |

### Wall time of the parts

| Part | Began | Seconds | Workers | Ended |
|---|---|---|---|---|
| first_refits | 2026-12-25T22:50:32Z | 1,588 | 20 | all ended |
| settle_first | 2026-12-25T23:17:03Z | 40.4 | 20 | all ended |
| extension_refits | 2026-12-25T23:17:47Z | 2,355 | 20 | all ended |
| settle_extension | 2026-12-25T23:57:06Z | 0.537 | 20 | all ended |
| cold_refits | 2026-12-25T23:57:10Z | 3,694 | 20 | all ended |
| default_again | 2026-12-26T00:58:47Z | 1,251 | 20 | all ended |
| small_refits | 2026-12-26T01:19:42Z | 4,442 | 20 | all ended |
| settle_arms | 2026-12-26T02:33:47Z | 31.3 | 20 | all ended |
| control_refits | 2026-12-26T02:34:21Z | 3,225 | 20 | all ended |
| settle_control | 2026-12-26T03:28:10Z | 7.47 | 20 | all ended |
| wider | 2026-12-26T03:28:22Z | 59.5 | 20 | all ended |
| tables | 2026-12-26T03:29:25Z | 10.3 | 1 | all ended |

