# U1 and U2: weights and spreads of the candidates in the 7-number family

Written by `experiments/quantify_shape_uncertainty/report.py`. Descriptive only: no E2 label changes. Five numbers in a cell are the smallest, the quartiles and the largest, with their count.

**Check D:** 0 cases where A and D differ in the pairs they find.

In 14 of 38 cases D has no candidate, so it says nothing of a pair there: 101 few, 105 few, 106 few, 107 few, 108 few, 115 few, 117 few, 123 few, 124 few, 101 middle, 144 middle, 168 middle, 171 middle, 177 middle.

## 1. Outcomes of the refits in the label pools

| Data and label | Pools | Ends | candidate | minimum that fails the check | edge | no minimum | no allowed start | Complete | Partial | Empty | Groups a pool | Pools with a pair | Moved 1.3 apart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| few: Ambiguous | 20 | 3100 | 2600 | 0 | 270 | 106 | 124 | 8 | 12 | 0 | 0: 3, 1: 17 | 0 | 399 |
| few: Few and unique | 10 | 1099 | 1099 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 1: 10 | 0 | 0 |
| middle: Middle and ambiguous | 15 | 1693 | 1645 | 0 | 0 | 0 | 48 | 10 | 5 | 0 | 1: 15 | 0 | 109 |
| middle: Middle and unique | 49 | 5377 | 5377 | 0 | 0 | 0 | 0 | 49 | 0 | 0 | 1: 49 | 0 | 0 |
| middle: Middle and stuck | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | none | 0 | 0 |
| many: Missed | 24 | 812 | 641 | 171 | 0 | 0 | 0 | 22 | 2 | 0 | 0: 2, 1: 22 | 0 | 0 |
| many: Default failed, area agrees | 15 | 210 | 200 | 10 | 0 | 0 | 0 | 12 | 3 | 0 | 0: 3, 1: 12 | 0 | 0 |
| many: Default not valid | 12 | 1042 | 1042 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 1: 12 | 0 | 0 |
| many: Found (control) | 20 | 3316 | 3316 | 0 | 0 | 0 | 0 | 20 | 0 | 0 | 1: 20 | 0 | 0 |
| many: Stuck everywhere | 87 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 87 | none | 0 | 0 |
| many: Many and ambiguous | 3 | 326 | 322 | 0 | 0 | 0 | 4 | 1 | 2 | 0 | 1: 3 | 0 | 22 |

## 3. Rows, cases labelled ambiguous, all pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 3 | 5 | 12 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 3 | 5 | 12 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 3 | 5 | 12 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 3 | 5 | 12 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 3 | 3 | 10 | 0 | 4 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 3 | 3 | 10 | 0 | 4 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 8 | 4 | 0 | 3 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 8 | 4 | 0 | 3 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |

## 3. Rows, cases labelled ambiguous, trusted pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 5 | 1 | 0 | 3 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 5 | 1 | 0 | 3 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 and 0 |

## 3. Rows, all label pools, all pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 5 | 13 | 12 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 5 | 13 | 12 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 5 | 13 | 12 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 5 | 13 | 12 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 5 | 9 | 10 | 0 | 6 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 5 | 9 | 10 | 0 | 6 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 59 | 5 | 16 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 59 | 5 | 16 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 59 | 5 | 16 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 59 | 5 | 16 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 44 | 4 | 16 | 16 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 44 | 4 | 16 | 16 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 67 | 7 | 87 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 67 | 7 | 87 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 67 | 7 | 87 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 67 | 7 | 87 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 57 | 7 | 87 | 10 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 57 | 7 | 87 | 10 | 0 and 0 |

## 3. Rows, all label pools, trusted pools

| Data | Density and resolution | 1 | 2 | 3 | 4 | 5 | empty | no supported answer | of 1 and 2: partial |
|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 and 0 |
| few | flat, fine | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 and 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 and 0 |
| few | simulation, fit | 0 | 0 | 0 | 9 | 0 | 0 | 2 | 0 and 0 |
| few | simulation, fine | 0 | 0 | 0 | 9 | 0 | 0 | 2 | 0 and 0 |
| middle | flat, fit | 0 | 0 | 0 | 53 | 2 | 0 | 0 | 0 and 0 |
| middle | flat, fine | 0 | 0 | 0 | 53 | 2 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 53 | 2 | 0 | 0 | 0 and 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 53 | 2 | 0 | 0 | 0 and 0 |
| middle | simulation, fit | 0 | 0 | 0 | 39 | 1 | 0 | 15 | 0 and 0 |
| middle | simulation, fine | 0 | 0 | 0 | 39 | 1 | 0 | 15 | 0 and 0 |
| many | flat, fit | 0 | 0 | 0 | 67 | 2 | 0 | 0 | 0 and 0 |
| many | flat, fine | 0 | 0 | 0 | 67 | 2 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 67 | 2 | 0 | 0 | 0 and 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 67 | 2 | 0 | 0 | 0 and 0 |
| many | simulation, fit | 0 | 0 | 0 | 57 | 2 | 0 | 10 | 0 and 0 |
| many | simulation, fine | 0 | 0 | 0 | 57 | 2 | 0 | 10 | 0 and 0 |

Rows: 1 = a differing pair, both with weight; 2 = a differing pair, one side weak; 3 = no differing pair, wide; 4 = no differing pair, narrower; 5 = no pair found, pool partial; empty = no passing end.

## Step 4: the largest weaker side of a differing pair, cases labelled ambiguous, all pools

| Data | Density and resolution | above 0.05 | above 0.01 (with those above 0.05) | equal to 0.01 | below 0.01 | no pair, pool complete | no pair found, pool partial | no supported answer | empty | pairs in partial pools (conditional) |
|---|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 0 | 8 | 12 | 0 | 0 | 0 |
| few | flat, fine | 0 | 0 | 0 | 0 | 8 | 12 | 0 | 0 | 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 0 | 8 | 12 | 0 | 0 | 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 0 | 8 | 12 | 0 | 0 | 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 6 | 10 | 4 | 0 | 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 6 | 10 | 4 | 0 | 0 |
| middle | flat, fit | 0 | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 |
| middle | flat, fine | 0 | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 0 | 10 | 5 | 0 | 0 | 0 |
| middle | simulation, fit | 0 | 0 | 0 | 0 | 8 | 4 | 3 | 0 | 0 |
| middle | simulation, fine | 0 | 0 | 0 | 0 | 8 | 4 | 3 | 0 | 0 |
| many | flat, fit | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | flat, fine | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | simulation, fit | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | simulation, fine | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |

## Step 4: the largest weaker side of a differing pair, cases labelled ambiguous, trusted pools

| Data | Density and resolution | above 0.05 | above 0.01 (with those above 0.05) | equal to 0.01 | below 0.01 | no pair, pool complete | no pair found, pool partial | no supported answer | empty | pairs in partial pools (conditional) |
|---|---|---|---|---|---|---|---|---|---|---|
| few | flat, fit | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| few | flat, fine | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| few | size-sensitive, fit | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| few | size-sensitive, fine | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| few | simulation, fit | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| few | simulation, fine | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| middle | flat, fit | 0 | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 |
| middle | flat, fine | 0 | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 |
| middle | size-sensitive, fit | 0 | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 |
| middle | size-sensitive, fine | 0 | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 |
| middle | simulation, fit | 0 | 0 | 0 | 0 | 5 | 1 | 3 | 0 | 0 |
| middle | simulation, fine | 0 | 0 | 0 | 0 | 5 | 1 | 3 | 0 | 0 |
| many | flat, fit | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | flat, fine | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | size-sensitive, fit | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | size-sensitive, fine | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | simulation, fit | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |
| many | simulation, fine | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 |

Changes of the row on one common set, the 128 pools with a supported answer under all three densities: size-sensitive: 0; simulation: 0; twice the resolution: 0. Left out: 32 without support under a density, 8 partial without a candidate, 103 empty.

## Every pool with passing ends

