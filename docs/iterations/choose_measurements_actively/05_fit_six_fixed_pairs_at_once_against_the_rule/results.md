# Results: six fixed pairs in one optimisation, against three pairs and then our rule

Run on 26 December 2026, 13:43 to 13:58 UTC, by `investigator-pairs`. Plan: `plan.md`. Scene: seed 1282, with its
saved noise.

**One scene is an example. It is no evidence about the average**; the average is the confirmation of activity 03.

## The answer

Built as the brief says, **the fixed side wins on this scene**: area error 0.056 against 0.104.

- **Fixed.** One optimisation on all six pairs, 60 steps from its circle, ends at 0.056.
- **Our rule.** One optimisation on three pairs ends at 0.104. Then the fit goes on from that shape as pairs 4, 5
  and 6 come in, and **it hardly moves**: 1, 0 and 40 steps, and the error stays at 0.104.
- **Why.** The three-pair shape lies on the edge of the allowed shapes, and in a valley of its own. Every step the
  fit tries from there is refused. Pushed off the edge by hand, it still ends at 0.10.
- **The check from circles** (not shown, not used) ends lower at 4, 5 and 6 pairs, at 0.061, 0.054 and 0.072.
  So the pairs are not the cause at 4 and 5 pairs. Going on from the old shape is.
- All shown ends pass their 95% line, so the misfit test gives no warning that the rule's side is stuck.

Videos, in `figures/`: `six_at_once_against_rule_with_noise.mp4` (side by side),
`six_at_once_fixed_side_with_noise.mp4` and `three_then_rule_side_with_noise.mp4` (each side alone).

## The two optimisations

Both sides start from the same 308 circles. The shown fit of a side is the one whose end has the lowest misfit M on
that side's own pairs: circle 214 for the fixed side (six pairs), circle 129 for the rule (three pairs). "M of the
truth" is the noise's own misfit on the same pairs.

| Side | Pairs in the fit | Start | Steps | M | 95% line | M of the truth | Area error | Image error |
|---|---|---|---|---|---|---|---|---|
| fixed | six, all from the start | circle | 60 | 42.2 | 79.1 | 47.7 | 0.056 | 0.236 |
| rule | 0-2, 24-26, 48-50 | circle | 72 | 19.6 | 43.8 | 24.9 | 0.104 | 0.328 |
| rule | + 30-32 | the shape it has | 1 | 31.7 | 55.8 | 32.1 | 0.104 | 0.328 |
| rule | + 16-18 | the shape it has | 0 | 46.2 | 67.5 | 44.9 | 0.104 | 0.328 |
| rule | + 38-40 | the shape it has | 40 | 48.0 | 79.1 | 52.2 | 0.104 | 0.323 |

- The fixed side's end is the same fit as the sixth count of activity 04, and the rule's three-pair end is its third
  count. The only thing that differs from activity 04 is how the rule's side goes on after three pairs.
- 126 of the 308 circles end under the line on the six fixed pairs, 125 on the rule's three.
- The rule's picks are 30-32, 16-18, 38-40. Activity 04 had 30-32, 38-40, 18-20. They differ from the fifth pair on,
  because the rule now reads a shape that did not move.
- With five pairs the rule's shown end lies above the truth's misfit (46.2 against 44.9). A best fit should lie
  below it. That is the one sign in the misfit that the fit is not at its best, and it is far inside the 95% line.
- Steps: the fitter counts 72 + 1 + 0 + 40 = 113 on the rule's side. Two of them move no number (by 1e-15 and
  4e-14), so the video shows 71 + 0 + 0 + 40 = 111.

### The check: the rule's pairs fitted from the 308 circles

Never shown and never used for a pick. "Image distance" is from the check's end to the shown end.

| Pairs | M, going on | M, from circles | Lower by | Area error, going on | Area error, from circles | Image distance |
|---|---|---|---|---|---|---|
| 4 | 31.7 | 28.2 | 3.6 | 0.104 | 0.061 | 0.32 |
| 5 | 46.2 | 38.8 | 7.5 | 0.104 | 0.054 | 0.28 |
| 6 | 48.0 | 45.8 | 2.2 | 0.104 | 0.072 | 0.24 |

**It ends lower at all three**, at another shape. At six pairs the rule's pairs fitted from circles (0.072) are still
above the fixed side (0.056). Activity 04's rule, with its own picks and fits from circles, ended at 0.046.

## Why the fit does not move

A look made after the run, saved in `six_at_once/stuck_1282.json` (`six_at_once_stuck.py`). It changes nothing of
the run and chooses nothing.

| Pairs | Fit that goes on | Drop in M it still predicts | Its last trials | Circle numbers first, then all ten |
|---|---|---|---|---|
| 4 | 1 step, M 31.7 | 6.0 | 2 refused | 45 steps, M 31.0, area error 0.104 |
| 5 | 0 steps, M 46.2 | 9.8 | 15 refused | 40 steps, M 46.0, area error 0.104 |
| 6 | 41 steps, M 48.0 | 3.9 | 2 refused, 1 not lower | 84 steps, M 48.0, area error 0.104 |

