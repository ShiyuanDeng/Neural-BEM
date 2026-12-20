# Plan: assess what to borrow from Fourier shape tracking

Opened 20 December 2026 by the coordinator. Carried out by `investigator-claude` (Fable 5.2).

## The user's words

"now another potential direction:", followed by the doc. For the XShapeEnc doc of
19 December the user asked for the same kind of work: "ask a fable subagent to acc think how would
those experiments/ideas potentially contribute to our work, if an idea turns out to be interestingf
we can even change the problem for it." This plan applies that request to the new doc.

The doc is [source_fourier_shape_representations_in_motion_capture.md](source_fourier_shape_representations_in_motion_capture.md),
pasted by the user on 20 December 2026. Its main suggestion for us is in "Link to boundary inverse
scattering with a Fourier curve": a damped Gauss-Newton step is a Kalman update (its equation 11),
so a fit could carry one trust level per coefficient, and a sequence of scans of a moving object
could start each frame from the predicted shape.

## Questions

1. What would the doc's ideas change in our image or area error? This is the standing objective;
   hole counts and topology are diagnostics only. Take at least these ideas:
   - the damped step read as a Kalman update, with one trust level per coefficient in place of a
     single damping value;
   - carrying that trust from one fit stage to the next (warm-up, ladder, full catalog, cleanup),
     read as "frames" of a static problem;
   - a prediction model per harmonic (random walk, similarity rule, decay per harmonic);
   - the doc's proposed experiment: a sequence of scans of a moving or deforming object, each frame
     started from the predicted shape.
2. Which line does each one serve: the TG-002 single-object, multi-frequency benchmark, or the
   single-view, several-body material map of `recover_multiple_interfaces`?
3. Are the doc's statements about our solver true? In particular: does our step match its
   equation 11 (our C9 damping metric is the diagonal of `H_GN` with a floor, not the identity), and
   does our geometry update pin the curve parameter as the doc assumes (`slider` keeps the relative
   speed change even; `resize` crops coefficients without an arclength refit)?
4. Does the view fit our plan 02 finding? There, the fit held the truth from every entry point, the
   band-3/4 outline starts recovered four of six misses, and near starts were lost in the warm-up and
   ladder while the fitted contrast drifted from 13.3 to between 15 and 66. Would per-coefficient trust
   carried across stages, or a prior on the contrast, keep those starts? How does this relate to the
   untested follow-up of fixing the material at its true value?
5. Is any idea worth changing the problem for, for example from one static scan to tracking a moving
   object? If so, which problem, what would it show about image or area error that the static
   problem cannot, and what would the first test be?

## Settings and limits

- Reading and thinking only. No solver runs, no network training.
- Small numeric checks of the doc's formulas, or of how our step relates to them, are allowed
  (EMNerf env). Record each one with its output in the assessment.
- Read the code before stating what it does: the A1 to C12 chain in
  `docs/reference/inverse_information_chain.md`, then `c9_lm.py`, `fit_stage.py`, the `slider`
  update, `real_only_policy.py` and `runner.py`. Say for each function whether it is on the default
  path.
- Reuse saved evidence: the plan 02 results in
  `docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/` and
  `results/bem/truth_band_starts/2026-12-19/`.
- Papers may be read online. Do not clone or run anyone's code without the coordinator's approval.
- The legacy workspace is for history only, as `AGENTS.md` says.

## Output

`assessment.md` in this folder: a ranked recommendation with reasons, not a survey. For each idea:
what it would change in our image or area error, which line it serves, its cost, and its first
falsifiable test. A section on changing the problem. Any experiment it recommends is proposed in a
new activity with its own `plan.md`, not run here. A test that leaves TG-002 or the current topic
needs the user's word, which the coordinator will ask for.

## Run budget

None. One assessment document.
