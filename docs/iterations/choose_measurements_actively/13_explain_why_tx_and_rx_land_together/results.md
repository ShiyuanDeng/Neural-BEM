# Tx and Rx land together because the score is highest there

Rescoring check on 29 December 2026 by reviewer-fable. It took 37 seconds on one CPU thread and ran no fits.

**No plan was written first.** This began as a read-only review of investigator-placement's answer to the user's
question "why current free sensor placement rule always choose the same location for tx and rx". The coordinator
then asked to keep it here. It rescored the 36 free choices of
[activity 11](../11_rerun_without_the_material_limit/results.md); nothing was fitted or measured again.

## Answer

The free rule puts Tx and Rx at the same angle because its score is highest there. The search is not the cause.
Three things act together:

1. **The equal-angle line is always a flat spot.** Swapping Tx and Rx changes nothing, so the score cannot slope
   across that line. It is either the top of a ridge or the bottom of a trough.
2. **Here it is the top.** The sensitivity rows of a pair are largest at zero gap and shrink steadily as the gap
   opens. That costs more than the new directions of a wider pair add.
3. **The rule charges nothing for zero gap.** A same-site reading gets the same noise as any other, coincident
   antennas are allowed, the search tries the line on purpose, and there is no smallest gap.

The user has since said that this work is theoretical, so zero gap is allowed. It becomes the default gap in
activity 14 (investigator-placement).

## Loss of score against the gap

The gap was opened about the chosen same-site angle, with all earlier information held fixed. The score is the
information gain in nats. The median same-site score is 2.10.

| Gap | Median loss | Smallest to largest loss | Share of 2.10 |
|---:|---:|---:|---:|
| 3° | 0.005 | 0.001 to 0.012 | 0.3% |
| 10° | 0.058 | 0.015 to 0.131 | 2.8% |
| 30° | 0.40 | 0.13 to 0.84 | 19% |
| 60° | 0.89 | 0.32 to 1.95 | 42% |
| 90° | 1.03 | 0.34 to 2.18 | 49% |
| 180° | 0.87 | 0.13 to 1.96 | 41% |

- No gap beat the same site in any of the 36 choices.
- The top is flat: near zero the loss is about 0.0006 for each degree squared. The sides are steep.
- **The search starts are not the cause.** On a map of all 2,628 pairs of a 5° ring, the highest score is at
  zero gap in 34 of 36 choices. The other two are the peanut's sixth pairs, 160° and 165° wide, which the search
  also found. The best pair at least 30° wide is a median 0.33 below the top.

## The investigator's numbers hold, its cause is a description

| Same site against the best rotated 10° pair | Investigator | This check | Best site chosen again |
|---|---:|---:|---:|
| Fixed noise, same site wins | 36 of 36 | 36 of 36 | 36 of 36 |
| Median advantage | 0.057 | 0.057 | 0.057 |
| Noise proportional to the pair's echo | 17 of 36 | 17 of 36 | 21 of 36 |
| Rows scaled to one size | 0 of 36 | 0 of 36 | 1 of 36 |
| Echo stronger at the same site | 2.2% | 2.2% | |
| Rows larger at the same site | 5.3% | 5.3% | |

The first two rows follow from the saved records alone. The rescoring matches the saved scores to 1e-13.

- **"Larger derivatives under fixed noise" restates the score.** The score reads only a pair's rows over the fixed
  noise, so larger rows and a higher score are the same fact one level down. The check is still useful: the win
  comes from the size of the rows. Their directions alone favour opening the gap, by 0.03 at 10° and 0.28 at 30°.
- **Echo strength is not the mechanism.** The echo never enters the score. At a 180° gap the echo is 2.7 times
  stronger, the rows are 0.81 times as large, and the score is 0.87 lower.
- **Fixed noise only decides the last 45°.** With noise proportional to the echo, the same site still beats every
  gap from 90° up in 36 of 36, and 60° in 34. Below 45° it is a coin flip: the equal-angle line is the top in 18
  of 36 and a shallow trough in the other 18.

## Other checks

- **The model is sound at zero gap.** Its Jacobian matches central differences of its own field to 1.9e-9 at zero
  gap and 1.6e-9 at 10°. The run's own field checks at the same site pass at 1.3e-13.
