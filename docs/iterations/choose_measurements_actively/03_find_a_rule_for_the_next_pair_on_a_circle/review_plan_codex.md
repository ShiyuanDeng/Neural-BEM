# Review of the next-pair plan

**Keep round 0 running. Change the following before round 1.**
Reviewer-codex, 26 December 2026. I read [the plan](plan.md) and
[scene](../../../../experiments/choose_next_pair/scene.py) at `d2c301248`
against [the brief](../brief_next_sensor_pair.md). No fits or GPU work.

## Before round 1

1. **Keep unopened data out of the noise scale used to pick.**
   [Lines 21, 30 and 45](plan.md#setting) define noise from the clean
   table of this body and give the fitter `eta`. Passing that exact scale
   reveals the strength of unseen echoes through the pass test, rival
   and fallback. Equal access across arms still leaks information.

   Keep the simulated 5% noise. Use an independently calibrated scale
   or an estimate from the opened pairs for fitting and picking. If
   using an estimate, call the pass line nominal. With opened values
   fixed, changing hidden entries must leave the pool and pick unchanged.
   Mark round 0 as using the true noise scale if it did.

2. **Fix the rival, return and fallback before scoring.**
   [Round 0](plan.md#round-0-the-practice-check) asks whether *any*
   two passes differ. Compare the extremes, as [E2 does][extremes].
   With passing areas 1, 1.15 and 1.35, the middle can fit best and
   have no rival itself. Count that distinction in the trigger rate.

   State whether stationarity is required, order the pair by a fixed
   data-only rule, and break ties by start index. Define the returned
   fit and the pick with zero passes or no rival. Keep every shape in
   the comparison, with a common failure score or explicit failure rule
   if no fit is valid. Truth-started fits stay diagnostic.

3. **Check the user's free score directly.** [Line 63](plan.md#rules)
   gets the direction right. Use the prediction difference, both
   Jacobians at state 1, the actual regularisation rows if any and
   consistent real and imaginary rows in noise units. Leave all eight
   variables free. Do not inherit [E1’s][old] rival derivative, weak
   prior or per-view scaling, or use step damping as regularisation.

   Compare scores against the [stated least-squares minimum][formula]
   on synthetic matrices, including a rank-deficient one. That minimum
   still works when the inverse does not. Name the held quantity in the
   separate rival arm. A nonlinear score may use predicted observations
   only. Reserve actual unseen observations for the ceiling and checks.

4. **Make the main comparison reproducible.** [Lines 58–68](plan.md#rules)
   name the right baseline. Specify the fixed sequences searched and
   choose the best by the same development objective and budgets.
   Include the strongest static competitors. Freeze one sequence per
   starting layout before scoring fresh shapes. A best pick per shape
   is the ceiling. A coarse ceiling bounds only that candidate set.

   Use the same initial pairs, eligible grid, noise draw per shape and
   pair, start bank, fitter and work limits. [Draw the bank once][bank]
   and slice it, since changing the requested count changes earlier
   starts. Share a pool only for identical opened histories. After
   picks diverge, refit each arm on its own measurements.

   Charge each arm its own elapsed fitting and choosing time, including
   rival search, fallback, scoring and retries. Charge shared work once
   per arm that needs it. A fixed sequence needs no online search.
   Match hardware and batch size, finish GPU work before timing ends,
   and keep offline tuning, simulation and truth checks separate.

## Before confirmation

The [seed blocks](plan.md#shapes-and-the-confirmation) are disjoint.
Freeze the exact block, sample count, budgets, weights, failure rule,
one primary rule and fixed comparator before opening it. Resample
paired shapes with all their budgets and repeats together. Keep failed
confirmations and count all tries.

**Replace “equal error within the interval” on line 76.** An interval
that includes zero can also allow a large loss. For a speed claim,
predeclare the largest acceptable increase in area error. Require the
upper confidence bound on added error below that margin and the upper
bound on paired time difference below zero, rule minus fixed. Otherwise
keep speed descriptive. Use a prespecified primary claim or account
for testing both routes to a win.

[extremes]: ../../../../experiments/tell_missed_from_ambiguous/checks.py#L60-L64
[old]: ../../../../experiments/choose_measured_views/scores.py#L275-L328
[formula]: ../brief_next_sensor_pair.md#the-users-words
[bank]: ../../../../experiments/choose_next_pair/scene.py#L137-L145
