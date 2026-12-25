# U1 and U2: weights and spreads of the candidates in the 7-number family

Written by `experiments/quantify_shape_uncertainty/report.py`. Descriptive only: no E2 label changes. Five numbers in a cell are the smallest, the quartiles and the largest, with their count.

**Check D:** 0 cases where A and D differ in the pairs they find.

In 2 of 7 cases D has no candidate, so it says nothing of a pair there: 0 few, 1 few.

## 1. Outcomes of the refits in the label pools

| Data and label | Pools | Ends | candidate | minimum that fails the check | edge | no minimum | no allowed start | Complete | Partial | Empty | Groups a pool | Pools with a pair | Moved 1.3 apart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| few: Ambiguous | 2 | 75 | 75 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 1: 2 | 0 | 9 |
| middle: Middle and unique | 2 | 70 | 70 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 1: 2 | 0 | 0 |
| many: Default not valid | 1 | 29 | 29 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1: 1 | 0 | 0 |
| many: Found (control) | 2 | 63 | 63 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 1: 2 | 0 | 0 |
| many: Stuck everywhere | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | none | 0 | 0 |

## 3. Rows, cases labelled ambiguous, all pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |

## 3. Rows, cases labelled ambiguous, trusted pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 and 0 |

## 3. Rows, all label pools, all pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 and 0 |

## 3. Rows, all label pools, trusted pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |

Rows: 1 = a differing pair, both with weight; 2 = a differing pair, one side weak; 3 = no differing pair, wide; 4 = no differing pair, narrower; 5 = no pair found, pool partial; empty = no passing end.

## Step 4: the largest weaker side of a differing pair, cases labelled ambiguous

| Data | Density and resolution | above 0.05 | above 0.01 | equal to 0.01 | below 0.01 | no pair | no supported answer | no candidate |
|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| few | flat, fine | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| middle | flat, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| middle | flat, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| middle | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| middle | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| many | flat, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| many | flat, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| many | simulation, fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| many | simulation, fine | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Rows between densities, 5 pools read under all three: size-sensitive: 0 change; simulation: 0 change. At twice the resolution: 0 change.

## Every pool with passing ends

| Case | Label | Pool | Ends | Groups | Rows | w2 | Second weight | Log odds | Width | Passing span (diagnostic) | Span across groups | Trusted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 few | Ambiguous | complete | 37 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.199 | 1.57 | 1 | yes |
| 1 few | Ambiguous | complete | 38 | 1 | 3 / 3 / no supported answer | - / - / - | - / - / - | - / - / - | 0.336 | 2.21 | 1 | no |
| 0 middle | Middle and unique | complete | 39 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0588 | 1.16 | 1 | yes |
| 1 middle | Middle and unique | complete | 31 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0643 | 1.19 | 1 | yes |
| 1 many | Found (control) | complete | 31 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0385 | 1.08 | 1 | yes |
| 2 many | Found (control) | complete | 32 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0295 | 1.09 | 1 | yes |
| 11 many | Default not valid | complete | 29 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0532 | 1.19 | 1 | yes |

Densities in this order: flat, size-sensitive, simulation. 5 further pools have no passing end.

## 4. The rule at 10 starts, all cases, against E2's labels

| Label | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| Default not valid | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 |
| Ambiguous | 2 | 2 | 1 | 0 | 2 | 0 | 2 | 1 |
| Found (control) | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| Stuck everywhere | 5 | 5 | 5 | 2 | 5 | 5 | 0 | 5 |
| Middle and unique | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| cost, cheap price |  | 7,107 | 4,500 | 13,225 | 1,426 | 15,689 | 1,426 | 11,502 |
| cost, equal price |  | 19,944 | 17,337 | 26,062 | 14,263 | 28,526 | 14,263 | 24,339 |
| cost, dear price |  | 148,311 | 145,704 | 154,429 | 142,630 | 156,893 | 142,630 | 152,706 |

## The middle group at 10 starts, all cases, against E2's labels

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all others | 2 | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## 4. The rule at 10 starts, without the partial pools

