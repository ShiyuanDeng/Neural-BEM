# Let the next pair support the next band

30 December 2026 · Activity 40 · investigator-policy · [Plan](plan.md)
· Saved evidence only. No new fits, signals or changes to defaults.

**Try buying pair four before widening a poorly supported step.**
Use the atlas to ask whether the measured residual needs a change the
current outline cannot make. Use the existing information score to choose
where to measure. A real, valid step must still improve the fit.

The strongest warning comes from the fixed star. At 0.6 GHz the wider
stage fit the readings **better** and later failed. Holding the narrower
stage gave a worse intermediate fit and a good final outline. The two
stages changed both the shape and update bands together.

## Which atlas and which policy?

There are several. The supplied filename identifies the September survey
unambiguously. The October four-control study matches the description of
gradual release most directly. I found no evidence that the user meant
only one of them, or that any old atlas chose the next sensor.

### September 2026 · frequency against normal motion

- **23 September.** The [first controller][early-code] tried the largest
  frequency jump that delivered at least a quarter of its predicted
  decrease. A harmonic had to be detectable within its measured range of
  linear accuracy. [Four starts][early] needed 9–11 frequency decisions
  instead of 29, at 1.08–1.14 times the solves. The measured band rule
  stalled on all four. This was an earlier shape representation.
- **24 September.** [The survey][survey] was introduced in [5b852c045][intro].
  At each accepted boundary and frequency it recorded sensitivity, signed
  residual gradient, the coupled Gauss–Newton matrix and spectrum, and
  proposed steps across 48 normal harmonics. [The record][survey-run]
  covers 159 states, 141 distinct curves and 2,679 cells. Its true-error
  layer is scoring only. [The trajectories][survey-data] used the legacy
  start, fixed contrast and nodal solver. The dense arrays were local.
- The [conditional solve][conditional] added in [e35eaef29][revision]
  re-solves with only the allowed coordinates. Cropping a wide step can
  even reverse the sign of a component. The [90% rule][parsimonious]
  chose the smallest admissible band retaining 90% of the best predicted
  drop. It helped peanut and hurt kite and hook on held-out cases.
- **25 September.** The [stored-curve study][storage] grew the 0.5 to
  1.25 GHz prefixes with update orders 3, 5, 7, 9 and storage 8, 12,
  16, 20. Padding storage to 192 left the curve unchanged. On all 19
  frequencies, [11, 15, 19 versus three repeats at 9][release] then cut
  boundary RMS from 0.4895 to 0.0241 mm on C and 0.5518 to 0.1096 mm
  on kite. Kite needed a denser replay, hit time limits and kept a sharp tip.
- **26 September.** The [action atlas][action] used the complete update
  derivative with a common physical step limit. [Kite][finite] predicted
  a 90% reduction at order 19. Its full step increased loss to 16.4 times
  the start. The order-22 trial crossed itself.
- The [prospective rule][rule] opened six more orders for an extra
  predicted drop of at least 10% of current loss. On six saved starts,
  [all 18 endpoints passed numerical checks][negative]. Atlas RMS was
  1.113 times fixed release and 1.005 times the stall rule, against a
  target of 0.8 or less. It spent 76 of 304 work units per decision.
  These were full-frequency continuations, with no new pairs.

### September–October 2026 · modal response and separate controls

The [29 September tail][tail-history] added updates in steps of six
towards the highest visible normal harmonic. Damped start plus tail
recovered 7 of 8 transfer attempts. Damping alone also recovered 7.
One target repeated development data. This does not isolate a tail gain.

On 13 October the [response atlas][modal-atlas] covered 114 cells at
five selected states on one TG-002 hook at contrast 13.3. The separate
[FourControlPolicy][four] set the following nominal stages. Each
frequency maximum included all lower catalog readings.

| Highest GHz | 0.25 | 0.5 | 0.75 | 1 | 1.25 | 1.5 | 1.75 | 2 | 2.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stored Cartesian order, K_geometry | 4 | 8 | 12 | 16 | 20 | 24 | 40 | 96 | 192 |
| Normal update order, M | 1 | 3 | 5 | 7 | 9 | 11 | 19 | 37 | 95 |

