"""Activity 10: how much of each stage the tracking fits of activities 03, 06, 07 and 09 used.

Reads saved records only (record.json, its stages file and step trace). No solver import, no fit, no GPU.
Writes count_stage_use_output.md and figures/area_error_against_work.{png,pdf} beside this file.
Definitions are those of plan.md, fixed before counting.

Run from the repository root:
    CUDA_VISIBLE_DEVICES= OPENBLAS_NUM_THREADS=1 ~/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_shape_tracking_ideas/10_measure_how_much_of_each_stage_tracking_uses/count_stage_use.py
"""
import collections
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RUNS = {'07': REPO/'results/bem/turning_target_c4/2026-12-20',
        '09': REPO/'results/bem/deforming_target_c4/2026-12-21',
        '03': REPO/'results/bem/turning_target/2026-12-20',
        '06': REPO/'results/bem/turning_target_noise/2026-12-20'}
LINE, MARGIN, CUT = .05, .001, .01            # 5% line, 0.1-point settling margin, 1% loss cut
STEP_OF_FRAME = {1: 5, 2: 5, 3: 15, 4: 15, 5: 45}  # 07, 03 and 06 frames: angles 0, 5, 10, 25, 40, 85
RELEASE = (11, 15, 19)                       # policy.py release_bands: quota 1500; every other band 304
STAGES = [f'full_{i}_M{m}' for i, m in enumerate((11, 15, 19, 25, 31, 37, 43, 49, 55, 61, 67, 73, 79, 85, 91), 1)]
COLD = ['warmup_real', 'ladder_1_real', 'ladder_2_real', 'ladder_3_real', 'ladder_4_real', *STAGES]
TRACKED = ('held', 'corrected')
STOP = {('NORMAL_OPTIMIZER_RETURN', 'no_decreasing_step'): 'no decreasing step',
        ('NORMAL_OPTIMIZER_RETURN', 'gradient_tolerance'): 'gradient tolerance',
        ('NORMAL_OPTIMIZER_RETURN', 'relative_step_tolerance'): 'tiny step',
        ('NORMAL_OPTIMIZER_RETURN', 'maximum_iterations'): 'step limit',
        ('NORMAL_OPTIMIZER_RETURN', 'loss_tolerance'): 'loss tolerance',  # 1e-14 clean; noise level when noisy
        ('STAGE_QUOTA_REACHED', None): 'unit quota',
        ('TRIAL_WALL_LIMIT', None): '120 s wall',
        ('TRIAL_SOLVE_CAP', None): 'unit cap',
        ('NUMERICAL_FAILURE', None): 'numerical failure'}
# Slide palette of 07's figures (experiments/comparison/report_truth_band_starts.py, lines 21-22).
SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, GREEN, ORANGE = '#2a78d6', '#1baf7a', '#eb6834'
CASE_COLOUR = {'asymmetric': BLUE, 'hook': ORANGE, 'c_shape': GREEN}

out = []


def say(*lines):
    out.extend(lines)


def read(path):
    return json.loads(Path(path).read_text())


def band(stage):
    return int(stage.rsplit('_M', 1)[1])


def pct(x, digits=2):
    return '–' if x is None else f'{100*x:.{digits}f}'


def med_max(values, fmt='{:g}'):
    values = [v for v in values if v is not None]
    if not values:
        return '–'
    return f'{fmt.format(float(np.median(values)))} ({fmt.format(max(values))})'


def group(reading):
    if reading in TRACKED:
        return 'tracked'
    return {'miss': 'missed', 'no usable state': 'no usable state'}.get(reading, 'unavailable')


# ---------------------------------------------------------------- contrast 4: 07 and 09 fits with traces
def load_c4():
    fits, unavailable, capped, cold, first_tries = [], [], [], [], []
    seen_cold = set()
    for act in ('07', '09'):
        root = RUNS[act]
        for path in sorted(root.glob('*/sequence/*/*/*/record.json')):
            data_set, _, case, frame, arm, _ = path.relative_to(root).parts
            frame = int(frame)
            if (path.parent/'record_first_try.json').is_file():
                first_tries.append(f'{act} {data_set} {case} frame {frame} {arm}')
            rec = read(path)
            if frame == 0:
                continue
            step = STEP_OF_FRAME[frame] if act == '07' else rec['turn_of_07_deg']
            base = dict(act=act, root=root, data_set=data_set, case=case, frame=frame, arm=arm, step=step, rec=rec,
                        slot=f'{act} {data_set} {case} {frame} {arm}')
            if arm == 'cold':
                key = (root/rec['stages_file']).resolve() if rec.get('stages_file') else None
                if key is not None and key not in seen_cold:
                    seen_cold.add(key)
                    cold.append(dict(base, stages=read(key)['stages']))
                continue
            if arm in ('capped', 'forecast_capped'):
                if rec.get('stages_file'):
                    capped.append(dict(base, stages=read(root/rec['stages_file'])['stages']))
                continue
            if arm == 'forecast' and rec.get('shared_record'):
                continue          # 09 forecast frame 1 is the carry fit itself: counted once, as carry
            if arm not in ('previous', 'forecast'):
                raise ValueError(path)
            g = group(rec['reading'])
            if g == 'unavailable':
                unavailable.append(dict(base, group=g))
                continue
            stages = read(root/rec['stages_file'])['stages']
            rows = read(root/rec['trace'])['rows']
            fits.append(dict(base, group=g, stages=stages, rows=rows, gpu=bool(rec.get('gpu_alone')),
                             units=rec['work_units'], seconds=rec['seconds'], outcome=rec['outcome']))
    return fits, unavailable, capped, cold, first_tries


