# Accumulated runtime on all three comparison pages

30 December 2026 · [Plan](plan.md) · [Script](../../../../experiments/choose_next_pair/show_runtime.py) · [Display](../../../../experiments/choose_next_pair/runtime_view/runtime.js)

**Each side of all eight films now shows its accumulated runtime and iterations, in the page and in full screen.** The clock moves at
the end of the warm-up, of each frequency, of each choice and of each fit with a new pair. No fit was run and no film was changed.

![The clocks under the film of the six fixed pairs](figures/clock_under_each_half_fixed_star.png)

## Where they are

All three are private to the user, at the same addresses as before.

| Page | Address | Version before | Version now |
|---|---|---|---|
| 26, paired, mixed or crossed | https://claude.ai/artifact/6DiAXcZUgN6BJHspjznhMq | `1798597956-999c` | `1798603431-101b` |
| 30, Active EM rule against ours | https://claude.ai/artifact/LJNhQktH9gMfq5KY2eJw8M | `1798601960-547c` | `1798603433-aa9d` |
| 31, six fixed pairs against ours | https://claude.ai/artifact/8KooZEYMwCLsimT2z3pXtN | `1798600934-24e7` | `1798603434-7096` |

New on each page: the two clocks, a table of every step with fitting and choosing time, and what is counted. [In full screen](figures/clock_in_full_screen_active_star.png)
the clocks stand beside or under the film.

## Totals

| Page | Shape | Side | Fit | Choosing | Sum | Iterations |
|---|---|---|---:|---:|---:|---:|
| 26 | Star | Paired | 1.14 s | 0.65 s | 1.79 s | 205 |
| 26 | Star | Mixed | 1.31 s | 1.26 s | 2.57 s | 140 |
| 26 | Star | Crossed | 1.00 s | 0.61 s | 1.61 s | 118 |
| 26 | C shape | Paired | 1.42 s | 0.51 s | 1.93 s | 292 |
| 26 | C shape | Mixed | 1.40 s | 1.32 s | 2.72 s | 196 |
| 26 | C shape | Crossed | 0.96 s | 1.29 s | 2.25 s | 177 |
| 30 | Star | Active EM rule | 33.79 s | 56.53 s | 90.32 s | 298 |
| 30, 31 | Star | Our rule | 32.38 s | 39.76 s | 72.14 s | 242 |
| 30 | C shape | Active EM rule | 29.60 s | 61.83 s | 91.43 s | 232 |
| 30, 31 | C shape | Our rule | 31.64 s | 74.27 s | 105.91 s | 240 |
| 31 | Star | Six fixed pairs, failed | 61.03 s | 0 | 61.03 s | 134 |
| 31 | C shape | Six fixed pairs | 9.12 s | 0 | 9.12 s | 87 |

## Limits

- **There is no time for a single iteration.** The runs saved one time and one number of iterations for each step. The clock stands
  still in between, and nothing was filled in. A time at every iteration would need new runs that save it.
- **No speed ranking.** Each fit was timed once. On page 30 both sides do the very same work up to the fifth frequency. It took 18.08 s
  and 18.50 s on the star, 15.76 s and 16.51 s on the C shape.
- **Page 26 used an older solver,** so its times cannot be set against the other two pages.
- **The fixed star's 61.03 s belong to a stuck search.** 41.29 s went into the third frequency.
- Not counted: simulating the readings, checks, saving files, and the first try at the paired star's fifth pair, which stopped with an
  error and saved no time.
- The last step of each fit includes setup outside the stages, at most 0.017 s. All times are rounded so that they add up, so a
  single step can differ from its record by 0.01 s.
- The updated private pages were not opened in a browser themselves. They hold the tested files. Only Chrome was tested. Where a browser refuses
  full screen, the film and its clocks fill the page instead. That was tested by making Chrome refuse.

## The later run on page 31

A separate box under the failed star says that the same six readings pass when 6 instead of 12 numbers stay free at 0.6 GHz: 2.4%
area error instead of 32.4%. It agrees with [activity 33's report](../33_delay_shape_modes_on_fixed_pairs/results.md). Misfit and area error were worked out again
from the saved outlines. The film, its clock and the tables keep the failed run. The later run's own 60.58 s and 232 iterations appear only in
the box, and include the warm-up and first stage it took over from the original.

## Checks

| Check | Result |
|---|---|
| Every fit and choice record against its run's list of hashes | All match |
| Steps against the whole clock and iteration count of each fit, and against the iterations in the film | All add up |
| Clocks, tables and marked rows of all eight films in Chrome, seeking forwards and backwards to both sides of every change, against values worked out separately from the raw records | 1,044 checks, none failed |
| All eight films played to the end at four times the speed | The clock was right on each of the more than 6,000 frames seen |
| The films themselves, one frame before and on each change | Nothing changes before. The film moves on the very same frame |
| Fixed side after its last frequency | Its clock stands still, marked as finished |
| Page, full screen and the fallback at 1280, 1920, 720, 390 and 844 px, light or dark | Nothing cut off, no jumps, no sideways scrolling |
| Files served by the three pages against `page/` | Same hashes, all 28. Films, posters and `data.js` have their old ones |
