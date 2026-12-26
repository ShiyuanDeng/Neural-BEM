# Results review of the fixed-family refit

**Fix the wording before closing. The seven readings stand.** I agree
with deferring directed search for these 29 cases. No new fits needed.

Reviewer-codex, 26 December 2026. I checked [results.md](results.md)
at `4ac016289` against the [plan](plan.md), the [tables][run] at
`54b1513c2` and the saved scores and references at `2ccc10f59`.

## Independent recount

I counted distinct (seed, layout) cases from the attempts, checked the
pools, local checks and carried decisions, then scored the saved shapes
against the simulated bodies with 2,048-point polygons. I used both
working limits, area error below 0.10 and image error below 0.35.
I ran no fits or solves.

| Starts | A from an end, MANY + MIDDLE | Total | Cold | Default again | Smaller |
|---|---|---:|---:|---:|---:|
| 1 | 54 + 8 | 62 | 11 | 4 | 0 |
| 2 | 59 + 12 | 71 | 34 | 6 | 1 |
| 5 | 59 + 14 | 73 | 61 | 6 | 1 |
| 10 | 60 + 14 | 74 | 70 | 7 | 1 |
| 20 | 60 + 14 | 74 | 73 | 9 | 1 |

- Each method had 103 cases. Every returned group in the three family
  arms recovered the body. **Zero wrong returns and zero differing pairs.**
  At 20 the cold arm missed only 155 MIDDLE of the 74. The largest errors
  across these arms were 0.0772 and 0.2803.
- Default again counts any valid pass. Its 102 passing ends cover 7 MANY
  and 2 MIDDLE cases. The sole pass in 425 MANY misses both tolerances.
  This arm selects no return. A recovered all nine by two starts.
- The 74 stopped cases carry forward unchanged. The 27 MANY and 2 MIDDLE
  cases sent on still had no candidate at 200. Their lowest checked points
  meet both error limits but fail the data check. They earn no recovery.
- The wider family recovered **27 of 29** from either the 20 or the 200
  pool, separately from A. The two left are 117 and 179 MANY. Drop “so
  no pass is expected” (line 91). Five of the seven whose simulated truth
  failed the data check still gave a passing fit in the wider family.

## Two claims to correct

**Control (lines 9, 17, 140–149 and 195–197).** The planned count is
right. All 40 had ends to try (1,475 total). In 8 MANY and 15 MIDDLE
cases the new group matched activity 01's group within 0.0001 standard
deviations. Zero of 40 gave a differing area. The other 17 gave no
candidate, so only 23 allow a direct comparison.

**Only 22 of those 23 meet the recovery limits.** In [112 MIDDLE][control]
the new group (start 184) and the reference (start 135) both have area
error 0.155 and image error 0.398. Their areas agree to better than one
part per million. Agreement can reproduce the same error. Remove “none in
the control” and scope the accuracy and tighter tolerance claims to the
stuck-case returns. Agreement in area cannot establish uniqueness.

**“Not in another basin” (lines 13, 73–80, 170 and 210).** The best
values at 20 and 200 agree within 3.1 × 10⁻⁹ in all 29. In 25 they
decreased slightly. Say “no material improvement”. The refit from the
projected truth agrees with the best value within 6.3 × 10⁻⁹.

Only **18 of the 22** in reading 7 came within 10⁻⁷ of it from start 0.
121 MANY, 127 MANY and both layouts of 175 had no allowed start there.
In 113 MANY, start 4 gave a stationary point at S = 28,766 and area
71.30 cm², against 109.61 and 45.63 cm² at start 0. A stationary point
need not be a minimum. The evidence shows repeated agreement at the
best point found. It cannot establish one basin or exclude a pass elsewhere.

## Family advantage and reading 7

The bodies favour A. Its projected gap was below 7% of the radius in
98 of 103 cases, against 10 of 103 for the smaller family. A recovered
46/50, 27/48 and 1/5 across the three bins. The gap ranges overlap
between successes and misses. These counts give no cutoff or basis for
generalising to other shapes. The comparison with default changes several
things at once.

**Discuss, then defer.** Of 93 cases whose simulated truth passes, 22
(20 MANY, 2 MIDDLE) had no A candidate through 200, above the line of
10. Neither cold nor the A reference recovered any of them. None is
therefore a demonstrated search miss under the plan's reference rule.

All 22 already had a checked point close in shape and material. Freeing
`c_2` from zero there recovered all 22. Say that this term helped on this
path (lines 193 and 211). The fit did not receive the true coefficient,
but the wider family contains the truth by construction. This makes a
directed change in area or permittivity a low priority for these cases.
The run neither tested the source's search in the default method nor
compared its cost. The seven missed ambiguous cases remain separate.

[run]: ../../../../results/shape_uncertainty/2026-12-25_refit_stuck_cases_in_the_fixed_family/
[control]: ../../../../results/shape_uncertainty/2026-12-25_refit_stuck_cases_in_the_fixed_family/control.json