def check_limits(fits):
    """The records' limits against the code: entry, quota per stage, cap and wall."""
    bad = []
    for f in fits:
        rec = f['rec']
        if rec['entry'] != 'full' or rec['entry_check']['first_stage'] != 'full_1_M11':
            bad.append((f['slot'], 'entry'))
        if rec['seconds_limit'] != 120.:
            bad.append((f['slot'], 'wall'))
        for s in f['stages']:
            w = s['work']
            if w['stage_quota'] != (1500 if band(s['stage']) in RELEASE else 304) or w['cap'] != 13412:
                bad.append((f['slot'], s['stage']))
            if s['K_geometry'] != 192 or s['M'] != band(s['stage']):
                bad.append((f['slot'], s['stage'], 'band'))
        # trace rows of a stage are its entry and its accepted steps, in order
        by = collections.defaultdict(list)
        for r in f['rows']:
            by[r['stage']].append(r['iteration'])
        for s in f['stages']:
            if by.get(s['stage']) != list(range(s['accepted_steps']+1)):
                bad.append((f['slot'], s['stage'], 'trace'))
        if f['rec'].get('area_error') is not None and abs(f['rows'][-1]['area_error']-f['rec']['area_error']) > 1e-12:
            bad.append((f['slot'], 'final area'))
    return bad


def stop_label(f, s):
    word = STOP[(s['outcome'], s['stop'])]
    if word == 'loss tolerance':
        return 'loss at noise level' if f['data_set'] != 'clean' else 'loss below 1e-14'
    return word


def solves_per_batch(stage):
    return stage['work']['solves'][f'{stage["stage"]}:initial_objective']


def trials(stage):
    """Candidate curves evaluated in the stage (accepted and rejected)."""
    return stage['work']['solves'].get(f'{stage["stage"]}:candidate', 0)//solves_per_batch(stage)


def points(f):
    """Rows (indices) of plan.md's points: first within 5%, stays within 5%, settled, last useful step."""
    rows = f['rows']
    err = [r['area_error'] for r in rows]
    final = err[-1]
    first = next((i for i, e in enumerate(err) if e is not None and e <= LINE), None)
    stays = None
    for i in range(len(err)-1, -1, -1):
        if err[i] is None or err[i] > LINE:
            break
        stays = i
    settled = next((i for i, e in enumerate(err) if e is not None and final is not None and e <= final+MARGIN), None)
    useful = [i for i in range(1, len(rows)) if rows[i]['stage'] == rows[i-1]['stage']
              and (rows[i-1]['loss']-rows[i]['loss'])/rows[i-1]['loss'] > CUT]
    return dict(first=first, stays=stays, settled=settled, useful=useful,
                loss_settled=useful[-1] if useful else 0)


def at(f, i):
    if i is None:
        return '–'
    r = f['rows'][i]
    return f'{r["stage"]}:{r["iteration"]}'


def after(f, i):
    """(units after row i, seconds after row i or None, fraction of units after)."""
    if i is None:
        return None, None, None
    units = f['units']-f['rows'][i]['work_units']
    seconds = f['seconds']-f['rows'][i]['seconds'] if f['gpu'] else None
    return units, seconds, units/f['units']


def stage_table(fits, title, names=STAGES, seconds=True):
    say(f'#### {title}', '')
    say(f'{len(fits)} fits.', '')
    say('| stage | quota | entered | skipped: fit ended | skipped: not released | 0 steps | steps, median (max) | '
        'limit | units, median (max) | seconds, median (max), GPU alone | rejected trials, median (max) | stops |',
        '|---|---|---|---|---|---|---|---|---|---|---|---|')
    for name in names:
        rows, ended, unreleased = [], 0, 0
        for f in fits:
            s = next((s for s in f['stages'] if s['stage'] == name), None)
            if s is None:
                done = f.get('outcome', f['rec'].get('outcome')) == 'COMPLETED_SCHEDULE'
                if name in STAGES[6:] and done:
                    unreleased += 1
                else:
                    ended += 1
                continue
            rows.append((f, s))
        if not rows:
            continue
        quota = rows[0][1]['work']['stage_quota']
        steps = [s['accepted_steps'] for _, s in rows]
        units = [s['work']['stage_units'] for _, s in rows]
        secs = [s['seconds'] for f, s in rows if f.get('gpu', f['rec'].get('gpu_alone'))]
        rejected = [trials(s)-s['accepted_steps'] for _, s in rows]
        stops = collections.Counter(stop_label(f, s) for f, s in rows)
        say(f'| {name} | {quota} | {len(rows)} | {ended} | {unreleased} | {sum(x == 0 for x in steps)} | '
            f'{med_max(steps)} | 22 | {med_max(units)} | '
            f'{med_max(secs, "{:.1f}") if seconds else "–"} | {med_max(rejected)} | '
            + ', '.join(f'{k} {v}' for k, v in stops.most_common()) + ' |')
    say('')


