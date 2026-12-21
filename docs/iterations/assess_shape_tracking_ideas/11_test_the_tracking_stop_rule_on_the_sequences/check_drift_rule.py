"""Activity 11, before any fit: how the coordinator's drift rule reads on cases whose answer is known. No fit.

The rule (plan, decision rule 2): on a clean sequence, a frame's drift is the new policy's end area error minus the end
of that frame's no-inheritance fit, which starts from the saved full-schedule carry outline of the previous frame. The
sequence drifts if that exceeds 0.25 points on at least 2 of frames 2 to 4, or if a frame ends above 5% while its
no-inheritance fit ends within 5%.

1. The replay (replay_loss_cut.py) has no drift by construction: each replayed frame starts from the saved
   full-schedule outline, so it is itself a set of no-inheritance fits. As its own reference every difference is
   0, so the rule reads no drift (trivially). The floor must also sit above the replay's frame-to-frame scatter on
   frames 1 to 2, which made the plan's first drift rule fire (review 85fcdda37).
2. 09's capped arm drifted (09 results, rule 3). Its exact no-inheritance reference is carry's own trace: carry's
   frame f starts from the saved full-schedule outline of frame f-1, and a fit capped at 259 units hands over the
   last accepted row at or below 247 units of that trace. 09's five identity checks showed this row for row, with
   area difference 0, on frame 1 of all five sequences (09 results, Checks). The rule must read drift on capped hook
   and c_shape.

Run from the repository root:
    python docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/check_drift_rule.py
"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay_loss_cut as RP  # noqa: E402

FLOOR, LINE, FRAMES = .0025, .05, (2, 3, 4)
CAPPED_STOP = 247
RUN_09 = RP.RUNS['09']


def verdict(ends, references):
    """(drift?, per-frame differences in points, reasons) for frames 2-4; None marks a frame with no outline."""
    differences, over, lost = {}, 0, []
    for f in FRAMES:
        end, ref = ends.get(f), references.get(f)
        if ref is None:
            continue
        if end is None or end > LINE:
            if ref <= LINE:
                lost.append(f)
        if end is not None:
            differences[f] = 100*(end-ref)
            over += end-ref > FLOOR
    reasons = ([f'{over} of frames 2-4 over {100*FLOOR:g} points'] if over >= 2 else []) + \
        ([f'frame {", ".join(map(str, lost))} above 5% with its no-inheritance fit within'] if lost else [])
    return bool(reasons), differences, reasons


def read(path):
    return json.loads(Path(path).read_text())


def main():
    lines = []
    say = lines.append
    say('# The drift rule on known cases (no fit)')
    say('')
    say(f'Written by [check_drift_rule.py](check_drift_rule.py). Floor {100*FLOOR:g} points; frames 2-4.')
    say('')
    say('## 1. The replay: no drift by construction')
    say('')
    fits = [f for f in RP.fits() if f['arm'] == 'previous' and f['data_set'] == 'clean']
    for f in fits:
        f['replay'] = RP.replay(f)
    sequences = sorted({(f['act'], f['case']) for f in fits})
    fired, rises = 0, []
    for act, case in sequences:
        seq = {f['frame']: f for f in fits if (f['act'], f['case']) == (act, case)}
        ends = {k: f['replay']['error'] for k, f in seq.items()}
        drift, _, _ = verdict(ends, ends)
        fired += drift
        if ends.get(1) is not None and ends.get(2) is not None:
            exact = all(p['exact'] for k in (1, 2) for p in seq[k]['replay']['per'])
            rises.append((100*(ends[2]-ends[1]), act, case, exact))
    say(f'As its own no-inheritance reference the replay differs by 0 on every frame, so the rule reads drift on '
        f'{fired} of {len(sequences)} clean sequences. This holds by construction.')
    say('')
    say('The plan\'s first rule fired on the replay\'s scatter between frames, rises of 0.001 to 0.046 points (review '
        '85fcdda37). The floor must clear that scatter. Frame-to-frame rises on the clean replay, frames 1 to 2 (both '
        '5° steps):')
    say('')
    for rise, act, case, exact in rises:
        say(f'- {act} {case}: {rise:+.3f} points ({"exact" if exact else "approximate"})')
    top = max(rises)
    say('')
    say(f'The largest is {top[0]:+.2f} points ({top[1]} {top[2]}), below the {100*FLOOR:g}-point floor. Rises do not '
        'enter the rule itself; only a frame\'s end minus its own no-inheritance end does.')
    say('')
    say('## 2. 09\'s capped arm against its exact no-inheritance reference')
    say('')
    say('| Sequence | Capped ends, frames 1-4 % | Reference (carry trace at ≤247 units) % | Capped minus reference, '
        'frames 2-4, points | Reads |')
    say('|---|---|---|---|---|')
    for data_set, cases in (('clean', ('asymmetric', 'hook', 'c_shape')), ('d0', ('asymmetric', 'hook'))):
        for case in cases:
            ends, refs = {}, {}
            for frame in (1, 2, 3, 4):
                folder = RUN_09/data_set/'sequence'/case/str(frame)
                capped = read(folder/'capped'/'record.json')
                ends[frame] = capped.get('area_error')
                carry = read(folder/'previous'/'record.json')
                if carry.get('trace'):
                    rows = [r for r in read(RUN_09/carry['trace'])['rows'] if r['work_units'] <= CAPPED_STOP]
                    refs[frame] = rows[-1]['area_error']
            drift, differences, reasons = verdict(ends, refs)
            label = 'noisy' if data_set == 'd0' else 'clean'
            say(f'| {label} {case} | {", ".join(f"{100*ends[f]:.2f}" for f in (1, 2, 3, 4))} | '
                f'{", ".join(f"{100*refs[f]:.2f}" if f in refs else "–" for f in (1, 2, 3, 4))} | '
                f'{", ".join(f"{v:+.2f}" for v in differences.values()) or "–"} | '
                f'{"DRIFT: " + "; ".join(reasons) if drift else "no drift"} |')
    say('')
    say('Frame 1 is the identity check: capped and carry start from the same outline, so the two are equal there. '
        'Noisy rows are shown for reference; the plan gives noisy sequences no verdict.')
    text = '\n'.join(lines)+'\n'
    (HERE/'check_drift_rule_output.md').write_text(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