| Case | Label | Pool | Ends | Groups | Rows | w2 | Second weight | Log odds | Width | Passing span (diagnostic) | Span across groups | Trusted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 few | Ambiguous | partial | 134 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 103 few | Ambiguous | partial | 91 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.402 | 2.13 | 1 | no |
| 104 few | Ambiguous | partial | 177 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.308 | 1.83 | 1 | no |
| 105 few | Ambiguous | partial | 190 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.898 | 8.43 | 1 | no |
| 106 few | Ambiguous | partial | 148 | 1 | 5 / 5 / no supported answer | - / - / - | - / - / - | - / - / - | 0.811 | 5.31 | 1 | no |
| 107 few | Ambiguous | partial | 105 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 108 few | Ambiguous | partial | 154 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.306 | 2.01 | 1 | no |
| 109 few | Ambiguous | complete | 156 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.251 | 1.75 | 1 | no |
| 112 few | Ambiguous | partial | 198 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.241 | 1.62 | 1 | no |
| 114 few | Ambiguous | complete | 183 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.206 | 1.66 | 1 | yes |
| 115 few | Ambiguous | partial | 167 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.822 | 5.43 | 1 | no |
| 116 few | Ambiguous | complete | 42 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.191 | 1.43 | 1 | yes |
| 117 few | Ambiguous | partial | 127 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 118 few | Ambiguous | complete | 135 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0769 | 1.18 | 1 | yes |
| 119 few | Ambiguous | complete | 137 | 1 | 3 / 3 / 3 | - / - / - | - / - / - | - / - / - | 0.333 | 2.38 | 1 | no |
| 120 few | Ambiguous | partial | 182 | 1 | 5 / 5 / no supported answer | - / - / - | - / - / - | - / - / - | 0.461 | 2.83 | 1 | no |
| 123 few | Ambiguous | complete | 198 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.227 | 1.6 | 1 | no |
| 124 few | Ambiguous | partial | 198 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.245 | 1.45 | 1 | no |
| 126 few | Ambiguous | complete | 197 | 1 | 3 / 3 / 3 | - / - / - | - / - / - | - / - / - | 0.527 | 3.86 | 1 | no |
| 128 few | Ambiguous | complete | 181 | 1 | 3 / 3 / 3 | - / - / - | - / - / - | - / - / - | 0.315 | 2.18 | 1 | no |
| 101 middle | Middle and ambiguous | complete | 121 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.142 | 1.53 | 1 | yes |
| 107 middle | Middle and ambiguous | complete | 108 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.128 | 1.48 | 1 | yes |
| 108 middle | Middle and ambiguous | complete | 4 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0557 | 1.14 | 1 | yes |
| 115 middle | Middle and ambiguous | partial | 119 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.136 | 1.51 | 1 | no |
| 117 middle | Middle and ambiguous | partial | 99 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.106 | 1.33 | 1 | no |
| 136 middle | Middle and ambiguous | complete | 164 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.1 | 1.32 | 1 | no |
| 144 middle | Middle and ambiguous | complete | 156 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0825 | 1.23 | 1 | yes |
| 145 middle | Middle and ambiguous | complete | 96 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0862 | 1.22 | 1 | no |
| 148 middle | Middle and ambiguous | complete | 9 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.109 | 1.25 | 1 | no |
| 149 middle | Middle and ambiguous | partial | 75 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.0944 | 1.29 | 1 | yes |
| 163 middle | Middle and ambiguous | complete | 151 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0745 | 1.16 | 1 | yes |
| 168 middle | Middle and ambiguous | complete | 167 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0895 | 1.28 | 1 | yes |
| 171 middle | Middle and ambiguous | partial | 181 | 1 | 5 / 5 / no supported answer | - / - / - | - / - / - | - / - / - | 0.145 | 1.33 | 1 | yes |
| 177 middle | Middle and ambiguous | partial | 126 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.165 | 1.55 | 1 | no |
| 178 middle | Middle and ambiguous | complete | 117 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0695 | 1.17 | 1 | yes |
| 177 many | Many and ambiguous | partial | 119 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.0853 | 1.27 | 1 | yes |
| 306 many | Many and ambiguous | partial | 80 | 1 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - | 0.0845 | 1.23 | 1 | yes |
| 350 many | Many and ambiguous | complete | 127 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0936 | 1.33 | 1 | yes |
| 100 few | Few and unique | complete | 134 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.22 | 1.76 | 1 | yes |
| 102 few | Few and unique | complete | 4 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.237 | 1.63 | 1 | yes |
| 110 few | Few and unique | complete | 161 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.211 | 1.48 | 1 | yes |
| 111 few | Few and unique | complete | 8 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.186 | 1.39 | 1 | yes |
| 113 few | Few and unique | complete | 51 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.144 | 1.34 | 1 | yes |
| 121 few | Few and unique | complete | 10 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.19 | 1.29 | 1 | yes |
| 122 few | Few and unique | complete | 144 | 1 | 3 / 3 / 3 | - / - / - | - / - / - | - / - / - | 0.379 | 2.04 | 1 | no |
| 125 few | Few and unique | complete | 190 | 1 | 3 / 3 / 3 | - / - / - | - / - / - | - / - / - | 0.281 | 1.98 | 1 | no |
| 127 few | Few and unique | complete | 197 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.154 | 1.31 | 1 | yes |
| 129 few | Few and unique | complete | 200 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0873 | 1.11 | 1 | yes |
| 100 middle | Middle and unique | complete | 187 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0499 | 1.14 | 1 | yes |
| 102 middle | Middle and unique | complete | 198 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0417 | 1.1 | 1 | yes |
| 103 middle | Middle and unique | complete | 4 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0349 | 1.06 | 1 | yes |
| 104 middle | Middle and unique | complete | 5 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0471 | 1.1 | 1 | yes |
| 105 middle | Middle and unique | complete | 154 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.155 | 1.43 | 1 | yes |
| 106 middle | Middle and unique | complete | 158 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0609 | 1.14 | 1 | yes |
| 109 middle | Middle and unique | complete | 5 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0492 | 1.11 | 1 | yes |
| 110 middle | Middle and unique | complete | 112 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0648 | 1.2 | 1 | yes |
| 112 middle | Middle and unique | complete | 175 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0803 | 1.09 | 1 | no |
| 114 middle | Middle and unique | complete | 60 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0476 | 1.13 | 1 | yes |
| 116 middle | Middle and unique | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0469 | 1.14 | 1 | yes |
| 119 middle | Middle and unique | complete | 187 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0467 | 1.12 | 1 | yes |
| 120 middle | Middle and unique | complete | 137 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.105 | 1.18 | 1 | no |
| 122 middle | Middle and unique | complete | 124 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0435 | 1.14 | 1 | yes |
| 123 middle | Middle and unique | complete | 157 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0961 | 1.34 | 1 | yes |
| 124 middle | Middle and unique | complete | 160 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0887 | 1.28 | 1 | yes |
| 125 middle | Middle and unique | complete | 107 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0438 | 1.14 | 1 | yes |
| 126 middle | Middle and unique | complete | 41 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.103 | 1.06 | 1 | yes |
| 128 middle | Middle and unique | complete | 157 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0608 | 1.18 | 1 | yes |
| 130 middle | Middle and unique | complete | 131 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0832 | 1.23 | 1 | yes |
| 132 middle | Middle and unique | complete | 1 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0482 | 1.06 | 1 | yes |
| 133 middle | Middle and unique | complete | 3 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.062 | 1.16 | 1 | yes |
| 137 middle | Middle and unique | complete | 172 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.051 | 1.13 | 1 | yes |
| 138 middle | Middle and unique | complete | 4 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0855 | 1.12 | 1 | yes |
| 139 middle | Middle and unique | complete | 148 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0814 | 1.22 | 1 | yes |
| 140 middle | Middle and unique | complete | 28 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0594 | 1.19 | 1 | yes |
| 141 middle | Middle and unique | complete | 33 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0671 | 1.13 | 1 | yes |
| 142 middle | Middle and unique | complete | 5 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0641 | 1.16 | 1 | yes |
| 143 middle | Middle and unique | complete | 157 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0601 | 1.18 | 1 | yes |
| 146 middle | Middle and unique | complete | 198 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0542 | 1.15 | 1 | yes |
| 147 middle | Middle and unique | complete | 180 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0537 | 1.15 | 1 | yes |
| 151 middle | Middle and unique | complete | 177 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0938 | 1.25 | 1 | yes |
| 152 middle | Middle and unique | complete | 177 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0675 | 1.1 | 1 | yes |
| 153 middle | Middle and unique | complete | 187 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0708 | 1.19 | 1 | yes |
| 154 middle | Middle and unique | complete | 93 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0462 | 1.08 | 1 | yes |
| 156 middle | Middle and unique | complete | 141 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0527 | 1.1 | 1 | yes |
| 158 middle | Middle and unique | complete | 20 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0598 | 1.15 | 1 | yes |
| 159 middle | Middle and unique | complete | 167 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.125 | 1.38 | 1 | yes |
| 160 middle | Middle and unique | complete | 94 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0681 | 1.15 | 1 | yes |
| 161 middle | Middle and unique | complete | 188 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0606 | 1.19 | 1 | yes |
| 164 middle | Middle and unique | complete | 115 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0959 | 1.25 | 1 | yes |
| 165 middle | Middle and unique | complete | 137 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0428 | 1.11 | 1 | yes |
| 166 middle | Middle and unique | complete | 180 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0682 | 1.16 | 1 | yes |
| 167 middle | Middle and unique | complete | 3 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0601 | 1.17 | 1 | yes |
| 169 middle | Middle and unique | complete | 178 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.091 | 1.21 | 1 | no |
| 170 middle | Middle and unique | complete | 99 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0614 | 1.17 | 1 | yes |
| 172 middle | Middle and unique | complete | 191 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0495 | 1.14 | 1 | yes |
| 173 middle | Middle and unique | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0527 | 1.12 | 1 | yes |
| 179 middle | Middle and unique | complete | 40 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0381 | 1.09 | 1 | yes |
| 100 many | Found (control) | complete | 198 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0308 | 1.04 | 1 | yes |
| 101 many | Found (control) | complete | 100 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.067 | 1.26 | 1 | yes |
| 103 many | Missed | complete | 2 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0232 | 1.01 | 1 | yes |
| 104 many | Default not valid | complete | 2 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.026 | 1.05 | 1 | yes |
| 105 many | Found (control) | complete | 155 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0924 | 1.21 | 1 | yes |
| 107 many | Default not valid | complete | 83 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0676 | 1.18 | 1 | yes |
| 108 many | Found (control) | complete | 152 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0364 | 1.08 | 1 | yes |
| 110 many | Default not valid | complete | 58 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0389 | 1.13 | 1 | yes |
| 111 many | Default not valid | complete | 139 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0349 | 1.11 | 1 | yes |
| 112 many | Found (control) | complete | 183 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0313 | 1.05 | 1 | yes |
| 114 many | Default not valid | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0273 | 1.07 | 1 | yes |
| 115 many | Found (control) | complete | 153 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0873 | 1.26 | 1 | yes |
| 116 many | Default not valid | complete | 128 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0292 | 1.03 | 1 | yes |
| 119 many | Found (control) | complete | 196 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0287 | 1.1 | 1 | yes |
| 120 many | Found (control) | complete | 178 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0618 | 1.18 | 1 | yes |
| 123 many | Found (control) | complete | 84 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.051 | 1.18 | 1 | yes |
| 124 many | Found (control) | complete | 184 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0481 | 1.16 | 1 | yes |
| 125 many | Default not valid | complete | 122 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0274 | 1.09 | 1 | yes |
| 126 many | Default not valid | complete | 3 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.054 | 1.08 | 1 | yes |
| 128 many | Found (control) | complete | 156 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0275 | 1.08 | 1 | yes |
| 130 many | Found (control) | complete | 179 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0552 | 1.18 | 1 | yes |
| 131 many | Found (control) | complete | 156 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0278 | 1.07 | 1 | yes |
| 132 many | Missed | partial | 163 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 133 many | Missed | complete | 2 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0291 | 1.09 | 1 | yes |
| 136 many | Missed | complete | 168 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0556 | 1.19 | 1 | yes |
| 137 many | Found (control) | complete | 187 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0294 | 1.08 | 1 | yes |
| 138 many | Found (control) | complete | 167 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0529 | 1.12 | 1 | yes |
| 140 many | Found (control) | complete | 188 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0387 | 1.15 | 1 | yes |
| 142 many | Found (control) | complete | 197 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0369 | 1.09 | 1 | yes |
| 143 many | Found (control) | complete | 150 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0385 | 1.16 | 1 | yes |
| 144 many | Found (control) | complete | 154 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0451 | 1.11 | 1 | yes |
| 145 many | Missed | complete | 70 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0532 | 1.18 | 1 | yes |
| 146 many | Found (control) | complete | 199 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0316 | 1.1 | 1 | yes |
| 154 many | Missed | partial | 8 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 156 many | Default not valid | complete | 155 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0319 | 1.08 | 1 | yes |
| 165 many | Missed | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.025 | 1.08 | 1 | yes |
| 169 many | Default failed, area agrees | complete | 5 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.042 | 1.12 | 1 | yes |
| 170 many | Default not valid | complete | 120 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0385 | 1.12 | 1 | yes |
| 174 many | Default not valid | complete | 133 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0262 | 1.08 | 1 | yes |
| 176 many | Default not valid | complete | 98 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0424 | 1.1 | 1 | yes |
| 187 many | Missed | complete | 38 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0589 | 1.23 | 1 | yes |
| 200 many | Missed | complete | 24 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0635 | 1.16 | 1 | yes |
| 206 many | Default failed, area agrees | complete | 1 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0318 | 1.09 | 1 | yes |
| 211 many | Default failed, area agrees | complete | 1 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0336 | 1.09 | 1 | yes |
| 218 many | Missed | complete | 7 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0236 | 1.06 | 1 | yes |
| 238 many | Missed | complete | 11 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.035 | 1.09 | 1 | yes |
| 240 many | Default failed, area agrees | complete | 3 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0287 | 1.05 | 1 | yes |
| 251 many | Missed | complete | 2 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0326 | 1.07 | 1 | yes |
| 252 many | Missed | complete | 4 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0296 | 1.03 | 1 | yes |
| 259 many | Missed | complete | 11 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0539 | 1.15 | 1 | yes |
| 294 many | Missed | complete | 24 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0425 | 1.16 | 1 | yes |
| 297 many | Missed | complete | 52 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.124 | 1.32 | 1 | yes |
| 299 many | Default failed, area agrees | partial | 5 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 305 many | Default failed, area agrees | complete | 23 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0243 | 1.07 | 1 | yes |
| 310 many | Missed | complete | 16 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0363 | 1.1 | 1 | yes |
| 325 many | Default failed, area agrees | complete | 72 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0335 | 1.08 | 1 | yes |
| 328 many | Default failed, area agrees | partial | 4 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 342 many | Missed | complete | 12 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0294 | 1.06 | 1 | yes |
| 344 many | Default failed, area agrees | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.028 | 1.09 | 1 | yes |
| 351 many | Default failed, area agrees | partial | 1 | 0 | 5 / 5 / 5 | - / - / - | - / - / - | - / - / - |  |  |  |  |
| 368 many | Default failed, area agrees | complete | 6 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0295 | 1.04 | 1 | yes |
| 374 many | Default failed, area agrees | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0351 | 1.04 | 1 | yes |
| 395 many | Default failed, area agrees | complete | 81 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0497 | 1.12 | 1 | yes |
| 410 many | Missed | complete | 174 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0366 | 1.11 | 1 | yes |
| 414 many | Default failed, area agrees | complete | 2 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0381 | 1.06 | 1 | yes |
| 418 many | Missed | complete | 6 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0428 | 1.05 | 1 | yes |
| 420 many | Missed | complete | 1 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0447 | 1.14 | 1 | yes |
| 422 many | Missed | complete | 4 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0337 | 1.05 | 1 | yes |
| 426 many | Missed | complete | 2 | 1 | 4 / 4 / no supported answer | - / - / - | - / - / - | - / - / - | 0.0269 | 1.06 | 1 | yes |
| 427 many | Missed | complete | 10 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0288 | 1.07 | 1 | yes |
| 435 many | Default failed, area agrees | complete | 4 | 1 | 4 / 4 / 4 | - / - / - | - / - / - | - / - / - | 0.0336 | 1.11 | 1 | yes |

Densities in this order: flat, size-sensitive, simulation. 103 further pools have no passing end.

## 4. The rule at 10 starts, right answers of E2's labels

