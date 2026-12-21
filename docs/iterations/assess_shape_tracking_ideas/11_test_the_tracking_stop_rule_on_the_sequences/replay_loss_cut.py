"""Activity 11: replay the user's 10% loss cut on the saved traces of 07 and 09 (no fit, no solver code).

The rule, inside each of stages 1 to 3 (``full_1_M11``, ``full_2_M15``, ``full_3_M19``): from accepted step 4 on,
end the stage when the step just accepted cut the loss by less than 10% of what the previous accepted step cut.

Reads each tracking fit's ``trace.json`` (one row per accepted state, step 0 = the stage's entry state) and
``stages.json`` (each stage's stop and work at its end). Written from the rule, not from activity 10's script.

What is exact and what is not:
- The first cut of a fit is exact: up to it, the new fit takes the saved fit's steps.
- A cut at a stage's last accepted step keeps that stage's end state, so the next stage starts as saved; only the
  candidates the saved stage tried after it are not charged.
- After a cut before the last step, the next stage starts from the cut state, which no saved fit started from. Later stages are read
  from the saved trace as an approximation, labelled so. The area error at the cut is that of the saved state.
- A stage cut after step k ends at ``units(k) + 38``: the accepted step's Jacobian rebuild (19 reciprocal units and
  19 for the contrast column) runs before the stop test, as in ``plain_progress_exit``.

Run from the repository root:
    python docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/replay_loss_cut.py
"""
import json
from pathlib import Path
import sys

import numpy as np

REPO = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
RUNS = {'07': REPO/'results/bem/turning_target_c4/2026-12-20', '09': REPO/'results/bem/deforming_target_c4/2026-12-21'}
STAGES = ('full_1_M11', 'full_2_M15', 'full_3_M19')
RATIO, FIRST_STEP = .1, 4
REBUILD = 38                    # units of the Jacobian rebuild after an accepted step
STEP_OF_FRAME = {1: 5, 2: 5, 3: 15, 4: 15, 5: 45}
TRACKED = ('held', 'corrected')


def read(path):
    return json.loads(Path(path).read_text())


def first_cut(rows):
    """The first accepted step k >= 4 whose loss cut is below RATIO times step k-1's; None if none."""
    loss = [r['loss'] for r in rows]
    for k in range(max(FIRST_STEP, 2), len(loss)):
        if loss[k-1]-loss[k] < RATIO*(loss[k-2]-loss[k-1]):
            return k
    return None


def fits():
    """Every tracking fit of 07 and 09 at contrast 4 with a trace: carry (both) and forecast (09, frames 2-5)."""
    out = []
    for act, root in RUNS.items():
        for path in sorted(root.glob('*/sequence/*/*/*/record.json')):
            data_set, _, case, frame, arm, _ = path.relative_to(root).parts
            frame = int(frame)
            if frame == 0 or arm not in ('previous', 'forecast'):
                continue
            rec = read(path)
            if rec.get('shared_record') or not rec.get('trace'):
                continue
            rows = read(root/rec['trace'])['rows']
            stages = read(root/rec['stages_file'])['stages']
            out.append(dict(act=act, data_set=data_set, case=case, frame=frame, arm=arm, rec=rec, rows=rows,
                            stages=stages, step=STEP_OF_FRAME[frame],
                            group='tracked' if rec['reading'] in TRACKED else rec['reading']))
    return out