| Label | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| Default not valid | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 |
| Ambiguous | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 0 |
| Found (control) | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| Stuck everywhere | 5 | 5 | 5 | 2 | 5 | 5 | 0 | 5 |
| Middle and unique | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| cost, cheap price |  | 2,697 | 1,835 | 1,835 | 713 | 6,251 | 713 | 4,752 |
| cost, equal price |  | 9,116 | 8,254 | 8,254 | 7,132 | 12,670 | 7,132 | 11,170 |
| cost, dear price |  | 73,299 | 72,437 | 72,437 | 71,315 | 76,853 | 71,315 | 75,354 |

## The middle group at 10 starts, without the partial pools

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all others | 2 | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

At 10 starts: 6 on weights, 5 on empty pool: E2's answer, 1 on partial pool: E2's answer. Against E2's rule 1 answers change. On top: size-sensitive density: 0 change, 0 without a supported answer; simulation density: 0 change, 1 without a supported answer; twice the resolution: 0 change, 0 without a supported answer.

## Against the weighted reference at 10 starts (0 partial left out, 5 empty keep E2's)

| Right answer | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| compute more | 7 | 6 | 6 | 4 | 6 | 7 | 0 | 6 |
| stop | 5 | 4 | 5 | 3 | 4 | 0 | 0 | 5 |

## 4. The rule at 20 starts, all cases, against E2's labels

| Label | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| Default not valid | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| Ambiguous | 2 | 1 | 1 | 0 | 2 | 0 | 2 | 1 |
| Found (control) | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| Stuck everywhere | 5 | 5 | 5 | 1 | 5 | 5 | 0 | 5 |
| Middle and unique | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 2 |
| cost, cheap price |  | 11,638 | 8,702 | 17,427 | 1,426 | 15,689 | 1,426 | 18,043 |
| cost, equal price |  | 24,475 | 21,539 | 30,264 | 14,263 | 28,526 | 14,263 | 30,880 |
| cost, dear price |  | 152,842 | 149,906 | 158,631 | 142,630 | 156,893 | 142,630 | 159,247 |

## The middle group at 20 starts, all cases, against E2's labels

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all others | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 2 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## 4. The rule at 20 starts, without the partial pools

| Label | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| Default not valid | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| Ambiguous | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| Found (control) | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| Stuck everywhere | 5 | 5 | 5 | 1 | 5 | 5 | 0 | 5 |
| Middle and unique | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 2 |
| cost, cheap price |  | 4,298 | 3,107 | 3,107 | 713 | 6,251 | 713 | 7,278 |
| cost, equal price |  | 10,716 | 9,526 | 9,526 | 7,132 | 12,670 | 7,132 | 13,696 |
| cost, dear price |  | 74,900 | 73,709 | 73,709 | 71,315 | 76,853 | 71,315 | 77,880 |

## The middle group at 20 starts, without the partial pools

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all others | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 2 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

At 20 starts: 6 on weights, 5 on empty pool: E2's answer, 1 on partial pool: E2's answer. Against E2's rule 0 answers change. On top: size-sensitive density: 0 change, 0 without a supported answer; simulation density: 0 change, 1 without a supported answer; twice the resolution: 0 change, 0 without a supported answer.

## Against the weighted reference at 20 starts (0 partial left out, 5 empty keep E2's)

| Right answer | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| compute more | 7 | 6 | 6 | 2 | 6 | 7 | 0 | 6 |
| stop | 5 | 5 | 5 | 4 | 4 | 0 | 0 | 5 |

## 4. The rule at 40 starts, all cases, against E2's labels

| Label | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| Default not valid | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| Ambiguous | 2 | 1 | 1 | 0 | 2 | 0 | 2 | 1 |
| Found (control) | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 2 |
| Stuck everywhere | 5 | 5 | 5 | 1 | 5 | 5 | 0 | 5 |
| Middle and unique | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| cost, cheap price |  | 20,338 | 17,585 | 26,310 | 1,426 | 15,689 | 1,426 | 30,183 |
| cost, equal price |  | 33,175 | 30,422 | 39,147 | 14,263 | 28,526 | 14,263 | 43,020 |
| cost, dear price |  | 161,542 | 158,789 | 167,514 | 142,630 | 156,893 | 142,630 | 171,387 |

## The middle group at 40 starts, all cases, against E2's labels

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all others | 2 | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## 4. The rule at 40 starts, without the partial pools