| Pools | Rows | Group | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | Ambiguous | 20 | 18 | 11 | 0 | 20 | 0 | 20 | 6 |
| all pools | with the fallback rows | Default not valid | 12 | 12 | 12 | 12 | 12 | 12 | 0 | 12 |
| all pools | with the fallback rows | Default failed, area agrees | 15 | 15 | 15 | 8 | 15 | 15 | 0 | 15 |
| all pools | with the fallback rows | Few and unique | 10 | 10 | 10 | 5 | 0 | 8 | 0 | 10 |
| all pools | with the fallback rows | Found (control) | 20 | 19 | 20 | 10 | 20 | 0 | 0 | 20 |
| all pools | with the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| all pools | with the fallback rows | Middle and ambiguous | 15 | 6 | 4 | 0 | 0 | 0 | 15 | 3 |
| all pools | with the fallback rows | Middle and stuck | 16 | 16 | 16 | 11 | 16 | 16 | 0 | 16 |
| all pools | with the fallback rows | Middle and unique | 49 | 49 | 49 | 25 | 49 | 21 | 0 | 49 |
| all pools | with the fallback rows | Missed | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 24 |
| all pools | with the fallback rows | Stuck everywhere | 87 | 87 | 87 | 42 | 87 | 87 | 0 | 87 |
| all pools | without the fallback rows | Ambiguous | 14 | 12 | 5 | 0 | 14 | 0 | 14 | 0 |
| all pools | without the fallback rows | Default not valid | 12 | 12 | 12 | 12 | 12 | 12 | 0 | 12 |
| all pools | without the fallback rows | Default failed, area agrees | 15 | 15 | 15 | 8 | 15 | 15 | 0 | 15 |
| all pools | without the fallback rows | Few and unique | 10 | 10 | 10 | 5 | 0 | 8 | 0 | 10 |
| all pools | without the fallback rows | Found (control) | 20 | 19 | 20 | 10 | 20 | 0 | 0 | 20 |
| all pools | without the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| all pools | without the fallback rows | Middle and ambiguous | 12 | 3 | 3 | 0 | 0 | 0 | 12 | 0 |
| all pools | without the fallback rows | Middle and stuck | 15 | 15 | 15 | 11 | 15 | 15 | 0 | 15 |
| all pools | without the fallback rows | Middle and unique | 49 | 49 | 49 | 25 | 49 | 21 | 0 | 49 |
| all pools | without the fallback rows | Missed | 23 | 23 | 23 | 23 | 23 | 23 | 0 | 23 |
| all pools | without the fallback rows | Stuck everywhere | 85 | 85 | 85 | 42 | 85 | 85 | 0 | 85 |
| trusted pools | with the fallback rows | Ambiguous | 3 | 1 | 0 | 0 | 3 | 0 | 3 | 0 |
| trusted pools | with the fallback rows | Default not valid | 11 | 11 | 11 | 11 | 11 | 11 | 0 | 11 |
| trusted pools | with the fallback rows | Default failed, area agrees | 7 | 7 | 7 | 5 | 7 | 7 | 0 | 7 |
| trusted pools | with the fallback rows | Few and unique | 8 | 8 | 8 | 4 | 0 | 6 | 0 | 8 |
| trusted pools | with the fallback rows | Found (control) | 20 | 19 | 20 | 10 | 20 | 0 | 0 | 20 |
| trusted pools | with the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| trusted pools | with the fallback rows | Middle and ambiguous | 8 | 3 | 1 | 0 | 0 | 0 | 8 | 2 |
| trusted pools | with the fallback rows | Middle and stuck | 7 | 7 | 7 | 6 | 7 | 7 | 0 | 7 |
| trusted pools | with the fallback rows | Middle and unique | 43 | 43 | 43 | 22 | 43 | 17 | 0 | 43 |
| trusted pools | with the fallback rows | Missed | 11 | 11 | 11 | 11 | 11 | 11 | 0 | 11 |
| trusted pools | with the fallback rows | Stuck everywhere | 12 | 12 | 12 | 6 | 12 | 12 | 0 | 12 |
| trusted pools | without the fallback rows | Ambiguous | 3 | 1 | 0 | 0 | 3 | 0 | 3 | 0 |
| trusted pools | without the fallback rows | Default not valid | 11 | 11 | 11 | 11 | 11 | 11 | 0 | 11 |
| trusted pools | without the fallback rows | Default failed, area agrees | 7 | 7 | 7 | 5 | 7 | 7 | 0 | 7 |
| trusted pools | without the fallback rows | Few and unique | 8 | 8 | 8 | 4 | 0 | 6 | 0 | 8 |
| trusted pools | without the fallback rows | Found (control) | 20 | 19 | 20 | 10 | 20 | 0 | 0 | 20 |
| trusted pools | without the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| trusted pools | without the fallback rows | Middle and ambiguous | 6 | 1 | 1 | 0 | 0 | 0 | 6 | 0 |
| trusted pools | without the fallback rows | Middle and stuck | 7 | 7 | 7 | 6 | 7 | 7 | 0 | 7 |
| trusted pools | without the fallback rows | Middle and unique | 43 | 43 | 43 | 22 | 43 | 17 | 0 | 43 |
| trusted pools | without the fallback rows | Missed | 11 | 11 | 11 | 11 | 11 | 11 | 0 | 11 |
| trusted pools | without the fallback rows | Stuck everywhere | 12 | 12 | 12 | 6 | 12 | 12 | 0 | 12 |

## Costs at 10 starts, right answers of E2's labels, pass-line cases

| Pools | Rows | Price | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | cheap | 2,377,253 | 2,463,118 | 3,034,143 | 2,015,316 | 3,083,076 | 2,162,129 | 2,815,776 |
| all pools | with the fallback rows | equal | 3,698,571 | 3,784,436 | 4,355,462 | 3,336,634 | 4,404,394 | 4,804,766 | 4,137,094 |
| all pools | with the fallback rows | dear | 16,911,755 | 16,997,620 | 17,568,645 | 16,549,818 | 17,617,578 | 31,231,133 | 17,350,278 |
| all pools | with the fallback rows | equal, every failed call at one | 3,698,925 | 3,784,857 | 4,355,940 | 3,336,940 | 4,404,872 | 4,805,072 | 4,137,521 |
| all pools | with the fallback rows | failed calls behind it | 354 | 421 | 479 | 306 | 477 | 306 | 427 |
| all pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | fits with unknown work behind it | 350 | 417 | 475 | 302 | 473 | 302 | 423 |
| all pools | without the fallback rows | cheap | 2,260,626 | 2,361,192 | 2,549,910 | 1,936,934 | 2,622,387 | 2,076,407 | 2,508,189 |
| all pools | without the fallback rows | equal | 3,185,549 | 3,286,115 | 3,474,833 | 2,861,857 | 3,547,310 | 4,256,582 | 3,433,112 |
| all pools | without the fallback rows | dear | 12,434,778 | 12,535,344 | 12,724,062 | 12,111,086 | 12,796,538 | 26,058,335 | 12,682,340 |
| all pools | without the fallback rows | equal, every failed call at one | 3,185,874 | 3,286,510 | 3,475,236 | 2,862,145 | 3,547,719 | 4,256,870 | 3,433,510 |
| all pools | without the fallback rows | failed calls behind it | 325 | 395 | 403 | 288 | 409 | 288 | 398 |
| all pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | fits with unknown work behind it | 321 | 391 | 399 | 284 | 405 | 284 | 394 |
| trusted pools | with the fallback rows | cheap | 1,293,487 | 1,298,056 | 1,209,964 | 1,064,959 | 1,248,518 | 1,145,706 | 1,338,975 |
| trusted pools | with the fallback rows | equal | 1,491,685 | 1,496,254 | 1,408,162 | 1,263,157 | 1,446,716 | 2,070,629 | 1,537,173 |
| trusted pools | with the fallback rows | dear | 3,473,662 | 3,478,231 | 3,390,139 | 3,245,134 | 3,428,693 | 11,319,858 | 3,519,150 |
| trusted pools | with the fallback rows | equal, every failed call at one | 1,491,825 | 1,496,397 | 1,408,291 | 1,263,271 | 1,446,852 | 2,070,743 | 1,537,316 |
| trusted pools | with the fallback rows | failed calls behind it | 140 | 143 | 129 | 114 | 136 | 114 | 143 |
| trusted pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | fits with unknown work behind it | 140 | 143 | 129 | 114 | 136 | 114 | 143 |
| trusted pools | without the fallback rows | cheap | 1,293,487 | 1,298,056 | 1,209,964 | 1,064,959 | 1,248,518 | 1,145,706 | 1,338,975 |
| trusted pools | without the fallback rows | equal | 1,491,685 | 1,496,254 | 1,408,162 | 1,263,157 | 1,446,716 | 2,070,629 | 1,537,173 |
| trusted pools | without the fallback rows | dear | 3,473,662 | 3,478,231 | 3,390,139 | 3,245,134 | 3,428,693 | 11,319,858 | 3,519,150 |
| trusted pools | without the fallback rows | equal, every failed call at one | 1,491,825 | 1,496,397 | 1,408,291 | 1,263,271 | 1,446,852 | 2,070,743 | 1,537,316 |
| trusted pools | without the fallback rows | failed calls behind it | 140 | 143 | 129 | 114 | 136 | 114 | 143 |
| trusted pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | fits with unknown work behind it | 140 | 143 | 129 | 114 | 136 | 114 | 143 |

## The middle group at 10 starts, right answers of E2's labels

| Pools | Rows | Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | measure more | 15 | 12 | 6 | 4 | 0 | 0 | 0 | 15 | 3 |
| all pools | with the fallback rows | all others | 65 | 52 | 65 | 65 | 36 | 65 | 37 | 0 | 65 |
| all pools | with the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| all pools | without the fallback rows | measure more | 12 | 10 | 3 | 3 | 0 | 0 | 0 | 12 | 0 |
| all pools | without the fallback rows | all others | 64 | 52 | 64 | 64 | 36 | 64 | 36 | 0 | 64 |
| all pools | without the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| trusted pools | with the fallback rows | measure more | 8 | 7 | 3 | 1 | 0 | 0 | 0 | 8 | 2 |
| trusted pools | with the fallback rows | all others | 50 | 40 | 50 | 50 | 28 | 50 | 24 | 0 | 50 |
| trusted pools | with the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| trusted pools | without the fallback rows | measure more | 6 | 5 | 1 | 1 | 0 | 0 | 0 | 6 | 0 |
| trusted pools | without the fallback rows | all others | 50 | 40 | 50 | 50 | 28 | 50 | 24 | 0 | 50 |
| trusted pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## 4. The rule at 10 starts, right answers of the weighted reference

| Pools | Rows | Group | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | compute more | 185 | 183 | 185 | 122 | 173 | 185 | 0 | 185 |
| all pools | with the fallback rows | stop | 62 | 54 | 58 | 20 | 56 | 0 | 0 | 61 |
| all pools | without the fallback rows | compute more | 182 | 180 | 182 | 122 | 170 | 182 | 0 | 182 |
| all pools | without the fallback rows | stop | 61 | 54 | 57 | 19 | 55 | 0 | 0 | 61 |
| trusted pools | with the fallback rows | compute more | 76 | 75 | 76 | 60 | 67 | 76 | 0 | 76 |
| trusted pools | with the fallback rows | stop | 53 | 50 | 52 | 19 | 51 | 0 | 0 | 52 |
| trusted pools | without the fallback rows | compute more | 76 | 75 | 76 | 60 | 67 | 76 | 0 | 76 |
| trusted pools | without the fallback rows | stop | 52 | 50 | 51 | 18 | 50 | 0 | 0 | 52 |

## Costs at 10 starts, right answers of the weighted reference, pass-line cases

| Pools | Rows | Price | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | cheap | 2,161,466 | 2,078,367 | 2,226,704 | 2,033,331 | 2,178,053 | 2,165,463 | 2,145,107 |
| all pools | with the fallback rows | equal | 2,557,861 | 2,210,499 | 2,226,704 | 2,561,859 | 2,178,053 | 3,883,177 | 2,145,107 |
| all pools | with the fallback rows | dear | 6,521,816 | 3,531,818 | 2,226,704 | 7,847,132 | 2,178,053 | 21,060,316 | 2,145,107 |
| all pools | with the fallback rows | equal, every failed call at one | 2,558,186 | 2,210,823 | 2,227,039 | 2,562,170 | 2,178,376 | 3,883,488 | 2,145,432 |
| all pools | with the fallback rows | failed calls behind it | 325 | 324 | 335 | 311 | 323 | 311 | 325 |
| all pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | fits with unknown work behind it | 321 | 320 | 331 | 307 | 319 | 307 | 321 |
| all pools | without the fallback rows | cheap | 2,161,466 | 2,078,367 | 2,226,704 | 2,033,331 | 2,178,053 | 2,165,463 | 2,145,107 |
| all pools | without the fallback rows | equal | 2,557,861 | 2,210,499 | 2,226,704 | 2,561,859 | 2,178,053 | 3,883,177 | 2,145,107 |
| all pools | without the fallback rows | dear | 6,521,816 | 3,531,818 | 2,226,704 | 7,847,132 | 2,178,053 | 21,060,316 | 2,145,107 |
| all pools | without the fallback rows | equal, every failed call at one | 2,558,186 | 2,210,823 | 2,227,039 | 2,562,170 | 2,178,376 | 3,883,488 | 2,145,432 |
| all pools | without the fallback rows | failed calls behind it | 325 | 324 | 335 | 311 | 323 | 311 | 325 |
| all pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | fits with unknown work behind it | 321 | 320 | 331 | 307 | 319 | 307 | 321 |
| trusted pools | with the fallback rows | cheap | 1,309,384 | 1,276,034 | 1,276,034 | 1,248,518 | 1,226,496 | 1,329,265 | 1,316,953 |
| trusted pools | with the fallback rows | equal | 1,375,450 | 1,276,034 | 1,276,034 | 1,446,716 | 1,226,496 | 2,254,188 | 1,316,953 |
| trusted pools | with the fallback rows | dear | 2,036,109 | 1,276,034 | 1,276,034 | 3,428,693 | 1,226,496 | 11,503,416 | 1,316,953 |
| trusted pools | with the fallback rows | equal, every failed call at one | 1,375,593 | 1,276,177 | 1,276,177 | 1,446,852 | 1,226,632 | 2,254,324 | 1,317,096 |
| trusted pools | with the fallback rows | failed calls behind it | 143 | 143 | 143 | 136 | 136 | 136 | 143 |
| trusted pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | fits with unknown work behind it | 143 | 143 | 143 | 136 | 136 | 136 | 143 |
| trusted pools | without the fallback rows | cheap | 1,309,384 | 1,276,034 | 1,276,034 | 1,248,518 | 1,226,496 | 1,329,265 | 1,316,953 |
| trusted pools | without the fallback rows | equal | 1,375,450 | 1,276,034 | 1,276,034 | 1,446,716 | 1,226,496 | 2,254,188 | 1,316,953 |
| trusted pools | without the fallback rows | dear | 2,036,109 | 1,276,034 | 1,276,034 | 3,428,693 | 1,226,496 | 11,503,416 | 1,316,953 |
| trusted pools | without the fallback rows | equal, every failed call at one | 1,375,593 | 1,276,177 | 1,276,177 | 1,446,852 | 1,226,632 | 2,254,324 | 1,317,096 |
| trusted pools | without the fallback rows | failed calls behind it | 143 | 143 | 143 | 136 | 136 | 136 | 143 |
| trusted pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | fits with unknown work behind it | 143 | 143 | 143 | 136 | 136 | 136 | 143 |