It used damped data through 1.25 GHz, repeated that prefix on real data,
then continued on real data. The trace cutoff started at 64 and rose on
accuracy checks. A stage could end below 1% progress over five accepted
steps. The [nominal run][paths] took no order-95 step.

[Eight of 18 policies recovered][four-results]. Storage capped at 64
gave the fastest successful return, 99.43 s including checks. The
adaptive contest tried holding or raising one of frequency, update or
storage. It timed out before the real-data switch after 709 monitor
field evaluations. These runs used certified spectral updates and 24
fixed pairs. The [research policy was removed][removed] on 25 October.

## What runs now

In the [inverse chain][chain], C12 decides which data and freedoms the
next stage gets. A1 stores the Cartesian curve. A2–A4 predict the
measured fields. B5 turns those into residuals. B6 defines which changes
can be attempted. B7–B8 say how the readings would change.

**Default real-only path.** [RealOnlyPolicy][real] warms up at the lowest
frequency with M 1 and storage 4. It then uses prefixes of the four
anchors 0.5, 0.75, 1, 1.25 GHz. M follows the largest exterior
wavenumber. Storage is twice M plus two. The 0.25 GHz warm-up frequency
returns with the whole catalog. October used inclusive prefixes.

[The settings][settings] then give 11, 15, 19, 25, 31, 37 at storage 192.
Full-data [noise discrepancy][noise] can end the fit. Otherwise the
[runner][runner] measures the [highest-frequency sensitivity][frontier]
once. It pairs sine and cosine columns and takes the last order reaching
1% of peak strength. The tail adds six at a time while below that order,
up to 95. Visibility alone says little about residual direction or safety.

The [19 November comparison][warm] raised clean recovery from 16 to 20
of 30 with the warm-up. Earlier widening helped C and lost two other
cases. Current [slider][slider] and [modal Müller][modal] supersede the
spectral example in the chain. Atlas decisions and pair choice are
experimental. The separate [four-phase option][phase] also uses damped
data and cannot simply replace this real-only schedule.

### The ring experiment uses a smaller shape family