| Label | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| Default not valid | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| Ambiguous | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| Found (control) | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 2 |
| Stuck everywhere | 5 | 5 | 5 | 1 | 5 | 5 | 0 | 5 |
| Middle and unique | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| cost, cheap price |  | 7,879 | 6,688 | 6,688 | 713 | 6,251 | 713 | 12,529 |
| cost, equal price |  | 14,298 | 13,106 | 13,106 | 7,132 | 12,670 | 7,132 | 18,948 |
| cost, dear price |  | 78,481 | 77,290 | 77,290 | 71,315 | 76,853 | 71,315 | 83,131 |

## The middle group at 40 starts, without the partial pools

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all others | 2 | 2 | 2 | 2 | 1 | 2 | 0 | 0 | 2 |
| reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

At 40 starts: 6 on weights, 5 on empty pool: E2's answer, 1 on partial pool: E2's answer. Against E2's rule 0 answers change. On top: size-sensitive density: 0 change, 0 without a supported answer; simulation density: 0 change, 1 without a supported answer; twice the resolution: 0 change, 0 without a supported answer.

## Against the weighted reference at 40 starts (0 partial left out, 5 empty keep E2's)

| Right answer | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|
| compute more | 7 | 6 | 6 | 2 | 6 | 7 | 0 | 6 |
| stop | 5 | 5 | 5 | 4 | 4 | 0 | 0 | 5 |

## 5. Gaps in S

| Data | Gap and resolution | Pools | Ends | Above 3.84 | Above 15.51 | Negative | Highest |
|---|---|---|---|---|---|---|---|
| few | stored, fit | 2 | 75 | 41 | 1 | 0 | 17.6 |
| few | candidates, fit | 2 | 75 | 0 | 0 | 0 | 8.56e-09 |
| few | across, fit | 2 | 75 | 59 | 2 | 0 | 19.8 |
| few | stored, fine | 2 | 75 | 41 | 1 | 0 | 17.6 |
| few | candidates, fine | 2 | 75 | 0 | 0 | 0 | 8.56e-09 |
| few | across, fine | 2 | 75 | 59 | 2 | 0 | 19.8 |
| middle | stored, fit | 2 | 70 | 19 | 5 | 0 | 21 |
| middle | candidates, fit | 2 | 70 | 0 | 0 | 0 | 1.09e-08 |
| middle | across, fit | 2 | 70 | 57 | 6 | 2 | 19.5 |
| middle | stored, fine | 2 | 70 | 19 | 5 | 0 | 21 |
| middle | candidates, fine | 2 | 70 | 0 | 0 | 0 | 1.09e-08 |
| middle | across, fine | 2 | 70 | 57 | 6 | 2 | 19.5 |
| many | stored, fit | 3 | 92 | 71 | 1 | 0 | 22.2 |
| many | candidates, fit | 3 | 92 | 0 | 0 | 0 | 9.91e-09 |
| many | across, fit | 3 | 92 | 74 | 1 | 0 | 22.8 |
| many | stored, fine | 3 | 92 | 71 | 1 | 0 | 22.2 |
| many | candidates, fine | 3 | 92 | 0 | 0 | 0 | 9.91e-09 |
| many | across, fine | 3 | 92 | 74 | 1 | 0 | 22.8 |

## 6. Pairs found in A and in D

| Data | in A only | in D only | in both | in neither |
|---|---|---|---|---|
| few | 0 | 0 | 0 | 2 |
| middle | 0 | 0 | 0 | 2 |
| many | 0 | 0 | 0 | 3 |

D read every end in 5 cases; its row agrees in 5. 2 cases are sampled and never complete in D.
D is read under the flat density only: the other two are defined for the 7 numbers of family A.

Check C: 5 cases, outcomes candidate: 5; S lower by 0.673 / 1.48 / 2.03 / 2.57 / 3.38 (5); area over A 0.9659 / 0.9913 / 0.9964 / 0.9981 / 0.9986 (5); width over A 1.08 / 1.17 / 1.17 / 1.37 / 1.8 (5).

## 7. The ends on which a label rests alone