def replay(fit):
    """Per stage 1-3: steps, first cut, units and area error at the cut and at the stage end; then the hand-over."""
    ends = {s['stage']: s for s in fit['stages']}
    per, entry_units, exact = [], 0, True
    total, handover_error, cut_seen = 0, None, False
    for label in STAGES:
        rows = [r for r in fit['rows'] if r['stage'] == label]
        if not rows or label not in ends:
            break
        end = ends[label]
        end_units = end['work']['work_units'] if end.get('work') else fit['rec']['work_units']
        k = first_cut(rows)
        n = rows[-1]['iteration']
        if k is None:
            cut_units, cut_error, used = None, None, end_units-entry_units
            last = rows[-1]
        else:
            cut_units = rows[k]['work_units']+REBUILD
            cut_error, used = rows[k]['area_error'], cut_units-entry_units
            last = rows[k]
        per.append(dict(stage=label, steps=n, stop=end.get('stop') or end.get('outcome'), cut=k,
                        saved_steps=None if k is None else n-k, saved_units=None if k is None else end_units-cut_units,
                        cut_error=cut_error, end_error=rows[-1]['area_error'], exact=exact))
        total += used
        handover_error = last['area_error']
        if k is not None and k < n:
            cut_seen = True
            exact = False          # later stages start from a state no saved fit had
        entry_units = end_units
        if end.get('outcome') not in ('NORMAL_OPTIMIZER_RETURN', 'STAGE_QUOTA_REACHED'):
            break
    f3 = [r for r in fit['rows'] if r['stage'] in STAGES]
    f3_units = max((ends[s]['work']['work_units'] for s in STAGES if s in ends and ends[s].get('work')), default=None)
    return dict(per=per, units=total, error=handover_error, any_cut=cut_seen,
                f3_units=f3_units, f3_error=f3[-1]['area_error'] if f3 else None)


def med(values, fmt='{:.0f}'):
    values = [v for v in values if v is not None]
    if not values:
        return '–'
    return f'{fmt.format(np.median(values))} ({fmt.format(min(values))}–{fmt.format(max(values))})'


