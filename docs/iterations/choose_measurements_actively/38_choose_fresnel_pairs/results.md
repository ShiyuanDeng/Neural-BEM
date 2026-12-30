# 38 · The active Fresnel comparison stopped before link four

30 December 2026 · [Plan and failed attempts](plan.md) · [Driver](../../../../experiments/choose_next_pair/fresnel_pairs.py) · [Records](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs/)

**No active choice was possible.** Neither a score grid nor a six-link
comparison exists. One of the two local outlines failed at every one of
32 scales. [Post-run checks](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs/review.json)
also found the shared outline crossed itself from 2–3 GHz onward despite
passing the 16,384-point guard. No fallback or tuning.

The 2001 rod used the planned 2–6 GHz, 26 mm centred start, contrast
2 recovered, air, incident calibration, shared warm-up and 48-node
stages checked at 96. The warm-up gave radius 1.97 mm and relative
permittivity 66.55. [All 180 calibration factors and the independent
air calculation](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs/state.json)
agreed within 3 parts in 100 trillion. The small dense fit persisted.

| Path | Steps | Fit seconds | Held-out relative error at 96 nodes | At 48 |
|---|---:|---:|---:|---:|
| Shared 3 | 217 | 3.337 | 64.62% | 64.66% |
| Preset 4 | 217 | 3.387 | 64.62% | 64.66% |
| Preset 5 | 217 | 3.436 | 64.62% | 64.66% |
| Preset 6 | 297 | 4.112 | 61.05% | 61.29% |

[Diagnostics](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs/summary.json)
use the same 144 withheld links. Preset 4 and 5 accepted no moves.
Six passed finer geometry checks but followed invalid states. Its
area-equivalent radius was 2.13 mm, permittivity 53.90, nominal area
error 97.98%. Recovery failed.

The [review](../../../../experiments/choose_next_pair/fresnel_review.py)
confirmed step 25 and damping 84.72886094429997. Fit clocks include
retained work and trial guards. They exclude the failed 26-step suffix
(0.092 s), discarded damping attempt, I/O, scoring and failed choice
(at most 0.349 s including intervening I/O). The discarded attempt had
already scored the holdout. No decision used those readings.
