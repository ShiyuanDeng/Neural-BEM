# Compare adaptive and fixed reception

30 December 2026. The user requested two comparisons on the same two
shapes. Both pages share X. The coordinator confirmed “Three crossed
readings at the start, then one link per new pair” for X, six fixed
same-site links for F and “The original rival-based rule from the
Active EM sensing report” for R. The visualiser owns activities 30 and 31.

## Records for the visualiser

Read `results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception/`.
Use `{shape}_2_{pairs}_{arm}.json` in each folder. Shapes are `star`
and `c_shape`. X and R have counts 3–6 if completed, F only 6.

- `observations/` contains **physical** `stations` (ordered Tx, Rx
  degrees by site), `slots` (Tx index, Rx index), `pairs` (angles
  sorted within each link for reciprocal calculations), `noise_slots`,
  `real` and `imag` by frequency then link. For X and R the first
  stations are [[0,0],[120,120],[240,240]], slots [[0,1],[1,2],[2,0]].
  New pairs append [Tx,Rx] with slot [j,j]. F has six diagonal slots.
- `fits/` uses [24’s format](../24_choose_pairs_during_each_fit/plan.md)
  with start, warmup on the initial count, five stages there and one at
  each addition. Each stage includes q, start_M, M, M_fine, N, free,
  steps, stop, valid, passes and accepted slider moves.
- `scores/` gives area_pct, errors, contrast, valid, passed, limit,
  misfit, fine_misfit, outline_checks, and states keyed by start,
  warmup where present, and stage_1 through stage_5 as applicable.
- `picks/` uses the **incoming** pair count 4–6. X retains 24’s states,
  end_problems, halved, grid_sites, grid_gains, gain, pair, refinements
  and links_added. Rows are Tx, columns Rx. No picks for F.
- R records decision, reason, rule, pool, rival or null, grid_sites,
  grid_gains or null, pair, gain and fallback distance where relevant.
  Pool entries identify the source, q, misfit, fine misfit, limit, pass
  and distance. A fallback must be labelled as such.
- `state.json` has status, per-arm progress, failures and sha256 by
  repo-relative path for inputs, modules and outputs. A stop preserves
  the prefix and `failures/` records the incoming count and reason.
  Use the final manifest once all arms have been resolved.

## Questions and fixed choices

Which locations and checks does each path reach? Can a real rival be
found under the allowed search? Show each path, including failures,
without a ranking from one noise draw. Each comparison uses the same
saved X path. No truth in selection or fitting, no earlier choices,
ten-number proxies, restart grids or shared solver changes.

- **F** acquires all six links at 0°, 60°, 120°, 180°, 240° and 300°
  before the warm-up. One co-located Tx and Rx per site. All six enter
  every stage. The user said in [05](../05_fit_six_fixed_pairs_at_once_against_the_rule/plan.md)
  “for fixed you literally just dont add more sensors during optimisation”.
- **X** acquires 0°→120°, 120°→240° and 240°→0° together as in
  [26](../26_start_with_crossed_pairs/plan.md). Choose one new link
  at a time with [27’s current information rule](../../../../experiments/choose_next_pair/adaptive_pairs.py),
  scoring the current 28-number fit and both physical x/y neighbours
  over the ordered 10° grid and continuous refinements. Keep any stop
  after twelve halvings. Never substitute another location.
