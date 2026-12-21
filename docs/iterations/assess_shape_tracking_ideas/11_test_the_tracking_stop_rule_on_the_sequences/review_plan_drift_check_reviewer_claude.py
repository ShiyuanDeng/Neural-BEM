"""reviewer-claude, 21 December 2026: plan 11's drift rule (decision rule 2), applied to the replay. No fit.

In replay_loss_cut.py every replayed frame starts from the saved full-schedule outline, so the replay has no drift
by construction: no frame inherits the new policy's own error. A drift rule should therefore not read drift on it.
This script uses the plan's replay (it imports replay_loss_cut.py) and applies rule 2 as the plan words it: in a
sequence where both policies tracked frames 1-4, drift if the error rises within both same-size pairs (1 to 2 and
3 to 4) and each rise is larger than the full-schedule carry's rise in that pair. Replay rows after a cut before
stage 3 are approximate (see the replay's header); frame-to-frame rises of frames 1 to 2 are mostly exact.

    /home/drdeng/miniconda3/envs/EMNerf/bin/python -I \
        docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/review_plan_drift_check_reviewer_claude.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay_loss_cut as RP  # noqa: E402

carry = {}
for f in RP.fits():
    if f['arm'] == 'previous':
        f['replay'] = RP.replay(f)
        carry[(f['act'], f['data_set'], f['case'], f['frame'])] = f
fired = eligible = 0
for key in sorted({k[:3] for k in carry}):
    seq = [carry.get((*key, frame)) for frame in range(1, 5)]
    if any(s is None or s['group'] != 'tracked' for s in seq):
        print(f'{key}: not eligible (the full-schedule carry did not track frames 1-4)')
        continue
    new = [s['replay']['error'] for s in seq]
    full = [s['rec']['area_error'] for s in seq]
    if any(e is None or e > .05 for e in new):
        print(f'{key}: not eligible (the replay is above 5% on a frame 1-4)')
        continue
    eligible += 1
    r12, r34, f12, f34 = new[1]-new[0], new[3]-new[2], full[1]-full[0], full[3]-full[2]
    drift = r12 > 0 and r34 > 0 and r12 > f12 and r34 > f34
    fired += drift
    exact = ['exact' if all(p['exact'] for p in s['replay']['per']) else 'approx.' for s in seq]
    print(f'{key}: replay ends % {[round(100*e, 3) for e in new]} ({", ".join(exact)}); full schedule % '
          f'{[round(100*e, 3) for e in full]}; rises: replay {100*r12:+.3f}, {100*r34:+.3f}; full {100*f12:+.3f}, '
          f'{100*f34:+.3f} -> rule 2 reads {"DRIFT" if drift else "no drift"}')
print(f'\nRule 2 reads drift on {fired} of {eligible} eligible sequences of a replay that has no drift by construction.')
