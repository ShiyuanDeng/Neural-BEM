# E2: labels, rule and permittivity gaps

Written by `experiments/tell_missed_from_ambiguous/report.py`.

## Labels of the searched cases, and the same cases at two other limits (no verdict)

| Label | Cases | 1.21 N | 99% point |
|---|---|---|---|
| Default failed, search passed | 51 | 46 | 52 |
| of these: Missed | 24 | 23 | 26 |
| of these: Default failed, area agrees | 15 | 13 | 14 |
| of these: Default not valid | 12 | 10 | 12 |
| of these: Default raised or unchecked | 0 | 0 | 0 |
| Ambiguous | 20 | 18 | 22 |
| Found (control) | 20 | 17 | 32 |
| Stuck everywhere | 87 | 96 | 73 |
| Many and ambiguous | 3 | 2 | 4 |
| Few and unique | 10 | 11 | 8 |
| Few and stuck | 0 | 1 | 0 |
| Middle and ambiguous | 15 | 13 | 16 |
| Middle and unique | 49 | 47 | 51 |
| Middle and stuck | 16 | 20 | 13 |
| start 0 passes | 72 | 65 | 89 |
| cases whose right answer changes | 0 | 6 (stop -> compute more), 5 (measure more -> compute more) | 3 (compute more -> measure more), 1 (stop -> measure more), 15 (compute more -> stop) |
| cases whose start 0 changes between passing (True) and not | 0 | 7 (True -> False) | 17 (False -> True) |

## The stuck share: how often no start passes, on the MANY cases searched

| How the cases were chosen | Cases | Stuck | Share |
|---|---|---|---|
| start 0 fails the check | 121 | 80 | 66% |
| start 0 is not valid | 20 | 7 | 35% |
| start 0 passes (cannot be stuck) | 20 | 0 | 0% |

## Right answers at 10 starts, pass-line groups

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 20 | 20 | 20 | 20 | 20 | 0 | 20 |
| Ambiguous | 20 | 18 | 11 | 0 | 0 | 20 | 20 |

## Right answers at 10 starts, all searched cases

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 24 | 24 | 24 | 24 | 24 | 0 | 24 |
| Default failed, area agrees | 15 | 15 | 15 | 8 | 15 | 0 | 15 |
| Default not valid | 12 | 12 | 12 | 12 | 12 | 0 | 12 |
| Ambiguous | 20 | 18 | 11 | 0 | 0 | 20 | 20 |
| Found (control) | 20 | 19 | 20 | 10 | 0 | 0 | 20 |
| Stuck everywhere | 87 | 87 | 87 | 42 | 87 | 0 | 87 |
| Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 3 | 0 |
| Few and unique | 10 | 10 | 10 | 5 | 8 | 0 | 0 |
| Middle and ambiguous | 15 | 6 | 4 | 0 | 0 | 15 | 0 |
| Middle and unique | 49 | 49 | 49 | 25 | 21 | 0 | 49 |
| Middle and stuck | 16 | 16 | 16 | 11 | 16 | 0 | 16 |

## What the budget of 10 starts finds, all searched cases

| Label | Cases | Holds a passing state | A passing state differs from start 0's end | Finite changes alter the answer |
|---|---|---|---|---|
| Missed | 24 | 12 | 12 of 24 | 0 |
| Default failed, area agrees | 15 | 7 | 0 of 15 | 0 |
| Default not valid | 12 | 11 | 0 of 0 | 0 |
| Ambiguous | 20 | 20 | 12 of 14 | 7 |
| Found (control) | 20 | 20 | 1 of 20 | 1 |
| Stuck everywhere | 87 | 14 | 2 of 80 | 0 |
| Many and ambiguous | 3 | 3 | 2 of 2 | 0 |
| Few and unique | 10 | 10 | 1 of 6 | 0 |
| Middle and ambiguous | 15 | 14 | 5 of 12 | 2 |
| Middle and unique | 49 | 46 | 3 of 38 | 0 |
| Middle and stuck | 16 | 8 | 0 of 9 | 0 |

## Cost at 10 starts over the pass-line cases, in factorisations