def main():
    lines = []
    say = lines.append
    all_fits = fits()
    for f in all_fits:
        f['replay'] = replay(f)
    tracked = [f for f in all_fits if f['group'] == 'tracked']
    say('# Replay of the 10% loss cut on the saved 07 and 09 traces')
    say('')
    say(f'Written by [replay_loss_cut.py](replay_loss_cut.py). Rule: from accepted step {FIRST_STEP}, end the stage '
        f'when the step cut the loss by less than {RATIO:g} of the previous step\'s cut; stages 1-3 only.')
    say('')
    say(f'Tracking fits with a trace: {len(all_fits)}; tracked (held or corrected): {len(tracked)}; '
        f'missed: {sum(f["group"] == "miss" for f in all_fits)}; no usable state: '
        f'{sum(f["group"] == "no usable state" for f in all_fits)}.')
    say('')
    say('## Where the rule fires, stage by stage (tracked fits; each stage read from its saved trace)')
    say('')
    say('| Stage | Fits entering | Rule fires | Fires before the last step | Steps in stage, median (max) | '
        'Steps saved, median (range) | Units saved, median (range) | Area error at cut %, median (range) | '
        'At stage end %, median (range) | Cut minus end, largest points |')
    say('|---|---|---|---|---|---|---|---|---|---|')
    for label in STAGES:
        rows = [p for f in tracked for p in f['replay']['per'] if p['stage'] == label]
        any_fire = [p for p in rows if p['cut'] is not None]
        fired = [p for p in any_fire if p['saved_steps'] > 0]
        steps = [p['steps'] for p in rows]
        say(f'| `{label}` | {len(rows)} | {len(any_fire)} | {len(fired)} | {np.median(steps):g} ({max(steps)}) | '
            f'{med([p["saved_steps"] for p in fired], "{:g}")} | {med([p["saved_units"] for p in fired])} | '
            f'{med([100*p["cut_error"] for p in fired], "{:.2f}")} | {med([100*p["end_error"] for p in fired], "{:.2f}")} | '
            f'{max((100*(p["cut_error"]-p["end_error"]) for p in fired), default=float("nan")):.2f} |')
    say('')
    say('Columns from "Steps saved" on count only cuts before the stage\'s last step. A cut at the last step saves '
        'no step. Stages 2 and 3 are read from the saved trace even where stage 1 was cut, so their counts are '
        'approximate for those fits; the "first cut" list below is exact.')
    say('')
    say('## The first cut that saves a step, per fit (exact)')
    say('')
    firsts = {}
    for f in tracked:
        first = next((p for p in f['replay']['per'] if p['cut'] is not None and p['saved_steps'] > 0), None)
        firsts.setdefault(first['stage'] if first else 'none in stages 1-3', []).append(f)
    for key in (*STAGES, 'none in stages 1-3'):
        group = firsts.get(key, [])
        say(f'- **{key}:** {len(group)} fits.')
    say('')
    say('## Hand-over under the new policy (stages 1-3 with the cut) against stages 1-3 without it and the full '
        'schedule, tracked fits, medians (range)')
    say('')
    say('Units and area error are exact for fits with no cut before stage 3, approximate otherwise (see the header). '
        'Seconds are not replayed.')
    say('')
    say('| Group | Fits | Full schedule: units · area % | Stages 1-3, no cut: units · area % | '
        'Stages 1-3 with the cut: units · area % | Exact rows |')
    say('|---|---|---|---|---|---|')
    for data_set in ('clean', 'd0'):
        for step in (5, 15):
            group = [f for f in tracked if f['data_set'] == data_set and f['step'] == step]
            if not group:
                continue
            exact = sum(all(p['exact'] for p in f['replay']['per']) for f in group)
            say(f'| {"clean" if data_set == "clean" else "noisy"} {step}° | {len(group)} | '
                f'{med([f["rec"]["work_units"] for f in group])} · {med([100*f["rec"]["area_error"] for f in group], "{:.2f}")} | '
                f'{med([f["replay"]["f3_units"] for f in group])} · {med([100*f["replay"]["f3_error"] for f in group], "{:.2f}")} | '
                f'{med([f["replay"]["units"] for f in group])} · {med([100*f["replay"]["error"] for f in group], "{:.2f}")} | '
                f'{exact} of {len(group)} |')
    say('')
    over = [f for f in tracked if f['replay']['error'] is not None and f['replay']['error'] > .05]
    say(f'Tracked fits whose replayed hand-over is above 5%: {len(over)}.')
    for f in over:
        say(f'- {f["act"]} {f["data_set"]} {f["case"]} frame {f["frame"]} {f["arm"]}: full schedule '
            f'{100*f["rec"]["area_error"]:.2f}%, replayed {100*f["replay"]["error"]:.2f}% after {f["replay"]["units"]} units.')
    say('')
    say('## Every tracking fit, stage by stage')
    say('')
    say('Per stage: steps taken / first cut step (– if none) / area error at the cut or the stage end, %. '
        '"Exact" says whether the row is exact (no earlier cut).')
    say('')
    say('| Fit | Reading | Full: units · % | `full_1_M11` | `full_2_M15` | `full_3_M19` | New policy: units · % |')
    say('|---|---|---|---|---|---|---|')
    for f in all_fits:
        cells = []
        for label in STAGES:
            p = next((p for p in f['replay']['per'] if p['stage'] == label), None)
            if p is None:
                cells.append('–')
                continue
            error = p['cut_error'] if p['cut'] is not None else p['end_error']
            cells.append(f'{p["steps"]} / {p["cut"] if p["cut"] is not None else "–"} / {100*error:.2f}'
                         + ('' if p['exact'] else ' (approx.)'))
        r = f['replay']
        say(f'| {f["act"]} {f["data_set"]} {f["case"]} {f["frame"]} {f["arm"]} | {f["rec"]["reading"]} | '
            f'{f["rec"]["work_units"]} · {100*f["rec"]["area_error"] if f["rec"].get("area_error") is not None else float("nan"):.2f} | '
            + ' | '.join(cells) + f' | {r["units"]} · {100*r["error"] if r["error"] is not None else float("nan"):.2f} |')
    text = '\n'.join(lines)+'\n'
    (HERE/'replay_loss_cut_output.md').write_text(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
