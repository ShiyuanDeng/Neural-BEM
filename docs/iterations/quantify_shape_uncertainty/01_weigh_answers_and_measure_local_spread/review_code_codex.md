# U1 and U2 frozen code review

**Verdict — fix.** A differing pair breaks the report. Missing inputs
can produce a complete pool, and the retry stops before the final
candidate decision. Correct these paths before the labelled run.

Reviewer-codex, 25 December 2026. I compared [code][code] at `8ccf9f579`
with the [frozen plan](plan.md) at `47e73fe3b`, the [seven fixes](review_plan_codex.md)
and the [second decision](decision_plan_coordinator.md). The code tree
is unchanged between those two commits.

## Must fix

### 1. The first differing pair prevents the report from being written

[report.py lines 180–186][truth] puts a NumPy boolean in
`heavier_is_nearer`. [The JSON write][json] raises `TypeError`.
I reproduced this in a temporary copy of the development tables with
the label rows replaced by `test_report.CASES`. The test checks equality
but never serialises the result. No pair means no such field on the dry run.

Convert the comparison to a Python boolean and test the actual summary
write with a pair. With that conversion the same summary serialised and
rendered to Markdown. Count equal weights separately. Three equal weights
gave “0 of 1” although neither side was heavier.

### 2. Do not count an unresolved pool as “no pair”

[report.py lines 92–98][counts] sends a missing w2 to
[pools.py lines 200–204][class] even for row 5. One candidate plus a
failed end gave row 5 **and** one “no pair” in step 4. A failed solve,
derivative or fine check can therefore support an absence claim.
Require completeness for “no pair”. Count partial without a pair apart,
including those with no candidate. Still count pairs found in partial
pools, flagged as conditional. Keep zero support distinct.

The “above 0.01” column excludes everything above 0.05. The test's
0.37754 pair contributes zero there. Give both cumulative counts as
requested, or show the disjoint interval with its correct heading and
also give the total above 0.01. Keep equality separate.

Classify before [packing to ten digits][pack]. I got row 1 at
0.050000000001 but “above 0.05” zero after reloading 0.05. Use the
same full-precision weights and saved pair IDs for the truth comparison.
Recomputing separation from rounded areas can change a boundary pair.

### 3. Refuse missing label inputs and check the freeze before work