| Price of 8 traces | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|
| cheap | 2,377,253 | 2,463,118 | 3,034,143 | 3,083,076 | 2,162,129 | 2,015,316 |
| equal | 3,698,571 | 3,784,436 | 4,355,462 | 4,404,394 | 4,804,766 | 3,336,634 |
| dear | 16,911,755 | 16,997,620 | 17,568,645 | 17,617,578 | 31,231,133 | 16,549,818 |
| cheap, each failed call at one factorisation | 2,377,607 | 2,463,539 | 3,034,622 | 3,083,553 | 2,162,435 | 2,015,622 |
| equal, each failed call at one factorisation | 3,698,925 | 3,784,857 | 4,355,940 | 4,404,872 | 4,805,072 | 3,336,940 |
| dear, each failed call at one factorisation | 16,912,109 | 16,998,041 | 17,569,124 | 17,618,055 | 31,231,439 | 16,550,124 |
| failed calls behind it | 354 | 421 | 479 | 477 | 306 | 306 |
| fits with unknown work behind it | 350 | 417 | 475 | 473 | 302 | 302 |
| of these, without any counts (no bound) | 0 | 0 | 0 | 0 | 0 | 0 |

## The middle group at 10 starts, 80 cases, 16 stuck

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | 6 | 4 | 0 | 0 | 15 | 0 |
| all others | 65 | 52 | 65 | 65 | 36 | 37 | 0 | 65 |
| reading |  |  | fails | fails | fails | fails | fails | fails |

## The middle group at 10 starts, without the stuck cases

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | 6 | 4 | 0 | 0 | 15 | 0 |
| all others | 49 | 40 | 49 | 49 | 25 | 21 | 0 | 49 |
| reading |  |  | fails | fails | fails | fails | fails | fails |

## The middle group at 10 starts: the right answer against the answer given

| Policy | Right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|---|
| rule | measure more | 6 | 7 | 2 |
| rule | stop | 0 | 28 | 0 |
| rule | compute more | 0 | 0 | 37 |
| rule without finite changes | measure more | 4 | 9 | 2 |
| rule without finite changes | stop | 0 | 28 | 0 |
| rule without finite changes | compute more | 0 | 0 | 37 |
| unseen minima | measure more | 0 | 1 | 14 |
| unseen minima | stop | 0 | 7 | 21 |
| unseen minima | compute more | 0 | 8 | 29 |
| always compute | measure more | 0 | 0 | 15 |
| always compute | stop | 0 | 0 | 28 |
| always compute | compute more | 0 | 0 | 37 |
| always measure | measure more | 15 | 0 | 0 |
| always measure | stop | 28 | 0 | 0 |
| always measure | compute more | 37 | 0 | 0 |
| trace count | measure more | 0 | 12 | 3 |
| trace count | stop | 0 | 28 | 0 |
| trace count | compute more | 0 | 0 | 37 |

## The middle group at 10 starts, the first 40 seeds, as first planned, 40 cases, 9 stuck

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 6 | 5 | 2 | 2 | 0 | 0 | 6 | 0 |
| all others | 34 | 28 | 34 | 34 | 21 | 23 | 0 | 34 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## The middle group at 10 starts, the first 40 seeds, as first planned, without the stuck cases

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 6 | 5 | 2 | 2 | 0 | 0 | 6 | 0 |
| all others | 25 | 20 | 25 | 25 | 15 | 14 | 0 | 25 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## The middle group at 10 starts, the first 40 seeds, as first planned: the right answer against the answer given

| Policy | Right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|---|
| rule | measure more | 2 | 2 | 2 |
| rule | stop | 0 | 11 | 0 |
| rule | compute more | 0 | 0 | 23 |
| rule without finite changes | measure more | 2 | 2 | 2 |
| rule without finite changes | stop | 0 | 11 | 0 |
| rule without finite changes | compute more | 0 | 0 | 23 |
| unseen minima | measure more | 0 | 0 | 6 |
| unseen minima | stop | 0 | 2 | 9 |
| unseen minima | compute more | 0 | 4 | 19 |
| always compute | measure more | 0 | 0 | 6 |
| always compute | stop | 0 | 0 | 11 |
| always compute | compute more | 0 | 0 | 23 |
| always measure | measure more | 6 | 0 | 0 |
| always measure | stop | 11 | 0 | 0 |
| always measure | compute more | 23 | 0 | 0 |
| trace count | measure more | 0 | 4 | 2 |
| trace count | stop | 0 | 11 | 0 |
| trace count | compute more | 0 | 0 | 23 |

