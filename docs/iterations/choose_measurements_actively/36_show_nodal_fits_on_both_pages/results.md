# Pages 30 and 31 now show the nodal solver, in 0.49 to 4.15 seconds

30 December 2026 · [Plan](plan.md) · [Activity 35, the fits](../35_compare_nodal_reception/results.md) · [Film script](../../../../experiments/choose_next_pair/video_against_crossed.py) · [Clock script](../../../../experiments/choose_next_pair/show_runtime.py)

**Every runtime on both pages is now a few seconds or less, and every fit passes the data check. One outcome changed: the star with six
fixed pairs passes, where the modal solver got stuck and failed.** I ran no fit. All four films, clocks, tables and texts are new.

![The star with six links each. The fixed fit on the left now passes](figures/fixed_star_now_passes.png)

## Where they are

The same addresses, still private to the user.

| Page | Address | Version before | Version now |
|---|---|---|---|
| 30, Active EM rule against ours | https://claude.ai/artifact/LJNhQktH9gMfq5KY2eJw8M | `1798635376-b930` | `1798636048-8fa9` |
| 31, six fixed pairs against ours | https://claude.ai/artifact/8KooZEYMwCLsimT2z3pXtN | `1798635380-d9e0` | `1798636052-d72e` |

Page 26 was not touched. It is still at `1798635371-ca19`.

## Runtime and outcome, nodal now and modal before

| Page | Shape | Side | Fit | Choosing | Sum now | Sum before | Iterations | Area error now | Before |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 30 | Star | Active EM rule | 1.07 s | 2.73 s | **3.80 s** | 90.32 s | 135 | 3.7% | 3.7% |
| 30, 31 | Star | Our rule | 1.00 s | 0.61 s | **1.61 s** | 72.14 s | 118 | 3.8% | 3.8% |
| 30 | C shape | Active EM rule | 1.20 s | 2.95 s | **4.15 s** | 91.43 s | 194 | 3.0% | 3.0% |
| 30, 31 | C shape | Our rule | 0.96 s | 1.29 s | **2.25 s** | 105.91 s | 177 | 2.4% | 2.4% |
| 31 | Star | Six fixed pairs | 1.06 s | 0 | **1.06 s** | 61.03 s | 174 | **2.4%, passes** | **32.4%, fails** |
| 31 | C shape | Six fixed pairs | 0.49 s | 0 | **0.49 s** | 9.12 s | 75 | 3.1% | 3.1% |

- **No total stands out.** The longest is the Active EM rule. About four fifths of its choosing time goes into making and checking 24 samples.
- **Both solvers chose the same places,** to within 0.03°, at all twelve choices.
- **The order on the star has turned.** With six links, the fixed pairs end at 2.4% and our rule at 3.8%. On the C shape it is 3.1% against 2.4%.
- **The later schedule makes no difference here.** The star passes with 2.4% either way, in 0.79 s instead of 1.06 s. The C shape stays at 3.1%, in
  0.53 s instead of 0.49 s. The box on page 31 now says this, and that the schedule was needed with the modal solver.

## What changed on the pages

- The solver is named in every film, beside both clocks, over the tables and in the notes. The notes also say that the short warm-up at
  0.4 GHz still uses the modal solver, as on page 26.
- Page 31 no longer tells of a stuck star, a crossing outline or refused steps. Page 30 no longer tells of step limits or of a fit
  timed twice.
- Each page gives the modal totals in one note. The modal films are in git at `dc2fcccc6` and in the older page versions.
- “Loss”, the sensor grid at the beginning, the constant score map, both shapes and full screen are as in activity 34.

![The clocks name the solver, here in full screen](figures/clocks_name_the_solver_full_screen.png)

## Limits

- **No speed ranking.** Everything was timed once. Our rule's fits and times come from activity 26, the left sides from activity 35. The
  warm-up of the fixed pairs was timed in activity 29.
- **The clocks move at the ends of steps.** The new left fits also saved times inside a step. Our rule's fits did not, so both sides keep to
  step ends.
- Sums are added from rounded parts, so that each table adds up. The Active EM totals show 3.80 s and 4.15 s. Unrounded they are 3.807 s and 4.157 s.
- **Passing is not settling.** At six links, only the two C shapes of page 31 meet the separate test for a settled fit. The pages say so.
- One noise draw, one start, two shapes. Neither page ranks the sides.
- **Page 26 now has an outdated note.** It says that it is “not comparable with the two newer pages”, because of an older solver. All
  three pages now use that solver. I was told not to edit page 26.
- The updated private pages were not opened in a browser themselves. They hold the tested files. Only Chrome was tested.

## Checks

| Check | Result |
|---|---|
| Hashes recorded by activity 35 | All 146 match |
| Loss at the start and end of every stage, limits, passes, area errors, all score maps and picks, and 144 samples, worked out again at 48 nodes, and the ends and samples also at 96 | All match |
| Our rule against activity 26, and the shared three-link fit of page 30 | The same numbers and clocks |
| Page data and clock files made again with the committed scripts | The same, byte for byte |
| Four films decoded in full | No errors, 1,385 frames each |
| The film against its clock, one frame before and on each of 12 changes | Nothing moves before. No clock moves off its frame |
| Score maps on screen against the saved scores of the pair they name | All 336 samples as expected, empty maps included |
| Clocks and tables against values worked out separately, seeking both ways and playing each film to the end at four times the speed | 516 checks, none failed |
| Page, full screen and the fallback at 1280, 1920, 720, 390 and 844 px | Nothing cut off, no jumps, no sideways scrolling |
| Words of every step on both pages, wide and narrow | The solver is named, and no claim about the old runs is left where it no longer holds |
| Typed statements, such as “four fifths”, “within 0.03°” and the modal totals | Checked against the raw records |
| Files served by the two pages against `page/` | Same hashes, all 16 |

One change shows less than the others: the star's first frequency ends without a step on every side, so there only the loss and the
clock move, not the area error.

## Rebuild

Use the plan's commands. `prepare` takes 4 s for both films side by side, `render` 1 min 38 s for all four with 20 workers.
