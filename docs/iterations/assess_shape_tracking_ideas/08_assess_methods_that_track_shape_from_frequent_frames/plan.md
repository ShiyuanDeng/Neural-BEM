# Assess methods that track shape from frequent frames

20 December 2026 · investigator-codex · Reading study

The user wants to detect movement in real time. Can frequent data tell us how
the current Fourier coefficients are changing, so we can predict smooth motion?
The user asked for conventional solutions and selected GPT-6.3 Astra at high
effort with Claude Opus and Sonnet readers. No frame interval was specified.

## Questions and comparisons

1. What has tracked a moving boundary from sequential scattering measurements,
   electrode voltages or nearby observations? Separate rigid pose, deformation,
   conductivity images and measured points on a contour.
2. For each method, record the state (including rates and material), motion
   assumptions, prior, noise, derivatives, data per update, cost and failure modes.
3. Compare carrying the last answer with four changes. Use successive data
   differences through B7–B8, forecast from past shapes, filter shape and rate
   together, or cap the Gauss–Newton corrections. Identify what is available
   before a new frame arrives. Check the [chain](../../../reference/inverse_information_chain.md)
   against the current slider, material, stage loop and tracking driver.
4. Would normal motion, equal arclength with a pinned origin, or registration
   keep a change of labels from looking like motion? Address the kite in
   [check 4](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md)
   and the one-step Kalman comparison in check 2.
5. How often must a complete observation arrive for each method? Count forward
   and Jacobian batches, trials and any reuse. Check the reported 45 s at 13.3
   and 7–56 s at 4. Keep acquisition time, fit time and projected costs separate.
6. What one or two single-change tests could disprove the recommendation on
   [07's turns](../07_test_tracking_a_turning_target_at_permittivity_4/plan.md)
   or 09's planned smooth deformation? Give a budget and a failure rule.

## Reading and checks

Start with the [user's document](../01_assess_what_to_borrow_from_fourier_shape_tracking/source_fourier_shape_representations_in_motion_capture.md),
[clean turns](../03_test_tracking_a_turning_target_from_a_known_first_frame/results.md)
and [noisy turns](../06_test_tracking_under_measurement_noise/results.md).
Search by measurement and state, then follow references to original papers,
books or official texts. Use public topic terms only. Check the suggested
dynamic EIT, microwave difference imaging, continuation, time-varying
optimisation, moving horizon, Kalman and particle contour methods.
For each claim used, reopen the primary text, locate a short exact quote and
page or equation, and check assumptions in context. Mark inaccessible leads
and distinguish our cost estimates and proposed adaptations from paper results.

The coordinator has paused Herdr until access is confirmed. Start the reading
independently now. After confirmation open two visible panes in w7 only.

- **lit-opus** (Claude Opus) — check the equations in dynamic impedance
  tomography and Fourier boundary filters. Identify what is actually carried,
  whether rates or conductivities are fitted, and how many forward and derivative
  evaluations are needed. Write `sources/opus_eit.md`.
- **lit-sonnet** (Claude Sonnet) — search broadly for tracking in inverse
  scattering and time-lapse microwave imaging. Fetch papers, separate shape
  from pose and image changes, and document the best direct precedents in
  `sources/sonnet_scattering.md`.

Each reader must give primary links, short quotes with locations, limits and
a handoff under its own name. Report permission prompts to the coordinator.
Close only the two new panes after handoff. I will check both notes, cover
optimisation and contour tracking, and rank by accuracy risk and work saved.

## Budget, commands and output

Zero fits, zero GPU use, no solver changes or authors' code. Read saved TG-002
records with one small CPU script. Recount timings and available work counts.
If the stored curves allow it, check the effect of relabelling on a forecast.
Run from this folder with `python3 checks.py > checks_output.txt`.
Use `rg -n` and `sed -n` on the named code and records. No new raw run.

Keep this plan, the script and output, source notes and `assessment.md` here.
The study is complete when the ranked table answers all six questions, each
claim can be checked, and each proposed test states a baseline, work budget
and an unaligned area-error rule counting gaps. Send the plan commit first.
Commit by path locally only. Independent review follows the assessment.
