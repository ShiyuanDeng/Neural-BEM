# U1 and U2 plan review

**Verdict — go with fixes.** Keep A as a study of the answers found in a
fixed family. Preserve every differing pair found, even in a partial search.
Keep the source's one change to the rule. Fix the counts and claims below
before freezing the run.

Reviewed by reviewer-codex on 25 December 2026. Line numbers refer to
[the plan](plan.md) at `4c0c40577`. I checked the [brief](../brief_investigator_fable.md),
[decision](decision_plan_coordinator.md) at `ce942c4d1` and
[local instructions](../source_experiment_instructions.md) lines 11–113.
Only saved development records went into the calculations. No fits or GPU.

## Must fix before running

### 1. Keep the three E2 actions and the two pools separate

Lines 176–181 turn rows 2 and 4 into “stop” even for a failed default.
That would lose the very missed fits the table should count. In
[E2's decision](../../../../experiments/tell_missed_from_ambiguous/checks.py#L86)
the first question is whether to measure. Otherwise a passing start 0
means stop and a failed start 0 means compute more.

Change only the first question to “does this pool have a differing pair
with both weights above 0.05?” Keep the original default pass bit. Score
against the frozen E2 labels and prices. For a weighted reference use the
same decision on the label pool alone. Keep the 103 empty label pools
visible, with no weights or U2 answer. An empty rule pool keeps E2's
compute action. A pool with passing ends but no successful refit is partial.

For each budget use [its own starts and changes](../../../../experiments/tell_missed_from_ambiguous/rule.py#L179).
The [rule CSV](../../../../experiments/tell_missed_from_ambiguous/rule.py#L386)
omits start 0. Include its passing refit, charge the new work once per
policy, and leave its original fit free. Never borrow minima, normalisation,
trust or fallback decisions from the 200 starts or a larger budget.

**Strike the second rule and the row 3 reference action.** Both came
after seeing the wide development cases. Scoring a width rule against a
reference built with that same width would reward agreement by design.
Keep width as a descriptive column. No evidence here shows that another
measurement would resolve it.

### 2. Separate a pair found from completeness

Lines 123–127 and 162–180 are too strict for existence and appropriately
cautious about absence. Fix the following order now, independently for
each label pool, budget and family. Retry as planned and count both costs.

| What the refits establish | Where to count it |
|---|---|
| A differing pair was found | Row 1 or 2 using weights among answers found. Mark complete or partial and split the counts. |
| No pair found and any end unresolved | Row 5 with the reasons. Never infer a single answer. |
| No pair found and every end succeeded | Row 3 or 4 with the width rules below. |
| No passing input | Separate empty count. No minimum or odds. |

A partial pair proves separation. A missing minimum could dilute the
normalised weights or supply a stronger pair. Show partial weights as
conditional only. Keep complete-only totals alongside them. Retain the
proposed E2 fallback for **any partial rule pool**, counted separately,
and omit partial references from the weighted score. Include all incurred
work even on fallback. Show U2 separately at the best answer found in
each partial pool. Apply the same flags to the 11 one-start cases and D.
Where no answer exists, mark the gap to the family minimum unavailable.
For stored ends give the gap to the best stored passing S as well. A
negative gap to A compares two different spaces.

Freeze duplicate handling too. Distance within 0.1 is non-transitive.
Use [the development ordering](../../../../experiments/quantify_shape_uncertainty/development_checks/read_wider.py#L27)
by increasing S, then stable end ID. Join the first matching representative
or open a new group. Record any multiple matches. Count a minimum once.

### 3. Define the densities and handle zero total weight

Lines 108–137. **A is a defensible restricted interpretation of q.**
With positive real first coefficient, the seven directions project to
the requested harmonics on a circle. Elsewhere their normal components
generally span a different space from E2's moving harmonics. Full rank
checks for slides locally, without proving those spaces coincide. Require
positive radius throughout or canonicalise before grouping. Use the actual
normal projections for the band. State this restriction up front.
Narrow lines 8–9 too. Stored S values on the same data are comparable
as misfits. Path dependence undermines treating those ends as isolated
minima of one fixed model for the determinant weights.

The undamped, unscaled information matrix and determinant weight are right
for the common volume in metres and log permittivity. The
[prototype](../../../../experiments/quantify_shape_uncertainty/development_checks/wider_family.py#L113)
already divides derivatives by noise. Do that once. Keep column scaling
for diagnostics only. Changing to orthonormal normal coordinates would
require transforming the prior density too.

- **Flat** is a good main comparison. Specify common bounds or call it
  constant relative density on admissible states. [Validity](../../../../experiments/tell_missed_from_ambiguous/line_scene.py#L78)
  imposes no finite horizontal box.
- **Size sensitivity** needs one radius definition. The quoted odds use
  equal-area radius. Use its inverse seventh power as a common relative
  density, without claiming a separate box centred at each fitted answer.
- **Simulation prior** correctly includes permittivity for the log change
  and inverse fourth power of the positive first coefficient for the two
  [drawn discs](../../../../experiments/tell_missed_from_ambiguous/line_scene.py#L104).
  Call it an approximation with extra knowledge. Omitting the positive
  second harmonic and rejection makes “bounds the best prior” unjustified.

**Zero total is real.** Both FEW development minima lie outside the
three-lobed disc. Its amplitude divided by the first coefficient is 0.15357
and 0.16869 against 0.15. All 75 of 75 A refits there have zero density.
Record “no supported answer” for that prior. Leave odds, weights, w2 and
row changes undefined. Report the common denominator for comparisons.
Flag support cutoffs near a minimum where point density can misstate mass.

**Keep w2** as the strongest weaker member of a separated pair. Report
ordinary second weight and odds separately. For U1 step 4 give the three
requested counts above 0.05, above 0.01 and below 0.01, showing equality
at 0.01 and no pair separately. In line 206, no pair strong under *all*
priors can still mean strong under *some*. Report support under each,
disagreement and missing readings. Drop the inference about abandoning
a reason for U4. Track the actual rare end, since another pair can set w2.

### 4. Limit what the rows say

Lines 78–79, 138–143, 166–175, 183–185 and 205–223 need these distinctions.

- **No differing pair** can still mean several distinct minima with close
  areas. For rows 3 and 4 give the count of minima. Use the best fit's
  own full 95% log-area width against log(1.3), before rounding. Report
  the span across minima separately. Two narrow intervals can jointly
  span 1.3. Their envelope has no stated 95% probability.
- **Row 2** can have a broad leading answer. Give its width too.
  “Weak rival” and “one answer” are different claims. Remove “becomes
  one answer” unless exactly one minimum was found in a complete pool.
- **Passing span** is algebraically right for the local quadratic model.
  It extrapolates beyond the two-standard-deviation probes. Even FEW 0
  reaches over 4.4 standard deviations. No actual passing endpoints follow.
  For failed probes withhold physical width conclusions and mark the
  row untrusted. Keep the linear estimate in a diagnostic column only.
  A steep rise along FEW 1's straight probes cannot bound a curved valley.
  Remove “the true range there is narrower” and “one valley alone gives
  E2's label”. Keep 95% width and data-check span separate throughout.
- **Check D** can lose an A pair or change weights or width with unchanged
  pair status. Compare both directions, and only claim row agreement
  when the rows were actually recomputed and agree. Flag any new D pair
  even when another D refit failed. C and D show sensitivity to the
  family. Neither bounds model error. A stall alone does not prove an edge.

### 5. State the resolution change and what qualifies as a minimum

Lines 114–123 and 152–156. Source rule 4 specifies E1's 64 and 128
nodes. [E2](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L139)
uses modal cutoff/workspace 24/48 and 48/96. The [modal solver](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L296)
has no nodal resolution. Keep E2's pair for comparability and have the
coordinator explicitly settle this departure before launch. Report both
for S, gaps, weights, rows and rule changes. At the finer setting check
the predicted drop too before describing the same point as a minimum.

Small predicted drop and full Jacobian rank establish approximate
stationarity. They do not exclude a saddle. Call these numerical candidates.
A lower probe two standard deviations away can be in another valley.
Flag it as untrusted. If small local steps show descent beyond the stop
tolerance, withhold the candidate from weights. Include the four endpoint
checks in the trust report. Specify unavailable derivatives or failed fine
checks as unresolved. Check a finite-difference permittivity column with
a different step from the one used to construct it.

### 6. Correct D's cost before choosing its size

Lines 91–94 and 228–231. [Development D](../../../../experiments/quantify_shape_uncertainty/development_checks/wider_family.py#L172)
only tried the cut start when nearest was invalid. It did **not** retry
a stall. On FEW, 67 of 75 used nearest, eight tried cut and one had
no start. Zero met the planned minimum criteria. The 75 records averaged
32.74 seconds, with maxima of 63.44 seconds and 1,800 factorisations.
The proposed retry can nearly double the work. The stated maxima do
not hold. A averaged 94.6 factorisations across 208 ends with this
prototype, against 50 budgeted. Reprice from the implementation and
count retries, failed calls, fine checks and right-hand sides.

### 7. Include both fixed-quantity spreads

Lines 193–194 should promise both conditional standard deviations
explicitly as U2 step 4 asks. Fix log area by conditioning on its
gradient, leaving other shape directions free. Deleting the radius
coordinate would fix something else. Both marginal-to-conditional
ratios then agree. Fixing the whole outline is a separate comparison.

## Suggestions

**Reduce FEW D if the coordinator changes decision 3.** Keep A in full,
and D on all 2,019 MIDDLE and MANY ends. On each of the 20 FEW cases
take the lowest and highest stored area and the lowest S, breaking ties
by start ID. Fill to eight distinct ends with evenly spaced ranks among
the remaining ends sorted by area then ID, including both extremes of
that remainder. Take all if fewer. Freeze the list before D.

At most 160 ends gives about 1.46 core-hours at the development mean
before retries, about 2.91 with two equally costly attempts. This can
find a counterexample and shows whether edges recur across cases.
It cannot establish absence of a rival or full D resolution. Mark FEW
as sampled even if every sampled refit succeeds. Keep the full search
if the coordinator needs an all-ends comparison.

**Keep the U2 multiplier and shared growth factor.** Close the loop
including the last segment, use the maximum absolute standardised
normal displacement in each draw, and record the seed and count.
The 94.5% line is a simulation check on the linear model. It says
nothing about coverage of the true shape.

**What was seen.** I found no use of the 14/21/3 split to set a cutoff.
The choices of family, probe limits, width rule and edge flag follow
development observations. The 11 rare cases and seed 117 are known
E2 examples. Keep all comparisons descriptive. Report actual half-widths
in place of calling everything below 0.10 “a few percent”.

## Numerical checks on saved development records

I used [wider_dev.jsonl.gz](../../../../results/shape_uncertainty/2026-12-25_development_checks/wider_dev.jsonl.gz)
at `4c0c40577`, taking the lowest S in A per case. All six normal maps
had rank seven. The smallest-to-largest ratios were 0.339–0.513.
The half-widths, passing spans and growth factors reproduce lines 71–76
to rounding. The FEW spans of 1.57 and 2.21 are linear estimates only.

For each case I projected the seven directions onto the unit normal,
added a zero material column and used the Cholesky factor of C.
I summed successive angles between the normalised rows around the
curve. Increasing 512 samples to 2,048 changed each multiplier by
less than 0.00001.

| Case | Multiplier | Inside out of 20,000 | Inside at 1.96 out of 20,000 |
|---|---:|---:|---:|
| FEW 0 | 2.928 | 19,126 | 12,408 |
| FEW 1 | 2.957 | 19,301 | 13,662 |
| MIDDLE 0 | 2.963 | 19,092 | 11,546 |
| MIDDLE 1 | 3.058 | 19,344 | 11,993 |
| MANY 1 | 3.034 | 19,254 | 11,875 |
| MANY 2 | 3.022 | 19,238 | 11,446 |

Draws used NumPy `default_rng(20261225)` reset per case, 20,000 rows
of eight standard normals on the 512-point grid. FEW 1 passes this
Gaussian check despite its failed nonlinearity probes. That is why
the two checks must stay separate.