def matrix(fits, title, key, labels, value):
    """Per stage (rows) against a split (columns): median (max) of value(fit, stage)."""
    say(f'#### {title}', '')
    cols = [(lab, [f for f in fits if key(f) == lab]) for lab in labels]
    cols = [(lab, fs) for lab, fs in cols if fs]
    say('| stage | ' + ' | '.join(f'{lab} (n={len(fs)})' for lab, fs in cols) + ' |',
        '|---|' + '---|'*len(cols))
    for name in STAGES:
        cells, anyone = [], False
        for _, fs in cols:
            vals = [value(f, s) for f in fs for s in f['stages'] if s['stage'] == name]
            anyone |= bool(vals)
            cells.append(f'{med_max(vals)} [{len(vals)}]' if vals else '–')
        if anyone:
            say(f'| {name} | ' + ' | '.join(cells) + ' |')
    say('', 'Cell: median (max) over the fits that entered the stage [their number].', '')


def mattered_truth(f, s):
    p = f['_points']
    idx = [i for i, r in enumerate(f['rows']) if r['stage'] == s['stage'] and r['iteration'] > 0]
    return sum(i <= p['settled'] for i in idx) if p['settled'] is not None else None


def useful_in(f, s):
    return sum(f['rows'][i]['stage'] == s['stage'] for i in f['_points']['useful'])


def last_useful_in(f, s):
    its = [f['rows'][i]['iteration'] for i in f['_points']['useful'] if f['rows'][i]['stage'] == s['stage']]
    return max(its) if its else 0


def stage_end_errors(fits, title):
    say(f'#### {title}', '')
    say('| stage | fits entered | end area error %, median (max) | within 5% at stage end | '
        'first within 5% in this stage | settled by stage end |', '|---|---|---|---|---|---|')
    for name in STAGES:
        ends, within, first, settled = [], 0, 0, 0
        for f in fits:
            idx = [i for i, r in enumerate(f['rows']) if r['stage'] == name]
            if not idx:
                continue
            e = f['rows'][idx[-1]]['area_error']
            ends.append(e)
            within += e is not None and e <= LINE
            p = f['_points']
            first += p['first'] is not None and f['rows'][p['first']]['stage'] == name
            settled += p['settled'] is not None and p['settled'] <= idx[-1]
        if ends:
            say(f'| {name} | {len(ends)} | {med_max([100*e for e in ends if e is not None], "{:.2f}")} | '
                f'{within} | {first} | {settled} |')
    say('', '"First within 5% in this stage" counts fits whose first row within 5% lies in the stage; a held fit '
        'counts in `full_1_M11` (its step 0). "Settled by stage end": the settled row lies in or before the stage.', '')


def per_fit_table(fits, title):
    say(f'#### {title}', '')
    say('| fit | step | GPU alone | outcome | start → end % | first within 5% (units, s) | stays within 5% '
        '(units, s) | settled (units, s) | last useful step (units, s) | total units, s |',
        '|---|---|---|---|---|---|---|---|---|---|')
    for f in fits:
        p = f['_points']

        def cell(i):
            if i is None:
                return '–'
            r = f['rows'][i]
            s = f' {r["seconds"]:.1f}' if f['gpu'] else ''
            return f'{at(f, i)} ({r["work_units"]}{"," if s else ""}{s})'
        start = f['rec']['start_area_error']
        say(f'| {f["slot"]} | {f["step"]}° | {"yes" if f["gpu"] else "no"} | {f["outcome"]} | '
            f'{pct(start)} → {pct(f["rec"].get("area_error"))} | {cell(p["first"])} | {cell(p["stays"])} | '
            f'{cell(p["settled"])} | {cell(p["loss_settled"])} | {f["units"]}'
            + (f', {f["seconds"]:.1f}' if f['gpu'] else '') + ' |')
    say('')


def after_summary(fits, title, split):
    say(f'#### {title}', '')
    say('| group | fits | after first within 5%: units, median (max) | share of units | seconds (GPU alone) | '
        'after settled: units | share | seconds | after last useful step: units | share | seconds |',
        '|---|---|---|---|---|---|---|---|---|---|---|')
    groups = collections.OrderedDict()
    for f in fits:
        groups.setdefault(split(f), []).append(f)
    groups['all'] = fits
    for name, fs in groups.items():
        cells = []
        for point in ('first', 'settled', 'loss_settled'):
            a = [after(f, f['_points'][point]) for f in fs]
            cells += [med_max([x[0] for x in a]), med_max([x[2] for x in a], '{:.2f}'),
                      med_max([x[1] for x in a], '{:.1f}')]
        say(f'| {name} | {len(fs)} | ' + ' | '.join(cells) + ' |')
    say('', 'Seconds are the fit clock, for fits with the GPU alone only; setup before the clock is not included.', '')


def overview(fits):
    say('| | clean 5° | clean 15° | clean 45° | noisy 5° | noisy 15° | noisy 45° |', '|---|---|---|---|---|---|---|')
    for g in ('tracked', 'missed', 'no usable state'):
        cells = []
        for ds in ('clean', 'd0'):
            for step in (5, 15, 45):
                cells.append(str(sum(f['group'] == g and f['data_set'] == ds and f['step'] == step for f in fits)))
        say(f'| {g} | ' + ' | '.join(cells) + ' |')
    say('')


# ---------------------------------------------------------------- replay of truth-free stop rules (plan.md)
RULES = [('S(1, 1%)', ('S', 1, .01)), ('S(2, 1%)', ('S', 2, .01)), ('S(1, 10%)', ('S', 1, .10)),
         ('S(2, 10%)', ('S', 2, .10)), ('G(10%)', ('G', .10)), ('G(50%)', ('G', .50)), ('G(90%)', ('G', .90)),
         ('F(1)', ('F', 1)), ('F(3)', ('F', 3))]