[Run.label_names][names] uses [E2's reader][reader], which skips absent
files. In a two-start synthetic case with two declared passes and only
`start_0000.json` present, it returned just that name. Its one successful
refit gave “complete”. Reproducing E2's rule rows cannot catch a missing
label-only start.

Require the full index set and verify the passing IDs against the
committed table before scheduling. Missing or mismatched records must
stop the part. Use a read-only case loader with the same checks.
[open_case][open] checks existence then calls [prepare][prepare], which
can generate truth and write into E2 if the file disappears in between.

[The launcher][lock] checks that the list is committed. The actual
[comparison][names] waits until family D, after A and C. A wrong list
still scheduled my first label task. Check the frozen digest and derived
list before the first refit. [The manifest][manifest] stores only the E2
path, seed flag and cases. A different clean code commit passes and
[existing task files][tasks] are reused. Pin the relevant code tree
and list in the manifest and verify them on every part and relaunch.
Allow unrelated commits. Include the imported parallel worker helper
in the code check.

### 4. Retry after a candidate fails its local check

[refit_end][retry] stops on a provisional candidate. The fine derivative,
fine drop and small steps are checked later. [settle][settle] then
discards the entire group on failure without trying the other start.
With both starts allowed and a simulated missing fine J, I got just
`nearest`, then “no minimum” and a partial pool. This can lose the only
rival and trigger fallback. Plan lines 134–142 require the other start.

After a failed first-member check, try the unused allowed start for
affected ends, regroup and check new first members until settled.
Keep retries and their charges specific to the pools that required
them. A different first member in a larger budget must not force a
retry into a smaller one. Keep both attempts and the reason for rejection.

[local_check][local] also accepts a singular fine J if its predicted
drop is small. With a zero fine material column, rank seven of eight
and zero drop I got `minimum=True`, then an undefined width and
“no supported answer” even for flat density. The packed table failed
on NaN. Check finite S and J, rank and the smallest singular value of J
with unit columns at both resolutions before weighting. Reject invalid
determinants as numerical failures, never as zero prior support.

At the fit resolution a known numerical failure on rechecking the
centre raises a generic error and can park the task. Give it an explicit
failed local outcome like the fine failure. Preserve propagation of
resource and unknown errors.

### 5. Make the promised comparisons use the same pools

[U2][u2] selects trusted cases from the best member's flags alone.
A trusted best and an untrusted rival made the pool untrusted in U1
but eligible for trusted U2. Carry pool trust into the spread record
and use it for the comparison required by plan line 162.

[The rule summary][summary] has no trusted-only tables, and only the
original-label score has a version excluding partial rule pools.
Give both scores with and without fallback and with the stated trust
filter. [Density changes][changes] currently use a different denominator
for each alternative and include unchanged fallbacks. Compare weighted
decisions on common supported pools, and list fallback, empty and
unsupported counts separately.

[Cost totals][cost] correctly add successful factorisations once.
Failed calls appear beside the total but never enter a priced comparison.
The unknown-work count also omits continued searches charged to a
policy. Restore [E2's zero/one failed-call comparison and search
accounting][prices] for the weighted policy, including on fallback.
Do not add failed calls twice.

## Checks that held

- Grouping uses rising S then name, the first representative's H and
  the first match. Multiple matches are recorded. Each budget rebuilds
  its own groups from start 0, its starts and its changes. Labels and
  D have separate groups. Reusing a check at the identical end is sound.
- [J][jac] is divided by noise once. For full-rank matrices the raw
  determinant, common measure, constant density, equal-area radius
  power and simulation density including the log-material change agree
  with the plan. With radii 30, 31 and 36 mm and equal H, misfits 20,
  20.4 and 26 gave second weight 0.43817, log odds 0.2 and w2 0.02665
  in row 2. Changing 26 to 21 gave w2 0.25009 in row 1.
- The three actions, start 0's original pass bit, partial and empty
  fallback and omission of partial label references worked. Start 0's
  original fit stays free. Its new work and each pool's first-member
  checks are charged once. Width never chooses the action.
- The five provisional outcomes and early retry worked. An accepted
  trial whose derivative fails has no candidate J. Missing fine S and
  failing the cutoff are distinct. Injected memory, file and allocation
  errors reported as ValueError propagated. The worker pool retries or parks
  these errors. The lock, stop and killed-worker tests passed.
- In the ordinary run with intact inputs only the report draws truth.
  The 512-node band, closed-loop multiplier, draws, both conditional
  spreads and growth ratios passed the saved-development checks.

## Readings 14–19 and suggestions

- **14** matches the stated exception for missing small steps. Show
  how many candidates had none available. Keep this separate from a
  failed evaluation at the candidate itself.
- **15** works. With one supported and one excluded group the weights
  were 1 and 0, w2 was zero and the pair stayed in row 2. Distinguish
  infinite odds here from no second group. With all groups excluded
  the density has no reading.
- **16–18** match. C starts once with the added coefficient zero.
  D uses flat density and sampled FEW never claims completeness.
  The rare-end test removes each end in turn, so two can qualify.
- **19** uses the lowest surviving member S separately at each resolution
  for candidate gaps. The across-space comparison still uses the best
  representative. Label that distinction. Save per-end gaps as well as
  the aggregate counts requested in the tables.

I ran 81 targeted tests in parallel across files, using synthetic inputs
and saved development records. All passed. The reproductions above were
additional checks. I did not repeat the full 111-test run, open labelled
cases, run physical fits or use a GPU.

[code]: ../../../../experiments/quantify_shape_uncertainty/
[truth]: ../../../../experiments/quantify_shape_uncertainty/report.py#L180
[json]: ../../../../experiments/quantify_shape_uncertainty/report.py#L407
[counts]: ../../../../experiments/quantify_shape_uncertainty/report.py#L92
[class]: ../../../../experiments/quantify_shape_uncertainty/pools.py#L200
[pack]: ../../../../experiments/quantify_shape_uncertainty/parts.py#L253
[names]: ../../../../experiments/quantify_shape_uncertainty/parts.py#L83
[reader]: ../../../../experiments/tell_missed_from_ambiguous/label.py#L224
[open]: ../../../../experiments/quantify_shape_uncertainty/refit.py#L74
[prepare]: ../../../../experiments/tell_missed_from_ambiguous/label.py#L201
[lock]: ../../../../experiments/quantify_shape_uncertainty/launch.sh#L29
[manifest]: ../../../../experiments/quantify_shape_uncertainty/parts.py#L362
[tasks]: ../../../../experiments/quantify_shape_uncertainty/parts.py#L188
[retry]: ../../../../experiments/quantify_shape_uncertainty/refit.py#L280
[settle]: ../../../../experiments/quantify_shape_uncertainty/pools.py#L121
[local]: ../../../../experiments/quantify_shape_uncertainty/local.py#L73
[u2]: ../../../../experiments/quantify_shape_uncertainty/report.py#L159
[summary]: ../../../../experiments/quantify_shape_uncertainty/rule_again.py#L155
[changes]: ../../../../experiments/quantify_shape_uncertainty/rule_again.py#L143
[cost]: ../../../../experiments/quantify_shape_uncertainty/rule_again.py#L103
[prices]: ../../../../experiments/tell_missed_from_ambiguous/rule.py#L240
[jac]: ../../../../experiments/quantify_shape_uncertainty/refit.py#L146

## Second look

**Verdict — go.** All five items in the [third decision](decision_plan_coordinator.md)
at `62e07c9fc` are closed. I checked only the changes from `8ccf9f579`
to `d6a4171c9` against the [plan](plan.md) at `67f89e52f`. The freeze
left the code unchanged. The launch decision stays with the coordinator.

### Checks against the decision and choices 20–28

- **1 and 2.** The [chain test](../../../../experiments/quantify_shape_uncertainty/test_chain.py#L52)
  writes and reads both summaries. The report uses saved pair IDs and
  full-precision classes. It counts eight pairs with a heavier side and
  one tie separately. Row 5 adds no evidence of absence.
- **3 (22–23).** Before scheduling each part, [inputs.py](../../../../experiments/quantify_shape_uncertainty/inputs.py#L133)
  checks the derived D list, E2 record digests, full label indices and
  passing names against both tables. The loader only reads. The labelled
  list has a fixed digest. The code digest is pinned at first launch
  and checked on reuse, so start from the reviewed tree. Its digest
  matches dry run 2.
- **4 (20–21, 26).** [Settling](../../../../experiments/quantify_shape_uncertainty/pools.py#L137)
  rejects the whole failed group, tries each unused allowed start and
  regroups. The rejection and retry outcome survive separately. I made
  start 1 lead the label group while the rule held only start 0. Failing
  start 1 alone made both label ends retry. The rule paid 395 factorisations.
  Failing start 0 alone left the label group intact. The rule paid 890,
  including one retry and both checks, with one failed call recorded apart.
  Restarting after each task in shuffled order left no work on replay.
- **4, numerical checks.** At each resolution the [local check](../../../../experiments/quantify_shape_uncertainty/local.py#L78)
  rejected a failed centre, nonfinite S, residual or J, a zero column,
  dependent columns, a weak scaled singular value and excessive drop.
  Both good controls passed and both memory errors propagated.
- **5 (24–25, 28).** U2 uses pool trust. Of 15 rule pools, 12 use weights,
  one falls back and two are empty. Removing empties leaves 13 trusted.
  Removing partial label references costs three cases and excluding
  fallback costs one more. Eleven weighted pools share support. The
  zero/one pricing includes continued searches and checks E2's failed
  calls and unknown work. **27** keeps sampled FEW in D out of “no pair”.

### Independent count and suggestion

For MIDDLE under flat density I get row 1 on seeds 0, 1, 9, 10, 11
and row 2 on 2, 3, 12. Seeds 1 and 3 are partial. With equal determinants,
gaps of 7 and 20 give weaker weights 0.02931 and 0.000045. Thus five
exceed 0.05 and six exceed 0.01. The ordinary circle's width 0.26133
falls just below 0.26236. Seed 4 doubles it (row 3), 5 and 8 give row 4,
6 gives row 5 and 7 is empty. Under simulation, 11 moves to row 2
with zero weaker weight and infinite odds, while 8 loses all support.
These counts follow from the plan.

Keep the one-pool retry example above as a regression test. Dry run 2
has neither a pair nor a partial label pool. All 94 selected tests passed.
I used synthetic records and saved development outputs only. No labelled
case, physical fit or GPU.
