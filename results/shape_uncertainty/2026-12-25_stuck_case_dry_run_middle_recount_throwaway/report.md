# The refit of E2's stuck cases in the fixed family

Worded by `experiments/refit_stuck_cases/report.py` (SHA-256 80c2a061b1b9, commit e9f4fe163) from the numbers in `report.json` (pinned code 5f447bc72c94, commit e9f4fe163). All of it is descriptive. The tolerances are working ones (area error below 0.1, image error below 0.35); the user has not set them.

**A development run.** The lines of the readings are for the plan's 103 cases (87 MANY) and are printed only to test the report.

## The readings

- **2. Wrong returns at 10 starts:** 0. none. **Under the policy to 21:** 0. none.
- **2. Differing pairs at 10 starts:** 0. none. **Under the policy to 21:** 0. none.
- **1. A passing state in most cases:** any data pass at 10 starts in 0 of 0 MANY cases (the line is 44 of 87: not met).
- **3. Recovered at 10 starts:** 10 of 12 cases: low yield (a majority of 103 is 52; 10 or fewer is low yield).
- **3b. Wrong returns against recovered cases at 10 starts:** 0 against 10.
- **6. Control:** of 12 cases, 8 had an end that does not pass, 3 a candidate from such an end, 0 a differing candidate.
- **7. No candidate of A through the extension:** 1 of the 11 cases whose truth passes (from 10 of 93 on, the source's directed search is to be discussed): 96 MIDDLE. Not recovered under the policy: 1 (no candidate through the extension: 1). Of these, the cold loop recovered none; the reference none; apart, the 9-number family 96 MIDDLE.
- **4 and 5** are the paired counts and the bins below. No line says what does the work, and no threshold is read.

### Beside reading 1, at 10 starts

| Cases | Of | Any data pass | A candidate | Recovered |
|---|---|---|---|---|
| MIDDLE | 12 | 10 | 10 | 10 |
| all | 12 | 10 | 10 | 10 |
| truth fails the check | 1 | 0 | 0 | 0 |

## Part A: the refits of the stored ends

### Outcomes without the truth

Each pool settled on its own.

| Starts | Cases | Of | a differing pair | a candidate, no differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | flag: any data pass | flag: a candidate | flag: a differing pair | flag: a failed local check | More than one group | Returned but not trusted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MIDDLE | 12 | 0 | 9 | 0 | 2 | 0 | 1 | 9 | 9 | 0 | 0 | 0 | 0 |
| 1 | all | 12 | 0 | 9 | 0 | 2 | 0 | 1 | 9 | 9 | 0 | 0 | 0 | 0 |
| 1 | truth fails the check | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | MIDDLE | 12 | 0 | 9 | 0 | 2 | 0 | 1 | 9 | 9 | 0 | 0 | 0 | 0 |
| 2 | all | 12 | 0 | 9 | 0 | 2 | 0 | 1 | 9 | 9 | 0 | 0 | 0 | 0 |
| 2 | truth fails the check | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | MIDDLE | 12 | 0 | 10 | 0 | 2 | 0 | 0 | 10 | 10 | 0 | 0 | 0 | 0 |
| 5 | all | 12 | 0 | 10 | 0 | 2 | 0 | 0 | 10 | 10 | 0 | 0 | 0 | 0 |
| 5 | truth fails the check | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 10 | MIDDLE | 12 | 0 | 10 | 0 | 2 | 0 | 0 | 10 | 10 | 0 | 0 | 0 | 0 |
| 10 | all | 12 | 0 | 10 | 0 | 2 | 0 | 0 | 10 | 10 | 0 | 0 | 0 | 0 |
| 10 | truth fails the check | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Cases by the first tested budget with a candidate (0: none)

| Cases | Budgets |
|---|---|
| MIDDLE | 0: 2, 1: 9, 5: 1 |
| all | 0: 2, 1: 9, 5: 1 |
| truth fails the check | 0: 1 |

### Recovery

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MIDDLE | 12 | 9 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 9 | 9 | 7 | 9 | 9 |
| 1 | all | 12 | 9 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 9 | 9 | 7 | 9 | 9 |
| 1 | truth fails the check | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | MIDDLE | 12 | 9 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 9 | 9 | 7 | 9 | 9 |
| 2 | all | 12 | 9 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 9 | 9 | 7 | 9 | 9 |
| 2 | truth fails the check | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | MIDDLE | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 10 | 10 | 8 | 10 | 10 |
| 5 | all | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 10 | 10 | 8 | 10 | 10 |
| 5 | truth fails the check | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 10 | MIDDLE | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 10 | 10 | 8 | 10 | 10 |
| 10 | all | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 10 | 10 | 8 | 10 | 10 |
| 10 | truth fails the check | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### The cases that went on past 10, with their own denominator

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 21 | MIDDLE | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 21 | all | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 21 | truth fails the check | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### All cases under the policy "stop at 10 with a candidate, else go on"

These are not full pools for every case.

| Starts | Cases | Of | recovered | wrong return | a differing pair | a passing state, no candidate | a stationary point above the limit | not checked | nothing | wrong: shape recovered only | wrong: at a differing area | wrong: neither | Returned | Shape recovered | area error below 0.05 | area error below 0.1 | area error below 0.23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 21 | MIDDLE | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 10 | 10 | 8 | 10 | 10 |
| 21 | all | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 10 | 10 | 8 | 10 | 10 |
| 21 | truth fails the check | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### The work of the policy, the mean of a case

| Starts | Cases | Added factorisations | Added seconds | From scratch, factorisations | From scratch, seconds |
|---|---|---|---|---|---|
| 21 | MIDDLE | 3,695 | 35.4 | 8,256 | 207 |
| 21 | all | 3,695 | 35.4 | 8,256 | 207 |
| 21 | truth fails the check | 6,880 | 52.8 | 13,020 | 115 |

### Single attempts of the first 10 starts

| Method | candidate | stationary point above the limit | not checked | edge | no minimum | no allowed start | no stored state | starts |
|---|---|---|---|---|---|---|---|---|
| A from E2's end | 72 | 38 | 0 | 21 | 2 | 17 | 0 | 120 |
| A from the circle | 24 | 25 | 0 | 57 | 13 | 1 | 0 | 120 |
| smaller family from E2's end | 16 | 176 | 0 | 8 | 3 | 10 | 0 | 120 |
| A from E2's end, all 21 starts of the cases that went on | 0 | 80 | 0 | 4 | 0 | 0 | 0 | 42 |

## Part B: the methods, pair by pair

Main is family A from E2's end. The methods differ in many things at once, so no cause is named.

### Main against A from the circle

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MIDDLE | a checked candidate | 1 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | a checked candidate | 2 | 12 | 4 | 5 | 0 | 3 |
| MIDDLE | a checked candidate | 5 | 12 | 10 | 0 | 0 | 2 |
| MIDDLE | a checked candidate | 10 | 12 | 10 | 0 | 0 | 2 |
| MIDDLE | any valid pass | 1 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | any valid pass | 2 | 12 | 4 | 5 | 0 | 3 |
| MIDDLE | any valid pass | 5 | 12 | 10 | 0 | 0 | 2 |
| MIDDLE | any valid pass | 10 | 12 | 10 | 0 | 0 | 2 |
| MIDDLE | recovered | 1 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | recovered | 2 | 12 | 4 | 5 | 0 | 3 |
| MIDDLE | recovered | 5 | 12 | 10 | 0 | 0 | 2 |
| MIDDLE | recovered | 10 | 12 | 10 | 0 | 0 | 2 |
| all | a checked candidate | 1 | 12 | 1 | 8 | 0 | 3 |
| all | a checked candidate | 2 | 12 | 4 | 5 | 0 | 3 |
| all | a checked candidate | 5 | 12 | 10 | 0 | 0 | 2 |
| all | a checked candidate | 10 | 12 | 10 | 0 | 0 | 2 |
| all | any valid pass | 1 | 12 | 1 | 8 | 0 | 3 |
| all | any valid pass | 2 | 12 | 4 | 5 | 0 | 3 |
| all | any valid pass | 5 | 12 | 10 | 0 | 0 | 2 |
| all | any valid pass | 10 | 12 | 10 | 0 | 0 | 2 |
| all | recovered | 1 | 12 | 1 | 8 | 0 | 3 |
| all | recovered | 2 | 12 | 4 | 5 | 0 | 3 |
| all | recovered | 5 | 12 | 10 | 0 | 0 | 2 |
| all | recovered | 10 | 12 | 10 | 0 | 0 | 2 |
| truth fails the check | a checked candidate | 1 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | a checked candidate | 2 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | a checked candidate | 5 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | a checked candidate | 10 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 1 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 2 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 5 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 10 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 1 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 2 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 5 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 10 | 1 | 0 | 0 | 0 | 1 |

### The work of the two, the mean of a case: main | A from the circle

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MIDDLE | 1 | 372 | 759 | 3.13 | 19 | 783 | 760 | 13.3 | 19 | 0 | 193 | 0 | 0 |
| MIDDLE | 2 | 528 | 1,548 | 4.35 | 32.3 | 1,372 | 1,549 | 28.7 | 32.3 | 0 | 193 | 0 | 0 |
| MIDDLE | 5 | 1,390 | 4,125 | 13.6 | 104 | 3,642 | 4,126 | 104 | 104 | 0 | 236 | 0 | 0 |
| MIDDLE | 10 | 3,063 | 8,195 | 30.6 | 288 | 7,090 | 8,196 | 197 | 288 | 27 | 541 | 0 | 0 |
| all | 1 | 372 | 759 | 3.13 | 19 | 783 | 760 | 13.3 | 19 | 0 | 193 | 0 | 0 |
| all | 2 | 528 | 1,548 | 4.35 | 32.3 | 1,372 | 1,549 | 28.7 | 32.3 | 0 | 193 | 0 | 0 |
| all | 5 | 1,390 | 4,125 | 13.6 | 104 | 3,642 | 4,126 | 104 | 104 | 0 | 236 | 0 | 0 |
| all | 10 | 3,063 | 8,195 | 30.6 | 288 | 7,090 | 8,196 | 197 | 288 | 27 | 541 | 0 | 0 |
| truth fails the check | 1 | 260 | 325 | 1.78 | 2.55 | 555 | 326 | 3.75 | 2.56 | 0 | 0 | 0 | 0 |
| truth fails the check | 2 | 520 | 700 | 3.59 | 5.13 | 1,116 | 701 | 8.65 | 5.13 | 0 | 0 | 0 | 0 |
| truth fails the check | 5 | 1,300 | 2,200 | 9 | 17.7 | 2,773 | 2,201 | 22.5 | 17.7 | 0 | 0 | 0 | 0 |
| truth fails the check | 10 | 2,600 | 5,720 | 17.8 | 68.9 | 5,654 | 5,721 | 48 | 69 | 0 | 2 | 0 | 0 |

### Main against default again

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MIDDLE | any valid pass | 1 | 12 | 3 | 6 | 1 | 2 |
| MIDDLE | any valid pass | 2 | 12 | 3 | 6 | 1 | 2 |
| MIDDLE | any valid pass | 5 | 12 | 3 | 7 | 1 | 1 |
| MIDDLE | any valid pass | 10 | 12 | 3 | 7 | 1 | 1 |
| all | any valid pass | 1 | 12 | 3 | 6 | 1 | 2 |
| all | any valid pass | 2 | 12 | 3 | 6 | 1 | 2 |
| all | any valid pass | 5 | 12 | 3 | 7 | 1 | 1 |
| all | any valid pass | 10 | 12 | 3 | 7 | 1 | 1 |
| truth fails the check | any valid pass | 1 | 1 | 0 | 0 | 1 | 0 |
| truth fails the check | any valid pass | 2 | 1 | 0 | 0 | 1 | 0 |
| truth fails the check | any valid pass | 5 | 1 | 0 | 0 | 1 | 0 |
| truth fails the check | any valid pass | 10 | 1 | 0 | 0 | 1 | 0 |

### The work of the two, the mean of a case: main | default again

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MIDDLE | 1 | 372 | 202 | 3.13 | 2.43 | 783 | 612 | 13.3 | 12.6 | 0 | 1 | 1 | 0 |
| MIDDLE | 2 | 528 | 430 | 4.35 | 7.8 | 1,372 | 1,274 | 28.7 | 32.2 | 0 | 1 | 1 | 0 |
| MIDDLE | 5 | 1,390 | 1,191 | 13.6 | 52.5 | 3,642 | 3,443 | 104 | 143 | 0 | 3 | 3 | 0 |
| MIDDLE | 10 | 3,063 | 2,275 | 30.6 | 124 | 7,090 | 6,302 | 197 | 290 | 27 | 9 | 9 | 0 |
| all | 1 | 372 | 202 | 3.13 | 2.43 | 783 | 612 | 13.3 | 12.6 | 0 | 1 | 1 | 0 |
| all | 2 | 528 | 430 | 4.35 | 7.8 | 1,372 | 1,274 | 28.7 | 32.2 | 0 | 1 | 1 | 0 |
| all | 5 | 1,390 | 1,191 | 13.6 | 52.5 | 3,642 | 3,443 | 104 | 143 | 0 | 3 | 3 | 0 |
| all | 10 | 3,063 | 2,275 | 30.6 | 124 | 7,090 | 6,302 | 197 | 290 | 27 | 9 | 9 | 0 |
| truth fails the check | 1 | 260 | 120 | 1.78 | 0.951 | 555 | 415 | 3.75 | 2.93 | 0 | 0 | 0 | 0 |
| truth fails the check | 2 | 520 | 230 | 3.59 | 1.84 | 1,116 | 826 | 8.65 | 6.9 | 0 | 0 | 0 | 0 |
| truth fails the check | 5 | 1,300 | 620 | 9 | 4.83 | 2,773 | 2,093 | 22.5 | 18.3 | 0 | 0 | 0 | 0 |
| truth fails the check | 10 | 2,600 | 1,338 | 17.8 | 10.4 | 5,654 | 4,392 | 48 | 40.6 | 0 | 0 | 0 | 0 |

### Main against smaller family from E2's end

| Cases | Question | Starts | Of | both | only main | only the other | neither |
|---|---|---|---|---|---|---|---|
| MIDDLE | a checked candidate | 1 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | a checked candidate | 2 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | a checked candidate | 5 | 12 | 2 | 8 | 0 | 2 |
| MIDDLE | a checked candidate | 10 | 12 | 2 | 8 | 0 | 2 |
| MIDDLE | any valid pass | 1 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | any valid pass | 2 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | any valid pass | 5 | 12 | 2 | 8 | 0 | 2 |
| MIDDLE | any valid pass | 10 | 12 | 2 | 8 | 0 | 2 |
| MIDDLE | recovered | 1 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | recovered | 2 | 12 | 1 | 8 | 0 | 3 |
| MIDDLE | recovered | 5 | 12 | 2 | 8 | 0 | 2 |
| MIDDLE | recovered | 10 | 12 | 2 | 8 | 0 | 2 |
| all | a checked candidate | 1 | 12 | 1 | 8 | 0 | 3 |
| all | a checked candidate | 2 | 12 | 1 | 8 | 0 | 3 |
| all | a checked candidate | 5 | 12 | 2 | 8 | 0 | 2 |
| all | a checked candidate | 10 | 12 | 2 | 8 | 0 | 2 |
| all | any valid pass | 1 | 12 | 1 | 8 | 0 | 3 |
| all | any valid pass | 2 | 12 | 1 | 8 | 0 | 3 |
| all | any valid pass | 5 | 12 | 2 | 8 | 0 | 2 |
| all | any valid pass | 10 | 12 | 2 | 8 | 0 | 2 |
| all | recovered | 1 | 12 | 1 | 8 | 0 | 3 |
| all | recovered | 2 | 12 | 1 | 8 | 0 | 3 |
| all | recovered | 5 | 12 | 2 | 8 | 0 | 2 |
| all | recovered | 10 | 12 | 2 | 8 | 0 | 2 |
| truth fails the check | a checked candidate | 1 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | a checked candidate | 2 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | a checked candidate | 5 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | a checked candidate | 10 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 1 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 2 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 5 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | any valid pass | 10 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 1 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 2 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 5 | 1 | 0 | 0 | 0 | 1 |
| truth fails the check | recovered | 10 | 1 | 0 | 0 | 0 | 1 |

### The work of the two, the mean of a case: main | smaller family from E2's end

The failed calls and the last two columns are sums over the cases.

| Cases | Starts | main, added, factorisations | other, added, factorisations | main, added, seconds | other, added, seconds | main, scratch, factorisations | other, scratch, factorisations | main, scratch, seconds | other, scratch, seconds | Failed calls added, main | Failed calls added, other | Fits with unknown work, other | Fits with lost counts, other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MIDDLE | 1 | 372 | 402 | 3.13 | 2.74 | 783 | 813 | 13.3 | 12.9 | 0 | 0 | 0 | 0 |
| MIDDLE | 2 | 528 | 789 | 4.35 | 5.25 | 1,372 | 1,633 | 28.7 | 29.6 | 0 | 0 | 0 | 0 |
| MIDDLE | 5 | 1,390 | 2,409 | 13.6 | 16.7 | 3,642 | 4,661 | 104 | 107 | 0 | 2 | 0 | 0 |
| MIDDLE | 10 | 3,063 | 5,911 | 30.6 | 46.6 | 7,090 | 9,938 | 197 | 213 | 27 | 119 | 0 | 0 |
| all | 1 | 372 | 402 | 3.13 | 2.74 | 783 | 813 | 13.3 | 12.9 | 0 | 0 | 0 | 0 |
| all | 2 | 528 | 789 | 4.35 | 5.25 | 1,372 | 1,633 | 28.7 | 29.6 | 0 | 0 | 0 | 0 |
| all | 5 | 1,390 | 2,409 | 13.6 | 16.7 | 3,642 | 4,661 | 104 | 107 | 0 | 2 | 0 | 0 |
| all | 10 | 3,063 | 5,911 | 30.6 | 46.6 | 7,090 | 9,938 | 197 | 213 | 27 | 119 | 0 | 0 |
| truth fails the check | 1 | 260 | 1,020 | 1.78 | 6.21 | 555 | 1,315 | 3.75 | 8.18 | 0 | 0 | 0 | 0 |
| truth fails the check | 2 | 520 | 2,040 | 3.59 | 12.2 | 1,116 | 2,636 | 8.65 | 17.3 | 0 | 0 | 0 | 0 |
| truth fails the check | 5 | 1,300 | 5,120 | 9 | 30.5 | 2,773 | 6,593 | 22.5 | 44 | 0 | 0 | 0 | 0 |
| truth fails the check | 10 | 2,600 | 10,280 | 17.8 | 60.7 | 5,654 | 13,334 | 48 | 90.9 | 0 | 0 | 0 | 0 |

### Passing ends of the default method again

| Seed | Data | End | S | Lowest of its case | Below 0.1 in area | Below 0.35 in image | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | MIDDLE | start_0005 | 39.2 | yes | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0001 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0009 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0004 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0000 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0002 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0008 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 8 | MIDDLE | start_0003 | 39.2 | no | yes | yes | 0.0322 | 0.179 | 0.989 | 0.998 |
| 24 | MIDDLE | start_0000 | 51.7 | yes | no | no | 0.249 | 0.523 | 0.921 | 1.05 |
| 32 | MIDDLE | start_0007 | 54.5 | yes | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0005 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0001 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0004 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0009 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0008 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0000 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0003 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0006 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 32 | MIDDLE | start_0002 | 54.5 | no | yes | yes | 0.0704 | 0.268 | 0.993 | 1.01 |
| 58 | MIDDLE | start_0001 | 55 | yes | yes | yes | 0.0643 | 0.257 | 0.98 | 1.02 |
| 58 | MIDDLE | start_0002 | 55.1 | no | yes | yes | 0.063 | 0.254 | 0.981 | 1.02 |
| 58 | MIDDLE | start_0000 | 55.2 | no | yes | yes | 0.0652 | 0.259 | 0.98 | 1.02 |
| 58 | MIDDLE | start_0005 | 55.2 | no | yes | yes | 0.0653 | 0.259 | 0.98 | 1.02 |
| 58 | MIDDLE | start_0003 | 55.4 | no | yes | yes | 0.0647 | 0.258 | 0.98 | 1.02 |

## Part C: the family

### Reach and recovery against the gap, within each family, at 10 starts

Counts only: no distance threshold is read from them.

| Family | Cases | Gap over the radius | Of | A candidate | Recovered |
|---|---|---|---|---|---|
| A | MIDDLE | below 3% | 8 | 7 | 7 |
| A | MIDDLE | 3% to under 7% | 4 | 3 | 3 |
| A | all | below 3% | 8 | 7 | 7 |
| A | all | 3% to under 7% | 4 | 3 | 3 |
| A | truth fails the check | 3% to under 7% | 1 | 0 | 0 |
| smaller | MIDDLE | below 3% | 1 | 1 | 1 |
| smaller | MIDDLE | 3% to under 7% | 2 | 1 | 1 |
| smaller | MIDDLE | 7% or more | 9 | 0 | 0 |
| smaller | all | below 3% | 1 | 1 | 1 |
| smaller | all | 3% to under 7% | 2 | 1 | 1 |
| smaller | all | 7% or more | 9 | 0 | 0 |
| smaller | truth fails the check | 7% or more | 1 | 0 | 0 |

### What the references from the truth say of the tested starts

Reached: a settled candidate group within 0.1 standard deviations of the checked, recovered reference. Open: the reference is no such point, so nothing is said of the family.

| Family of the reference | Tested | reached | search miss | open |
|---|---|---|---|---|
| A | A from E2's end, 10 starts | 10 | 0 | 2 |
| A | A from E2's end, last pool | 10 | 0 | 2 |
| A | A from the circle, 10 starts | 10 | 0 | 2 |
| smaller | smaller family from E2's end, 10 starts | 2 | 0 | 10 |

### Search misses

None.

### A, then the 9-number family, from the lowest point above the limit

The truth lies in this family. Its successes are in no count of A.

| Pool that asks | Asked | The point is a minimum | A data pass | A checked candidate | Recovered |
|---|---|---|---|---|---|
| 1 | 2 | 2 | 2 | 2 | 2 |
| 10 | 2 | 2 | 2 | 2 | 2 |
| 21 | 2 | 2 | 2 | 2 | 2 |

### Its cases

| Seed | Data | Asked by the pools of | S in A | The point | area_error of the point | S in the wider family | Outcome | A checked candidate | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 58 | MIDDLE | 1 | 58.8 | a minimum above the limit | 0.0718 | 42.5 | candidate | yes | 0.0589 | 0.246 | 0.987 | 1.02 |
| 58 | MIDDLE | 10, 21 | 58.8 | a minimum above the limit | 0.0718 | 42.5 | candidate | yes | 0.0589 | 0.246 | 0.987 | 1.02 |
| 96 | MIDDLE | 1 | 56.1 | a minimum above the limit | 0.0356 | 40.9 | candidate | yes | 0.0168 | 0.129 | 0.998 | 0.995 |
| 96 | MIDDLE | 10, 21 | 56.1 | a minimum above the limit | 0.0356 | 40.9 | candidate | yes | 0.0168 | 0.129 | 0.998 | 0.995 |

## Part D: the control

### Ends that do not pass, of the control cases

| Data | cases | with an end | with a candidate | with a differing candidate | with a passing state alone | ends |
|---|---|---|---|---|---|---|
| many | 0 | 0 | 0 | 0 | 0 | 0 |
| middle | 12 | 8 | 3 | 0 | 0 | 41 |
| all | 12 | 8 | 3 | 0 | 0 | 41 |

### Both sides of every differing candidate

None.

### Passing states that are no candidate

None.

## Every case

### One line a case; the errors are those of the return under the policy to 21

| Seed | Data | Truth passes | Both layouts | c2 over radius | Gap A | Gap smaller | 1 start | 10 starts | Policy | First budget | S | area_error | image_error | area_ratio | permittivity_ratio | Half-width of log area | Not trusted | Cold, 10 | Smaller, 10 | Reference says of main | Wider |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 | MIDDLE | yes | no | 0.0882 | 0.0143 | 0.0799 | recovered | recovered | recovered | 1 | 33.3 | 0.0358 | 0.189 | 0.994 | 0.997 | 0.0221 |  | recovered | above the limit | reached |  |
| 9 | MIDDLE | yes | no | 0.137 | 0.0378 | 0.121 | recovered | recovered | recovered | 1 | 44.9 | 0.0357 | 0.188 | 1 | 0.991 | 0.0225 |  | recovered | above the limit | reached |  |
| 24 | MIDDLE | yes | no | 0.0604 | 0.00948 | 0.0784 | recovered | recovered | recovered | 1 | 34.9 | 0.0281 | 0.17 | 0.979 | 1.01 | 0.0296 |  | recovered | above the limit | reached |  |
| 32 | MIDDLE | yes | no | 0.148 | 0.0357 | 0.121 | recovered | recovered | recovered | 1 | 35.2 | 0.053 | 0.232 | 0.994 | 1.01 | 0.033 |  | recovered | above the limit | reached |  |
| 35 | MIDDLE | yes | no | 0.0786 | 0.00733 | 0.0457 | nothing | recovered | recovered | 5 | 29.4 | 0.016 | 0.129 | 0.993 | 1.01 | 0.0217 |  | recovered | recovered | reached |  |
| 36 | MIDDLE | yes | no | 0.12 | 0.0432 | 0.184 | recovered | recovered | recovered | 1 | 51 | 0.0633 | 0.253 | 1 | 1.01 | 0.0166 |  | recovered | above the limit | reached |  |
| 43 | MIDDLE | yes | no | 0.0104 | 0.00406 | 0.172 | recovered | recovered | recovered | 1 | 31.6 | 0.0151 | 0.123 | 1.01 | 0.999 | 0.0419 |  | recovered | above the limit | reached |  |
| 53 | MIDDLE | yes | no | 0.136 | 0.0129 | 0.0464 | recovered | recovered | recovered | 1 | 53.8 | 0.0278 | 0.165 | 1.01 | 0.985 | 0.0206 |  | recovered | above the limit | reached |  |
| 55 | MIDDLE | yes | no | 0.134 | 0.00612 | 0.0234 | recovered | recovered | recovered | 1 | 26.8 | 0.0146 | 0.122 | 0.996 | 1.01 | 0.0234 |  | recovered | recovered | reached |  |
| 58 | MIDDLE | no | no | 0.12 | 0.0645 | 0.235 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 10, 21 |
| 78 | MIDDLE | yes | no | 0.105 | 0.0147 | 0.0738 | recovered | recovered | recovered | 1 | 46.7 | 0.0431 | 0.205 | 1.03 | 0.979 | 0.0171 |  | recovered | above the limit | reached |  |
| 96 | MIDDLE | yes | no | 0.0775 | 0.0209 | 0.125 | above the limit | above the limit | above the limit |  |  |  |  |  |  |  |  | above the limit | above the limit | open | recovered from 1; recovered from 10, 21 |

### Candidate groups that miss the tolerances, beside the returned ones

None.

### Passing states of cases without a candidate, and the lowest points above the limit

In the cold loop and the smaller family a point above the limit is provisional: it had no local check and is not called a minimum.

| Method | Seed | Data | Starts | What | End | Start | S | area_error | image_error | area_ratio | permittivity_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A from E2's end | 58 | MIDDLE | 1 | lowest point above the limit | start_0000 | nearest | 58.8 | 0.0718 | 0.272 | 0.979 | 1.02 |
| A from E2's end | 58 | MIDDLE | 10, 21 | lowest point above the limit | start_0004 | nearest | 58.8 | 0.0718 | 0.272 | 0.979 | 1.02 |
| A from E2's end | 96 | MIDDLE | 1 | lowest point above the limit | start_0000 | nearest | 56.1 | 0.0356 | 0.187 | 1.01 | 0.985 |
| A from E2's end | 96 | MIDDLE | 10, 21 | lowest point above the limit | start_0007 | nearest | 56.1 | 0.0356 | 0.187 | 1.01 | 0.985 |
| A from the circle | 58 | MIDDLE | 10 | lowest point above the limit | start_0006 | circle | 58.8 | 0.0718 | 0.272 | 0.979 | 1.02 |
| A from the circle | 96 | MIDDLE | 10 | lowest point above the limit | start_0001 | circle | 56.1 | 0.0356 | 0.187 | 1.01 | 0.985 |
| smaller family from E2's end | 8 | MIDDLE | 10 | lowest point above the limit | start_0005 | nearest | 72.1 | 0.107 | 0.33 | 0.968 | 1.01 |
| smaller family from E2's end | 9 | MIDDLE | 10 | lowest point above the limit | start_0004 | cut | 215 | 0.133 | 0.364 | 1.01 | 0.995 |
| smaller family from E2's end | 24 | MIDDLE | 10 | lowest point above the limit | start_0000 | cut | 80.5 | 0.0972 | 0.311 | 0.999 | 0.997 |
| smaller family from E2's end | 32 | MIDDLE | 10 | lowest point above the limit | start_0009 | nearest | 125 | 0.116 | 0.34 | 1.01 | 0.999 |
| smaller family from E2's end | 36 | MIDDLE | 10 | lowest point above the limit | start_0007 | nearest | 1,352 | 0.207 | 0.457 | 0.98 | 1.01 |
| smaller family from E2's end | 43 | MIDDLE | 10 | lowest point above the limit | start_0000 | cut | 245 | 0.213 | 0.445 | 1.07 | 0.966 |
| smaller family from E2's end | 53 | MIDDLE | 10 | lowest point above the limit | start_0002 | nearest | 80.2 | 0.0508 | 0.224 | 0.999 | 0.985 |
| smaller family from E2's end | 58 | MIDDLE | 10 | lowest point above the limit | start_0002 | nearest | 625 | 0.212 | 0.465 | 0.951 | 1.02 |
| smaller family from E2's end | 78 | MIDDLE | 10 | lowest point above the limit | start_0004 | cut | 264 | 0.0894 | 0.299 | 0.971 | 0.998 |
| smaller family from E2's end | 96 | MIDDLE | 10 | lowest point above the limit | start_0001 | nearest | 135 | 0.132 | 0.358 | 1.03 | 0.978 |

## Work and times

### Work done, each task once

| Part | Data | Records | Factorisations | Right-hand sides | Reciprocal | Failed calls | Unknown work | Lost counts | Core hours | Slowest, seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| main, first step: lines | MIDDLE | 120 | 33,855 | 135,420 | 33,380 | 27 | 0 | 0 | 0.095 | 41.5 |
| main, extension: lines | MIDDLE | 22 | 7,580 | 30,320 | 7,580 | 0 | 0 | 0 | 0.016 | 16.4 |
| main, first step: checks | MIDDLE | 26 | 7,540 | 30,160 | 1,040 | 0 | 0 | 0 | 0.0185 | 3.09 |
| cold: lines | MIDDLE | 120 | 95,440 | 381,760 | 91,300 | 541 | 0 | 0 | 0.952 | 1,278 |
| cold: checks | MIDDLE | 12 | 3,480 | 13,920 | 480 | 0 | 0 | 0 | 0.00852 | 3.16 |
| small: lines | MIDDLE | 120 | 70,476 | 281,904 | 69,540 | 119 | 0 | 0 | 0.154 | 58.3 |
| small: checks | MIDDLE | 4 | 920 | 3,680 | 160 | 0 | 0 | 0 | 0.00214 | 1.98 |
| control: lines | MIDDLE | 41 | 36,970 | 147,880 | 35,300 | 266 | 0 | 0 | 0.224 | 161 |
| control: checks | MIDDLE | 3 | 870 | 3,480 | 120 | 0 | 0 | 0 | 0.00197 | 2.5 |
| default: fits | MIDDLE | 120 | 27,303 | 109,212 | 44,336 | 9 | 9 | 0 | 0.412 | 390 |
| wider: point, refit and checks | MIDDLE | 4 | 3,380 | 13,520 | 1,120 | 0 | 0 | 0 | 0.00731 | 6.65 |
| E2's own fits of starts 0 to 9 | MIDDLE | 120 | 48,319 | 193,276 | 64,776 | 9 | 9 | 0 | 0.556 | 169 |
| E2's own fits of starts 0 to 20 | MIDDLE | 252 | 100,528 | 402,112 | 136,220 | 15 | 15 | 0 | 1.3 | 196 |
| references from the truth, charged apart | MIDDLE | 24 | 6,860 | 27,440 | 3,980 | 0 | 0 | 0 | 0.0139 |  |
| data checks of the simulated object, in no cost above | MIDDLE | 12 | 120 | 480 | 0 | 0 | 0 | 0 | 0.000827 |  |

### Wall time of the parts

| Part | Began | Seconds | Workers | Ended |
|---|---|---|---|---|
| first_refits | 2026-12-25T22:43:27Z | 0.00173 | 4 | all ended |
| settle_first | 2026-12-25T22:43:28Z | 0.019 | 4 | all ended |
| extension_refits | 2026-12-25T22:43:30Z | 0.0101 | 4 | all ended |
| settle_extension | 2026-12-25T22:43:31Z | 0.0112 | 4 | all ended |
| cold_refits | 2026-12-25T22:43:32Z | 0.00178 | 4 | all ended |
| default_again | 2026-12-25T22:43:33Z | 0.00176 | 4 | all ended |
| small_refits | 2026-12-25T22:43:34Z | 0.00181 | 4 | all ended |
| settle_arms | 2026-12-25T22:43:35Z | 0.0147 | 4 | all ended |
| control_refits | 2026-12-25T22:43:37Z | 0.0104 | 4 | all ended |
| settle_control | 2026-12-25T22:43:38Z | 0.0124 | 4 | all ended |
| wider | 2026-12-25T22:43:39Z | 0.0212 | 4 | all ended |
| tables | 2026-12-25T22:43:40Z | 0.322 | 1 | all ended |