| Case | End | Outcome of its refit | Group | Its weight | Pool | Trusted |
|---|---|---|---|---|---|---|
| 0 few | start_0037 | candidate | start_0030 | 1 / 1 / - | complete | True |

## 8. New work

| Part | Data | Records | Attempts | Retries | Factorisations | at twice the resolution | Right-hand sides | Reciprocal | Failed calls | Core hours |
|---|---|---|---|---|---|---|---|---|---|---|
| label_refits | few | 75 | 75 | 0 | 7875 | 375 | 16500 | 4090 | 0 | 0.017 |
| label_refits | middle | 70 | 70 | 0 | 7070 | 350 | 29680 | 7420 | 0 | 0.0148 |
| label_refits | many | 92 | 92 | 0 | 7440 | 460 | 63200 | 15800 | 0 | 0.0155 |
| rule_refits | few | 100 | 98 | 0 | 10585 | 490 | 22150 | 5480 | 0 | 0.023 |
| rule_refits | middle | 103 | 103 | 0 | 10425 | 515 | 43760 | 10940 | 0 | 0.0216 |
| rule_refits | many | 134 | 134 | 0 | 10970 | 670 | 93120 | 23280 | 0 | 0.0231 |
| checks | few | 6 |  |  | 1650 | 90 | 3480 | 120 | 0 | 0.00426 |
| checks | middle | 6 |  |  | 1650 | 90 | 6960 | 240 | 0 | 0.00425 |
| checks | many | 8 |  |  | 2200 | 120 | 18560 | 640 | 0 | 0.00485 |
| family_c | few | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| family_c | middle | 4 |  |  | 1600 | 40 | 6560 | 1000 | 0 | 0.00343 |
| family_c | many | 6 |  |  | 1850 | 60 | 15280 | 1920 | 0 | 0.00388 |
| family_d | few | 16 | 30 | 14 | 28700 | 150 | 57700 | 12240 | 0 | 0.27 |
| family_d | middle | 70 | 70 | 0 | 10450 | 350 | 43200 | 10460 | 0 | 0.0193 |
| family_d | many | 92 | 92 | 0 | 10760 | 460 | 89760 | 22000 | 0 | 0.0204 |
| checks_d | few | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| checks_d | middle | 2 |  |  | 670 | 30 | 2800 | 80 | 0 | 0.0016 |
| checks_d | many | 3 |  |  | 1005 | 45 | 8400 | 240 | 0 | 0.00231 |

The checks at 20 first members: 20 are minima, not: none. Largest relative error of a column of J 9.01e-09, 0 above 1e-6; H at twice the resolution within 2.78e-10.