def fires(f, rule):
    """Row where the rule hands over, or None if it never fires (then the fit runs as it ran)."""
    rows, kind = f['rows'], rule[0]
    loss = [r['loss'] for r in rows]
    if kind == 'S':
        _, k, eps = rule
        cuts = []
        for i in range(1, len(rows)):
            if rows[i]['iteration'] == 0:
                cuts = []
                continue
            cuts.append((loss[i-1]-loss[i])/loss[i-1])
            if len(cuts) >= k and all(c < eps for c in cuts[-k:]):
                return i
        return None
    if kind == 'G':
        eps = rule[1]
        for name in STAGES:
            idx = [i for i, r in enumerate(rows) if r['stage'] == name]
            if idx and (loss[idx[0]]-loss[idx[-1]])/loss[idx[0]] < eps:
                return idx[-1]
        return None
    idx = [i for i, r in enumerate(rows) if r['stage'] == STAGES[rule[1]-1]]
    return idx[-1] if idx else None


def handover(f, rule):
    """(row or None, units, seconds or None, area error) at hand-over; the fit's own end if the rule never fires."""
    i = fires(f, rule)
    if i is None:
        return None, f['units'], f['seconds'] if f['gpu'] else None, f['rec'].get('area_error')
    r = f['rows'][i]
    return i, r['work_units'], r['seconds'] if f['gpu'] else None, r['area_error']


def replay_summary(fits, title, split):
    say(f'#### {title}', '')
    say('| rule | group | fits | fired | hand-over units, median (max) | share of full units, median (max) | '
        'seconds, median (max), GPU alone | area error at hand-over %, median (max) | full schedule % | '
        'worse than full, points, median (max) | within 5%: hand-over / full |',
        '|---|---|---|---|---|---|---|---|---|---|---|')
    groups = collections.OrderedDict()
    for f in fits:
        groups.setdefault(split(f), []).append(f)
    for name, rule in [('full schedule', None)] + RULES:
        for g, fs in groups.items():
            if rule is None:
                h = [(None, f['units'], f['seconds'] if f['gpu'] else None, f['rec'].get('area_error')) for f in fs]
            else:
                h = [handover(f, rule) for f in fs]
            full = [f['rec'].get('area_error') for f in fs]
            worse = [100*(a[3]-b) for a, b in zip(h, full) if a[3] is not None and b is not None]
            say(f'| {name} | {g} | {len(fs)} | {sum(a[0] is not None for a in h) if rule else "–"} | '
                f'{med_max([a[1] for a in h])} | {med_max([a[1]/f["units"] for a, f in zip(h, fs)], "{:.2f}")} | '
                f'{med_max([a[2] for a in h], "{:.1f}")} | {med_max([100*a[3] for a in h if a[3] is not None], "{:.2f}")} | '
                f'{med_max([100*b for b in full if b is not None], "{:.2f}")} | {med_max(worse, "{:.2f}")} | '
                f'{sum(a[3] is not None and a[3] <= LINE for a in h)} / {sum(b is not None and b <= LINE for b in full)} |')
    say('', '"Fired": the rule handed over before the fit\'s own end. Where it never fires, the hand-over is the fit\'s '
        'end, as run. Seconds are the fit clock (GPU alone only); setup is apart, below.', '')


def replay_per_fit(fits, title):
    say(f'#### {title}', '')
    say('Each cell: hand-over units · area error %. "=" means the rule never fired, so the fit ran as it ran.', '')
    say('| fit | step | reading | full: units · % | ' + ' | '.join(n for n, _ in RULES) + ' |',
        '|---|---|---|---|' + '---|'*len(RULES))
    for f in fits:
        cells = []
        for _, rule in RULES:
            i, u, _, a = handover(f, rule)
            cells.append('=' if i is None else f'{u} · {pct(a)}')
        say(f'| {f["slot"]} | {f["step"]}° | {f["rec"]["reading"]} | {f["units"]} · {pct(f["rec"].get("area_error"))} | '
            + ' | '.join(cells) + ' |')
    say('')