## Right answers at 20 starts, pass-line groups

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 20 | 20 | 20 | 18 | 20 | 0 | 20 |
| Ambiguous | 20 | 18 | 14 | 1 | 0 | 20 | 20 |

## Right answers at 20 starts, all searched cases

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 24 | 24 | 24 | 22 | 24 | 0 | 24 |
| Default failed, area agrees | 15 | 15 | 15 | 10 | 15 | 0 | 15 |
| Default not valid | 12 | 12 | 12 | 10 | 12 | 0 | 12 |
| Ambiguous | 20 | 18 | 14 | 1 | 0 | 20 | 20 |
| Found (control) | 20 | 19 | 20 | 12 | 0 | 0 | 20 |
| Stuck everywhere | 87 | 87 | 87 | 41 | 87 | 0 | 87 |
| Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 3 | 0 |
| Few and unique | 10 | 9 | 9 | 5 | 8 | 0 | 0 |
| Middle and ambiguous | 15 | 8 | 7 | 0 | 0 | 15 | 0 |
| Middle and unique | 49 | 49 | 49 | 31 | 21 | 0 | 49 |
| Middle and stuck | 16 | 16 | 16 | 10 | 16 | 0 | 16 |

## What the budget of 20 starts finds, all searched cases

| Label | Cases | Holds a passing state | A passing state differs from start 0's end | Finite changes alter the answer |
|---|---|---|---|---|
| Missed | 24 | 18 | 18 of 24 | 0 |
| Default failed, area agrees | 15 | 7 | 0 of 15 | 0 |
| Default not valid | 12 | 11 | 0 of 0 | 0 |
| Ambiguous | 20 | 20 | 12 of 14 | 4 |
| Found (control) | 20 | 20 | 1 of 20 | 1 |
| Stuck everywhere | 87 | 13 | 1 of 80 | 0 |
| Many and ambiguous | 3 | 3 | 2 of 2 | 0 |
| Few and unique | 10 | 10 | 1 of 6 | 0 |
| Middle and ambiguous | 15 | 14 | 7 of 12 | 1 |
| Middle and unique | 49 | 48 | 5 of 38 | 0 |
| Middle and stuck | 16 | 8 | 0 of 9 | 0 |

## Cost at 20 starts over the pass-line cases, in factorisations

| Price of 8 traces | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|
| cheap | 2,532,220 | 2,528,114 | 3,191,826 | 3,083,076 | 2,162,129 | 2,015,316 |
| equal | 3,853,538 | 3,849,432 | 4,513,144 | 4,404,394 | 4,804,766 | 3,336,634 |
| dear | 17,066,722 | 17,062,616 | 17,726,328 | 17,617,578 | 31,231,133 | 16,549,818 |
| cheap, each failed call at one factorisation | 2,532,601 | 2,528,555 | 3,192,338 | 3,083,553 | 2,162,435 | 2,015,622 |
| equal, each failed call at one factorisation | 3,853,919 | 3,849,873 | 4,513,656 | 4,404,872 | 4,805,072 | 3,336,940 |
| dear, each failed call at one factorisation | 17,067,103 | 17,063,057 | 17,726,840 | 17,618,055 | 31,231,439 | 16,550,124 |
| failed calls behind it | 381 | 441 | 512 | 477 | 306 | 306 |
| fits with unknown work behind it | 375 | 435 | 506 | 473 | 302 | 302 |
| of these, without any counts (no bound) | 0 | 0 | 0 | 0 | 0 | 0 |

## The middle group at 20 starts, 80 cases, 16 stuck

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | 8 | 7 | 0 | 0 | 15 | 0 |
| all others | 65 | 52 | 65 | 65 | 41 | 37 | 0 | 65 |
| reading |  |  | fails | fails | fails | fails | fails | fails |

