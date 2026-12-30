# Crossed adaptive links and six fixed sites on draw 2

30 December 2026 · [Plan](plan.md) · [Runner](../../../../experiments/choose_next_pair/compare_reception.py) · [Run record](../../../../results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/state.json)

**Both C shape fits passed.** At six links the area errors were 2.36%
for the crossed start with information gain (X) and 3.14% for all
six uniform same-site links from the start (F). Fixed star failed
the data check and its outline crossed itself at fine resolution.
Star remains unranked. Each shape has one draw. The two arms differ
in initial links, timing of acquisition and later positions.

## Six-link endpoints

Area error is missing plus excess area as a percentage of true area.
The two raw misfits use trace cutoffs 24 and 48. Both must be at most
79.082 for 60 real values, with a valid fit. Steps include the warm-up.

| Shape | Arm | Area error | Contrast | Misfit 24 | Misfit 48 | Check | Steps | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Star | X | 3.76% | 3.9881 | 24.812 | 24.813 | pass | 242 | 75.74 |
| Star | F | 32.38% | 3.6279 | 8539.849 | 8509.332 | fail | 134 | 74.12 |
| C shape | X | 2.36% | 3.9976 | 28.926 | 28.926 | pass | 240 | 111.23 |
| C shape | F | 3.14% | 4.0086 | 35.862 | 35.862 | pass | 87 | 11.07 |

Wall time includes acquisition, choices, checks and writing. All three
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

## Method and evidence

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
difference was below 7.1 × 10⁻¹⁷. All 60 input and output hashes matched.

## Active EM comparison status

R was held out of this launch. At sibling commit `d7ce3e8`,
`examples/rank_pairs.py` uses a verified local sample with the largest
symmetric area difference from the fitted centre. It includes prior rows
and stops without a distinct sample. The source report’s multistart
rival proposal and the companion’s farthest fallback are different.
No R pick or finding is implied by the X and F results.