def replay(fits, capped):
    say('## Q6. Replay of truth-free stop rules on the saved traces', '')
    say('Rules as fixed in [plan.md](plan.md#replay-of-simple-stop-rules-added-at-the-coordinators-request-21-december): '
        'S(k, ε) hands over once each of the last k steps of a stage cut the loss by less than ε; G(ε) after the first '
        'stage whose loss falls by less than ε from entry to end; F(n) at the end of stage n. Each frame is replayed '
        'from its saved start, so drift along a sequence is not captured.', '')
    setup = [f['rec']['elapsed_s']-f['rec']['seconds'] for f in fits if f['gpu']]
    fc = [f['rec']['forecast_seconds'] for f in fits if f['arm'] == 'forecast' and f['rec'].get('forecast_seconds')]
    say(f'**Setup, apart from the fit clock** (elapsed minus fit seconds, GPU-alone fits): median {np.median(setup):.2f} s, '
        f'range {min(setup):.2f}–{max(setup):.2f} s over {len(setup)} fits. 09\'s forecast itself took '
        f'{med_max(fc, "{:.2f}")} s, median (max), on the CPU before setup.', '')

    # check: a replayed truncation against a real truncated run with the same start (09 capped frame 1)
    say('**Check against a real truncated run.** 09 `capped` frame 1 starts from the same frame-0 outline as carry '
        'frame 1 and was stopped by the unit cap at 247 units:', '')
    say('| case, data | start % (capped / carry) | capped end: units, loss, area % | carry trace at the same units: '
        'row, loss, area % |', '|---|---|---|---|')
    carry1 = {(f['case'], f['data_set']): f for f in fits if f['act'] == '09' and f['arm'] == 'previous' and f['frame'] == 1}
    for c in capped:
        if c['arm'] != 'capped' or c['frame'] != 1 or (c['case'], c['data_set']) not in carry1:
            continue
        f = carry1[(c['case'], c['data_set'])]
        units = c['rec']['work_units']
        last = max(i for i, r in enumerate(f['rows']) if r['work_units'] <= units)
        r = f['rows'][last]
        say(f'| {c["case"]}, {c["data_set"]} | {pct(c["rec"]["start_area_error"], 4)} / {pct(f["rec"]["start_area_error"], 4)} | '
            f'{units}, {c["stages"][-1]["final_loss"]:.6e}, {pct(c["rec"]["area_error"], 4)} | '
            f'{at(f, last)} at {r["work_units"]}, {r["loss"]:.6e}, {pct(r["area_error"], 4)} |')
    say('')

    tracked = [f for f in fits if f['group'] == 'tracked']
    lab = lambda f: f'{"clean" if f["data_set"] == "clean" else "noisy"} {f["step"]}°'
    replay_summary(sorted(tracked, key=lambda f: (f['data_set'], f['step'])), 'Tracked fits, by data and step size', lab)
    replay_summary(sorted(tracked, key=lambda f: (f['data_set'], f['act'], f['arm'])),
                   'Tracked fits, by data, activity and arm',
                   lambda f: f'{"clean" if f["data_set"] == "clean" else "noisy"} {f["act"]} {f["arm"]}')
    apart = [f for f in fits if f['group'] != 'tracked']
    replay_summary(apart, 'Missed and no-usable-state fits (apart)', lambda f: f['group'])
    say('A hand-over state of a no-usable-state fit is a saved accepted state, but its outline was not checked for '
        'self-crossing here: the traces keep the area error only, not the outline.', '')

    # noisy fits: the noise stop against the rules
    noisy = [f for f in fits if f['data_set'] == 'd0']
    say('#### Noisy fits: the noise stop against the rules', '')
    reached = [f for f in noisy if f['outcome'] == 'NOISE_DISCREPANCY_REACHED']
    say(f'{len(reached)} of {len(noisy)} noisy carried and forecast fits ended at the noise level. The others: '
        + ', '.join(f'{f["slot"]} ({f["outcome"]}, {f["rec"]["reading"]}, {f["units"]} units)'
                    for f in noisy if f['outcome'] != 'NOISE_DISCREPANCY_REACHED') + '.', '')
    say('| rule | noise-stopped fits where the rule hands over earlier | hand-over units / noise-stop units, median '
        '(max) | area error change, points, median (max) |', '|---|---|---|---|')
    for name, rule in RULES:
        h = [(handover(f, rule), f) for f in reached]
        earlier = [(a, f) for a, f in h if a[0] is not None and a[1] < f['units']]
        say(f'| {name} | {len(earlier)} of {len(reached)} | {med_max([a[1]/f["units"] for a, f in h], "{:.2f}")} | '
            f'{med_max([100*(a[3]-f["rec"]["area_error"]) for a, f in h if a[3] is not None], "{:.2f}")} |')
    say('')
    replay_per_fit(sorted(fits, key=lambda f: (f['data_set'], f['act'], f['arm'], f['case'], f['frame'])),
                   'Every carried and forecast fit')


# ---------------------------------------------------------------- figure
def figure(fits):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    floor = 1e-4
    fig, axes = plt.subplots(2, 3, figsize=(13.333, 7.5), facecolor=SURFACE, sharex=True, sharey=True)
    fig.subplots_adjust(left=.07, right=.98, top=.83, bottom=.16, wspace=.06, hspace=.22)
    fig.text(.07, .955, 'Carried fits at contrast 4: area error inside each fit, against work', fontsize=14,
             fontweight='bold', color=INK, va='top')
    fig.text(.07, .905, 'Activities 07 (turns, solid) and 09 (stretches, dashed). Dots mark stage entries '
             '(full_1_M11, full_2_M15, ...). Most of the work comes after the fit is first within 5%.',
             fontsize=9.5, color=MUTED, va='top')
    carried = [f for f in fits if f['arm'] == 'previous']
    for r, ds in enumerate(('clean', 'd0')):
        for c, step in enumerate((5, 15, 45)):
            ax = axes[r, c]
            ax.set_facecolor(SURFACE)
            for side in ('top', 'right'):
                ax.spines[side].set_visible(False)
            for side in ('left', 'bottom'):
                ax.spines[side].set_color(SPINE)
            ax.tick_params(colors=MUTED, labelsize=8)
            for f in carried:
                if f['data_set'] != ds or f['step'] != step:
                    continue
                x = [row['work_units'] for row in f['rows']]
                y = [max(row['area_error'], floor) if row['area_error'] is not None else np.nan for row in f['rows']]
                ls = '-' if f['act'] == '07' else (0, (4, 2))
                colour = CASE_COLOUR[f['case']]
                ax.plot(x, y, color=colour, lw=1.4, ls=ls, alpha=.9)
                entries = [i for i, row in enumerate(f['rows']) if row['iteration'] == 0]
                ax.plot([x[i] for i in entries], [y[i] for i in entries], ls='none', marker='o', ms=3.2,
                        mfc=SURFACE, mec=colour, mew=1.)
            ax.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
            ax.set_yscale('log')
            ax.set_ylim(floor*.6, 2.)
            ax.set_xlim(0, 5000)
            ax.minorticks_off()
            ax.set_title(f'{"clean" if ds == "clean" else "1% noise"}, {step}°-sized steps', fontsize=10.5,
                         fontweight='bold', color=INK, loc='left')
            if r == 1:
                ax.set_xlabel('work units into the fit', fontsize=9, color=MUTED)
    for ax in axes[:, 0]:
        ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.])
        ax.set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
        ax.text(4950, LINE*1.2, '5%', fontsize=8.5, color=INK, va='bottom', ha='right')
    handles = [Line2D([], [], color=CASE_COLOUR[k], lw=2, label=k.replace('_', '-')) for k in CASE_COLOUR]
    handles += [Line2D([], [], color=MUTED, lw=1.4, label='07, turns'),
                Line2D([], [], color=MUTED, lw=1.4, ls=(0, (4, 2)), label='09, stretches'),
                Line2D([], [], color=MUTED, lw=0, marker='o', ms=4, mfc=SURFACE, mec=MUTED, label='stage entry')]
    fig.legend(handles=handles, loc='lower center', ncol=6, frameon=False, fontsize=9, labelcolor=INK,
               bbox_to_anchor=(.5, .055))
    fig.text(.07, .03, 'One point per accepted step; x is the runner\'s work units, which do not change with GPU load. '
             'Area error: missing plus extra area over true area, no alignment.\nMisses and fits with no usable state '
             'are drawn too. Noisy c_shape is in 07 only.', fontsize=7.6, color=MUTED, va='top', linespacing=1.5)
    (HERE/'figures').mkdir(exist_ok=True)
    for suffix in ('png', 'pdf'):
        fig.savefig(HERE/'figures'/f'area_error_against_work.{suffix}', dpi=200, facecolor=SURFACE)
    plt.close(fig)