## The middle group at 20 starts, without the stuck cases

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | 8 | 7 | 0 | 0 | 15 | 0 |
| all others | 49 | 40 | 49 | 49 | 31 | 21 | 0 | 49 |
| reading |  |  | fails | fails | fails | fails | fails | fails |

## The middle group at 20 starts: the right answer against the answer given

| Policy | Right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|---|
| rule | measure more | 8 | 5 | 2 |
| rule | stop | 0 | 28 | 0 |
| rule | compute more | 0 | 0 | 37 |
| rule without finite changes | measure more | 7 | 6 | 2 |
| rule without finite changes | stop | 0 | 28 | 0 |
| rule without finite changes | compute more | 0 | 0 | 37 |
| unseen minima | measure more | 0 | 1 | 14 |
| unseen minima | stop | 0 | 13 | 15 |
| unseen minima | compute more | 0 | 9 | 28 |
| always compute | measure more | 0 | 0 | 15 |
| always compute | stop | 0 | 0 | 28 |
| always compute | compute more | 0 | 0 | 37 |
| always measure | measure more | 15 | 0 | 0 |
| always measure | stop | 28 | 0 | 0 |
| always measure | compute more | 37 | 0 | 0 |
| trace count | measure more | 0 | 12 | 3 |
| trace count | stop | 0 | 28 | 0 |
| trace count | compute more | 0 | 0 | 37 |

## The middle group at 20 starts, the first 40 seeds, as first planned, 40 cases, 9 stuck

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 6 | 5 | 3 | 3 | 0 | 0 | 6 | 0 |
| all others | 34 | 28 | 34 | 34 | 24 | 23 | 0 | 34 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## The middle group at 20 starts, the first 40 seeds, as first planned, without the stuck cases

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 6 | 5 | 3 | 3 | 0 | 0 | 6 | 0 |
| all others | 25 | 20 | 25 | 25 | 18 | 14 | 0 | 25 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## The middle group at 20 starts, the first 40 seeds, as first planned: the right answer against the answer given

| Policy | Right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|---|
| rule | measure more | 3 | 1 | 2 |
| rule | stop | 0 | 11 | 0 |
| rule | compute more | 0 | 0 | 23 |
| rule without finite changes | measure more | 3 | 1 | 2 |
| rule without finite changes | stop | 0 | 11 | 0 |
| rule without finite changes | compute more | 0 | 0 | 23 |
| unseen minima | measure more | 0 | 0 | 6 |
| unseen minima | stop | 0 | 5 | 6 |
| unseen minima | compute more | 0 | 4 | 19 |
| always compute | measure more | 0 | 0 | 6 |
| always compute | stop | 0 | 0 | 11 |
| always compute | compute more | 0 | 0 | 23 |
| always measure | measure more | 6 | 0 | 0 |
| always measure | stop | 11 | 0 | 0 |
| always measure | compute more | 23 | 0 | 0 |
| trace count | measure more | 0 | 4 | 2 |
| trace count | stop | 0 | 11 | 0 |
| trace count | compute more | 0 | 0 | 23 |

## The pass line

| Part | Holds |
|---|---|
| groups complete | yes |
| missed | yes |
| ambiguous | yes |
| cheaper than always compute | yes |
| cheaper than always measure | yes |
| passed | yes |
| the cost test changes with each failed call at one factorisation | no |
| cheaper than always compute: whatever the failed calls cost | decided |
| cheaper than always measure: whatever the failed calls cost | decided |
| fits with unknown work: rule | 375 |
| fits with unknown work: always compute | 473 |
| fits with unknown work: always measure | 302 |

## Right answers at 40 starts, pass-line groups

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 20 | 19 | 20 | 18 | 20 | 0 | 20 |
| Ambiguous | 20 | 18 | 17 | 4 | 0 | 20 | 20 |

