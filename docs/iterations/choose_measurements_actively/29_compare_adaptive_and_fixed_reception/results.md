# Two adaptive rules and six fixed sites on draw 2

30 December 2026 · [Plan](plan.md) · [Runner](../../../../experiments/choose_next_pair/compare_reception.py) · [Run record](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/state.json)

**All three C shape fits passed.** At six links the area errors were 2.36%
for information gain (X), 2.99% for the local sample rule (R) and 3.14% for all
six uniform same-site links from the start (F). Fixed star failed
the data check and its outline crossed itself at fine resolution.
Star remains unranked. Each shape has one draw. R and X began with
identical crossed readings and fitted states. F also differs in the
initial links and timing of acquisition.

## Six-link endpoints

Area error is missing plus excess area as a percentage of true area.
The two raw misfits use trace cutoffs 24 and 48. Both must be at most
79.082 for 60 real values, with a valid fit. Steps include the warm-up.

| Shape | Arm | Area error | Contrast | Misfit 24 | Misfit 48 | Check | Steps | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Star | X | 3.76% | 3.9881 | 24.812 | 24.813 | pass | 242 | 75.74 |
| Star | R | 3.68% | 3.9479 | 22.863 | 22.863 | pass | 298 | 94.14 |
| Star | F | 32.38% | 3.6279 | 8539.849 | 8509.332 | fail | 134 | 74.12 |
| C shape | X | 2.36% | 3.9976 | 28.926 | 28.926 | pass | 240 | 111.23 |
| C shape | R | 2.99% | 3.9935 | 32.479 | 32.479 | pass | 232 | 96.51 |
| C shape | F | 3.14% | 4.0086 | 35.862 | 35.862 | pass | 87 | 11.07 |

Wall time includes acquisition, choices, checks and writing. All five
passing ends also met the separate settlement check. These times describe
this run on one CPU thread per fit.

## How X chose each new link

The first three readings were 0°→120°, 120°→240° and 240°→0°.
All three entered the warm-up together. The three-link area errors were
5.86% on star and 5.58% on C shape. Both passed. For each addition,
[the rule](../../../../experiments/choose_next_pair/adaptive_pairs.py)
used its own last fit and two nearby states with physical x/y moves.
It scored one prospective link at a time and refined both angles
continuously. Each decision was saved before acquiring the new reading.

| Shape | Added link | Tx degrees | Rx degrees | Gain | Area error after fitting |
| --- | ---: | ---: | ---: | ---: | ---: |
| Star | 4 | 40.32464 | 40.32465 | 9.51317 | 3.95% |
| Star | 5 | 325.56361 | 325.56361 | 7.25864 | 3.80% |
| Star | 6 | 273.84050 | 273.84049 | 5.40330 | 3.76% |
| C shape | 4 | 208.72266 | 208.72267 | 9.72950 | 3.91% |
| C shape | 5 | 183.56434 | 183.56434 | 5.31350 | 2.90% |
| C shape | 6 | 278.91321 | 278.91321 | 3.54222 | 2.36% |

All six additions passed the data check. All Tx/Rx gaps were below
0.000011°. The [choice records](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/picks/)
retain both neighbours, grid and refinement scores. Five choices
needed one halving and one needed none. No neighbour remained invalid.

Eight of twelve refinements reported precision loss. The selected
positions had the highest recorded gains among grid and refinement
endpoints. A separate calculation in reading space agreed with all six
winning gains within 7 × 10⁻¹¹. This does not establish exact optimality.

## Fixed sites and failures

F used 0°, 60°, 120°, 180°, 240°, 300°, with a co-located transmitter and
receiver at each site. All six links were present before the warm-up.
The five stages used 12, 24, 36, 48 and 60 real values. No later pair
was added. X and F share three starting sites but no initial link.
Noise was assigned by ordered slot as recorded in the [observations](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/observations/).

- [Fixed star](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/fits/star_2_6_F.json) first missed
  the data check at 12 numbers. The final stage refused all 15 trials.
  At 16, 22 and 28 numbers the outline was simple at 512 and 1,024
  points but crossed at 16,384. The absolute polygon area difference
  after repair was about 0.000046 mm². The original states are preserved.
- X star reached 120 updates at its first 28-number stage. It passed
  the data check there and settled at the next addition. X C shape
  missed the intermediate check at 12 numbers and F C shape at six.
  No other saved stage showed a fine crossing.

## Method and evidence for X and F