## The middle group at 10 starts, right answers of the weighted reference

| Pools | Rows | Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | all others | 75 | 60 | 72 | 73 | 39 | 75 | 39 | 0 | 74 |
| all pools | with the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| all pools | without the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | all others | 73 | 59 | 71 | 71 | 38 | 73 | 38 | 0 | 73 |
| all pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| trusted pools | with the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | all others | 56 | 45 | 54 | 55 | 30 | 56 | 25 | 0 | 55 |
| trusted pools | with the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| trusted pools | without the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | all others | 55 | 44 | 54 | 54 | 29 | 55 | 25 | 0 | 55 |
| trusted pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

At 10 starts: 152 on weights, 106 on empty pool: E2's answer, 13 on partial pool: E2's answer. Pools: 133 trusted, 25 not trusted, 7 without a candidate, 106 empty (in no trusted table). The weighted reference leaves out 24 partial label pools; 103 empty ones keep E2's answer.

Against E2's rule 17 answers change. On one common set of 123 rows that rest on weights under all three densities: size-sensitive density: 0 change; simulation density: 0 change; twice the resolution: 0 change. Left out: 13 fallback, 106 empty, 29 unsupported.

## 4. The rule at 20 starts, right answers of E2's labels

| Pools | Rows | Group | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | Ambiguous | 20 | 18 | 14 | 1 | 20 | 0 | 20 | 8 |
| all pools | with the fallback rows | Default not valid | 12 | 12 | 12 | 10 | 12 | 12 | 0 | 12 |
| all pools | with the fallback rows | Default failed, area agrees | 15 | 15 | 15 | 10 | 15 | 15 | 0 | 15 |
| all pools | with the fallback rows | Few and unique | 10 | 9 | 9 | 5 | 0 | 8 | 0 | 10 |
| all pools | with the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| all pools | with the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| all pools | with the fallback rows | Middle and ambiguous | 15 | 8 | 7 | 0 | 0 | 0 | 15 | 5 |
| all pools | with the fallback rows | Middle and stuck | 16 | 16 | 16 | 10 | 16 | 16 | 0 | 16 |
| all pools | with the fallback rows | Middle and unique | 49 | 49 | 49 | 31 | 49 | 21 | 0 | 49 |
| all pools | with the fallback rows | Missed | 24 | 24 | 24 | 22 | 24 | 24 | 0 | 24 |
| all pools | with the fallback rows | Stuck everywhere | 87 | 87 | 87 | 41 | 87 | 87 | 0 | 87 |
| all pools | without the fallback rows | Ambiguous | 12 | 10 | 6 | 1 | 12 | 0 | 12 | 0 |
| all pools | without the fallback rows | Default not valid | 12 | 12 | 12 | 10 | 12 | 12 | 0 | 12 |
| all pools | without the fallback rows | Default failed, area agrees | 15 | 15 | 15 | 10 | 15 | 15 | 0 | 15 |
| all pools | without the fallback rows | Few and unique | 10 | 9 | 9 | 5 | 0 | 8 | 0 | 10 |
| all pools | without the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| all pools | without the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| all pools | without the fallback rows | Middle and ambiguous | 10 | 3 | 3 | 0 | 0 | 0 | 10 | 0 |
| all pools | without the fallback rows | Middle and stuck | 15 | 15 | 15 | 10 | 15 | 15 | 0 | 15 |
| all pools | without the fallback rows | Middle and unique | 49 | 49 | 49 | 31 | 49 | 21 | 0 | 49 |
| all pools | without the fallback rows | Missed | 23 | 23 | 23 | 21 | 23 | 23 | 0 | 23 |
| all pools | without the fallback rows | Stuck everywhere | 85 | 85 | 85 | 41 | 85 | 85 | 0 | 85 |
| trusted pools | with the fallback rows | Ambiguous | 3 | 1 | 0 | 0 | 3 | 0 | 3 | 0 |
| trusted pools | with the fallback rows | Default not valid | 11 | 11 | 11 | 10 | 11 | 11 | 0 | 11 |
| trusted pools | with the fallback rows | Default failed, area agrees | 7 | 7 | 7 | 5 | 7 | 7 | 0 | 7 |
| trusted pools | with the fallback rows | Few and unique | 8 | 8 | 8 | 4 | 0 | 6 | 0 | 8 |
| trusted pools | with the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| trusted pools | with the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| trusted pools | with the fallback rows | Middle and ambiguous | 8 | 4 | 3 | 0 | 0 | 0 | 8 | 3 |
| trusted pools | with the fallback rows | Middle and stuck | 7 | 7 | 7 | 5 | 7 | 7 | 0 | 7 |
| trusted pools | with the fallback rows | Middle and unique | 45 | 45 | 45 | 28 | 45 | 19 | 0 | 45 |
| trusted pools | with the fallback rows | Missed | 17 | 17 | 17 | 15 | 17 | 17 | 0 | 17 |
| trusted pools | with the fallback rows | Stuck everywhere | 11 | 11 | 11 | 4 | 11 | 11 | 0 | 11 |
| trusted pools | without the fallback rows | Ambiguous | 3 | 1 | 0 | 0 | 3 | 0 | 3 | 0 |
| trusted pools | without the fallback rows | Default not valid | 11 | 11 | 11 | 10 | 11 | 11 | 0 | 11 |
| trusted pools | without the fallback rows | Default failed, area agrees | 7 | 7 | 7 | 5 | 7 | 7 | 0 | 7 |
| trusted pools | without the fallback rows | Few and unique | 8 | 8 | 8 | 4 | 0 | 6 | 0 | 8 |
| trusted pools | without the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| trusted pools | without the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| trusted pools | without the fallback rows | Middle and ambiguous | 5 | 1 | 1 | 0 | 0 | 0 | 5 | 0 |
| trusted pools | without the fallback rows | Middle and stuck | 7 | 7 | 7 | 5 | 7 | 7 | 0 | 7 |
| trusted pools | without the fallback rows | Middle and unique | 45 | 45 | 45 | 28 | 45 | 19 | 0 | 45 |
| trusted pools | without the fallback rows | Missed | 17 | 17 | 17 | 15 | 17 | 17 | 0 | 17 |
| trusted pools | without the fallback rows | Stuck everywhere | 11 | 11 | 11 | 4 | 11 | 11 | 0 | 11 |

## Costs at 20 starts, right answers of E2's labels, pass-line cases

| Pools | Rows | Price | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | cheap | 2,532,220 | 2,528,114 | 3,191,826 | 2,015,316 | 3,083,076 | 2,162,129 | 3,090,851 |
| all pools | with the fallback rows | equal | 3,853,538 | 3,849,432 | 4,513,144 | 3,336,634 | 4,404,394 | 4,804,766 | 4,412,170 |
| all pools | with the fallback rows | dear | 17,066,722 | 17,062,616 | 17,726,328 | 16,549,818 | 17,617,578 | 31,231,133 | 17,625,353 |
| all pools | with the fallback rows | equal, every failed call at one | 3,853,919 | 3,849,873 | 4,513,656 | 3,336,940 | 4,404,872 | 4,805,072 | 4,412,622 |
| all pools | with the fallback rows | failed calls behind it | 381 | 441 | 512 | 306 | 477 | 306 | 453 |
| all pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | fits with unknown work behind it | 375 | 435 | 506 | 302 | 473 | 302 | 447 |
| all pools | without the fallback rows | cheap | 2,365,005 | 2,377,928 | 2,540,220 | 1,922,253 | 2,488,593 | 2,061,725 | 2,581,401 |
| all pools | without the fallback rows | equal | 3,157,796 | 3,170,719 | 3,333,011 | 2,715,044 | 3,281,384 | 4,109,769 | 3,374,192 |
| all pools | without the fallback rows | dear | 11,085,706 | 11,098,629 | 11,260,921 | 10,642,954 | 11,209,294 | 24,590,203 | 11,302,102 |
| all pools | without the fallback rows | equal, every failed call at one | 3,158,142 | 3,171,128 | 3,333,431 | 2,715,332 | 3,281,783 | 4,110,057 | 3,374,610 |
| all pools | without the fallback rows | failed calls behind it | 346 | 409 | 420 | 288 | 399 | 288 | 418 |
| all pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | fits with unknown work behind it | 340 | 403 | 414 | 284 | 395 | 284 | 412 |
| trusted pools | with the fallback rows | cheap | 1,580,629 | 1,579,104 | 1,491,012 | 1,263,843 | 1,447,402 | 1,359,272 | 1,632,652 |
| trusted pools | with the fallback rows | equal | 1,778,827 | 1,777,302 | 1,689,210 | 1,462,041 | 1,645,600 | 2,416,326 | 1,830,850 |
| trusted pools | with the fallback rows | dear | 3,760,804 | 3,759,279 | 3,671,187 | 3,444,018 | 3,627,577 | 12,986,873 | 3,812,827 |
| trusted pools | with the fallback rows | equal, every failed call at one | 1,778,982 | 1,777,460 | 1,689,354 | 1,462,165 | 1,645,746 | 2,416,450 | 1,831,008 |
| trusted pools | with the fallback rows | failed calls behind it | 155 | 158 | 144 | 124 | 146 | 124 | 158 |
| trusted pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | fits with unknown work behind it | 155 | 158 | 144 | 124 | 146 | 124 | 158 |
| trusted pools | without the fallback rows | cheap | 1,580,629 | 1,579,104 | 1,491,012 | 1,263,843 | 1,447,402 | 1,359,272 | 1,632,652 |
| trusted pools | without the fallback rows | equal | 1,778,827 | 1,777,302 | 1,689,210 | 1,462,041 | 1,645,600 | 2,416,326 | 1,830,850 |
| trusted pools | without the fallback rows | dear | 3,760,804 | 3,759,279 | 3,671,187 | 3,444,018 | 3,627,577 | 12,986,873 | 3,812,827 |
| trusted pools | without the fallback rows | equal, every failed call at one | 1,778,982 | 1,777,460 | 1,689,354 | 1,462,165 | 1,645,746 | 2,416,450 | 1,831,008 |
| trusted pools | without the fallback rows | failed calls behind it | 155 | 158 | 144 | 124 | 146 | 124 | 158 |
| trusted pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | fits with unknown work behind it | 155 | 158 | 144 | 124 | 146 | 124 | 158 |

## The middle group at 20 starts, right answers of E2's labels

| Pools | Rows | Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | measure more | 15 | 12 | 8 | 7 | 0 | 0 | 0 | 15 | 5 |
| all pools | with the fallback rows | all others | 65 | 52 | 65 | 65 | 41 | 65 | 37 | 0 | 65 |
| all pools | with the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| all pools | without the fallback rows | measure more | 10 | 8 | 3 | 3 | 0 | 0 | 0 | 10 | 0 |
| all pools | without the fallback rows | all others | 64 | 52 | 64 | 64 | 41 | 64 | 36 | 0 | 64 |
| all pools | without the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| trusted pools | with the fallback rows | measure more | 8 | 7 | 4 | 3 | 0 | 0 | 0 | 8 | 3 |
| trusted pools | with the fallback rows | all others | 52 | 42 | 52 | 52 | 33 | 52 | 26 | 0 | 52 |
| trusted pools | with the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| trusted pools | without the fallback rows | measure more | 5 | 4 | 1 | 1 | 0 | 0 | 0 | 5 | 0 |
| trusted pools | without the fallback rows | all others | 52 | 42 | 52 | 52 | 33 | 52 | 26 | 0 | 52 |
| trusted pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## 4. The rule at 20 starts, right answers of the weighted reference

