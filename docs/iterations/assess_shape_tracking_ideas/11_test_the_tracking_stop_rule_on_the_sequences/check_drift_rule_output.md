# The drift rule on known cases (no fit)

Written by [check_drift_rule.py](check_drift_rule.py). Floor 0.25 points; frames 2-4.

## 1. The replay: no drift by construction

As its own no-inheritance reference the replay differs by 0 on every frame, so the rule reads drift on 0 of 6 clean sequences. This holds by construction.

The plan's first rule fired on the replay's scatter between frames, rises of 0.001 to 0.046 points (review 85fcdda37). The floor must clear that scatter. Frame-to-frame rises on the clean replay, frames 1 to 2 (both 5° steps):

- 07 asymmetric: +0.007 points (approximate)
- 07 c_shape: +0.001 points (exact)
- 07 hook: +0.223 points (exact)
- 09 asymmetric: +0.040 points (approximate)
- 09 c_shape: +0.001 points (exact)
- 09 hook: +0.036 points (exact)

The largest is +0.22 points (07 hook), below the 0.25-point floor. Rises do not enter the rule itself; only a frame's end minus its own no-inheritance end does.

## 2. 09's capped arm against its exact no-inheritance reference

| Sequence | Capped ends, frames 1-4 % | Reference (carry trace at ≤247 units) % | Capped minus reference, frames 2-4, points | Reads |
|---|---|---|---|---|
| clean asymmetric | 0.66, 1.26, 18.05, 33.02 | 0.66, 0.65, 17.26, 23.34 | +0.62, +0.79, +9.69 | DRIFT: 3 of frames 2-4 over 0.25 points |
| clean hook | 0.55, 1.02, 2.70, 4.77 | 0.55, 0.57, 1.81, 2.65 | +0.46, +0.89, +2.12 | DRIFT: 3 of frames 2-4 over 0.25 points |
| clean c_shape | 0.21, 0.48, 4.02, 5.70 | 0.21, 0.28, 3.64, 2.78 | +0.20, +0.38, +2.92 | DRIFT: 2 of frames 2-4 over 0.25 points; frame 4 above 5% with its no-inheritance fit within |
| noisy asymmetric | 0.69, 1.33, 17.97, 32.93 | 0.69, 0.70, 17.25, – | +0.63, +0.72 | DRIFT: 2 of frames 2-4 over 0.25 points |
| noisy hook | 0.76, 1.18, 2.76, 4.90 | 0.76, 0.76, 1.89, 2.88 | +0.43, +0.87, +2.02 | DRIFT: 3 of frames 2-4 over 0.25 points |

Frame 1 is the identity check: capped and carry start from the same outline, so the two are equal there. Noisy rows are shown for reference; the plan gives noisy sequences no verdict.