The 03:18–03:22 UTC launch used [activity 27](../27_use_modal_slider_for_placement/results.md)
on CPU, TG-002 star and C shape, true contrast 4 estimated, draw 2 and
noise 0.0004445 per real component. Each fit began once from the
centred 65 mm circle at contrast 2. Band-1 warm-up at 0.4 GHz,
no localisation. Modal Müller and slider throughout. The five cumulative
frequencies 0.4 to 1.2 GHz released 6, 12, 16, 22 and 28 numbers.

The [fit records](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/fits/) and
[scores](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/scores/) preserve all 26 stages.
All 676 accepted slider moves replayed exactly, including held entries.
Every carry and reading prefix matched. The largest relative difference
in replayed cost was below 4.3 × 10⁻¹⁶. The largest absolute reading
difference was below 7.1 × 10⁻¹⁷. All 60 hashes in the first manifest matched.

## Active EM sensing with 24 local alternatives

The user chose one centred start and 24 candidates. We adapted
`examples/rank_pairs.py` and `uncertainty/compatible.py` from sibling
repository `active-em-sensing` at `d7ce3e8`. The [R driver](../../../../experiments/choose_next_pair/sample_reception.py)
uses the same TG-002 modal slider fit as X. The starting readings,
warm-up and five initial stage endpoints matched X exactly on each shape.
After each decision only R’s own outline and material continued.

**All six choices used a verified local sample.** At each decision
12 random directions and their opposites gave 24 alternatives around
the current fit. All 144 passed after up to three attempts per direction,
294 direct checks in total. None entered the main fit. No fallback ran.
These samples describe local uncertainty. The experiment did not search
for a separate minimum or establish that a second solution exists.

### What R chose

The area column gives the symmetric difference between the current
outline and its most different compatible sample. It uses no truth.
Raw and profiled gaps are squared differences in noise units before
and after linear compensation. The last column scores the continued
fit against truth only after acquiring the new link.

| Shape | Added link | Tx degrees | Rx degrees | Area (mm²) | Raw gap | Profiled gap | Area error after fitting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Star | 4 | 283.84810 | 283.84656 | 369.66 | 48.891 | 2.563 | 5.78% |
| Star | 5 | 7.50136 | 7.50150 | 289.10 | 10.729 | 2.119 | 4.66% |
| Star | 6 | 33.49215 | 273.57509 | 255.93 | 30.355 | 4.743 | 3.68% |
| C shape | 4 | 219.65380 | 219.65380 | 279.04 | 30.451 | 1.927 | 2.78% |
| C shape | 5 | 256.07830 | 256.07832 | 198.05 | 30.918 | 4.542 | 2.66% |
| C shape | 6 | 212.34691 | 212.34687 | 130.30 | 13.512 | 5.552 | 2.99% |

All full-frequency R states passed. Star reached the 120-update limit
at three and four links, then met the settlement check at five and six.
No R stage outline crossed at any of the three checked resolutions.
The [choices](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/picks/) retain all sample attempts and scores.

### What was shared and what was adapted

- The seed 20261221, signed directions, linear step size and nonlinear
  shrinkage follow the sibling example. Each trace here contains one
  link’s five complex readings. On every link the increase in squared
  residual had to stay within the mean original squared residual per
  link. The 28 coordinates, geometry checks and prior widths come from
  our ring model. We also required the 95% check at both resolutions.
- The selected sample had the largest symmetric area difference from
  the centre above a numerical floor of 0.000001 mm². The field
  difference was scored after a local least-squares adjustment at the
  centre, charging for changes to old readings and prior rows.
- R and X used identical angular grids, refinement seeds and tolerances.
  All six winning R refinements reported precision loss. Each improved
  on its grid maximum by at least 0.0011. The score at the chosen angles
  agreed with an independent reading-space calculation within 6 × 10⁻¹⁰.
  The angles are the best recorded endpoints, with no claim of exact
  continuous optimisation.

### Checks on the 03:37–03:40 UTC launch

Four [unit tests](../../../../experiments/choose_next_pair/test_sample_reception.py)
passed. We checked the sampling calculations against the sibling code,
then reconstructed every final proposal from its signed direction and
saved scales and checked the direct per-link residuals. The sibling’s
`profiled_gap` reproduced all 7,776 grid scores and six picked scores
within 3.6 × 10⁻¹⁰. No sibling file or shared solver default changed.

All 517 accepted slider moves in the 16 R stages replayed exactly.
The largest relative cost difference was below 3.8 × 10⁻¹⁶ and the
largest absolute reading difference below 9.9 × 10⁻¹⁷. The final
[manifest](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/state.json) matched all 91 hashes, including
the original X and F records. Code is in `c2f278a69`, R evidence in
`af05c2a7f` and X and F evidence in `e4a3a2572`.