| Pools | Rows | Group | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | compute more | 185 | 182 | 183 | 117 | 173 | 185 | 0 | 185 |
| all pools | with the fallback rows | stop | 62 | 54 | 57 | 29 | 56 | 0 | 0 | 60 |
| all pools | without the fallback rows | compute more | 182 | 179 | 180 | 117 | 170 | 182 | 0 | 182 |
| all pools | without the fallback rows | stop | 60 | 54 | 56 | 28 | 55 | 0 | 0 | 60 |
| trusted pools | with the fallback rows | compute more | 83 | 82 | 83 | 61 | 74 | 83 | 0 | 83 |
| trusted pools | with the fallback rows | stop | 53 | 50 | 52 | 26 | 51 | 0 | 0 | 52 |
| trusted pools | without the fallback rows | compute more | 83 | 82 | 83 | 61 | 74 | 83 | 0 | 83 |
| trusted pools | without the fallback rows | stop | 52 | 50 | 51 | 25 | 50 | 0 | 0 | 52 |

## Costs at 20 starts, right answers of the weighted reference, pass-line cases

| Pools | Rows | Price | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | cheap | 2,272,703 | 2,203,757 | 2,297,882 | 2,033,331 | 2,178,053 | 2,165,463 | 2,277,190 |
| all pools | with the fallback rows | equal | 2,669,098 | 2,468,020 | 2,363,948 | 2,561,859 | 2,178,053 | 3,883,177 | 2,343,256 |
| all pools | with the fallback rows | dear | 6,633,054 | 5,110,657 | 3,024,607 | 7,847,132 | 2,178,053 | 21,060,316 | 3,003,915 |
| all pools | with the fallback rows | equal, every failed call at one | 2,669,440 | 2,468,362 | 2,364,299 | 2,562,170 | 2,178,376 | 3,883,488 | 2,343,598 |
| all pools | with the fallback rows | failed calls behind it | 342 | 342 | 351 | 311 | 323 | 311 | 342 |
| all pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | fits with unknown work behind it | 338 | 338 | 347 | 307 | 319 | 307 | 338 |
| all pools | without the fallback rows | cheap | 2,258,329 | 2,190,485 | 2,213,940 | 2,025,991 | 2,100,042 | 2,158,122 | 2,255,896 |
| all pools | without the fallback rows | equal | 2,588,659 | 2,388,683 | 2,280,006 | 2,488,452 | 2,100,042 | 3,809,770 | 2,255,896 |
| all pools | without the fallback rows | dear | 5,891,955 | 4,370,660 | 2,940,665 | 7,113,066 | 2,100,042 | 20,326,250 | 2,255,896 |
| all pools | without the fallback rows | equal, every failed call at one | 2,589,000 | 2,389,024 | 2,280,347 | 2,488,763 | 2,100,356 | 3,810,081 | 2,256,237 |
| all pools | without the fallback rows | failed calls behind it | 341 | 341 | 341 | 311 | 314 | 311 | 341 |
| all pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | fits with unknown work behind it | 337 | 337 | 337 | 307 | 310 | 307 | 337 |
| trusted pools | with the fallback rows | cheap | 1,596,526 | 1,557,082 | 1,557,082 | 1,447,402 | 1,425,380 | 1,542,831 | 1,610,630 |
| trusted pools | with the fallback rows | equal | 1,662,592 | 1,557,082 | 1,557,082 | 1,645,600 | 1,425,380 | 2,599,885 | 1,610,630 |
| trusted pools | with the fallback rows | dear | 2,323,251 | 1,557,082 | 1,557,082 | 3,627,577 | 1,425,380 | 13,170,432 | 1,610,630 |
| trusted pools | with the fallback rows | equal, every failed call at one | 1,662,750 | 1,557,240 | 1,557,240 | 1,645,746 | 1,425,526 | 2,600,031 | 1,610,788 |
| trusted pools | with the fallback rows | failed calls behind it | 158 | 158 | 158 | 146 | 146 | 146 | 158 |
| trusted pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | fits with unknown work behind it | 158 | 158 | 158 | 146 | 146 | 146 | 158 |
| trusted pools | without the fallback rows | cheap | 1,596,526 | 1,557,082 | 1,557,082 | 1,447,402 | 1,425,380 | 1,542,831 | 1,610,630 |
| trusted pools | without the fallback rows | equal | 1,662,592 | 1,557,082 | 1,557,082 | 1,645,600 | 1,425,380 | 2,599,885 | 1,610,630 |
| trusted pools | without the fallback rows | dear | 2,323,251 | 1,557,082 | 1,557,082 | 3,627,577 | 1,425,380 | 13,170,432 | 1,610,630 |
| trusted pools | without the fallback rows | equal, every failed call at one | 1,662,750 | 1,557,240 | 1,557,240 | 1,645,746 | 1,425,526 | 2,600,031 | 1,610,788 |
| trusted pools | without the fallback rows | failed calls behind it | 158 | 158 | 158 | 146 | 146 | 146 | 158 |
| trusted pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | fits with unknown work behind it | 158 | 158 | 158 | 146 | 146 | 146 | 158 |

## The middle group at 20 starts, right answers of the weighted reference

| Pools | Rows | Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | all others | 75 | 60 | 72 | 73 | 44 | 75 | 39 | 0 | 74 |
| all pools | with the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| all pools | without the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | all others | 73 | 59 | 71 | 71 | 43 | 73 | 38 | 0 | 73 |
| all pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| trusted pools | with the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | all others | 58 | 47 | 56 | 57 | 35 | 58 | 27 | 0 | 57 |
| trusted pools | with the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| trusted pools | without the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | all others | 57 | 46 | 56 | 56 | 34 | 57 | 27 | 0 | 57 |
| trusted pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

At 20 starts: 155 on weights, 99 on empty pool: E2's answer, 17 on partial pool: E2's answer. Pools: 140 trusted, 25 not trusted, 7 without a candidate, 99 empty (in no trusted table). The weighted reference leaves out 24 partial label pools; 103 empty ones keep E2's answer.

Against E2's rule 16 answers change. On one common set of 124 rows that rest on weights under all three densities: size-sensitive density: 0 change; simulation density: 0 change; twice the resolution: 0 change. Left out: 17 fallback, 99 empty, 31 unsupported.

## 4. The rule at 40 starts, right answers of E2's labels

| Pools | Rows | Group | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | Ambiguous | 20 | 18 | 17 | 4 | 20 | 0 | 20 | 11 |
| all pools | with the fallback rows | Default not valid | 12 | 12 | 12 | 11 | 12 | 12 | 0 | 12 |
| all pools | with the fallback rows | Default failed, area agrees | 15 | 15 | 15 | 11 | 15 | 15 | 0 | 15 |
| all pools | with the fallback rows | Few and unique | 10 | 8 | 9 | 2 | 0 | 8 | 0 | 10 |
| all pools | with the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| all pools | with the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| all pools | with the fallback rows | Middle and ambiguous | 15 | 8 | 7 | 0 | 0 | 0 | 15 | 5 |
| all pools | with the fallback rows | Middle and stuck | 16 | 16 | 16 | 9 | 16 | 16 | 0 | 16 |
| all pools | with the fallback rows | Middle and unique | 49 | 49 | 49 | 30 | 49 | 21 | 0 | 49 |
| all pools | with the fallback rows | Missed | 24 | 23 | 24 | 22 | 24 | 24 | 0 | 24 |
| all pools | with the fallback rows | Stuck everywhere | 87 | 87 | 87 | 42 | 87 | 87 | 0 | 87 |
| all pools | without the fallback rows | Ambiguous | 9 | 7 | 6 | 3 | 9 | 0 | 9 | 0 |
| all pools | without the fallback rows | Default not valid | 12 | 12 | 12 | 11 | 12 | 12 | 0 | 12 |
| all pools | without the fallback rows | Default failed, area agrees | 14 | 14 | 14 | 11 | 14 | 14 | 0 | 14 |
| all pools | without the fallback rows | Few and unique | 10 | 8 | 9 | 2 | 0 | 8 | 0 | 10 |
| all pools | without the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| all pools | without the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| all pools | without the fallback rows | Middle and ambiguous | 9 | 3 | 2 | 0 | 0 | 0 | 9 | 0 |
| all pools | without the fallback rows | Middle and stuck | 15 | 15 | 15 | 9 | 15 | 15 | 0 | 15 |
| all pools | without the fallback rows | Middle and unique | 49 | 49 | 49 | 30 | 49 | 21 | 0 | 49 |
| all pools | without the fallback rows | Missed | 22 | 21 | 22 | 20 | 22 | 22 | 0 | 22 |
| all pools | without the fallback rows | Stuck everywhere | 85 | 85 | 85 | 41 | 85 | 85 | 0 | 85 |
| trusted pools | with the fallback rows | Ambiguous | 3 | 1 | 1 | 1 | 3 | 0 | 3 | 0 |
| trusted pools | with the fallback rows | Default not valid | 12 | 12 | 12 | 11 | 12 | 12 | 0 | 12 |
| trusted pools | with the fallback rows | Default failed, area agrees | 9 | 9 | 9 | 8 | 9 | 9 | 0 | 9 |
| trusted pools | with the fallback rows | Few and unique | 8 | 7 | 8 | 2 | 0 | 6 | 0 | 8 |
| trusted pools | with the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| trusted pools | with the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| trusted pools | with the fallback rows | Middle and ambiguous | 9 | 4 | 3 | 0 | 0 | 0 | 9 | 2 |
| trusted pools | with the fallback rows | Middle and stuck | 6 | 6 | 6 | 4 | 6 | 6 | 0 | 6 |
| trusted pools | with the fallback rows | Middle and unique | 46 | 46 | 46 | 28 | 46 | 20 | 0 | 46 |
| trusted pools | with the fallback rows | Missed | 18 | 17 | 18 | 16 | 18 | 18 | 0 | 18 |
| trusted pools | with the fallback rows | Stuck everywhere | 11 | 11 | 11 | 6 | 11 | 11 | 0 | 11 |
| trusted pools | without the fallback rows | Ambiguous | 3 | 1 | 1 | 1 | 3 | 0 | 3 | 0 |
| trusted pools | without the fallback rows | Default not valid | 12 | 12 | 12 | 11 | 12 | 12 | 0 | 12 |
| trusted pools | without the fallback rows | Default failed, area agrees | 9 | 9 | 9 | 8 | 9 | 9 | 0 | 9 |
| trusted pools | without the fallback rows | Few and unique | 8 | 7 | 8 | 2 | 0 | 6 | 0 | 8 |
| trusted pools | without the fallback rows | Found (control) | 20 | 19 | 20 | 12 | 20 | 0 | 0 | 20 |
| trusted pools | without the fallback rows | Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 0 | 3 | 0 |
| trusted pools | without the fallback rows | Middle and ambiguous | 6 | 2 | 1 | 0 | 0 | 0 | 6 | 0 |
| trusted pools | without the fallback rows | Middle and stuck | 6 | 6 | 6 | 4 | 6 | 6 | 0 | 6 |
| trusted pools | without the fallback rows | Middle and unique | 46 | 46 | 46 | 28 | 46 | 20 | 0 | 46 |
| trusted pools | without the fallback rows | Missed | 18 | 17 | 18 | 16 | 18 | 18 | 0 | 18 |
| trusted pools | without the fallback rows | Stuck everywhere | 11 | 11 | 11 | 6 | 11 | 11 | 0 | 11 |

## Costs at 40 starts, right answers of E2's labels, pass-line cases

| Pools | Rows | Price | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | cheap | 2,833,213 | 2,744,860 | 3,384,972 | 2,015,316 | 3,083,076 | 2,162,129 | 3,656,370 |
| all pools | with the fallback rows | equal | 4,220,597 | 4,066,178 | 4,706,290 | 3,336,634 | 4,404,394 | 4,804,766 | 4,977,689 |
| all pools | with the fallback rows | dear | 18,094,440 | 17,279,362 | 17,919,474 | 16,549,818 | 17,617,578 | 31,231,133 | 18,190,872 |
| all pools | with the fallback rows | equal, every failed call at one | 4,221,024 | 4,066,601 | 4,706,840 | 3,336,940 | 4,404,872 | 4,805,072 | 4,978,214 |
| all pools | with the fallback rows | failed calls behind it | 427 | 423 | 550 | 306 | 477 | 306 | 525 |
| all pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | fits with unknown work behind it | 421 | 417 | 544 | 302 | 473 | 302 | 492 |
| all pools | without the fallback rows | cheap | 2,459,654 | 2,396,093 | 2,470,314 | 1,817,346 | 2,256,231 | 1,949,478 | 2,633,270 |
| all pools | without the fallback rows | equal | 3,120,313 | 2,990,686 | 3,064,907 | 2,411,939 | 2,850,824 | 3,733,258 | 3,227,863 |
| all pools | without the fallback rows | dear | 9,726,904 | 8,936,619 | 9,010,840 | 8,357,872 | 8,796,757 | 21,571,055 | 9,173,796 |
| all pools | without the fallback rows | equal, every failed call at one | 3,120,693 | 2,991,065 | 3,065,344 | 2,412,222 | 2,851,208 | 3,733,541 | 3,228,313 |
| all pools | without the fallback rows | failed calls behind it | 380 | 379 | 437 | 283 | 384 | 283 | 450 |
| all pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | fits with unknown work behind it | 374 | 373 | 431 | 279 | 380 | 279 | 444 |
| trusted pools | with the fallback rows | cheap | 1,872,038 | 1,831,112 | 1,773,598 | 1,381,867 | 1,565,426 | 1,484,636 | 1,926,810 |
| trusted pools | with the fallback rows | equal | 2,136,301 | 2,029,310 | 1,971,796 | 1,580,065 | 1,763,624 | 2,607,757 | 2,125,008 |
| trusted pools | with the fallback rows | dear | 4,778,938 | 4,011,287 | 3,953,773 | 3,562,042 | 3,745,601 | 13,838,963 | 4,106,985 |
| trusted pools | with the fallback rows | equal, every failed call at one | 2,136,530 | 2,029,539 | 1,972,014 | 1,580,238 | 1,763,819 | 2,607,930 | 2,125,240 |
| trusted pools | with the fallback rows | failed calls behind it | 229 | 229 | 218 | 173 | 195 | 173 | 232 |
| trusted pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | fits with unknown work behind it | 227 | 227 | 216 | 171 | 193 | 171 | 230 |
| trusted pools | without the fallback rows | cheap | 1,872,038 | 1,831,112 | 1,773,598 | 1,381,867 | 1,565,426 | 1,484,636 | 1,926,810 |
| trusted pools | without the fallback rows | equal | 2,136,301 | 2,029,310 | 1,971,796 | 1,580,065 | 1,763,624 | 2,607,757 | 2,125,008 |
| trusted pools | without the fallback rows | dear | 4,778,938 | 4,011,287 | 3,953,773 | 3,562,042 | 3,745,601 | 13,838,963 | 4,106,985 |
| trusted pools | without the fallback rows | equal, every failed call at one | 2,136,530 | 2,029,539 | 1,972,014 | 1,580,238 | 1,763,819 | 2,607,930 | 2,125,240 |
| trusted pools | without the fallback rows | failed calls behind it | 229 | 229 | 218 | 173 | 195 | 173 | 232 |
| trusted pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | fits with unknown work behind it | 227 | 227 | 216 | 171 | 193 | 171 | 230 |