## Right answers at 40 starts, all searched cases

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 24 | 23 | 24 | 22 | 24 | 0 | 24 |
| Default failed, area agrees | 15 | 15 | 15 | 11 | 15 | 0 | 15 |
| Default not valid | 12 | 12 | 12 | 11 | 12 | 0 | 12 |
| Ambiguous | 20 | 18 | 17 | 4 | 0 | 20 | 20 |
| Found (control) | 20 | 19 | 20 | 12 | 0 | 0 | 20 |
| Stuck everywhere | 87 | 87 | 87 | 42 | 87 | 0 | 87 |
| Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 3 | 0 |
| Few and unique | 10 | 8 | 9 | 2 | 8 | 0 | 0 |
| Middle and ambiguous | 15 | 8 | 7 | 0 | 0 | 15 | 0 |
| Middle and unique | 49 | 49 | 49 | 30 | 21 | 0 | 49 |
| Middle and stuck | 16 | 16 | 16 | 9 | 16 | 0 | 16 |

## What the budget of 40 starts finds, all searched cases

| Label | Cases | Holds a passing state | A passing state differs from start 0's end | Finite changes alter the answer |
|---|---|---|---|---|
| Missed | 24 | 20 | 20 of 24 | 1 |
| Default failed, area agrees | 15 | 10 | 0 of 15 | 0 |
| Default not valid | 12 | 12 | 0 of 0 | 0 |
| Ambiguous | 20 | 20 | 13 of 14 | 1 |
| Found (control) | 20 | 20 | 1 of 20 | 1 |
| Stuck everywhere | 87 | 13 | 2 of 80 | 0 |
| Many and ambiguous | 3 | 3 | 2 of 2 | 0 |
| Few and unique | 10 | 10 | 1 of 6 | 1 |
| Middle and ambiguous | 15 | 15 | 7 of 12 | 1 |
| Middle and unique | 49 | 49 | 6 of 38 | 0 |
| Middle and stuck | 16 | 7 | 0 of 9 | 0 |

## Cost at 40 starts over the pass-line cases, in factorisations

| Price of 8 traces | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|
| cheap | 2,833,213 | 2,744,860 | 3,384,972 | 3,083,076 | 2,162,129 | 2,015,316 |
| equal | 4,220,597 | 4,066,178 | 4,706,290 | 4,404,394 | 4,804,766 | 3,336,634 |
| dear | 18,094,440 | 17,279,362 | 17,919,474 | 17,617,578 | 31,231,133 | 16,549,818 |
| cheap, each failed call at one factorisation | 2,833,640 | 2,745,283 | 3,385,522 | 3,083,553 | 2,162,435 | 2,015,622 |
| equal, each failed call at one factorisation | 4,221,024 | 4,066,601 | 4,706,840 | 4,404,872 | 4,805,072 | 3,336,940 |
| dear, each failed call at one factorisation | 18,094,867 | 17,279,785 | 17,920,024 | 17,618,055 | 31,231,439 | 16,550,124 |
| failed calls behind it | 427 | 423 | 550 | 477 | 306 | 306 |
| fits with unknown work behind it | 421 | 417 | 544 | 473 | 302 | 302 |
| of these, without any counts (no bound) | 0 | 0 | 0 | 0 | 0 | 0 |

## The middle group at 40 starts, 80 cases, 16 stuck

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | 8 | 7 | 0 | 0 | 15 | 0 |
| all others | 65 | 52 | 65 | 65 | 39 | 37 | 0 | 65 |
| reading |  |  | fails | fails | fails | fails | fails | fails |

## The middle group at 40 starts, without the stuck cases

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | 8 | 7 | 0 | 0 | 15 | 0 |
| all others | 49 | 40 | 49 | 49 | 30 | 21 | 0 | 49 |
| reading |  |  | fails | fails | fails | fails | fails | fails |

## The middle group at 40 starts: the right answer against the answer given

| Policy | Right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|---|
| rule | measure more | 8 | 5 | 2 |
| rule | stop | 0 | 28 | 0 |
| rule | compute more | 0 | 0 | 37 |
| rule without finite changes | measure more | 7 | 6 | 2 |
| rule without finite changes | stop | 0 | 28 | 0 |
| rule without finite changes | compute more | 0 | 0 | 37 |
| unseen minima | measure more | 0 | 3 | 12 |
| unseen minima | stop | 0 | 13 | 15 |
| unseen minima | compute more | 0 | 11 | 26 |
| always compute | measure more | 0 | 0 | 15 |
| always compute | stop | 0 | 0 | 28 |
| always compute | compute more | 0 | 0 | 37 |
| always measure | measure more | 15 | 0 | 0 |
| always measure | stop | 28 | 0 | 0 |
| always measure | compute more | 37 | 0 | 0 |
| trace count | measure more | 0 | 12 | 3 |
| trace count | stop | 0 | 28 | 0 |
| trace count | compute more | 0 | 0 | 37 |

