# Review of the plan to refit stuck cases

**Verdict — go with fixes.** Take cut 1 and keep all three comparisons
at 20 starts. The development counts support testing the method. They
do not isolate the effect of the family or establish that a failed
reference rules out a solution. The launch decision stays with the coordinator.

Reviewer-codex, 25 December 2026. I checked [the plan](plan.md) at
`8968828ca` against the [brief](../brief_investigator_fable_stuck_cases.md)
at `314fee629` and [development records][dev]. Development seeds only.
I ran no fits or GPU work. Line numbers below refer to the reviewed plan.

## Must fix before the run

### 1. Separate observed passes from checked candidates

[Lines 11–14 and 65–132](plan.md#what-the-development-seeds-showed-25-december).
The recorded counts below hold **before** settling each budget.
[The local check script][check] checks the lowest S among all 21
MANY refits from ends, once per successful case. All 20 checks pass,
including trust. **None of the 20 checked points came from start 0.**
All are close to start 0, but its own check is missing. Cold, smaller,
MIDDLE, wider and truth starts also lack the full checks in these files.
Call those counts provisional. Apply the frozen checks in the planned run.

[Lines 138–157](plan.md#definitions). For each pool, look through
**both attempted starts and any retry requested by that pool** for
a passing state or the lowest above-limit point. [The stored counts field][refit]
can keep the first failed attempt even when the other passes at an edge.
Keep the case hierarchy, plus separate flags for any data pass, candidate,
differing pair and failed check. A missing fine solve is unresolved,
never evidence of S above the limit. Verify stationarity before calling
an above-limit point a minimum, or call it a provisional stationary point.
Use [settle][settle] directly or flat density only outside A.

### 2. Make Part B a paired comparison of methods

[Lines 13, 99–111, 175–187 and 216](plan.md#part-b-what-does-the-work).
The design answers whether A’s loop can work from the circles and
whether restarting the default fit helps on these selected cases.
Its changes include the family, projection, retries, frequency schedule,
stop, step control and work limits. Move the qualification at line 235
to the headline. Drop “the family does the work” and “E2’s end is needed”.

- Compare **any valid pass at both resolutions** across all arms, then
  checked candidates across family arms. Show truth errors of default
  passes too. Keep invalid starts in the denominator. MANY 35’s cold
  start 0 was outside the permittivity range. A from the stored end succeeded.
- Show both succeed / only main / only comparator / neither at each
  matched budget, including recovery beside reach. At five starts
  main and cold share 20 successes, cold adds seed 43. At one start
  they share six and main adds 14. Aggregate ratios hide which cases
  changed. Replace reading 4’s causal lines with those counts.
- Price both added work and work from scratch. Include the start 0
  estimate even for cold, both resolutions, failed calls, checks and
  retries. Add E2’s original cost to both restart arms. At five starts
  cold averaged 3,144 factorisations per case against 735 **added** for
  main before local checks. Equal starts do not buy equal work.
  E2’s zero from circles follows from selection. The MANY development
  inputs predate E2’s series budget, as [the loader][arms] notes.

### 3. Define recovery before seeing results

[Lines 158–164 and 213–215](plan.md#definitions). **0.23 is too loose
for “the right object”.** It excludes an area ratio of 1.3, but a centred
disc with 22% excess area and correct material would pass with image
error about 0.47. A perfect outline passes even with the wrong material.

I suggest **area error below 0.10** for shape recovery. For a claim about
the material map also require **image error below 0.35**. With correct
material, 10% area error gives about 0.316 image error. These are proposed
working tolerances, not user requirements or calibrated lines. Show errors
continuously and counts below 0.05, 0.10 and 0.23. The current 30 best
development results clear both proposed limits. Only 27 clear 0.05 in area.

Choose the returned group before truth by lowest fit S, then start index.
Call it “candidate found without a differing pair” even if several groups
remain. Score the selected candidate, flag every other wrong candidate,
and keep differing pairs unresolved. Distinguish a failed tolerance from
proof of a different object. Keep the ten truth-fail cases in the 103
with a separate breakdown. Split by layout and note the 12 shared seeds.

Reading 1’s 44/87 is a majority for **any pass** on MANY. Show candidate
reach and recovery separately. For reading 3, 52/103 is a majority
recovered. At most 10 is low yield, even if E2 had zero. State the
wrong-return warning separately so it cannot conflict with 11–51.

### 4. Limit what the family and reference checks can establish

[Lines 94–97, 113–118, 189–197 and 217](plan.md#part-c-the-family-advantage).
Report the bins **within each family**. All 21 entries at 7% or above
come from the smaller family. A ranges from 0.41% to 6.61%.
A missed seed 43 at the smallest gap and succeeded on seed 28 at the
largest. A’s 20 versus the smaller family’s two is a paired sensitivity
to removing a term. Reading 5 cannot establish a distance threshold
or explain every miss. Specify the generating radius and the directed
gap after the numerical projection. It is not a global minimum distance.

A checked, accurate candidate from truth proves one was reachable in
that family. If the tested starts missed it, record a search miss.
A failed reference leaves existence open, including MANY 36, 58 and 78.
A wider success shows a benefit from the extra term on that path.
It cannot certify A’s best possible fit or the cheaper next method.
Keep both references after the tables are committed, checked and charged
separately. Label the wider result by its own triggering budget.

### 5. Give the control a measurable question

[Lines 199–205 and 218](plan.md#part-d-the-control).
Keep the 40 fixed cases. Refitting **nonpassing** ends adds evidence
beyond activity 01. Its existing group supplies a comparison, not proof
of uniqueness. Count new area-separated candidates and show each side’s
truth errors. A different candidate can be closer to truth. Drop “false
second answers” and treat 0–2/40 only as a descriptive frequency.

Show how many cases had any nonpassing end, any refit candidate and
any differing candidate. In the MIDDLE development controls, four of
12 had no end to try and five more yielded no candidate from those ends.
Zero differing candidates there rests on three informative comparisons.
Keep all 40 in the headline denominator and split by layout.

### 6. Take cut 1, define the stopping decision and rewrite reading 7

[Lines 166–173, 219 and 262–265](plan.md#part-a-the-refits-of-the-stored-ends).
Settle 1, 2, 5, 10 and 20 independently for every case. Freeze the list
with **zero settled candidate groups at 20**, before reading truth.
Extend just those through index 199, including passing edges. A differing pair
at 20 is unresolved and stops under this definition. Keep cuts 2 and 3
off so the paired comparisons survive at 20.

- Split the launcher’s first part at 20 and settle before scheduling
  the extension. Pin the control reference from activity 01 as well.
  At 40, 100 and 200 show the extended subset with its own denominator.
  For all 103 report the policy “stop at 20 with a candidate, otherwise
  continue”, carrying stopped decisions and costs forward. These are
  not full-budget pools. A new first member can change a check on regrouping.
- Drop the ten-block comparison across all 103. Later blocks describe
  selected misses only. They also lack the special start 0. Drop claims
  about all 200 groups, edge rates and stalls across stopped cases.
  Report first success at a tested budget unless every prefix was checked.
- Reading 7 can count the 93 truth-pass cases still unrecovered **by
  that policy**. Split stopped wrong returns and differing pairs from
  extended misses. I would trigger discussion of the source’s directed
  search at ten or more of 93 with **no A candidate through the extension**.
  Show accurate candidates found by cold or the reference among them.
  Review wider successes separately. Neither that threshold nor an
  above-limit majority establishes which next search would cost less.

## Independent recount

I checked the start indices 0–20, counted the saved outcomes and compared
the two misfits. Each row below has 504 records except MIDDLE’s 252.
The last four columns count cases by number of starts.

| Development arm | Passing ends or provisional candidates | 1 | 2 | 5 | 20 and 21 |
|---|---:|---:|---:|---:|---:|
| MANY from ends | 386 | 20 | 20 | 20 | 20 |
| MANY cold | 182 | 6 | 12 | 21 | 21 |
| MANY default again | 0 | 0 | 0 | 0 | 0 |
| MANY last stage | 0 | 0 | 0 | 0 | 0 |
| MANY smaller | 40 | 2 | 2 | 2 | 2 |
| MIDDLE from ends | 150 | 9 | 9 | 10 | 10 |

MANY from ends had 59 above-limit outcomes, 35 without a start,
18 edges and six stalls. Smaller succeeded on 35 and 55. Default again
had 470 checked failures, 33 invalid and one error at seed 4, index 17.
Last stage accepted no step on 467 ends.

I verified all 504 local MIDDLE starts against the committed digests.
The 12 stuck-looking seeds are 8, 9, 24, 32, 35, 36, 43, 53, 55,
58, 78 and 96. Seed 35 first succeeds at index 2. Seeds 58 and 96
remain above the limit. MIDDLE has 41 above-limit outcomes, 36 without
a start, 22 edges and three “no minimum” outcomes. One of those,
seed 43 index 5, lacks both misfits. Calling all three stalls hides it.

I recomputed the polygon errors at 2,048 points from the saved states
and seeded development outlines. Best area errors were 0.01194–0.05732
on MANY and 0.01464–0.06327 on MIDDLE. Maximum image errors were
0.24038 and 0.25317. Recomputing the projection gaps gave these counts.

| Family | Below 3% | 3% to under 7% | At least 7% |
|---|---:|---:|---:|
| A | 9/11 | 11/13 | 0/0 |
| Smaller | 1/1 | 1/2 | 0/21 |
| Combined case-family observations | 10/12 | 12/15 | 0/21 |

## Cost and suggestions for the freeze

[Lines 239–267](plan.md#run-budget). The full estimate of roughly 48
core-hours is plausible. I get 20.8 for A and 25.5 for the comparisons
and controls before checks, wider and references. A’s passed MANY ends
average 1.09 s and 111 factorisations. All MANY starts at index 0 average
1.33 s and 127 before checks. A local check adds 2.53 s and 290.

**Reprice cut 1 conditionally.** I used the observed first 20, then
priced the next 180 at each case’s mean for indices 1–20 only where
the first 20 missed. MANY misses cost 7.50 s per draw versus 2.62
on successes. Scaling by layout to 87 and 16 gives **8.0 core-hours
and 1.62 million factorisations for A**, saving about 13 hours.
That puts the whole study near 35 core-hours at the other planned costs.
If 40% need extension at those miss costs, A takes about 16.3 hours.

Resampling whole development cases within layout 10,000 times gave
central 95% ranges of 16.4–25.5 hours for full A and 4.7–11.8 for cut A.
These describe the development sample. The labelled cases stayed stuck
through 200 starts. Only four MANY and two MIDDLE misses price the tail.

- Treat 40–60 and 115 hours as scenarios. The 115 stresses A alone.
  Single cold, default and smaller runs reached 350, 739 and 231 s.
  Time each arm and the extension separately. At 206 wider attempts
  of 30 s, the upper scenario is 1.72 hours before checks.
- Default’s 197 factorisations omits fine checks. The 470 completed
  checks alone raise it to about 202 per start. Count checks once per
  distinct task in actual work and once per requesting pool in comparisons.
- Before launch, test the cut with a failed local check and retry,
  a second attempt that passes at an edge, an invalid cold start, a
  wrong stopped return and a differing pair. Verify the extension list
  and report totals survive restart. No change to activity 01 is needed.

[dev]: ../../../../results/shape_uncertainty/2026-12-25_stuck_case_development_checks/
[check]: ../../../../experiments/refit_stuck_cases/development_checks/check_candidates.py
[arms]: ../../../../experiments/refit_stuck_cases/development_checks/refit_ends.py
[refit]: ../../../../experiments/quantify_shape_uncertainty/refit.py#L286
[settle]: ../../../../experiments/quantify_shape_uncertainty/pools.py#L137