- **On the edge.** The three-pair shape is an allowed shape, but 12 of 16 random pushes of size 1e-5 give a shape
  that is not allowed (its outline crosses itself). The fit stops with "no decreasing step", not at a flat point and
  not at the permittivity limit: the steps it wants are refused.
- **In its own valley.** Pushes of 1e-4 and 1e-3 that give an allowed shape end at M 28.9 (four pairs), 39.2 (five)
  and 47.3 (six), with area error 0.102 to 0.104. The fits from circles end at 28.2, 38.8 and 45.8 with area error
  0.061, 0.054 and 0.072. So there are two valleys. They differ by 0.4 to 1.5 in M and both pass the line.
- Holding the outline first, as the frozen run did for a carried answer, gives the same stuck end.
- Reading: the noisy three-pair data put the answer in the worse valley, and a fit that only goes on from its shape
  stays there. The confirmed run of activity 03 refitted from a bank of starts at every count; this one does not.

## What is still unsure

200 refits for each settled shape's pairs, made as in activity 04: the data plus one more draw of the known noise,
fitted from its own 32 circles. Unsure area: what 5% to 95% of the refits cover, over the true area.

| Side | Pairs | All 200 | Two halves | Refits |
|---|---|---|---|---|
| fixed | 6 | 0.357 | 0.335, 0.359 | activity 04's |
| rule | 3 | 0.467 | 0.489, 0.434 | activity 04's |
| rule | 4 | 0.384 | 0.421, 0.351 | activity 04's |
| rule | 5 | 0.332 | 0.336, 0.318 | new (pair 16-18) |
| rule | 6 | 0.295 | 0.300, 0.291 | new (pairs 16-18, 38-40) |

- Stable by the line of activity 04: the two halves lie within a quarter of their mean at every row.
- **Read this with care.** Every refit starts from circles, on the rule's side too. The map says what the data of
  those pairs leave open. It does not say where the stuck fit went. So this chart favours the rule (0.30 against
  0.36) while the rule's shown guess is the worse one, and part of that guess lies outside its own map.
- New refits: 617,749 and 567,905 solves, 136 s and 113 s on the card; at least 18 valid ends a refit.

## The videos

1920 x 1080, 24 frames a second. Time is the optimisation: one tick is one step of each fit, 0.2 s.

- `six_at_once_against_rule_with_noise.mp4`, 43.5 s. Left: the six pairs are solid from the first frame to the
  last. Right: three pairs from the first frame; a pair appears only when the shape has settled. With pairs 4 and 5
  the film says that the fit cannot move, and waits 2.2 s.
- Under it: error of the guess against optimisation step for both sides, with the mark where the rule adds a pair.
  All three marks are at step 71, since the shape did not move between them. Beside it the unsure area, for settled
  shapes only.
- `six_at_once_fixed_side_with_noise.mp4` (20.5 s) and `three_then_rule_side_with_noise.mp4` (43.5 s): one side
  alone, from the same frames code (`--only fixed`, `--only rule`).
- Title: "with noise". Foot and key: one shape is an example and no evidence about the average.
- Checked by stills and by frames pulled from each file.

## Settings as run, and what went wrong on the way

- As in `plan.md`; nothing was changed after a result was seen. No frozen file of activity 03 was changed.
- The fits ran on the card. The path of a fit is read on the CPU by running the frozen fitter again with its step
  limit at 0, 1, 2, ...; the path's end equals the fit's end to 1e-15 on every fit.
- First try, 13:41 UTC: my own check of the path stopped the run, because the fitter counted a last step of size
  3e-15. The check now compares the end states. No result had been seen.
- The run was repeated from the committed code (`70e6180d7`) and gave the same paths and ends, number for number.
  The file on disk is that repeat.
- `even_ring.py`: the refit of one pair list is now a function of its own (`refit_pairs`), so that both activities
  use the same code. Check: it gives activity 04's saved refits at four pairs again, 200 of 200 with no difference
  (`six_at_once/same_refits_1282.json`).

## Limits

- One scene, one noise draw. No evidence about the average.
- "Goes on from the shape it has" is one start. The result says what that does on this scene; it does not say that
  the rule's pairs are worse.
- The fixed side has no fit with fewer than six pairs, so the two sides can be compared at the end only.
- The search for the lowest end is 308 circles on each side; a lower end may exist.

## Files

- Code: `experiments/choose_next_pair/six_at_once.py`, `six_at_once_stuck.py`, `video_six_at_once.py`.
- Results: `results/active_sensing/2026-12-26_next_pair_on_a_circle/six_at_once/`: `paths_1282.json` (both paths,
  every step, the check), `refits_1282.npz` and `.json`, `stuck_1282.json`, the logs.
- Videos: `figures/`.
