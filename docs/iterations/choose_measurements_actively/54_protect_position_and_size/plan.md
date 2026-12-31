# 54 · Protect position and size together across the full grid

31 December 2026 · investigator-fresnel · before reporting [53][53]

Retain the user's [three measures, settings and repeatability test][51],
one centred start, free material, 50's general method and exactly six
links on each fresh path. No changes to shared defaults or page.

## Decision from acquired evidence

[53's comparison][compare] shows that choosing for radius and material
alone opened a near-diametric separation of 175° or 185°. The transmit
and receive directions nearly cancel in the [phase check][phase]. New
links then offered little location redundancy. The largest local centre
shift was 3.95 mm, up from 0.41 in [51][51]. Even the final mean
radius and material covariance determinant was larger.

## One joint choice rule

Return to the whole measured pool. At **every** choice minimise the
worst local covariance determinant on both centre coordinates, radius
and log material, after omitting one previous link at a time. Marginalise
shape and calibration with the current priors. This combines the two
roles without setting an exchange rate or forcing a separation. The
determinant rankings are invariant under a common local unit change.
Check scores independently in measurement space. Keep all keys and
save the winner before opening a link. No search over fits or settings.

Run full then the two disjoint transmitter masks. Reuse exact prefixes
and 50's fixed baseline. Compare mean disagreement and worst local shift
to 51 and 53, plus radius and material information and acquired deletion
error. For repeatability on a measure all three returns must reach 5%.
Assess this only after freezing, without choosing a favourable trial.

## Limits and reporting

At most nine new stages. Use 50's one-thread environment, numerical
limits, validity, clocks and data checks. Save all failures. Freeze
before the 144-link report and keep unscaled field errors too.
Use only the acquired evidence for decisions. No forward translation,
reference inputs, tuning on withheld fields or area scores. Retain the
position limit and conditional interpretation of the independent phase
calculation. If the joint policy cannot resolve the stability trade-off,
check whether any concrete independent measurement issue remains before
closing. Avoid further variations on these ranking rules.

Run in [46's environment][46] and keep [all records][out].

```bash
python -m experiments.choose_next_pair.rod_joint_information freeze
python -m experiments.choose_next_pair.rod_joint_information score
```

[46]: ../46_recover_coarse_rod/plan.md
[51]: ../51_test_matched_phase_choices/plan.md
[53]: ../53_separate_rod_size_and_material/plan.md
[compare]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/comparison.json
[phase]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/phase_position.json
[out]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/