## The middle group at 40 starts, the first 40 seeds, as first planned, 40 cases, 9 stuck

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 6 | 5 | 3 | 3 | 0 | 0 | 6 | 0 |
| all others | 34 | 28 | 34 | 34 | 23 | 23 | 0 | 34 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## The middle group at 40 starts, the first 40 seeds, as first planned, without the stuck cases

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 6 | 5 | 3 | 3 | 0 | 0 | 6 | 0 |
| all others | 25 | 20 | 25 | 25 | 18 | 14 | 0 | 25 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## The middle group at 40 starts, the first 40 seeds, as first planned: the right answer against the answer given

| Policy | Right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|---|
| rule | measure more | 3 | 1 | 2 |
| rule | stop | 0 | 11 | 0 |
| rule | compute more | 0 | 0 | 23 |
| rule without finite changes | measure more | 3 | 1 | 2 |
| rule without finite changes | stop | 0 | 11 | 0 |
| rule without finite changes | compute more | 0 | 0 | 23 |
| unseen minima | measure more | 0 | 0 | 6 |
| unseen minima | stop | 0 | 5 | 6 |
| unseen minima | compute more | 0 | 5 | 18 |
| always compute | measure more | 0 | 0 | 6 |
| always compute | stop | 0 | 0 | 11 |
| always compute | compute more | 0 | 0 | 23 |
| always measure | measure more | 6 | 0 | 0 |
| always measure | stop | 11 | 0 | 0 |
| always measure | compute more | 23 | 0 | 0 |
| trace count | measure more | 0 | 4 | 2 |
| trace count | stop | 0 | 11 | 0 |
| trace count | compute more | 0 | 0 | 23 |

## The permittivity gap

| Read-out | Value |
|---|---|
| single-start G at least 3 times many-start G | 32 of 162 (twice the resolution: 32) |
| the same for the excess | 48 of 162 (twice the resolution: 48) |
| area of the state behind G over the rival's: smallest, median, largest | 0.80, 0.99, 1.04 |
| area of the state behind G over object 1's: smallest, median, largest | 0.38, 0.69, 1.78 |
| cases: all, eligible, without a rival, not scored | 20, 18, 2, 0 |
| candidates: all, complete | 162, 162 |
| incomplete candidates | none |
| refits: all, raised, without an accepted step, at the cap on steps, at the budget on series terms | 1296, 0, 6, 57, 0 |
| refits whose end is left out | 8 crosses itself |
| shared starts | 324 ended |

## Work

| Part | Fits | Factorisations | Right-hand sides | Reciprocal | With unknown work | Core hours | Wall hours |
|---|---|---|---|---|---|---|---|
| Data generation (nodal) |  | 8,000 | 39,200 |  | 0 | 0.2 |  |
| Part A: labels | 54,729 | 17,710,937 | 109,749,694 | 32,247,502 | 6170 | 293.9 | 14.8 |
| Part B: the rule | 14,890 | 4,625,138 | 28,489,102 | 8,909,968 | 1183 | 81.3 | 5.8 |
| Part C: refits | 1,296 | 137,675 | 413,025 | 256,095 | 0 | 2.1 | 0.2 |
| Part C: scoring of states |  | 20,920 | 229,760 |  | 0 |  |  |
| Truth scoring (this report) |  | 2,710 | 16,680 |  | 0 |  |  |

## Ends of the fits

| Part | no end | invalid end state | check not computed | fails the check | passes | numerical stops | runner exceptions | met the budget |
|---|---|---|---|---|---|---|---|---|
| Part A | 0 | 3311 | 13 | 34175 | 17230 | 6192 | 1 | 22 |
| Part B | 0 | 834 | 7 | 9142 | 4907 | 1188 | 0 | 5 |

A numerical stop returns a state, which is counted by its kind too. A fit that met the budget on its series terms is one of the numerical stops. Part C's refits: 0 numerical stops, 0 raised.