- **R is on hold** pending the coordinator’s clarification. The
  [report](../source_report_active_em_sensing.md) requires separate
  passing answers on the same data. Activity 03’s original
  [profiled gap](../../../../experiments/choose_next_pair/rules.py)
  scores the remaining prediction difference after allowing the fitted
  parameters to adapt. A single endpoint cannot supply a rival. Neither
  intermediate iterates nor X’s nearby states qualify. Without a second
  real fit there is no rival decision. The report’s decision loop stops
  on agreement. For a six-link illustration the [companion instructions](../source_experiment_instructions.md)
  and [default no-score branch](../../../../experiments/choose_next_pair/run_round.py#L329)
  instead allow a labelled farthest-pair fallback. Proposed fallback
  uses 03’s 630 distinct unordered pairs on the 10° ring, maximising
  the minimum two-angle distance to acquired links with either Tx/Rx
  ordering and taking the first tie. No R acquisition before clarification.

## Method and checks

Use TG-002 star and C shape, draw 2, real data with noise 0.0004445
per component by ordered slot. X and R share the three initial crossed
noise slots. F has no common initial link with X or R. Assign F’s
0°, 120°, 240° the original diagonal slots 0, 1, 2 and 60°, 180°,
300° the remaining diagonal slots 3, 4, 5. Simulation uses the modal
ring at trace cutoff 64, contrast 4, separately from the fit.

Use [27’s CPU fit](../27_use_modal_slider_for_placement/results.md)
on one thread. Start once from the centred 65 mm circle, contrast 2
estimated, band-1 warm-up at 0.4 GHz and no localisation. Modal Müller
and slider throughout, cumulative 0.4 to 1.2 GHz in 0.2 GHz steps,
6, 12, 16, 22, 28 numbers. Keep the penalty, speed and material limits,
120 updates or 300 trials per stage, early noise stop of 1.21 per value
at the first four stages, full stop at five frequencies. Carry the
entire outline and material with all numbers and frequencies active.

Check the exact starts, links, noise, prefixes, holds, moves and carries.
Check misfits at trace cutoffs 24 and 48, coefficient windows 48 and 96,
and the 95% limit at both. Compare independent cost to 1e-6 relative.
Check outline crossings at 512, 1,024 and 16,384 points. Keep flags
even when the fit continues. A successful record explains each choice
and reproduces the state or records precisely where it stopped.

## Budget and commands

Two shapes by three arms at most. Start X and F only, four fits.
No extra timing fits. Write results.md here and keep all raw records
at the path above.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
out=results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception
python -m experiments.choose_next_pair.compare_reception --out "$out" --arms X F
```

## Scope of the first launch

The user subsequently allowed “multiple starts only for the rival
search, keeping the main fit centred”. The sibling repository at
`d7ce3e8`, examples/rank_pairs.py, uses a verified local perturbation,
includes prior rows in the gap and raises when no distinct sample
exists. It has no farthest fallback. Hold R pending clarification.
This launch runs only X and F using the command above. The checks
read truth only after each measured fit and never return scores to
the picker. File hashes include the solver modules and each output.

## Confirmed R design before its launch

After comparing the report with the sibling repository, the user asked
“shall we start with circle then from there compute 24 candidates?”
and left the smaller choices to me. Use the **local sample rule** from
`active-em-sensing` at `d7ce3e8` (`uncertainty/compatible.py`,
`examples/rank_pairs.py` and `design.py`). This resolves the hold above.
There is one centred fit per shape. The 24 candidates are alternative
states around the current fitted answer, never starts for new inversions.
No sample replaces the main fit. They do not demonstrate separate minima.

- R uses exactly X’s crossed readings at three and the same solver,
  physical constraints, prior widths, five frequencies and stopping
  rules. Assert identical initial data and all five initial fitted
  stages. Make its own decisions after three, four and five links.
- At each decision use the sibling defaults of 12 Gaussian directions
  and their negatives, seed 20261221, in the current fit’s regularised
  Gauss–Newton metric. Use the 28 physical coordinates and log material.
  Scale both signs together into legal geometry, then shorten each ray
  using its linear prediction and up to three direct checks. Compare
  each link’s five complex readings as one trace. Allow an increase
  of at most the mean original squared residual per link on any link.
  Save all attempts. Check geometry at 16,384 points as well.
- Also require the main fit and selected sample to pass the 95% data
  check at both modal resolutions. Use the largest symmetric difference
  in area from the centre among verified samples (512-point polygons,
  above 0.000001 mm² to ignore numerical equality). This local distinction
  is separate from the report’s test for competing solutions. Stop if
  no eligible pair of states exists. No farthest fallback.
- Predict the difference at each proposed new link. Use the fitted
  centre’s Jacobian for both old and new observations. Append the
  inverse prior widths from X to the whitened old rows. Score the
  squared residual after a linear least-squares compensation as in the
  sibling’s profiled gap. Use the same 36 by 36 ordered grid, seeds and
  continuous BFGS refinements as X. No future reading enters this choice.
  Verify each winning score separately. Two R fits, at most six choices
  and 144 proposals with up to three checks each. No full refits of
  candidate states. Preserve X and F, including their hashes.

For the visualiser, `picks/*_R.json` has `decision` (rival or stop),
`reason`, `rule`, `settings`, `main_passed`, `pool` (24 entries),
`counts` (run, passing, distinct), `rival` (zero-based pool index or
null), `rival_q`, `grid_sites`, `grid_gains`, `pair`, `gain`,
`refinements` and `links_added`. Each entry includes `q`, `misfit`,
`fine_misfit`, `limit`, `valid`, `simple`, `passed` (all checks),
`distance` (mm²), `distinct`, `source` and `attempts`. The key
“rival” here means a verified local sample only. Name it as such on
the page. Use the same environment as above.

```bash
python -m unittest experiments.choose_next_pair.test_sample_reception
python -m experiments.choose_next_pair.sample_reception --out "$out"
```