## The middle group at 40 starts, right answers of E2's labels

| Pools | Rows | Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | measure more | 15 | 12 | 8 | 7 | 0 | 0 | 0 | 15 | 5 |
| all pools | with the fallback rows | all others | 65 | 52 | 65 | 65 | 39 | 65 | 37 | 0 | 65 |
| all pools | with the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| all pools | without the fallback rows | measure more | 9 | 8 | 3 | 2 | 0 | 0 | 0 | 9 | 0 |
| all pools | without the fallback rows | all others | 64 | 52 | 64 | 64 | 39 | 64 | 36 | 0 | 64 |
| all pools | without the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| trusted pools | with the fallback rows | measure more | 9 | 8 | 4 | 3 | 0 | 0 | 0 | 9 | 2 |
| trusted pools | with the fallback rows | all others | 52 | 42 | 52 | 52 | 32 | 52 | 26 | 0 | 52 |
| trusted pools | with the fallback rows | reading |  |  | fails | fails | fails | fails | fails | fails | fails |
| trusted pools | without the fallback rows | measure more | 6 | 5 | 2 | 1 | 0 | 0 | 0 | 6 | 0 |
| trusted pools | without the fallback rows | all others | 52 | 42 | 52 | 52 | 32 | 52 | 26 | 0 | 52 |
| trusted pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

## 4. The rule at 40 starts, right answers of the weighted reference

| Pools | Rows | Group | Cases | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | compute more | 185 | 180 | 182 | 115 | 173 | 185 | 0 | 185 |
| all pools | with the fallback rows | stop | 62 | 54 | 56 | 29 | 56 | 0 | 0 | 60 |
| all pools | without the fallback rows | compute more | 181 | 176 | 178 | 113 | 169 | 181 | 0 | 181 |
| all pools | without the fallback rows | stop | 60 | 54 | 56 | 29 | 56 | 0 | 0 | 60 |
| trusted pools | with the fallback rows | compute more | 88 | 85 | 87 | 67 | 79 | 88 | 0 | 88 |
| trusted pools | with the fallback rows | stop | 53 | 50 | 52 | 27 | 51 | 0 | 0 | 53 |
| trusted pools | without the fallback rows | compute more | 87 | 84 | 86 | 66 | 78 | 87 | 0 | 87 |
| trusted pools | without the fallback rows | stop | 53 | 50 | 52 | 27 | 51 | 0 | 0 | 53 |

## Costs at 40 starts, right answers of the weighted reference, pass-line cases

| Pools | Rows | Price | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | cheap | 2,498,337 | 2,436,412 | 2,570,067 | 2,033,331 | 2,178,053 | 2,165,463 | 2,524,968 |
| all pools | with the fallback rows | equal | 2,960,798 | 2,832,807 | 2,702,199 | 2,561,859 | 2,178,053 | 3,883,177 | 2,657,100 |
| all pools | with the fallback rows | dear | 7,585,412 | 6,796,762 | 4,023,518 | 7,847,132 | 2,178,053 | 21,060,316 | 3,978,418 |
| all pools | with the fallback rows | equal, every failed call at one | 2,961,175 | 2,833,184 | 2,702,587 | 2,562,170 | 2,178,376 | 3,883,488 | 2,657,477 |
| all pools | with the fallback rows | failed calls behind it | 377 | 377 | 388 | 311 | 323 | 311 | 377 |
| all pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | fits with unknown work behind it | 373 | 373 | 384 | 307 | 319 | 307 | 373 |
| all pools | without the fallback rows | cheap | 2,460,069 | 2,401,565 | 2,433,754 | 2,018,650 | 2,061,906 | 2,150,782 | 2,470,771 |
| all pools | without the fallback rows | equal | 2,790,399 | 2,665,828 | 2,565,886 | 2,415,045 | 2,061,906 | 3,736,364 | 2,470,771 |
| all pools | without the fallback rows | dear | 6,093,695 | 5,308,465 | 3,887,204 | 6,379,000 | 2,061,906 | 19,592,184 | 2,470,771 |
| all pools | without the fallback rows | equal, every failed call at one | 2,790,773 | 2,666,202 | 2,566,262 | 2,415,356 | 2,062,220 | 3,736,675 | 2,471,145 |
| all pools | without the fallback rows | failed calls behind it | 374 | 374 | 376 | 311 | 314 | 311 | 374 |
| all pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | fits with unknown work behind it | 370 | 370 | 372 | 307 | 310 | 307 | 370 |
| trusted pools | with the fallback rows | cheap | 1,887,934 | 1,847,009 | 1,847,009 | 1,565,426 | 1,543,404 | 1,668,195 | 1,904,788 |
| trusted pools | with the fallback rows | equal | 2,020,066 | 1,913,075 | 1,913,075 | 1,763,624 | 1,543,404 | 2,791,316 | 1,904,788 |
| trusted pools | with the fallback rows | dear | 3,341,384 | 2,573,734 | 2,573,734 | 3,745,601 | 1,543,404 | 14,022,522 | 1,904,788 |
| trusted pools | with the fallback rows | equal, every failed call at one | 2,020,298 | 1,913,307 | 1,913,307 | 1,763,819 | 1,543,599 | 2,791,511 | 1,905,020 |
| trusted pools | with the fallback rows | failed calls behind it | 232 | 232 | 232 | 195 | 195 | 195 | 232 |
| trusted pools | with the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | fits with unknown work behind it | 230 | 230 | 230 | 193 | 193 | 193 | 230 |
| trusted pools | without the fallback rows | cheap | 1,887,934 | 1,847,009 | 1,847,009 | 1,565,426 | 1,543,404 | 1,668,195 | 1,904,788 |
| trusted pools | without the fallback rows | equal | 2,020,066 | 1,913,075 | 1,913,075 | 1,763,624 | 1,543,404 | 2,791,316 | 1,904,788 |
| trusted pools | without the fallback rows | dear | 3,341,384 | 2,573,734 | 2,573,734 | 3,745,601 | 1,543,404 | 14,022,522 | 1,904,788 |
| trusted pools | without the fallback rows | equal, every failed call at one | 2,020,298 | 1,913,307 | 1,913,307 | 1,763,819 | 1,543,599 | 2,791,511 | 1,905,020 |
| trusted pools | without the fallback rows | failed calls behind it | 232 | 232 | 232 | 195 | 195 | 195 | 232 |
| trusted pools | without the fallback rows | fits without counts behind it | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | fits with unknown work behind it | 230 | 230 | 230 | 193 | 193 | 193 | 230 |

## The middle group at 40 starts, right answers of the weighted reference

| Pools | Rows | Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | trace count | always compute | always measure | rule with weights |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all pools | with the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | with the fallback rows | all others | 75 | 60 | 72 | 73 | 44 | 75 | 39 | 0 | 75 |
| all pools | with the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| all pools | without the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all pools | without the fallback rows | all others | 73 | 59 | 70 | 71 | 43 | 73 | 37 | 0 | 73 |
| all pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| trusted pools | with the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | with the fallback rows | all others | 59 | 48 | 57 | 58 | 37 | 59 | 28 | 0 | 59 |
| trusted pools | with the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |
| trusted pools | without the fallback rows | measure more | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| trusted pools | without the fallback rows | all others | 58 | 47 | 56 | 57 | 36 | 58 | 27 | 0 | 58 |
| trusted pools | without the fallback rows | reading |  |  | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read | too few to read |

At 40 starts: 156 on weights, 92 on empty pool: E2's answer, 23 on partial pool: E2's answer. Pools: 145 trusted, 25 not trusted, 9 without a candidate, 92 empty (in no trusted table). The weighted reference leaves out 24 partial label pools; 103 empty ones keep E2's answer.

Against E2's rule 15 answers change. On one common set of 126 rows that rest on weights under all three densities: size-sensitive density: 0 change; simulation density: 0 change; twice the resolution: 0 change. Left out: 23 fallback, 92 empty, 30 unsupported.

## 5. Gaps in S

| Data | Gap and resolution | Pools | Ends | Above 3.84 | Above 15.51 | Negative | Highest |
|---|---|---|---|---|---|---|---|
| few | stored, fit | 30 | 4199 | 2653 | 79 | 0 | 23.5 |
| few | candidates, fit | 27 | 3699 | 0 | 0 | 0 | 1.75e-08 |
| few | across, fit | 27 | 3833 | 2212 | 93 | 347 | 25.8 |
| few | stored, fine | 30 | 4199 | 2652 | 80 | 0 | 23.5 |
| few | candidates, fine | 27 | 3699 | 0 | 0 | 0 | 1.75e-08 |
| few | across, fine | 27 | 3833 | 2213 | 93 | 347 | 25.8 |
| middle | stored, fit | 64 | 7070 | 3882 | 577 | 0 | 34.3 |
| middle | candidates, fit | 64 | 7022 | 0 | 0 | 0 | 1.33e-08 |
| middle | across, fit | 64 | 7070 | 4032 | 921 | 1021 | 33.4 |
| middle | stored, fine | 64 | 7070 | 3882 | 577 | 0 | 34.3 |
| middle | candidates, fine | 64 | 7022 | 0 | 0 | 0 | 1.33e-08 |
| middle | across, fine | 64 | 7070 | 4032 | 921 | 1021 | 33.4 |
| many | stored, fit | 74 | 5706 | 2211 | 872 | 0 | 43.5 |
| many | candidates, fit | 69 | 5521 | 0 | 0 | 0 | 1e-08 |
| many | across, fit | 69 | 5525 | 3414 | 1578 | 567 | 45.7 |
| many | stored, fine | 74 | 5706 | 2211 | 872 | 0 | 43.5 |
| many | candidates, fine | 69 | 5521 | 0 | 0 | 0 | 1e-08 |
| many | across, fine | 69 | 5525 | 3414 | 1578 | 567 | 45.7 |

Stored: a stored end against the lowest stored S. Candidates: a candidate against the lowest S among the candidates at that resolution. Across: a stored end against the first member of the best group, two spaces, so it can be negative.

## 6. Pairs found in A and in D

| Data | in A only | in D only | in both | in neither |
|---|---|---|---|---|
| few | 0 | 0 | 0 | 20 |
| middle | 0 | 0 | 0 | 15 |
| many | 0 | 0 | 0 | 3 |

D read every end in 18 cases; its row agrees in 9. 20 cases are sampled and never complete in D.
D is read under the flat density only: the other two are defined for the 7 numbers of family A.

Check C: 133 cases, outcomes candidate: 103, edge: 28, no minimum: 2; S lower by 0.0538 / 1.12 / 2.42 / 5.86 / 29.9 (103); area over A 0.9245 / 0.9950 / 0.9989 / 1.0011 / 1.0179 (103); width over A 0.977 / 1.03 / 1.1 / 1.24 / 4.13 (103).

## 7. The ends on which a label rests alone

