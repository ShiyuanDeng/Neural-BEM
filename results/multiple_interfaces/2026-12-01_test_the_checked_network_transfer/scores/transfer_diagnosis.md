## Why the check added holes on sixes and nines

From the frozen files only, after unsealing, by `opus-diagnostic`: [transfer_diagnosis.json](transfer_diagnosis.json), made by [diagnose.py](../../../../experiments/test_checked_network_blind/diagnose.py). Primary reading, held-out arm against the network alone.

**Every added hole is a "cavity" call on a small hole.** On sixes and nines the check added 23 copy holes and removed 10.
- In all 23 added rows the check said "cavity" on a hole the network alone did not have at ring size. In 21 of them the interpolated-input map had no ring-sized hole either, so a hole too small to be charged to the network alone was charged to the checked network once called. In the other 2 (nines 627 and 733, noisy) the network drew a ring-sized hole only with the interpolated input.
- The holes are small: 33 to 88 pixels, median 49, every one lying wholly inside the filled region.
- They passed thinly: gains 0.022 to 0.081, median 0.036; relative margins 0.0013 to 0.065, median 0.021.
- All 10 removed rows are ring-sized holes the check refused.
- On zeros the same causes ran the other way: 15 removed (14 refused by the check, 1 by the changed input) and 2 added, both on scene 750 and both a cavity call on a small hole.

**How the digits differ.** Medians per scene; the same rule made every copy.

| | Zeros | Sixes | Nines |
|---|---:|---:|---:|
| True air pixels | 320 | 83 | 82.5 |
| Hole at the wall level, pixels | 573 | 191 | 196 |
| Air centre from the object centre, in object radii | 0.08 | 0.38 | 0.35 |
| Same, upward | −0.04 | −0.31 | +0.32 |
| Fill value, as a share of the peak contrast | 0.83 | 0.80 | 0.82 |
| Copy rows called "cavity" | 3 of 76 | 6 of 20 | 28 of 68 |
| Of those, on a hole smaller than ring-sized | 2 | 5 | 18 |
| Median gain on a copy with a proposed hole | −0.001 | 0.011 | 0.014 |
| Median misfit of the filled map on a copy | 0.26 | 0.18 | 0.17 |
| Median gain on a ring | 0.68 | 0.43 | 0.33 |

- **Hole size.** The holes of sixes and nines are about a quarter the size of the zeros'. The network's hole in a filled copy is then near or below the 50-pixel ring size, where the primary reading does not charge the network alone but does charge a cavity call.
- **Position.** Nines have the hole above the object centre and sixes below it, at about a third of the object radius; zeros have it near the centre. The proposed holes still sit inside the filled region in every changed row, so the position does not mislead the proposal. It is a difference between the digits, not a shown cause.
- **Filling.** The copies were filled the same way in all three digits, at about 0.8 of the peak contrast. Filling is not what differs.
- **Map level.** In the added rows the network map's own half-peak, where the proposal looks, lies above the truth's wall level by a median of 0.034 (zeros 0.086). The proposal therefore sees a larger hole than the scorer does: 4 of the 23 added holes are ring-sized at the map's own level but not at the truth level.
- **Why small holes pass on sixes and nines.** On their copies the gain of keeping the network's small hole is small but positive, while on zero copies it is near zero. The filled maps of sixes and nines also fit better (misfit 0.17 to 0.18 against 0.26), which lowers the relative threshold. One reading, not tested: filling a small loop at the surrounding wall value overshoots a copy whose true fill is about 0.8 of the peak contrast, and a small air hole partly undoes that overshoot.