## U2: the best candidate of each label pool, complete, all

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 2 | 0.199 / 0.234 / 0.268 / 0.302 / 0.336 (2) | 1 | 0.0237 / 0.0248 / 0.026 / 0.0272 / 0.0284 (2) | -0.983 / -0.98 / -0.977 / -0.974 / -0.971 (2) | 2.93 / 2.94 / 2.94 / 2.95 / 2.96 (2) | 0.956 / 0.958 / 0.961 / 0.963 / 0.965 (2) | 0.62 / 0.636 / 0.652 / 0.667 / 0.683 (2) | 4.2 / 4.5 / 4.79 / 5.09 / 5.38 (2) |
| middle | 2 | 0.0588 / 0.0602 / 0.0615 / 0.0629 / 0.0643 (2) | 0 | 0.00664 / 0.00719 / 0.00773 / 0.00828 / 0.00882 (2) | -0.885 / -0.867 / -0.849 / -0.831 / -0.814 (2) | 2.96 / 2.99 / 3.01 / 3.03 / 3.06 (2) | 0.955 / 0.958 / 0.961 / 0.964 / 0.967 (2) | 0.577 / 0.583 / 0.588 / 0.594 / 0.6 (2) | 1.72 / 1.83 / 1.93 / 2.04 / 2.15 (2) |
| many | 3 | 0.0295 / 0.034 / 0.0385 / 0.0458 / 0.0532 (3) | 0 | 0.00291 / 0.00347 / 0.00403 / 0.00612 / 0.00821 (3) | -0.874 / -0.811 / -0.749 / -0.683 / -0.616 (3) | 3.02 / 3.03 / 3.03 / 3.04 / 3.05 (3) | 0.962 / 0.962 / 0.963 / 0.964 / 0.966 (3) | 0.572 / 0.583 / 0.594 / 0.603 / 0.613 (3) | 1.27 / 1.39 / 1.51 / 1.78 / 2.06 (3) |
| few: Ambiguous | 2 | 0.199 / 0.234 / 0.268 / 0.302 / 0.336 (2) | 1 | 0.0237 / 0.0248 / 0.026 / 0.0272 / 0.0284 (2) | -0.983 / -0.98 / -0.977 / -0.974 / -0.971 (2) | 2.93 / 2.94 / 2.94 / 2.95 / 2.96 (2) | 0.956 / 0.958 / 0.961 / 0.963 / 0.965 (2) | 0.62 / 0.636 / 0.652 / 0.667 / 0.683 (2) | 4.2 / 4.5 / 4.79 / 5.09 / 5.38 (2) |
| middle: Middle and unique | 2 | 0.0588 / 0.0602 / 0.0615 / 0.0629 / 0.0643 (2) | 0 | 0.00664 / 0.00719 / 0.00773 / 0.00828 / 0.00882 (2) | -0.885 / -0.867 / -0.849 / -0.831 / -0.814 (2) | 2.96 / 2.99 / 3.01 / 3.03 / 3.06 (2) | 0.955 / 0.958 / 0.961 / 0.964 / 0.967 (2) | 0.577 / 0.583 / 0.588 / 0.594 / 0.6 (2) | 1.72 / 1.83 / 1.93 / 2.04 / 2.15 (2) |
| many: Default not valid | 1 | 0.0532 / 0.0532 / 0.0532 / 0.0532 / 0.0532 (1) | 0 | 0.00821 / 0.00821 / 0.00821 / 0.00821 / 0.00821 (1) | -0.874 / -0.874 / -0.874 / -0.874 / -0.874 (1) | 3.05 / 3.05 / 3.05 / 3.05 / 3.05 (1) | 0.966 / 0.966 / 0.966 / 0.966 / 0.966 (1) | 0.613 / 0.613 / 0.613 / 0.613 / 0.613 (1) | 2.06 / 2.06 / 2.06 / 2.06 / 2.06 (1) |
| many: Found (control) | 2 | 0.0295 / 0.0317 / 0.034 / 0.0363 / 0.0385 (2) | 0 | 0.00291 / 0.00319 / 0.00347 / 0.00375 / 0.00403 (2) | -0.749 / -0.716 / -0.683 / -0.65 / -0.616 (2) | 3.02 / 3.03 / 3.03 / 3.03 / 3.03 (2) | 0.962 / 0.962 / 0.962 / 0.963 / 0.963 (2) | 0.572 / 0.578 / 0.583 / 0.588 / 0.594 (2) | 1.27 / 1.33 / 1.39 / 1.45 / 1.51 (2) |