| Case | End | Outcome of its refit | Group | Its weight | Pool | Trusted |
|---|---|---|---|---|---|---|
| 107 middle | start_0192 | candidate | start_0076 | 1 / 1 / 1 | complete | True |
| 108 middle | start_0174 | candidate | start_0089 | 1 / 1 / 1 | complete | True |
| 114 few | start_0182 | candidate | start_0026 | 1 / 1 / 1 | complete | True |
| 116 few | start_0090 | candidate | start_0103 | 1 / 1 / 1 | complete | True |
| 116 few | start_0187 | candidate | start_0103 | 1 / 1 / 1 | complete | True |
| 118 few | start_0109 | candidate | start_0042 | 1 / 1 / 1 | complete | True |
| 136 middle | start_0172 | candidate | start_0119 | 1 / 1 / 1 | complete | False |
| 148 middle | start_0000 | candidate | start_0000 | 1 / 1 / 1 | complete | False |
| 163 middle | start_0186 | candidate | start_0081 | 1 / 1 / - | complete | True |
| 168 middle | start_0193 | candidate | start_0062 | 1 / 1 / 1 | complete | True |
| 178 middle | start_0087 | candidate | start_0053 | 1 / 1 / 1 | complete | True |
| 350 many | start_0015 | candidate | start_0157 | 1 / 1 / 1 | complete | True |

## 8. New work

| Part | Data | Records | Attempts | Second starts | Factorisations | at twice the resolution | Right-hand sides | Reciprocal | Failed calls | Core hours |
|---|---|---|---|---|---|---|---|---|---|---|
| label_refits | few | 4199 | 4498 | 423 | 2904240 | 22490 | 5853460 | 1321930 | 0 | 11.6 |
| label_refits | middle | 7070 | 7022 | 0 | 764180 | 35110 | 3197160 | 798160 | 0 | 2.44 |
| label_refits | many | 5706 | 5883 | 181 | 513090 | 29415 | 4340040 | 1085000 | 0 | 1.77 |
| rule_refits | few | 1209 | 1311 | 131 | 893891 | 6555 | 1800892 | 405780 | 28 | 4.31 |
| rule_refits | middle | 2063 | 2047 | 2 | 221150 | 10235 | 925540 | 231120 | 0 | 0.788 |
| rule_refits | many | 1635 | 1671 | 36 | 145390 | 8355 | 1229960 | 307480 | 0 | 0.535 |
| retries | few | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| retries | middle | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| retries | many | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| checks | few | 86 |  |  | 23565 | 1290 | 49710 | 1720 | 0 | 0.124 |
| checks | middle | 199 |  |  | 54725 | 2985 | 230840 | 7960 | 0 | 0.23 |
| checks | many | 208 |  |  | 57200 | 3120 | 482560 | 16640 | 0 | 0.237 |
| family_c | few | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| family_c | middle | 105 |  |  | 90505 | 935 | 365760 | 70580 | 0 | 0.758 |
| family_c | many | 132 |  |  | 54750 | 1290 | 448320 | 67800 | 0 | 0.32 |
| family_d | few | 160 | 209 | 62 | 163115 | 1045 | 328320 | 74370 | 0 | 1.35 |
| family_d | middle | 1693 | 2279 | 672 | 1521950 | 11395 | 6133380 | 1320780 | 0 | 13.7 |
| family_d | many | 326 | 301 | 0 | 79545 | 1505 | 648400 | 159720 | 0 | 0.214 |
| retries_d | few | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| retries_d | middle | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| retries_d | many | 0 |  |  | 0 | 0 | 0 | 0 | 0 | 0 |
| checks_d | few | 11 |  |  | 3465 | 165 | 7260 | 220 | 0 | 0.0183 |
| checks_d | middle | 10 |  |  | 3170 | 150 | 13280 | 400 | 0 | 0.0175 |
| checks_d | many | 3 |  |  | 980 | 45 | 8200 | 240 | 0 | 0.00301 |

The checks at 493 first members: 493 are minima, not: none. Largest relative error of a column of J 4.83e-06, 4 above 1e-6; H at twice the resolution within 4.15e-08. 0 had no small step available at all; apart from these, the centre itself failed in 0.

## U2: the best candidate of each label pool, complete, all

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 18 | 0.0769 / 0.187 / 0.216 / 0.273 / 0.527 (18) | 5 | 0.0161 / 0.0202 / 0.0246 / 0.0351 / 0.0852 (18) | -0.992 / -0.979 / -0.961 / -0.934 / -0.773 (18) | 2.9 / 2.91 / 2.94 / 2.95 / 3.07 (18) | 0.954 / 0.955 / 0.958 / 0.962 / 0.973 (18) | 0.597 / 0.613 / 0.636 / 0.654 / 0.685 (18) | 1.57 / 2.8 / 3.66 / 4.93 / 7.77 (18) |
| middle | 59 | 0.0349 / 0.0505 / 0.062 / 0.0858 / 0.155 (59) | 0 | 0.00323 / 0.00707 / 0.00947 / 0.0127 / 0.0209 (59) | -0.967 / -0.922 / -0.888 / -0.832 / -0.614 (59) | 2.93 / 2.99 / 3.01 / 3.02 / 3.06 (59) | 0.953 / 0.958 / 0.96 / 0.962 / 0.968 (59) | 0.567 / 0.581 / 0.59 / 0.608 / 0.658 (59) | 1.27 / 1.8 / 2.17 / 2.59 / 3.93 (59) |
| many | 67 | 0.0232 / 0.0293 / 0.0351 / 0.0489 / 0.124 (67) | 0 | 0.00177 / 0.00394 / 0.00559 / 0.00695 / 0.0114 (67) | -0.956 / -0.887 / -0.857 / -0.771 / -0.524 (67) | 2.92 / 2.96 / 2.99 / 3.01 / 3.06 (67) | 0.953 / 0.955 / 0.957 / 0.959 / 0.969 (67) | 0.554 / 0.57 / 0.58 / 0.595 / 0.642 (67) | 1.17 / 1.57 / 1.94 / 2.17 / 3.42 (67) |
| few: Ambiguous | 8 | 0.0769 / 0.202 / 0.239 / 0.319 / 0.527 (8) | 3 | 0.0161 / 0.0208 / 0.0282 / 0.0357 / 0.0852 (8) | -0.992 / -0.987 / -0.965 / -0.913 / -0.773 (8) | 2.9 / 2.93 / 2.95 / 3.02 / 3.07 (8) | 0.956 / 0.957 / 0.96 / 0.966 / 0.973 (8) | 0.597 / 0.626 / 0.646 / 0.653 / 0.676 (8) | 1.57 / 2.46 / 3.95 / 6.31 / 7.77 (8) |
| few: Few and unique | 10 | 0.0873 / 0.162 / 0.201 / 0.233 / 0.379 (10) | 2 | 0.0177 / 0.0202 / 0.0231 / 0.0311 / 0.0381 (10) | -0.99 / -0.976 / -0.961 / -0.945 / -0.874 (10) | 2.9 / 2.91 / 2.92 / 2.94 / 2.96 (10) | 0.954 / 0.955 / 0.956 / 0.958 / 0.962 (10) | 0.601 / 0.613 / 0.623 / 0.651 / 0.685 (10) | 2.06 / 3.06 / 3.66 / 4.64 / 6.98 (10) |
| middle: Middle and ambiguous | 10 | 0.0557 / 0.0765 / 0.0878 / 0.107 / 0.142 (10) | 0 | 0.00405 / 0.00919 / 0.00996 / 0.0114 / 0.0127 (10) | -0.942 / -0.919 / -0.885 / -0.866 / -0.74 (10) | 3 / 3.02 / 3.04 / 3.05 / 3.06 (10) | 0.96 / 0.962 / 0.965 / 0.967 / 0.968 (10) | 0.578 / 0.6 / 0.621 / 0.627 / 0.63 (10) | 1.49 / 2 / 2.15 / 2.54 / 2.99 (10) |
| middle: Middle and unique | 49 | 0.0349 / 0.0492 / 0.0606 / 0.0803 / 0.155 (49) | 0 | 0.00323 / 0.00686 / 0.00947 / 0.013 / 0.0209 (49) | -0.967 / -0.922 / -0.888 / -0.832 / -0.614 (49) | 2.93 / 2.99 / 3 / 3.02 / 3.06 (49) | 0.953 / 0.957 / 0.959 / 0.961 / 0.968 (49) | 0.567 / 0.579 / 0.588 / 0.605 / 0.658 (49) | 1.27 / 1.8 / 2.17 / 2.59 / 3.93 (49) |
| many: Missed | 22 | 0.0232 / 0.0292 / 0.0357 / 0.0511 / 0.124 (22) | 0 | 0.00186 / 0.00296 / 0.00425 / 0.00598 / 0.00856 (22) | -0.956 / -0.857 / -0.775 / -0.701 / -0.524 (22) | 2.95 / 2.97 / 3 / 3.01 / 3.06 (22) | 0.955 / 0.956 / 0.958 / 0.959 / 0.969 (22) | 0.554 / 0.571 / 0.576 / 0.593 / 0.642 (22) | 1.17 / 1.4 / 1.58 / 1.94 / 3.42 (22) |
| many: Default failed, area agrees | 12 | 0.0243 / 0.0293 / 0.0335 / 0.0358 / 0.0497 (12) | 0 | 0.00177 / 0.00214 / 0.00578 / 0.00688 / 0.00846 (12) | -0.914 / -0.882 / -0.859 / -0.698 / -0.57 (12) | 2.92 / 2.94 / 2.95 / 2.98 / 3.01 (12) | 0.953 / 0.953 / 0.954 / 0.956 / 0.959 (12) | 0.559 / 0.57 / 0.577 / 0.581 / 0.612 (12) | 1.22 / 1.4 / 1.96 / 2.12 / 2.47 (12) |
| many: Default not valid | 12 | 0.026 / 0.0274 / 0.0334 / 0.0398 / 0.0676 (12) | 0 | 0.00318 / 0.0055 / 0.00598 / 0.00804 / 0.00871 (12) | -0.914 / -0.891 / -0.877 / -0.826 / -0.728 (12) | 2.94 / 2.95 / 2.97 / 2.99 / 3.02 (12) | 0.953 / 0.954 / 0.955 / 0.957 / 0.96 (12) | 0.56 / 0.567 / 0.577 / 0.595 / 0.612 (12) | 1.46 / 1.78 / 2.08 / 2.2 / 2.46 (12) |
| many: Found (control) | 20 | 0.0275 / 0.0311 / 0.0386 / 0.0535 / 0.0924 (20) | 0 | 0.0026 / 0.00499 / 0.00601 / 0.00771 / 0.0114 (20) | -0.948 / -0.89 / -0.873 / -0.833 / -0.677 (20) | 2.93 / 2.97 / 2.99 / 3.01 / 3.06 (20) | 0.953 / 0.956 / 0.958 / 0.96 / 0.967 (20) | 0.562 / 0.574 / 0.584 / 0.613 / 0.629 (20) | 1.36 / 1.81 / 2.05 / 2.19 / 3.13 (20) |
| many: Many and ambiguous | 1 | 0.0936 / 0.0936 / 0.0936 / 0.0936 / 0.0936 (1) | 0 | 0.00618 / 0.00618 / 0.00618 / 0.00618 / 0.00618 (1) | -0.94 / -0.94 / -0.94 / -0.94 / -0.94 (1) | 3.01 / 3.01 / 3.01 / 3.01 / 3.01 (1) | 0.963 / 0.963 / 0.963 / 0.963 / 0.963 (1) | 0.632 / 0.632 / 0.632 / 0.632 / 0.632 (1) | 2.93 / 2.93 / 2.93 / 2.93 / 2.93 (1) |