The [user's continuation rule][carry] keeps one fit through six pairs.
[Activity 29][comparison] starts with 0°→120°, 120°→240°, 240°→0°.
One [warm-up][initial] fits centre, radius and contrast. Today all five
prefix stages run on these three links **before** pair four.

| Active real GHz through | Free real numbers including material | Mutable Cartesian orders | Normal update M | Real readings at 3 links |
|---|---:|---|---:|---:|
| 0.4 | 6 | −1 to +1 | 2 | 6 |
| 0.6 | 12 | −3 to +2 | 5 | 12 |
| 0.8 | 16 | −4 to +3 | 7 | 18 |
| 1.0 | 22 | −5 to +5 | 10 | 24 |
| 1.2 | 28 | −7 to +6 | 13 | 30 |

- **Frequency** changes the rows used in A3–B5. Each pair supplies
  one complex number per frequency. Real frequency still gives two
  real components per reading.
- **Stored shape** changes which Cartesian coefficients may move.
  After warm-up the [array][storage-ring] stays at K_geometry 7, with
  +7 zero. The [mask][mask] opens complex orders together. Centre,
  real radius and log permittivity stay free.
- **Update band** sets the normal harmonics B6 asks slider to realize
  within that mask. [Preparation][prepare] currently derives M from the
  free count. Six numbers give five normal coordinates plus material.
  M 13 does not store order 13. In saved ring JSON, `M` is **misfit**.
  Read `update_modes` for the update order.
- **Trace cutoff** controls field accuracy. [24 and 48][fields] are
  working and check resolutions. Their coefficient windows are 48 and
  96. None of those numbers opens a new measurement or shape order.

### How the next pair is chosen

Use the [information rule][original] called X in [the comparison][comparison].
The separate [local-sample rule][rival] scores compensated predictions.
[Mixed reception][mixed] scores all newly received links together.
Here the budget buys one ordered Tx/Rx link at a time.

1. At the last accepted fit, [B7–B8 design rows][jac] describe
   changes in stored x/y coefficients and log material in noise units.
   [X][gain] adds its prior precision to the measured rows' information.
   This prior and the [fit penalty][fit] have different jobs.
2. [Two neighbours][near] move in opposite directions along the largest
   physical change per unit of local precision. The 95% misfit allowance
   has a floor of one. Halve both moves together up to 12 times for
   validity. These are local alternatives without refitting.
3. [Rank candidates][search] by the mean predicted reduction in log
   uncertainty volume over the three states. Score 36 by 36 ordered
   angle pairs, refine from the best overall, adjacent and same-site
   seeds, and verify the winner [in reading space][direct]. No candidate
   reading enters its score.
4. [Save the choice before acquisition][acquire]. Append the link,
   keep all past readings and [carry the accepted state][continue].
   The experimental [C9 proposal and C11–C12 loop][stage] use slider,
   constraints and decreasing penalised cost. The default solver has
   [its own stage loop][default-stage].

## What the saved ring fits establish

30 December, TG-002 star and C shape, contrast 4 estimated from 2,
draw 2, noise standard deviation 0.0004445 per real component.
I compared the [original stages][fits] with the [delayed stages][delayed].
For both shapes the saved first stage and the next starting misfit match
exactly. All six fixed links were already present.

| Fixed links | Free at 0.6 GHz | M at 0.6 GHz | Raw misfit there | Final raw misfit | Area error | Final check |
|---|---:|---:|---:|---:|---:|---|
| Star | 12 | 5 | 57.63 | 8,539.85 | 32.38% | Failed, crossing |
| Star | 6 | 2 | 88.83 | 43.22 | 2.37% | Passed |
| C shape | 12 | 5 | 28.14 | 35.86 | 3.14% | Passed |
| C shape | 6 | 2 | 3,562.51 | 35.86 | 3.14% | Passed |

The [first crossing][delay-report] was at 0.8 GHz, accepted step 37,
visible at 16,384 samples. Both held paths later opened 16, 22 and 28.
This comparison isolates release timing on those readings. It cannot
tell us whether storage freedom or update freedom caused the difference.

[Crossed X][comparison] passed at six links with area error 3.76% on
star and 2.36% on C. Star hit 120 accepted steps at three links and
settled at four. C missed the intermediate 0.6 GHz check and recovered.
A missed intermediate check alone should not end the fit.

The [six winning gains][picks] fell from 9.51 to 5.40 on star and
9.73 to 3.54 on C. All six choices nearly coincided. Eight of twelve
refinements warned about precision. The best recorded scores were
verified, with no guarantee of a global maximum.

The fixed and X runs differ in first links and acquisition timing.
The [nodal repeat][nodal] also changed the fixed-star outcome and left
five of eight endpoints unsettled. Neither comparison ranks sensors
independently of fitting policy.

## Proposed decision at C12

**Keep the five rows of the ring table as ceilings.** Permit an earlier
fourth pair and separate the stored mask from M. Everything below is a
proposal for the experiment driver. The spare-reading and one-noise-unit
checks are new heuristics to test, with no claim of calibrated confidence.

### 1. Admit readings in order

Buy the three crossed links. Each acquisition costs all five frequencies.
Mask unopened rows from fitting, scoring and decisions. Keep truth,
clean simulated fields and noise draws inside the acquisition service.
Only the link coordinates, released noisy values, known noise scale,
fit state and fixed model settings reach the controller.

Use the centred 65 mm start, recovered contrast, real 0.4 GHz band-1
warm-up, modal Müller and slider, no localization. Run the first
6-number stage.

For every prefix, finish when raw misfit reaches 1.21 per real value,
the predicted drop falls below 1e-8, no valid descent remains, or the
stage limit is reached. At full frequency keep the [usual settlement
rule][settled] and omit the early noise exit. Distinguish every stop.
On a valid partial result, admit just the next frequency for all owned
links. Carry the same shape, holds and contrast. Never restart.

### 2. Check support before freeing more coordinates

At entry to each new prefix, evaluate the carried state on those rows.
If already within the noise target, keep both bands. Otherwise compare
holding with the following choices up to this prefix's ceilings.

- Open the next stored block with the current M.
- Raise M one listed level within the open mask.
- Open both next levels together if allowed by the new mask.

Never let M exceed the table entry for the open mask. At a fixed mask,
opening M adds proposals. Opening the mask at fixed M changes slider's
least-squares solution, so even old directions can move differently.

Build one small atlas per decision. For each admitted frequency keep
the noise-scaled residual and Cartesian derivative including material.
Map these through each actual B6 preparation to form its coupled B8
matrix and signed gradient. Reuse fields and reciprocal rows. Include
the same fit penalty, constraints and damping in each restricted C9
solve. These are local proposals from one state, with no branch fits.

Use the following checks in order.

1. Require at least two more real data rows than free stored numbers
   including material. This leaves one spare complex reading.
   Apply this after the shared first stage. Row count alone cannot
   establish independence.
2. For each legal proposal project its predicted change in the
   noise-scaled readings off the span of the current B7–B8 data
   columns, including material. Scale nonzero columns to unit length
   and use an SVD with a relative cutoff of 1e-10. Exclude penalty
   and damping rows from this projection.
   Require a remaining norm of at least one and a larger predicted
   penalised decrease than holding at the same damping.
3. Prefer the passing choice with the fewest additional free numbers,
   then lowest M. Try its actual [slider move][trial]. Commit a release
   only with a valid C11 decrease on the **same rows**. If refused,
   retain the old state and bands, log the reason and fit at the old
   bands. A change of data never counts as an accepted step.

After a successful release, continue that stage. If it stalls above
noise with room below the ceilings, repeat the decision from the new
state within the same stage budget. Each release must advance a level.
A quiet prefix can leave some detail locked until more data arrive.

### 3. Buy information when support is missing

If no wider choice passes the first two checks above noise, and an
unopened level remains, spend **at most one** of the three additions
before full frequency. Only score at a valid state. Evaluate X on
the active frequencies in the next allowed stored mask,
keeping material, restricted prior and both physical neighbours. Freeze
other entries. Recompute the reach from this prefix's raw misfit and
row count. For an update-only decision use the current mask.

Use the candidate's predicted rows only. Save the state, active links,
prefix, mask, M, scores and winner before revealing its measurements.
Append the new link, re-evaluate the same prefix and try the decision
once more. Without support, fit at current bands and advance frequency
at the next stop. The score compares links of equal cost. It never
competes numerically with a predicted loss decrease.

At 1.2 GHz buy all remaining pairs one by one up to six. After each,
repeat the band checks and fit the enlarged measured set, even if the
previous set passed. Keep every frequency and every released coordinate.
With the full mask and catalog this is ordinary X. Where geometry limits
placements, rank only legal, available links. The [measured arc][arc]
excludes the near-coincident winners above.

### 4. Stop and retain failures

Keep the 120 accepted steps and 300 trials per stage. Charge failed
proposals, checks and choices. On a valid limit exit carry the state
with a flag. Reject invalid trials before commitment, including a
16,384-point crossing check for this test. It remains a sampled check.

Stop with the last safe state on failed warm-up, unusable base field,
invalid neighbours after 12 halvings, no positive verified legal gain,
unavailable reading or exhausted global budget. Keep failed records.
A refinement warning permits the best independently verified finite
candidate. Do not query a second pair to replace a bad observation.

Only six links at all five frequencies complete acquisition. Report
limited resolution separately if either ceiling remains closed.
For full success require all bands open, a simple curve, raw misfit at most
79.082 for 60 real values at both cutoffs, and predicted drops at most
1e-6 at both. Report a pass without settlement separately. These
[ring checks][comparison] differ from the [benchmark score][tg].

### Illustration, starting from actual star readings

1. [Three crossed links][star3] at 0.4 GHz give 1.775 on six values
   after warm-up. The target is 7.26. Advance to 0.6 GHz.
2. On entry the same outline gives 25.617 on twelve values, above
   14.52. Opening twelve numbers would leave zero spare readings.
   **This is where the proposal would ask for pair four.**
3. Score on two frequencies for the next 12-number mask. After pair
   four there are 16 real values. If mask-only passes, open 12 with
   M 2. If the next check also supports M 5, open it. Otherwise wait
   for 0.8 GHz. Then continue through 1.0 and 1.2 and pairs five and six.

Step 3 is hypothetical. The [saved fourth pick][star4] near 40.325°
used five frequencies and all 28 numbers. Reusing it as the early winner
would leak later information. The saved stages lack the per-frequency
Jacobians and alternative slider preparations needed to replay the test.

[Crossed C][c3] entered 0.6 GHz at 779.77 and would also buy pair four.
Both triggers follow from the small row count and excess misfit alone.
The atlas would first distinguish the possible releases after acquisition.
The weak direction could still be dominated by the prior on a short
prefix. Neither example establishes a better pair or a better outline.

## Smallest fair test

First check the plumbing without fitting. At a saved full state recover
the recorded X gain and active slider columns. At a prefix, changing
masked future readings or the truth file must leave the decision
unchanged. Check that a proposed mask-only release keeps M fixed,
and widening M alone preserves held entries.

Then use **four paths per case**. Two paths test a bundle. Four can
separate the value of choosing angles from changing the schedule.

| Schedule | Fixed additions | X additions |
|---|---|---|
| Existing five stages, then pairs | Crossed start, fixed sequence | Existing crossed X |
| Proposed measured release | Same fixed sequence when requested | Combined procedure |

Use TG-002 star and C shape at contrast 4, one new common noise draw
per shape, for eight paths. Freeze draw 40, fixed same-site additions
at 60°, 180°, 300° in that order, thresholds and code before looking.
These are design choices. Neither six fixed links at the start nor a
different initial triangle is a matched control.

All arms use the same three initial readings, [noise by arrival slot][draw],
same penalty, geometry checks, CPU thread, warm-up, fit limits and
30 complex readings. Share only identical prefixes and charge each arm
in full. Allow eight post-warm-up stages in total, one per frequency
and one per addition. Charge a split prefix as two stages. Cap total
wall time at 300 s per path including scoring and diagnostics.

Compare within each row for pair choice and within each column for the
schedule, including acquisition timing. If later decisions diverge these
are effects of the whole policy. Separating timing from band release
would need a further matched replay.

Freeze returns before truth scoring. Compare failures first, then
missing-plus-excess area, recovered contrast, time and accepted steps.
Log raw fit, settlement, crossings, all decisions and time spent choosing.
A useful signal requires no lost full success on either shape and a new
success or lower area error on both at equal reading budget, relative to
each single-change control. Report time even if accuracy improves.
One draw is a feasibility check only. No comparison was run here.

## What must change before that test

[Gain][gain] currently requires ten real values per link and [design
rows][jac] always use five frequencies. [Preparation][prepare] sizes
the map from the free count. It needs a separate M and a rectangular
map when the mask grows first. [Continuation][continue] and [replay][replay]
also assume every added link follows the full ladder.

Keep those changes in the experiment. Use the existing [slider API][slider]
and current modal rows. The [survey's nodal derivative][old-derivative]
and its per-frequency normalization do not implement this noise-scaled
slider calculation. No solver-default change is needed.

[early-code]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/experiments/shape_continuation/policy.py
[early]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/results/validation/shape_continuation/SC-017-atlas-controller/README.md
[survey]: ../../../../experiments/shape_continuation/atlas_survey.py#L50
[intro]: https://github.com/ShiyuanDeng/Neural-BEM/commit/5b852c045740a3acdfb80d19fd4fb98ffc069997
[survey-run]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/docs/iterations/shape_frequency_continuation/iteration_08/01_results.md
[survey-data]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/results/validation/shape_continuation/SC-022-atlas-survey/README.md
[c3]: ../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/fits/c_shape_2_3_X.json
[conditional]: ../../../../experiments/shape_continuation/atlas_survey.py#L71
[revision]: https://github.com/ShiyuanDeng/Neural-BEM/commit/e35eaef29e0043aa87e2a98af659273aebda53a5
[parsimonious]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/docs/iterations/shape_frequency_continuation/iteration_09/01_results.md
[storage]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/results/validation/shape_continuation/SC-035-state-band/README.md
[release]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/results/validation/shape_continuation/SC-038-update-band-release/README.md
[action]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/experiments/shape_continuation/action_atlas.py#L33
[finite]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/docs/iterations/shape_frequency_continuation/iteration_23/01_results.md
[rule]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/results/validation/shape_continuation/SC-043-prospective-band/run.py#L104
[negative]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/results/validation/shape_continuation/SC-043-prospective-band/README.md
[tail-history]: https://github.com/ShiyuanDeng/Neural-BEM/blob/143dda8752cb34b9d6c1a33170a9cf9f9eb3b115/docs/iterations/modal_atlas/iteration_06/01_results.md
[modal-atlas]: https://github.com/ShiyuanDeng/Neural-BEM/blob/bbf00cec66311e4aaaf20b313ab3dc9734c257b2/experiments/benchmark/ma007_atlas.py
[four]: https://github.com/ShiyuanDeng/Neural-BEM/blob/bbf00cec66311e4aaaf20b313ab3dc9734c257b2/solvers/bem_inverse/four_control_policy.py#L15
[paths]: https://github.com/ShiyuanDeng/Neural-BEM/blob/bbf00cec66311e4aaaf20b313ab3dc9734c257b2/results/validation/modal_atlas/MA-007/research18-001/actual_paths.json
[four-results]: https://github.com/ShiyuanDeng/Neural-BEM/blob/bbf00cec66311e4aaaf20b313ab3dc9734c257b2/docs/iterations/modal_atlas/iteration_07/06_research18_results.md
[removed]: https://github.com/ShiyuanDeng/Neural-BEM/commit/105af638090f0942ec934c15badea4d009c2d921
[chain]: ../../../reference/inverse_information_chain.md
[real]: ../../../../solvers/bem_inverse/real_only_policy.py#L99
[settings]: ../../../../solvers/bem_inverse/policy.py#L87
[noise]: ../../../../solvers/bem_inverse/policy.py#L222
[runner]: ../../../../solvers/bem_inverse/runner.py#L241
[frontier]: ../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L347
[warm]: ../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md
[slider]: ../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92
[modal]: ../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L112
[phase]: ../../../../solvers/bem_inverse/continuation_policy.py#L8
[carry]: ../21_continue_one_fit_to_six_pairs/plan.md
[comparison]: ../29_compare_adaptive_and_fixed_reception/results.md
[initial]: ../../../../experiments/choose_next_pair/mixed_circle.py#L106
[storage-ring]: ../../../../experiments/choose_next_pair/replay_wider_a.py#L34
[mask]: ../../../../experiments/choose_next_pair/mixed_circle.py#L128
[prepare]: ../../../../experiments/choose_next_pair/modal_fit.py#L83
[fields]: ../../../../experiments/choose_next_pair/modal_fit.py#L22
[original]: ../03_find_a_rule_for_the_next_pair_on_a_circle/results.md
[rival]: ../../../../experiments/choose_next_pair/sample_reception.py
[mixed]: ../24_choose_pairs_during_each_fit/results.md
[jac]: ../../../../experiments/choose_next_pair/modal_fit.py#L71
[gain]: ../../../../experiments/choose_next_pair/adaptive_pairs.py#L74
[fit]: ../../../../experiments/choose_next_pair/modal_fit.py#L116
[near]: ../../../../experiments/choose_next_pair/adaptive_pairs.py#L60
[search]: ../../../../experiments/choose_next_pair/adaptive_pairs.py#L118
[direct]: ../../../../experiments/choose_next_pair/rules.py#L153
[acquire]: ../../../../experiments/choose_next_pair/compare_reception.py#L145
[continue]: ../../../../experiments/choose_next_pair/adaptive_pairs.py#L162
[stage]: ../../../../experiments/choose_next_pair/modal_fit.py#L134
[default-stage]: ../../../../solvers/bem_inverse/fit_stage.py#L142
[fits]: ../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/fits/
[delayed]: ../../../../results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs/
[delay-report]: ../33_delay_shape_modes_on_fixed_pairs/results.md
[picks]: ../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/picks/
[nodal]: ../35_compare_nodal_reception/results.md
[settled]: ../../../../experiments/choose_next_pair/replay_wider_a.py#L133
[trial]: ../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L215
[arc]: ../37_check_fresnel_pair_geometry/results.md
[tg]: ../../../../experiments/benchmark/README.md
[star3]: ../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/fits/star_2_3_X.json
[star4]: ../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/picks/star_2_4_X.json
[draw]: ../../../../experiments/choose_next_pair/continuous_data.py#L44
[replay]: ../../../../experiments/choose_next_pair/compare_reception.py#L105
[old-derivative]: ../../../../solvers/bem_inverse/continuation/forward.py#L300
