# The dry run counted again by the changed code

Written by `compare.py` beside this file. Old: code `d8fa98623`. New: the same local records, no fit and no solve.

## MANY

Tasks begun in the parts, from the state files: cold_refits 0, control_refits 0, default_again 0, extension_refits 0, first_refits 0, references 0, settle_arms 0, settle_control 0, settle_extension 0, settle_first 0, small_refits 0, wider 0.

Byte for byte the same: goes_on.json, checks.json.gz, local_records.sha256, references.json.gz, beside_truth.json.gz. Not the same: none.

The records on disk give 2 failed calls more in default again and 0 more in E2's stored fits; fits with lost counts: 0 and 0. 319 places with failed calls were compared with the records.

| File | failed calls by E2's rule | new key: fits with lost counts | row of a retry | new column of an attempt | new key of report.json | time | provenance | UNEXPECTED |
|---|---|---|---|---|---|---|---|---|
| pools.json.gz | 2 | 217 | 0 | 0 | 0 | 0 | 0 | 0 |
| summary.json | 4 | 408 | 0 | 0 | 0 | 0 | 0 | 0 |
| work.json | 1 | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| control.json | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| wider.json | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| attempts.csv.gz | 0 | 0 | 0 | 1208 | 0 | 0 | 0 | 0 |
| report.json | 9 | 1267 | 0 | 0 | 16 | 35 | 4 | 0 |

## MIDDLE

Tasks begun in the parts, from the state files: cold_refits 0, control_refits 0, default_again 0, extension_refits 0, first_refits 0, references 0, settle_arms 0, settle_control 0, settle_extension 0, settle_first 0, small_refits 0, wider 0.

Byte for byte the same: goes_on.json, checks.json.gz, local_records.sha256, references.json.gz, beside_truth.json.gz. Not the same: none.

The records on disk give 0 failed calls more in default again and 0 more in E2's stored fits; fits with lost counts: 0 and 0. 558 places with failed calls were compared with the records.

| File | failed calls by E2's rule | new key: fits with lost counts | row of a retry | new column of an attempt | new key of report.json | time | provenance | UNEXPECTED |
|---|---|---|---|---|---|---|---|---|
| pools.json.gz | 0 | 424 | 0 | 0 | 0 | 0 | 0 | 0 |
| summary.json | 0 | 328 | 0 | 0 | 0 | 0 | 0 | 0 |
| work.json | 0 | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| control.json | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| wider.json | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| attempts.csv.gz | 0 | 0 | 0 | 1410 | 0 | 0 | 0 | 0 |
| report.json | 0 | 1050 | 0 | 0 | 23 | 35 | 4 | 0 |

## Unexpected

None.

## Every other difference that is no new key or column

| Run | File | Place | Old | New | Class |
|---|---|---|---|---|---|
| many | pools.json.gz | methods / default / 9 / added / failed_calls | 1 | 3 | failed calls by E2's rule |
| many | pools.json.gz | methods / default / 9 / scratch / failed_calls | 1 | 3 | failed calls by E2's rule |
| many | summary.json | pairs / 36 / cost / other, added / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | summary.json | pairs / 36 / cost / other, scratch / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | summary.json | pairs / 38 / cost / other, added / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | summary.json | pairs / 38 / cost / other, scratch / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | work.json | default: fits / many / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | pairs / 45 / cost / other, added / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | pairs / 45 / cost / other, scratch / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | pairs / 47 / cost / other, added / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | pairs / 47 / cost / other, scratch / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | tables / pairs / 45 / cost / other, added / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | tables / pairs / 45 / cost / other, scratch / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | tables / pairs / 47 / cost / other, added / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | tables / pairs / 47 / cost / other, scratch / failed_calls | 9 | 11 | failed calls by E2's rule |
| many | report.json | work / default: fits / many / failed_calls | 9 | 11 | failed calls by E2's rule |

## Every new key of report.json

- control_differing
- control_passing
- pinned
- reach
- readings / (each) / first_step / count
- readings / (each) / policy / count
- returned_errors
- search_misses
- table / (each) / says_of_the_last_pool
- truth_check_work
- verdicts
- work_of_pairs

All differences, new columns, lost counts, times and provenance included, are in `differences.csv.gz`.