# ---------------------------------------------------------------- contrast 13.3: stage ends only
def load_c13():
    fits = []
    root = RUNS['03']
    for path in sorted(root.glob('sequence/*/*/*/record.json')):
        _, case, frame, arm, _ = path.relative_to(root).parts
        if arm == 'cold' or frame == '0':
            continue
        rec = read(path)
        fits.append(dict(act='03', set='03 sequence', arm=arm, case=case, frame=int(frame),
                         step=f'{STEP_OF_FRAME[int(frame)]}°', rec=rec, group=group(rec['reading'])))
    for path in sorted(root.glob('moves/*/*/record.json')):
        _, case, move, _ = path.relative_to(root).parts
        rec = read(path)
        kind, size = move.split('-')
        fits.append(dict(act='03', set='03 moves', arm='moves', case=case, frame=None,
                         step=f'{size}°' if kind == 'turn' else f'{size} mm', rec=rec, group=group(rec['reading'])))
    root = RUNS['06']
    for path in sorted(root.glob('*/sequence/*/*/previous/record.json')):
        draw, _, case, frame, _, _ = path.relative_to(root).parts
        if frame == '0':
            continue
        rec = read(path)
        fits.append(dict(act='06', set=f'06 {draw}', arm='previous', case=case, frame=int(frame),
                         step=f'{STEP_OF_FRAME[int(frame)]}°', rec=rec, group=group(rec['reading'])))
    return fits


def c13_table(fits, title):
    say(f'#### {title}', '')
    say(f'{len(fits)} fits.', '')
    say('| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | '
        'first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |',
        '|---|---|---|---|---|---|---|---|---|')
    marks = []
    for f in fits:
        st = f['rec']['stages']
        err = [s['area_error'] for s in st]
        final = f['rec']['area_error']
        first = next((i for i, e in enumerate(err) if e <= LINE), None)
        settled = next((i for i, e in enumerate(err) if final is not None and e <= final+MARGIN), None)
        cuts = [None]+[(st[i-1]['final_loss']-st[i]['final_loss'])/st[i-1]['final_loss'] > CUT
                       for i in range(1, len(st))]
        marks.append((f, first, settled, cuts))
    for k, name in enumerate(STAGES):
        rows = [(f, a, b, c) for f, a, b, c in marks if len(f['rec']['stages']) > k]
        if not rows:
            continue
        steps = [f['rec']['stages'][k]['accepted_steps'] for f, *_ in rows]
        ends = [100*f['rec']['stages'][k]['area_error'] for f, *_ in rows]
        say(f'| {name} | {len(rows)} | {sum(s == 0 for s in steps)} | {med_max(steps)} | 22 | '
            f'{med_max(ends, "{:.3f}")} | {sum(a == k for _, a, _, _ in rows)} | {sum(b == k for _, _, b, _ in rows)} | '
            + ('–' if k == 0 else str(sum(bool(c[k]) for *_, c in rows))) + ' |')
    say('', 'Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage '
        'has no entry loss in these records, so its loss cut is not known.', '')