## U2: the best candidate of each label pool, complete, trusted

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 1 | 0.199 / 0.199 / 0.199 / 0.199 / 0.199 (1) | 0 | 0.0237 / 0.0237 / 0.0237 / 0.0237 / 0.0237 (1) | -0.971 / -0.971 / -0.971 / -0.971 / -0.971 (1) | 2.93 / 2.93 / 2.93 / 2.93 / 2.93 (1) | 0.956 / 0.956 / 0.956 / 0.956 / 0.956 (1) | 0.62 / 0.62 / 0.62 / 0.62 / 0.62 (1) | 4.2 / 4.2 / 4.2 / 4.2 / 4.2 (1) |
| middle | 2 | 0.0588 / 0.0602 / 0.0615 / 0.0629 / 0.0643 (2) | 0 | 0.00664 / 0.00719 / 0.00773 / 0.00828 / 0.00882 (2) | -0.885 / -0.867 / -0.849 / -0.831 / -0.814 (2) | 2.96 / 2.99 / 3.01 / 3.03 / 3.06 (2) | 0.955 / 0.958 / 0.961 / 0.964 / 0.967 (2) | 0.577 / 0.583 / 0.588 / 0.594 / 0.6 (2) | 1.72 / 1.83 / 1.93 / 2.04 / 2.15 (2) |
| many | 3 | 0.0295 / 0.034 / 0.0385 / 0.0458 / 0.0532 (3) | 0 | 0.00291 / 0.00347 / 0.00403 / 0.00612 / 0.00821 (3) | -0.874 / -0.811 / -0.749 / -0.683 / -0.616 (3) | 3.02 / 3.03 / 3.03 / 3.04 / 3.05 (3) | 0.962 / 0.962 / 0.963 / 0.964 / 0.966 (3) | 0.572 / 0.583 / 0.594 / 0.603 / 0.613 (3) | 1.27 / 1.39 / 1.51 / 1.78 / 2.06 (3) |
| few: Ambiguous | 1 | 0.199 / 0.199 / 0.199 / 0.199 / 0.199 (1) | 0 | 0.0237 / 0.0237 / 0.0237 / 0.0237 / 0.0237 (1) | -0.971 / -0.971 / -0.971 / -0.971 / -0.971 (1) | 2.93 / 2.93 / 2.93 / 2.93 / 2.93 (1) | 0.956 / 0.956 / 0.956 / 0.956 / 0.956 (1) | 0.62 / 0.62 / 0.62 / 0.62 / 0.62 (1) | 4.2 / 4.2 / 4.2 / 4.2 / 4.2 (1) |
| middle: Middle and unique | 2 | 0.0588 / 0.0602 / 0.0615 / 0.0629 / 0.0643 (2) | 0 | 0.00664 / 0.00719 / 0.00773 / 0.00828 / 0.00882 (2) | -0.885 / -0.867 / -0.849 / -0.831 / -0.814 (2) | 2.96 / 2.99 / 3.01 / 3.03 / 3.06 (2) | 0.955 / 0.958 / 0.961 / 0.964 / 0.967 (2) | 0.577 / 0.583 / 0.588 / 0.594 / 0.6 (2) | 1.72 / 1.83 / 1.93 / 2.04 / 2.15 (2) |
| many: Default not valid | 1 | 0.0532 / 0.0532 / 0.0532 / 0.0532 / 0.0532 (1) | 0 | 0.00821 / 0.00821 / 0.00821 / 0.00821 / 0.00821 (1) | -0.874 / -0.874 / -0.874 / -0.874 / -0.874 (1) | 3.05 / 3.05 / 3.05 / 3.05 / 3.05 (1) | 0.966 / 0.966 / 0.966 / 0.966 / 0.966 (1) | 0.613 / 0.613 / 0.613 / 0.613 / 0.613 (1) | 2.06 / 2.06 / 2.06 / 2.06 / 2.06 (1) |
| many: Found (control) | 2 | 0.0295 / 0.0317 / 0.034 / 0.0363 / 0.0385 (2) | 0 | 0.00291 / 0.00319 / 0.00347 / 0.00375 / 0.00403 (2) | -0.749 / -0.716 / -0.683 / -0.65 / -0.616 (2) | 3.02 / 3.03 / 3.03 / 3.03 / 3.03 (2) | 0.962 / 0.962 / 0.962 / 0.963 / 0.963 (2) | 0.572 / 0.578 / 0.583 / 0.588 / 0.594 (2) | 1.27 / 1.33 / 1.39 / 1.45 / 1.51 (2) |

## U2: the best candidate of each label pool, partial, all

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 0 |  | 0 |  |  |  |  |  |  |
| middle | 0 |  | 0 |  |  |  |  |  |  |
| many | 0 |  | 0 |  |  |  |  |  |  |

## U2: the best candidate of each label pool, partial, trusted

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 0 |  | 0 |  |  |  |  |  |  |
| middle | 0 |  | 0 |  |  |  |  |  |  |
| many | 0 |  | 0 |  |  |  |  |  |  |

## Beside the truth (description only)

| Data | Area of the candidates over the true area |
|---|---|
| few | 1.07 / 1.07 / 1.08 / 1.08 / 1.09 (2) |
| middle | 0.978 / 0.985 / 0.992 / 0.998 / 1.01 (2) |
| many | 0.983 / 0.989 / 0.995 / 1 / 1.01 (3) |

The heavier side of the pair behind w2 is the nearer one in 0 of 0.