- **It is not special to this body.** The twelve three-pair fits were changed, not refitted: contrast 1.5, 2.5,
  as fitted (near 4) and 6, at half and full size. The top stays within one 5° map step of zero gap in 92 of 96.
  The four others are contrast 1.5 at full size, with tops 75° to 115° wide.

| Contrast | Size | Top within 5° of zero gap | Median change of the best score at 30° |
|---|---:|---:|---:|
| 1.5 | half | 12 of 12 | −0.08 |
| 1.5 | full | 8 of 12 | −0.03 |
| 2.5 | half | 12 of 12 | −0.09 |
| 2.5 | full | 12 of 12 | −0.20 |
| as fitted | half | 12 of 12 | −0.12 |
| as fitted | full | 12 of 12 | −0.47 |
| 6 | half | 12 of 12 | −0.20 |
| 6 | full | 12 of 12 | −0.50 |

- **Recovery was no better or worse.** Mean area error is 17.72% for free placement against 14.82% on the 10°
  grid. The difference comes from the C shape, whose free fit gets stuck at pair four (70.5% against 19.9%).
  Without the C shape both are 13.80% ([activity 11](../11_rerun_without_the_material_limit/results.md)).

## Still unexplained

Why the rows are largest at zero gap. The textbook far-field reason is that a wide pair acts as a same-site pair
at a lower frequency, lowered by the cosine of half the gap. Rescoring the same site at those lower frequencies
gives only a small part of the loss:

| Gap | Real loss | Loss from the lower frequency alone |
|---:|---:|---:|
| 10° | 0.058 | 0.011 |
| 30° | 0.40 | 0.08 |
| 60° | 0.89 | 0.28 |

The rest was not traced. The body is not in the far field of the 0.30 m ring.

## What only a real setup would need

This work is theoretical, so a same-site reading is taken as measurable, with the same noise as any other.
A real setup would have to check that. There the direct signal from Tx into Rx grows as the antennas close, and
one antenna cannot easily send and receive at once.

The test is a rescoring with a noise that grows as the gap closes, sized from the hardware. It needs no fits:
`check_gap_score.py` already rescales each pair's rows. Because the top is flat, a smallest gap of a few degrees
would cost little by the score: 0.005 at 3° and 0.058 at 10°.

## What this does not show

- Rescoring holds the earlier fit fixed. It does not say how a different fourth pair would change later fits.
- Six simulated shapes with two noise draws, one ring radius, one band and one noise size.
- The changed states are not fits of any data. They only show where the score peaks for another body.

## Evidence

- Scripts: [`check_gap_score.py`](../../../../experiments/choose_next_pair/check_gap_score.py) and
  [`check_gap_changed_states.py`](../../../../experiments/choose_next_pair/check_gap_changed_states.py).
- [Outputs](../../../../results/active_sensing/2026-12-29_check_gap_score/): `saved_choices_summary.json` and
  `changed_states_summary.json` hold every number above; `saved_choices.json` and `changed_states.json` hold each
  choice and state. Both summaries carry the hashes of the script and of the source `steps.jsonl`.
- Source: the `old_free` choices in the
  [run folder of activity 11](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/).
- The score reads the B7 rows (the data Jacobian) of the experimental ring model. It is not on the default path.
  - Rows over the noise: [`continuous.py:26`](../../../../experiments/choose_next_pair/continuous.py#L26);
    the score: [`rules.py:153`](../../../../experiments/choose_next_pair/rules.py#L153).
  - Tx and Rx enter a row as a plain product: [`model.py:271`](../../../../experiments/choose_next_pair/model.py#L271).
  - The same-site line is searched on purpose: [`continuous.py:128`](../../../../experiments/choose_next_pair/continuous.py#L128).
  - Coincident antennas allowed, one noise for every reading:
    [`continuous_data.py:26`](../../../../experiments/choose_next_pair/continuous_data.py#L26) and
    [`continuous_data.py:44`](../../../../experiments/choose_next_pair/continuous_data.py#L44).

```bash
OUT=results/active_sensing/2026-12-29_check_gap_score
PYTHONPATH=solvers:. python -m experiments.choose_next_pair.check_gap_score --out $OUT
PYTHONPATH=solvers:. python -m experiments.choose_next_pair.check_gap_changed_states --out $OUT
```