def main():
    fits, unavailable, capped, cold, first_tries = load_c4()
    for f in fits:
        f['_points'] = points(f)
    tracked = [f for f in fits if f['group'] == 'tracked']
    apart = [f for f in fits if f['group'] != 'tracked']
    clean = [f for f in tracked if f['data_set'] == 'clean']
    noisy = [f for f in tracked if f['data_set'] == 'd0']

    say('# Activity 10: stage use of the tracking fits, counted from saved records', '',
        'Written by `count_stage_use.py`. Definitions: [plan.md](plan.md). Area errors and their changes are in '
        'percent; "noisy" is 1% noise, draw 0.', '')
    say('## Records read', '')
    say(f'- Contrast 4 tracking fits that ran: {len(fits)} ({sum(f["act"] == "07" for f in fits)} from 07, '
        f'{sum(f["act"] == "09" for f in fits)} from 09; {sum(f["arm"] == "forecast" for f in fits)} of them 09 '
        'forecasts).')
    say(f'- Unavailable (no fit ran, missing predecessor): ' + ', '.join(f['slot'] for f in unavailable) + '.')
    say(f'- Kept records used. Sequence slots with a first try kept beside them ({len(first_tries)}; the first try '
        'is not counted): ' + ', '.join(first_tries) + '. Four more first tries in 07 are of `plot/` records, '
        'which are not tracking fits and are not read.')
    bad = check_limits(fits)
    say(f'- Limits read from the records against the code (entry `full` at `full_1_M11`, M as named, K_geometry 192, '
        f'quota 1500 for bands 11/15/19 and 304 after, cap 13412, wall 120 s, trace rows = entry + accepted steps, '
        f'last trace row = record area error): {len(bad)} mismatches' + (f': {bad}' if bad else '.'))
    say(f'- GPU alone: {sum(f["gpu"] for f in tracked)} of {len(tracked)} tracked fits; seconds only from these.', '')
    say('Fits by group:', '')
    overview(fits)

    # ---- fit outcomes
    say('## What ended each tracking fit', '')
    say('| group | data | outcome | fits |', '|---|---|---|---|')
    for (g, ds, o), n in sorted(collections.Counter((f['group'], f['data_set'], f['outcome']) for f in fits).items()):
        say(f'| {g} | {ds} | {o} | {n} |')
    say('')

    # ---- cost structure
    say('## What a stage costs, from the ledger', '')
    per_batch = collections.Counter(solves_per_batch(s) for f in fits for s in f['stages'])
    zero = [s['work']['stage_units'] for f in fits for s in f['stages'] if s['accepted_steps'] == 0]
    zero_trials = collections.Counter((s['work']['stage_units'], trials(s)) for f in fits for s in f['stages']
                                      if s['accepted_steps'] == 0)
    clean_steps = [s['work']['stage_units'] for f in fits for s in f['stages']
                   if trials(s) == s['accepted_steps'] and s['accepted_steps'] > 0 and
                   s['outcome'] == 'NORMAL_OPTIMIZER_RETURN']
    say(f'- One forward batch (all frequencies) is {dict(per_batch)} units.')
    say(f'- A stage with 0 accepted steps cost {med_max(zero)} units, median (max), over {len(zero)} stages. '
        f'(units, candidates tried): {dict(sorted(zero_trials.items()))}.')
    say(f'- Stages that returned normally with every candidate accepted cost 57 + 57 × steps units: '
        f'{sum((u-57) % 57 == 0 for u in clean_steps)} of {len(clean_steps)} such stages fit that rule.')
    nds = [(s, trials(s)-s['accepted_steps']) for f in fits for s in f['stages']
           if s['stop'] == 'no_decreasing_step']
    say(f'- "No decreasing step" ended {len(nds)} stages. In {sum(r == 0 for _, r in nds)} of them no candidate was '
        'evaluated after the last accepted step: every proposed step was under the relative step tolerance (1e-7), '
        'so the stage had in effect converged. The other '
        f'{sum(r > 0 for _, r in nds)} rejected {med_max([r for _, r in nds if r > 0])} candidates, median (max).')
    q = [s for f in fits for s in f['stages'] if s['outcome'] == 'STAGE_QUOTA_REACHED']
    say(f'- "Unit quota" ended {len(q)} stages, all with quota {sorted({s["work"]["stage_quota"] for s in q})}; '
        f'their accepted steps: {dict(sorted(collections.Counter(s["accepted_steps"] for s in q).items()))}.', '')

    # ---- per stage
    say('## Q2. Use per stage, tracked fits', '')
    stage_table(clean, 'Clean, all step sizes')
    stage_table(noisy, 'Noisy, all step sizes')
    lab = lambda f: f'{"clean" if f["data_set"] == "clean" else "noisy"} {f["step"]}°'
    order = [f'{d} {s}°' for d in ('clean', 'noisy') for s in (5, 15, 45)]
    matrix(tracked, 'Accepted steps per stage, by data and step size', lab, order, lambda f, s: s['accepted_steps'])
    matrix(tracked, 'Accepted steps per stage, by data and case',
           lambda f: f'{"clean" if f["data_set"] == "clean" else "noisy"} {f["case"]}',
           [f'{d} {c}' for d in ('clean', 'noisy') for c in ('asymmetric', 'hook', 'c_shape')],
           lambda f, s: s['accepted_steps'])
    matrix(tracked, 'Accepted steps per stage, by activity and arm', lambda f: f'{f["act"]} {f["arm"]}',
           ['07 previous', '09 previous', '09 forecast'], lambda f, s: s['accepted_steps'])
    matrix(tracked, 'Work units per stage, by data and step size', lab, order, lambda f, s: s['work']['stage_units'])

    # ---- Q3a
    say('## Q3a. With the truth', '')
    stage_end_errors(clean, 'Clean: area error at stage ends')
    stage_end_errors(noisy, 'Noisy: area error at stage ends')
    matrix(tracked, 'Steps that mattered (at or before the settled row), by data and step size', lab, order,
           mattered_truth)
    per_fit_table(tracked, 'Every tracked fit: where it is first within 5%, stays within 5%, settles, and its last '
                  'useful step')

    # ---- Q3b
    say('## Q3b. Without the truth: steps that cut the loss by more than 1%', '')
    matrix(tracked, 'Useful steps per stage, by data and step size', lab, order, useful_in)
    matrix(tracked, 'Last useful step of each stage (0 if none), by data and step size', lab, order, last_useful_in)
    agree = collections.Counter()
    for f in tracked:
        p = f['_points']
        a, b = p['settled'], p['loss_settled']
        agree['last useful step before settled' if b < a else 'last useful step at settled' if b == a
              else 'last useful step after settled'] += 1
    say('Where the last useful step falls against the settled row (truth): ' + ', '.join(
        f'{k} {v}' for k, v in agree.most_common()) + '.', '')

    # ---- Q5
    say('## Q5. Work after each point', '')
    after_summary(tracked, 'Tracked fits, by data and step size', lab)
    after_summary(tracked, 'Tracked fits, by data and case',
                  lambda f: f'{"clean" if f["data_set"] == "clean" else "noisy"} {f["case"]}')
    say('#### Per stage: allowed against used (tracked fits)', '')
    say('| stage | step limit | quota | steps taken | mattered (truth) | useful (loss cut > 1%) |', '|---|---|---|---|---|---|')
    for name in STAGES:
        rows = [(f, s) for f in tracked for s in f['stages'] if s['stage'] == name]
        if rows:
            say(f'| {name} | 22 | {rows[0][1]["work"]["stage_quota"]} | {med_max([s["accepted_steps"] for _, s in rows])} '
                f'| {med_max([mattered_truth(f, s) for f, s in rows])} | {med_max([useful_in(f, s) for f, s in rows])} |')
    say('', 'Median (max) over the tracked fits that entered the stage, clean and noisy together.', '')

    # ---- apart
    say('## Missed and no-usable-state fits (apart)', '')
    say('| fit | step | outcome | reading | start → end % | steps per stage | units | lowest error on the way % |',
        '|---|---|---|---|---|---|---|---|')
    for f in apart:
        errs = [r['area_error'] for r in f['rows'] if r['area_error'] is not None]
        say(f'| {f["slot"]} | {f["step"]}° | {f["outcome"]} | {f["rec"]["reading"]} | '
            f'{pct(f["rec"]["start_area_error"])} → {pct(f["rec"].get("area_error"))} | '
            + ' '.join(str(s['accepted_steps']) for s in f['stages']) + f' | {f["units"]} | '
            f'{pct(min(errs)) if errs else "–"} |')
    say('')
    stage_table(apart, 'Missed and no-usable-state fits, per stage')

    replay(fits, capped)

    # ---- capped
    say('## 09 capped arms (one line)', '')
    caps = collections.Counter((f['arm'], s['stage'], s['accepted_steps'], s['work']['stage_units'],
                                stop_label(f, s)) for f in capped for s in f['stages'])
    say(f'{len(capped)} capped fits ran (frames 1–5, `capped` and `forecast_capped`, shared frame-1 records '
        'included). Their stages, as (arm, stage, steps, units, stop): '
        + '; '.join(f'{k} ×{v}' for k, v in sorted(caps.items())) + '.', '')

    # ---- cold
    say('## Cold fits (reference only)', '')
    stage_table(cold, 'Cold fits of 07 and 09 (frames 1–5, each stages file once), every reading', names=COLD)

    # ---- contrast 13.3
    say('## Contrast 13.3 (03 and 06), reported apart', '')
    c13 = load_c13()
    say('Fits by set and group: ' + ', '.join(f'{k[0]} {k[1]} {v}' for k, v in sorted(collections.Counter(
        (f['set'] + ('' if f['arm'] in ('moves',) else f' {f["arm"]}'), f['group']) for f in c13).items())) + '.', '')
    c13_table([f for f in c13 if f['set'] == '03 sequence' and f['arm'] == 'previous' and f['group'] == 'tracked'],
              '03 carry (sequence `previous`), tracked fits, clean')
    c13_table([f for f in c13 if f['set'] == '03 sequence' and f['arm'] == 'known_turn'],
              '03 known turn (starts at the true outline), every fit')
    say('Note: cog turned by 45° is its own shape (start and end 0%, 0 steps in every stage); it counts among the '
        'tracked 45° turns below.', '')
    for step in ('5°', '15°', '45°'):
        c13_table([f for f in c13 if f['set'] == '03 moves' and f['step'] == step and f['group'] == 'tracked'],
                  f'03 single turns of {step} from the true outline, tracked fits')
    c13_table([f for f in c13 if f['set'] == '03 moves' and f['step'].endswith('mm') and f['group'] == 'tracked'],
              '03 single shifts of 1, 2, 4 and 8 mm from the true outline, tracked fits')
    c13_table([f for f in c13 if f['act'] == '06' and f['group'] == 'tracked'], '06 carry under 1% noise, draws 0 and 1')
    say('Contrast 13.3 fits not tracked: ' + ', '.join(
        f'{f["set"]}{"" if f["arm"] == "moves" else " " + f["arm"]} {f["case"]} '
        f'{"frame " + str(f["frame"]) if f["frame"] else f["step"]} ({f["rec"]["reading"]}, '
        f'{f["rec"]["outcome"]})' for f in c13 if f['group'] != 'tracked') + '.', '')

    figure(fits)
    (HERE/'count_stage_use_output.md').write_text('\n'.join(out)+'\n')
    print(f'{len(fits)} contrast-4 fits, {len(c13)} contrast-13.3 fits; wrote count_stage_use_output.md and the figure')


if __name__ == '__main__':
    main()