## U2: the best candidate of each label pool, complete, trusted

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 11 | 0.0769 / 0.149 / 0.19 / 0.209 / 0.237 (11) | 0 | 0.0161 / 0.0191 / 0.0211 / 0.0231 / 0.0357 (11) | -0.978 / -0.961 / -0.953 / -0.926 / -0.773 (11) | 2.9 / 2.92 / 2.93 / 2.94 / 2.96 (11) | 0.954 / 0.955 / 0.956 / 0.958 / 0.962 (11) | 0.597 / 0.608 / 0.617 / 0.632 / 0.667 (11) | 1.57 / 2.65 / 3.32 / 3.66 / 4.84 (11) |
| middle | 53 | 0.0349 / 0.0495 / 0.0608 / 0.0814 / 0.155 (53) | 0 | 0.00323 / 0.00686 / 0.00931 / 0.0125 / 0.0209 (53) | -0.967 / -0.922 / -0.877 / -0.829 / -0.614 (53) | 2.93 / 2.99 / 3 / 3.02 / 3.06 (53) | 0.953 / 0.958 / 0.959 / 0.961 / 0.968 (53) | 0.567 / 0.579 / 0.588 / 0.605 / 0.658 (53) | 1.27 / 1.79 / 2.08 / 2.59 / 3.93 (53) |
| many | 67 | 0.0232 / 0.0293 / 0.0351 / 0.0489 / 0.124 (67) | 0 | 0.00177 / 0.00394 / 0.00559 / 0.00695 / 0.0114 (67) | -0.956 / -0.887 / -0.857 / -0.771 / -0.524 (67) | 2.92 / 2.96 / 2.99 / 3.01 / 3.06 (67) | 0.953 / 0.955 / 0.957 / 0.959 / 0.969 (67) | 0.554 / 0.57 / 0.58 / 0.595 / 0.642 (67) | 1.17 / 1.57 / 1.94 / 2.17 / 3.42 (67) |
| few: Ambiguous | 3 | 0.0769 / 0.134 / 0.191 / 0.199 / 0.206 (3) | 0 | 0.0161 / 0.0174 / 0.0187 / 0.0201 / 0.0215 (3) | -0.953 / -0.937 / -0.92 / -0.846 / -0.773 (3) | 2.9 / 2.92 / 2.94 / 2.94 / 2.94 (3) | 0.956 / 0.957 / 0.957 / 0.957 / 0.958 (3) | 0.597 / 0.601 / 0.605 / 0.628 / 0.65 (3) | 1.57 / 2.06 / 2.55 / 2.93 / 3.32 (3) |
| few: Few and unique | 8 | 0.0873 / 0.151 / 0.188 / 0.213 / 0.237 (8) | 0 | 0.0177 / 0.0198 / 0.0215 / 0.0245 / 0.0357 (8) | -0.978 / -0.968 / -0.954 / -0.939 / -0.874 (8) | 2.91 / 2.92 / 2.93 / 2.94 / 2.96 (8) | 0.954 / 0.955 / 0.955 / 0.958 / 0.962 (8) | 0.601 / 0.612 / 0.619 / 0.629 / 0.667 (8) | 2.06 / 2.91 / 3.35 / 3.98 / 4.84 (8) |
| middle: Middle and ambiguous | 7 | 0.0557 / 0.072 / 0.0825 / 0.109 / 0.142 (7) | 0 | 0.00405 / 0.00804 / 0.00939 / 0.0113 / 0.0127 (7) | -0.942 / -0.926 / -0.879 / -0.853 / -0.74 (7) | 3 / 3.01 / 3.04 / 3.04 / 3.04 (7) | 0.96 / 0.962 / 0.963 / 0.965 / 0.968 (7) | 0.578 / 0.591 / 0.601 / 0.627 / 0.63 (7) | 1.49 / 1.93 / 2.1 / 2.65 / 2.99 (7) |
| middle: Middle and unique | 46 | 0.0349 / 0.0484 / 0.0601 / 0.0682 / 0.155 (46) | 0 | 0.00323 / 0.00662 / 0.00914 / 0.0125 / 0.0209 (46) | -0.967 / -0.916 / -0.874 / -0.822 / -0.614 (46) | 2.93 / 2.98 / 3 / 3.02 / 3.06 (46) | 0.953 / 0.957 / 0.959 / 0.961 / 0.967 (46) | 0.567 / 0.578 / 0.587 / 0.603 / 0.658 (46) | 1.27 / 1.76 / 2.06 / 2.49 / 3.93 (46) |
| many: Missed | 22 | 0.0232 / 0.0292 / 0.0357 / 0.0511 / 0.124 (22) | 0 | 0.00186 / 0.00296 / 0.00425 / 0.00598 / 0.00856 (22) | -0.956 / -0.857 / -0.775 / -0.701 / -0.524 (22) | 2.95 / 2.97 / 3 / 3.01 / 3.06 (22) | 0.955 / 0.956 / 0.958 / 0.959 / 0.969 (22) | 0.554 / 0.571 / 0.576 / 0.593 / 0.642 (22) | 1.17 / 1.4 / 1.58 / 1.94 / 3.42 (22) |
| many: Default failed, area agrees | 12 | 0.0243 / 0.0293 / 0.0335 / 0.0358 / 0.0497 (12) | 0 | 0.00177 / 0.00214 / 0.00578 / 0.00688 / 0.00846 (12) | -0.914 / -0.882 / -0.859 / -0.698 / -0.57 (12) | 2.92 / 2.94 / 2.95 / 2.98 / 3.01 (12) | 0.953 / 0.953 / 0.954 / 0.956 / 0.959 (12) | 0.559 / 0.57 / 0.577 / 0.581 / 0.612 (12) | 1.22 / 1.4 / 1.96 / 2.12 / 2.47 (12) |
| many: Default not valid | 12 | 0.026 / 0.0274 / 0.0334 / 0.0398 / 0.0676 (12) | 0 | 0.00318 / 0.0055 / 0.00598 / 0.00804 / 0.00871 (12) | -0.914 / -0.891 / -0.877 / -0.826 / -0.728 (12) | 2.94 / 2.95 / 2.97 / 2.99 / 3.02 (12) | 0.953 / 0.954 / 0.955 / 0.957 / 0.96 (12) | 0.56 / 0.567 / 0.577 / 0.595 / 0.612 (12) | 1.46 / 1.78 / 2.08 / 2.2 / 2.46 (12) |
| many: Found (control) | 20 | 0.0275 / 0.0311 / 0.0386 / 0.0535 / 0.0924 (20) | 0 | 0.0026 / 0.00499 / 0.00601 / 0.00771 / 0.0114 (20) | -0.948 / -0.89 / -0.873 / -0.833 / -0.677 (20) | 2.93 / 2.97 / 2.99 / 3.01 / 3.06 (20) | 0.953 / 0.956 / 0.958 / 0.96 / 0.967 (20) | 0.562 / 0.574 / 0.584 / 0.613 / 0.629 (20) | 1.36 / 1.81 / 2.05 / 2.19 / 3.13 (20) |
| many: Many and ambiguous | 1 | 0.0936 / 0.0936 / 0.0936 / 0.0936 / 0.0936 (1) | 0 | 0.00618 / 0.00618 / 0.00618 / 0.00618 / 0.00618 (1) | -0.94 / -0.94 / -0.94 / -0.94 / -0.94 (1) | 3.01 / 3.01 / 3.01 / 3.01 / 3.01 (1) | 0.963 / 0.963 / 0.963 / 0.963 / 0.963 (1) | 0.632 / 0.632 / 0.632 / 0.632 / 0.632 (1) | 2.93 / 2.93 / 2.93 / 2.93 / 2.93 (1) |

## U2: the best candidate of each label pool, partial, all

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 9 | 0.241 / 0.306 / 0.402 / 0.811 / 0.898 (9) | 7 | 0.0238 / 0.0338 / 0.041 / 0.0994 / 0.117 (9) | -0.999 / -0.998 / -0.993 / -0.983 / -0.964 (9) | 2.9 / 2.9 / 2.94 / 2.96 / 3.01 (9) | 0.956 / 0.962 / 0.964 / 0.969 / 0.971 (9) | 0.654 / 0.675 / 0.686 / 0.697 / 0.728 (9) | 3.78 / 5.5 / 8.29 / 14.8 / 18.3 (9) |
| middle | 5 | 0.0944 / 0.106 / 0.136 / 0.145 / 0.165 (5) | 0 | 0.00344 / 0.00609 / 0.0115 / 0.0179 / 0.0205 (5) | -0.961 / -0.958 / -0.947 / -0.896 / -0.862 (5) | 3.02 / 3.02 / 3.02 / 3.05 / 3.06 (5) | 0.964 / 0.965 / 0.966 / 0.966 / 0.967 (5) | 0.611 / 0.618 / 0.62 / 0.622 / 0.644 (5) | 1.97 / 2.26 / 3.11 / 3.5 / 3.63 (5) |
| many | 2 | 0.0845 / 0.0847 / 0.0849 / 0.0851 / 0.0853 (2) | 0 | 0.00915 / 0.0093 / 0.00944 / 0.00959 / 0.00973 (2) | -0.933 / -0.932 / -0.931 / -0.93 / -0.928 (2) | 3.03 / 3.04 / 3.04 / 3.05 / 3.06 (2) | 0.964 / 0.965 / 0.966 / 0.968 / 0.969 (2) | 0.627 / 0.632 / 0.636 / 0.641 / 0.645 (2) | 2.69 / 2.71 / 2.73 / 2.75 / 2.77 (2) |
| few: Ambiguous | 9 | 0.241 / 0.306 / 0.402 / 0.811 / 0.898 (9) | 7 | 0.0238 / 0.0338 / 0.041 / 0.0994 / 0.117 (9) | -0.999 / -0.998 / -0.993 / -0.983 / -0.964 (9) | 2.9 / 2.9 / 2.94 / 2.96 / 3.01 (9) | 0.956 / 0.962 / 0.964 / 0.969 / 0.971 (9) | 0.654 / 0.675 / 0.686 / 0.697 / 0.728 (9) | 3.78 / 5.5 / 8.29 / 14.8 / 18.3 (9) |
| middle: Middle and ambiguous | 5 | 0.0944 / 0.106 / 0.136 / 0.145 / 0.165 (5) | 0 | 0.00344 / 0.00609 / 0.0115 / 0.0179 / 0.0205 (5) | -0.961 / -0.958 / -0.947 / -0.896 / -0.862 (5) | 3.02 / 3.02 / 3.02 / 3.05 / 3.06 (5) | 0.964 / 0.965 / 0.966 / 0.966 / 0.967 (5) | 0.611 / 0.618 / 0.62 / 0.622 / 0.644 (5) | 1.97 / 2.26 / 3.11 / 3.5 / 3.63 (5) |
| many: Many and ambiguous | 2 | 0.0845 / 0.0847 / 0.0849 / 0.0851 / 0.0853 (2) | 0 | 0.00915 / 0.0093 / 0.00944 / 0.00959 / 0.00973 (2) | -0.933 / -0.932 / -0.931 / -0.93 / -0.928 (2) | 3.03 / 3.04 / 3.04 / 3.05 / 3.06 (2) | 0.964 / 0.965 / 0.966 / 0.968 / 0.969 (2) | 0.627 / 0.632 / 0.636 / 0.641 / 0.645 (2) | 2.69 / 2.71 / 2.73 / 2.75 / 2.77 (2) |

## U2: the best candidate of each label pool, partial, trusted

| Data | Pools | Full 95% width of log area | At 0.262 or more | sd log permittivity | Correlation | Multiplier | Inside at it | Inside at 1.96 | Growth |
|---|---|---|---|---|---|---|---|---|---|
| few | 0 |  | 0 |  |  |  |  |  |  |
| middle | 2 | 0.0944 / 0.107 / 0.12 / 0.132 / 0.145 (2) | 0 | 0.00344 / 0.00545 / 0.00746 / 0.00947 / 0.0115 (2) | -0.947 / -0.926 / -0.904 / -0.883 / -0.862 (2) | 3.02 / 3.02 / 3.02 / 3.02 / 3.02 (2) | 0.964 / 0.964 / 0.964 / 0.964 / 0.965 (2) | 0.618 / 0.619 / 0.62 / 0.621 / 0.622 (2) | 1.97 / 2.26 / 2.54 / 2.82 / 3.11 (2) |
| many | 2 | 0.0845 / 0.0847 / 0.0849 / 0.0851 / 0.0853 (2) | 0 | 0.00915 / 0.0093 / 0.00944 / 0.00959 / 0.00973 (2) | -0.933 / -0.932 / -0.931 / -0.93 / -0.928 (2) | 3.03 / 3.04 / 3.04 / 3.05 / 3.06 (2) | 0.964 / 0.965 / 0.966 / 0.968 / 0.969 (2) | 0.627 / 0.632 / 0.636 / 0.641 / 0.645 (2) | 2.69 / 2.71 / 2.73 / 2.75 / 2.77 (2) |
| middle: Middle and ambiguous | 2 | 0.0944 / 0.107 / 0.12 / 0.132 / 0.145 (2) | 0 | 0.00344 / 0.00545 / 0.00746 / 0.00947 / 0.0115 (2) | -0.947 / -0.926 / -0.904 / -0.883 / -0.862 (2) | 3.02 / 3.02 / 3.02 / 3.02 / 3.02 (2) | 0.964 / 0.964 / 0.964 / 0.964 / 0.965 (2) | 0.618 / 0.619 / 0.62 / 0.621 / 0.622 (2) | 1.97 / 2.26 / 2.54 / 2.82 / 3.11 (2) |
| many: Many and ambiguous | 2 | 0.0845 / 0.0847 / 0.0849 / 0.0851 / 0.0853 (2) | 0 | 0.00915 / 0.0093 / 0.00944 / 0.00959 / 0.00973 (2) | -0.933 / -0.932 / -0.931 / -0.93 / -0.928 (2) | 3.03 / 3.04 / 3.04 / 3.05 / 3.06 (2) | 0.964 / 0.965 / 0.966 / 0.968 / 0.969 (2) | 0.627 / 0.632 / 0.636 / 0.641 / 0.645 (2) | 2.69 / 2.71 / 2.73 / 2.75 / 2.77 (2) |

## Beside the truth (description only)

| Data | Area of the candidates over the true area |
|---|---|
| few | 0.819 / 0.948 / 0.975 / 1.01 / 1.17 (27) |
| middle | 0.953 / 0.984 / 0.998 / 1.01 / 1.05 (64) |
| many | 0.952 / 0.993 / 0.999 / 1.01 / 1.03 (69) |

Of the pairs behind w2 the heavier is nearer in 0 of 0, 0 pairs with equal weights apart.
