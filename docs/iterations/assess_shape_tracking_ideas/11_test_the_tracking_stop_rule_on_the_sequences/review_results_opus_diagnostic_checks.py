"""opus-diagnostic's recount of activity 11's results, from the saved records only. No fit, no forward solve.

Independent of summarise_results.py: it re-scores every end and start from the saved outlines and truths, and applies
the frozen plan's rules (3f9fa6d68) with its own code. check_drift_rule.verdict is imported only to compare with.
Writes review_results_opus_diagnostic_checks_output.md beside this file.

Run from the repository root, EMNerf environment, CPU only:
    CUDA_VISIBLE_DEVICES= OPENBLAS_NUM_THREADS=1 PYTHONPATH=solvers:. python \
        docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/review_results_opus_diagnostic_checks.py
"""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_drift_rule as DR  # noqa: E402  (compared with, not used for my verdicts)

from bem_inverse.io import curve_from  # noqa: E402
from experiments.benchmark import campaign as C  # noqa: E402
from experiments.comparison import check_truth_band_starts as starts  # noqa: E402
from experiments.comparison import track_turning_target as T  # noqa: E402
from experiments.comparison import track_with_stop_rule_c4 as D  # noqa: E402

ROOT = C.ROOT/'results/bem/stop_rule_c4/2026-12-21'
PIN, BASE = '3f9fa6d68', 'd0551a5fd'
LINE, FLOOR = .05, .0025
STAGES = ('full_1_M11', 'full_2_M15', 'full_3_M19')
out = []
say = out.append


def read(path):
    path = Path(path)
    if not path.is_file():
        return None
    return json.loads(gzip.open(path).read() if path.suffix == '.gz' else path.read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(['git', *args], cwd=C.ROOT, capture_output=True, text=True, check=True).stdout


def new(motion, ds, scene, frame, arm):
    return read(D.sequence_folder(ROOT, motion, ds, scene, frame, arm)/'record.json')


def saved(motion, ds, scene, frame, arm):
    return read(D.saved_folder(motion, ds, scene, frame)/arm/'record.json')


def fitted(r):
    return bool(r) and r.get('attempt') is not None and not r.get('shared_with')


def end(r):
    return r.get('area_error') if r and r.get('usable', True) and r.get('reading') not in ('unavailable',) else None


def tracked(r):
    return bool(r) and r.get('reading') in ('held', 'corrected')


def within(r):
    return end(r) is not None and end(r) <= LINE


def region(truth_path, cache={}):
    if truth_path not in cache:
        cache[truth_path] = starts.curve_region(curve_from(read(C.ROOT/truth_path)))
    return cache[truth_path]


def p(x, d=4):
    return '–' if x is None else f'{100*x:.{d}f}'


# ------------------------------------------------------------------ 1. inventory and code pin
say('# Review checks for activity 11 results (opus-diagnostic; no fit)')
say('')
say('## 1. Inventory and code pin')
say('')
slots = D.fit_slots()
records = {s: read(ROOT/s/'record.json') for s in slots}
fits = {s: r for s, r in records.items() if fitted(r)}
unavail = [s for s, r in records.items() if r and r.get('reading') == 'unavailable']
say(f'- Slots {len(slots)}; with a record {sum(r is not None for r in records.values())}; fitted {len(fits)}; '
    f'unavailable {len(unavail)}: {unavail}')
tickets = sorted((ROOT/'attempts').glob('*.json'))
attempt_ids = [r['attempt'] for r in fits.values()]
say(f'- Tickets {len(tickets)}; fit attempt numbers unique {len(set(attempt_ids)) == len(attempt_ids)}; '
    f'every fit has its own ticket file {all((ROOT/"attempts"/f"{a:03d}.json").is_file() for a in attempt_ids)}')
say(f'- Outcomes {dict(Counter(r["outcome"] for r in fits.values()))}')
say(f'- GPU alone in every fit: {all(r.get("gpu_alone") for r in fits.values())}; policy settings all as the rule: '
    f'{all(r.get("policy_settings") == D.RULE for r in fits.values())}')
hashes = Counter(r.get('solver_diff_sha256') for r in fits.values())
pinned_diff = hashlib.sha256(git('diff', BASE, PIN, '--', 'solvers').encode()).hexdigest()
code = read(ROOT/'checks/code/record.json') or {}
go = read(sorted((ROOT/'checks/code_at_go').glob('*.json'))[0])
say(f'- Solver diff hashes in fit records: {dict((k[:12], v) for k, v in hashes.items())}')
say(f'- `git diff {BASE} {PIN} -- solvers` hashes to {pinned_diff[:12]}; checks/code {code.get("solver_diff_sha256", "")[:12]}; '
    f'code_at_go {go["solver_diff_sha256"][:12]}; all equal {len(hashes) == 1 and pinned_diff in hashes and pinned_diff == go["solver_diff_sha256"] == code.get("solver_diff_sha256")}')
driver_at_pin = hashlib.sha256(git('show', f'{PIN}:experiments/comparison/track_with_stop_rule_c4.py').encode()).hexdigest()
for key in ('d11_driver_sha256', 'driver_sha256', 'c4_driver_sha256'):
    say(f'- `{key}` in fit records: {dict((k[:12] if k else k, v) for k, v in Counter(r.get(key) for r in fits.values()).items())}')
say(f'- Driver at {PIN} hashes to {driver_at_pin[:12]}; equals every record\'s d11 hash '
    f'{set(r.get("d11_driver_sha256") for r in fits.values()) == {driver_at_pin}}')
heads = sorted(Counter(r['commit'] for r in fits.values()).items(), key=lambda kv: kv[0])
paths = ['solvers', 'experiments/benchmark', 'experiments/cleaned_interface', 'experiments/comparison',
         'experiments/gaugal_comparison', 'experiments/shape_continuation']
for head, n in heads:
    changed = git('diff', '--name-only', PIN, head, '--', *paths).split()
    say(f'- HEAD {head[:9]} ({n} fits): files under {", ".join(paths)} changed from {PIN}: {changed or "none"}')
say('')

# ------------------------------------------------------------------ 2. readings re-scored from the outlines
say('## 2. Every reading, re-scored from the saved outline and truth')
say('')
worst_end = worst_start = 0.
mismatch = []
for s, r in fits.items():
    reg = region(r['truth_path'])
    e = starts.area_score(r['final_curve'], reg) if r.get('usable') else None
    st = starts.area_score(r['start']['curve'], reg)
    if e is not None:
        worst_end = max(worst_end, abs(e-r['area_error']))
    worst_start = max(worst_start, abs(st-r['start_area_error']))
    if T.reading(st, e) != r['reading']:
        mismatch.append((s, T.reading(st, e), r['reading']))
say(f'- {len(fits)} fits: largest |re-scored end − recorded| {worst_end:.2e}; largest |re-scored start − recorded| '
    f'{worst_start:.2e}; readings that differ: {mismatch or "none"}')
near = sorted(((abs(end(r)-LINE), s, end(r)) for s, r in fits.items() if end(r) is not None), key=lambda x: x[0])[:5]
say('- Ends closest to the 5% line (unrounded): ' + '; '.join(f'{s} {100*e:.4f}%' for _, s, e in near))
say('')

# ------------------------------------------------------------------ 3. rule 1
say('## 3. Rule 1 (frames 1–4 the full-schedule carry tracked; new carry must end within 5%)')
say('')
wall_comp = []
for ds in ('clean', 'd0'):
    n, lost, per = 0, [], []
    for motion, d, scene in D.SEQUENCES:
        if d != ds:
            continue
        comp = [f for f in range(1, 5) if tracked(saved(motion, d, scene, f, 'previous'))]
        kept = [f for f in comp if within(new(motion, d, scene, f, 'carry_rule'))]
        n += len(comp)
        per.append(f'{motion} {scene} {len(kept)}/{len(comp)}')
        for f in comp:
            sv = saved(motion, d, scene, f, 'previous')
            first = (D.saved_folder(motion, d, scene, f)/'previous'/'record_first_try.json').is_file()
            if sv.get('outcome') == 'TRIAL_WALL_LIMIT' or first:
                wall_comp.append(f'{ds} {motion} {scene} {f}: outcome {sv["outcome"]}, first try kept {first}, '
                                 f'end {p(end(sv))}%')
            if f not in kept:
                r = new(motion, d, scene, f, 'carry_rule')
                lost.append(f'{motion} {scene} {f}: new {p(end(r))}% ({r.get("reading")}) vs full {p(end(sv))}%')
    say(f'- {ds}: {n} comparator frames, lost {len(lost)}: {lost}. Per sequence: {"; ".join(per)}')
say('- Comparator frames (rule 1) whose saved fit stopped at the wall or was a rerun:')
for line in wall_comp:
    say(f'  - {line}')
say('')

# ------------------------------------------------------------------ 4. rule 2
say('## 4. Rule 2 (clean drift against the no-inheritance arm), my own rule code')
say('')
for motion, ds, scene in D.SEQUENCES:
    if ds != 'clean':
        continue
    ends = {f: end(new(motion, ds, scene, f, 'carry_rule')) for f in (2, 3, 4)}
    refs = {f: end(new(motion, ds, scene, f, D.NO_INHERITANCE)) for f in (2, 3, 4)}
    over = [f for f in (2, 3, 4) if ends[f] is not None and refs[f] is not None and ends[f]-refs[f] > FLOOR]
    lost = [f for f in (2, 3, 4) if refs[f] is not None and refs[f] <= LINE and (ends[f] is None or ends[f] > LINE)]
    mine = len(over) >= 2 or bool(lost)
    theirs = DR.verdict(ends, {f: v for f, v in refs.items() if v is not None})[0]
    starts_ok = []
    for f in (2, 3, 4):
        ni = new(motion, ds, scene, f, D.NO_INHERITANCE)
        prev = saved(motion, ds, scene, f-1, 'previous')
        starts_ok.append(ni['start']['curve'] == prev['final_curve'] and ni['start']['contrast'] == prev['contrast']
                         and sha(C.ROOT/ni['start_record']) == ni['start_record_sha256'])
    say(f'- {motion} {scene}: carry {[p(ends[f], 3) for f in (2, 3, 4)]}, no inheritance {[p(refs[f], 3) for f in (2, 3, 4)]}, '
        f'drift {[f"{100*(ends[f]-refs[f]):+.3f}" for f in (2, 3, 4)]} points; over floor {over}; lost vs held {lost}; '
        f'drift {mine}; summary\'s verdict agrees {mine == theirs}; no-inheritance starts = saved previous outline, '
        f'contrast and hash {all(starts_ok)}')
say('')

# ------------------------------------------------------------------ 5. rule 3
say('## 5. Rule 3 (09 forecast, frames 2–4 the full-schedule forecast tracked)')
say('')
for ds in ('clean', 'd0'):
    n, lost = 0, []
    for motion, d, scene in D.SEQUENCES:
        if motion != 'deforming' or d != ds:
            continue
        for f in (2, 3, 4):
            sv = saved(motion, d, scene, f, 'forecast')
            if not tracked(sv):
                continue
            n += 1
            r = new(motion, d, scene, f, 'forecast_rule')
            if not within(r):
                lost.append(f'{scene} {f}: {p(end(r))}% ({r["outcome"]}) vs {p(end(sv))}% (saved {sv["outcome"]})')
    say(f'- {ds}: {n} frames, lost {len(lost)}: {lost}')
gaps, fcap = [], []
for motion, d, scene in D.SEQUENCES:
    if motion != 'deforming' or scene == 'asymmetric':
        continue
    for f in (2, 3, 4):
        a, b = end(new(motion, d, scene, f, 'forecast_rule')), end(new(motion, d, scene, f, 'carry_rule'))
        gaps.append(abs(a-b))
        c = saved(motion, d, scene, f, 'forecast_capped')
        if f in (3, 4) and d == 'clean' and end(c) is not None:
            fcap.append(f'{scene} {f}: {100*(end(c)-a):.3f}')
fb = [s for s, r in fits.items() if r.get('forecast_fallback')]
say(f'- Hook and c_shape, frames 2–4, clean and noisy: largest |forecast end − carry end| {100*max(gaps):.4f} points')
say(f'- Forecast + cap end minus new forecast end, clean hook and c_shape frames 3–4, points: {fcap}')
say(f'- Forecast fits that fell back to carry: {fb or "none"}')
say('')

# ------------------------------------------------------------------ 6. the 29 shared-start fits: identity and split
say('## 6. Fits that share a saved start: identity and the two parts of the policy')
say('')
KEY = ('stage', 'iteration', 'work_units', 'loss', 'area_error')
pairs, bad, rows_split, extra = [], [], [], []
for motion, ds, scene in D.SEQUENCES:
    for f in (1, 2, 3, 4):
        arm = 'carry_rule' if f == 1 else D.NO_INHERITANCE
        if f > 1 and ds != 'clean':
            continue
        r, sv = new(motion, ds, scene, f, arm), saved(motion, ds, scene, f, 'previous')
        if not fitted(r):
            continue
        ours = read(ROOT/r['trace'])['rows']
        theirs = read(D.RUNS[motion]/sv['trace'])['rows']
        # the longest prefix of identical rows, and where the first step-saving difference is
        same = 0
        for a, b in zip(ours, theirs):
            if tuple(a[k] for k in KEY) != tuple(b[k] for k in KEY):
                break
            same += 1
        cut_stage = next((e['stage'] for e in r['stage_ends'] if e['stop'] == 'small_loss_cut'), None)
        need = (max(i for i, x in enumerate(ours) if x['stage'] == cut_stage)+1) if cut_stage else len(ours)
        start_same = r['start']['curve'] == sv['start']['curve'] and r['start']['contrast'] == sv['start']['contrast']
        if same < need or not start_same:
            bad.append(f'{motion} {ds} {scene} {f}: identical rows {same}, needed {need}, same start {start_same}')
        stages = read(D.RUNS[motion]/sv['stages_file'])['stages']
        s3 = [x for x in stages if x['stage'] == 'full_3_M19']
        if not s3 or not s3[0].get('work'):
            extra.append(f'{motion} {ds} {scene} {f}: saved fit has no stage-3 end')
            continue
        u3 = s3[0]['work']['work_units']
        a3 = [x for x in theirs if x['stage'] == 'full_3_M19'][-1]['area_error']
        rows_split.append((sv['work_units'], u3, r['work_units'], end(sv), a3, end(r), f'{motion} {ds} {scene} {f}'))
        pairs.append((motion, ds, scene, f, arm))
say(f'- {len(pairs)} fits; prefix not identical up to the end of the first cut stage, or a different start: {bad or "none"}; '
    f'left out of the split: {extra or "none"}')
full, s3u, cut = (sum(x[i] for x in rows_split) for i in (0, 1, 2))
say(f'- Units: full {full}, stages 1–3 alone {s3u}, with the cut {cut}. Dropping stages 4 on saves '
    f'{100*(full-s3u)/full:.3f}% of full; the cut a further {100*(s3u-cut)/full:.3f}% of full '
    f'({100*(s3u-cut)/s3u:.3f}% of stages 1–3)')
d_stage = [x[4]-x[3] for x in rows_split]
d_cut = [x[5]-x[4] for x in rows_split]
say(f'- Area change from dropping stages 4 on: median {100*median(d_stage):+.4f}, range {100*min(d_stage):+.4f} to '
    f'{100*max(d_stage):+.4f} points; from the cut: median {100*median(d_cut):+.4f}, range {100*min(d_cut):+.4f} to '
    f'{100*max(d_cut):+.4f} points')
say(f'- Fits where the cut saved units: {sum(x[1] > x[2] for x in rows_split)}; cost more: '
    f'{[x[6] for x in rows_split if x[2] > x[1]] or "none"}')
# the same split on clean and noisy apart, and on frame-1 fits apart
for label, keep in (('clean', lambda x: ' clean ' in x[6]), ('noisy', lambda x: ' d0 ' in x[6])):
    g = [x for x in rows_split if keep(x)]
    if g:
        a, b, c = (sum(x[i] for x in g) for i in (0, 1, 2))
        say(f'  - {label} ({len(g)} fits): stages 4 on {100*(a-b)/a:.1f}% of full; cut {100*(b-c)/a:.1f}% of full')
say('')

# ------------------------------------------------------------------ 7. cost medians (rule 4) and setup
say('## 7. Cost of a frame (rule 4), setup apart')
say('')


def med(xs):
    xs = [x for x in xs if x is not None]
    return (median(xs), len(xs)) if xs else (None, 0)


def secs(r):
    return r['seconds'] if fitted(r) and r.get('gpu_alone') else None


for ds in ('clean', 'd0'):
    for name, frames in (('5°', (1, 2)), ('15°', (3, 4))):
        cols = {k: ([], []) for k in ('new', 'full', 'capped', 'forecast_capped', 'forecast_rule')}
        setup, cap_setup = [], []
        for motion, d, scene in D.SEQUENCES:
            if d != ds:
                continue
            for f in frames:
                sv = saved(motion, d, scene, f, 'previous')
                if not tracked(sv):
                    continue
                recs = dict(new=new(motion, d, scene, f, 'carry_rule'), full=sv)
                if motion == 'deforming':
                    recs.update(capped=saved(motion, d, scene, f, 'capped'),
                                forecast_capped=saved(motion, d, scene, f, 'forecast_capped'),
                                forecast_rule=new(motion, d, scene, f, 'forecast_rule'))
                for k, rec in recs.items():
                    if fitted(rec):
                        cols[k][0].append(rec['work_units'])
                        cols[k][1].append(secs(rec))
                        if k in ('capped', 'forecast_capped') and rec.get('elapsed_s') and rec.get('seconds'):
                            cap_setup.append(rec['elapsed_s']-rec['seconds'])
                if fitted(recs['new']):
                    setup.append(recs['new']['setup_s'])
        cells = []
        for k, (us, ss) in cols.items():
            (mu, n), (ms, m) = med(us), med(ss)
            cells.append(f'{k} {mu if mu is None else round(mu)} u · {ms if ms is None else round(ms, 2)} s (n {n}, {m})')
        say(f'- {ds} {name}: ' + '; '.join(cells) + f'; new setup median {round(med(setup)[0], 2)} s; '
            f'cap setup median {round(med(cap_setup)[0], 2) if cap_setup else "–"} s (n {len(cap_setup)})')
ms_unit = sorted(1000*r['seconds']/r['work_units'] for r in fits.values() if r['work_units'])
say(f'- Fit-clock ms a unit over all {len(ms_unit)} fits: median {median(ms_unit):.2f}; largest '
    f'{", ".join(f"{x:.1f}" for x in ms_unit[-4:])}')
say(f'- Setup over all fits: median {median(r["setup_s"] for r in fits.values()):.2f} s, range '
    f'{min(r["setup_s"] for r in fits.values()):.2f}–{max(r["setup_s"] for r in fits.values()):.2f} s')
say('')

# ------------------------------------------------------------------ 8. stage stops, and the shape-change replay
say('## 8. Stage stops and the shape-change form of the rule')
say('')
by = {s: Counter() for s in STAGES}
for r in fits.values():
    for e in r['stage_ends']:
        if e['stage'] in by:
            by[e['stage']][e['stop'] or e['outcome']] += 1
for s in STAGES:
    say(f'- `{s}` stops: {dict(by[s])}')
shape = Counter()
earlier = []
kept_ok = True
for slot, r in fits.items():
    kept = r.get('kept_states')
    kept_ok &= kept is not None and sha(ROOT/kept['path']) == kept['sha256']
    states = read(ROOT/kept['path'])['states']
    for stage in STAGES:
        mine = [x for x in states if x['stage'] == stage]
        if not mine:
            continue
        its = [x['iteration'] for x in mine]
        assert its == list(range(len(its))), (slot, stage, its)   # entry state 0, then every accepted step
        change = [None]+[starts.area_score(b['curve'], starts.curve_region(curve_from(a['curve'])))
                         for a, b in zip(mine, mine[1:])]
        last = len(mine)-1
        stop = next(e['stop'] or e['outcome'] for e in r['stage_ends'] if e['stage'] == stage)
        fire = next((k for k in range(4, last+1) if change[k] < .1*change[k-1]), None)
        if last < 4:
            what = 'stage ended before step 4'
        elif fire is None:
            what = 'does not fire'
        elif fire == last:
            what = 'same step'
        else:
            what = 'earlier'
            truth = region(r['truth_path'])
            earlier.append(f'{slot} {stage}: step {fire} of {last} ({stop}); area there '
                           f'{100*starts.area_score(mine[fire]["curve"], truth):.3f}% vs '
                           f'{100*starts.area_score(mine[-1]["curve"], truth):.3f}% at the stage end')
        shape[(stage, what, 'cut' if stop == 'small_loss_cut' else 'other stop')] += 1
say(f'- Kept-state hashes match their files: {kept_ok}; every stage keeps its entry state and every accepted step')
for (stage, what, stop), n in sorted(shape.items()):
    say(f'- `{stage}` {what}, stage ended by {stop}: {n}')
for line in earlier:
    say(f'- earlier: {line}')
say('')

# ------------------------------------------------------------------ 9. where the clean drift comes from
say('## 9. Carry against no inheritance on the frames above the floor: starts, loss-drop ratios, stops')
say('')
say('Start-to-start is the area error between the two starting outlines. A ratio is a step\'s loss drop over the '
    'previous step\'s (the cut fires below 0.1 from step 4).')
say('')
for motion, scene, f in (('deforming', 'asymmetric', 3), ('deforming', 'asymmetric', 4), ('turning', 'hook', 4),
                         ('turning', 'asymmetric', 4), ('deforming', 'c_shape', 4)):
    a, b = (new(motion, 'clean', scene, f, arm) for arm in ('carry_rule', D.NO_INHERITANCE))
    gap = starts.area_score(a['start']['curve'], starts.curve_region(curve_from(b['start']['curve'])))
    say(f'- {motion} {scene} {f}: start error {p(a["start_area_error"], 3)} vs {p(b["start_area_error"], 3)}%, '
        f'start-to-start {p(gap, 3)}%, contrast {a["start"]["contrast"]:.4f} vs {b["start"]["contrast"]:.4f}; '
        f'end {p(end(a), 3)} vs {p(end(b), 3)}%; units {a["work_units"]} vs {b["work_units"]}')
    for arm, r in (('carry', a), ('no inheritance', b)):
        rows = read(ROOT/r['trace'])['rows']
        cells = []
        for stage in STAGES:
            loss = [x['loss'] for x in rows if x['stage'] == stage]
            area = [x['area_error'] for x in rows if x['stage'] == stage]
            drop = [loss[i-1]-loss[i] for i in range(1, len(loss))]
            ratios = [f'{drop[i]/drop[i-1]:.3g}' for i in range(1, len(drop))]
            stop = next(e['stop'] or e['outcome'] for e in r['stage_ends'] if e['stage'] == stage)
            cells.append(f'{stage}: {len(loss)-1} steps, {stop}, ends {p(area[-1], 2) if area else "–"}%, '
                         f'ratios from step 2 [{", ".join(ratios)}]')
        say(f'  - {arm}: ' + '; '.join(cells))
say('')

# ------------------------------------------------------------------ 10. smaller readings
say('## 10. Smaller readings')
say('')
nf = [f'{s} ({r["work_units"]} units)' for s, r in fits.items() if r['outcome'] == 'NUMERICAL_FAILURE']
say(f'- Numerical failures: {nf}')
fb = []
for s, r in fits.items():
    if r.get('forecast_fallback'):
        motion, ds, _, scene, f, _ = s.split('/')
        old = saved(motion, ds, scene, int(f), 'forecast') or {}
        fb.append(f'{s} (refused: {r.get("forecast_refused")}; the saved full-schedule forecast fell back too: '
                  f'{bool(old.get("forecast_fallback"))})')
say(f'- Forecast fits that started from the latest outline because the forecast was refused: {fb}')
sys.path.insert(0, str(HERE))
import replay_loss_cut as RP  # noqa: E402  (the plan's replay, unchanged since the pin)
ACT = dict(turning='07', deforming='09')
reps = {(f['act'], f['data_set'], f['case'], f['frame'], f['arm']): RP.replay(f) for f in RP.fits()}
unit_gaps, area_gaps = [], []
for motion, ds, scene, f, arm in pairs:
    r, rp = new(motion, ds, scene, f, arm), reps[(ACT[motion], ds, scene, f, 'previous')]
    unit_gaps.append((r['work_units']-rp['units'], f'{motion} {ds} {scene} {f}'))
    area_gaps.append(abs(end(r)-rp['error']))
say(f'- Replay against the 29 shared-start fits: units differ on {[x for x in unit_gaps if x[0]] or "none"}; largest '
    f'|area difference| {100*max(area_gaps):.4f} points; noisy fits among the 29: '
    f'{sum(ds == "d0" for _, ds, *_ in pairs)}, all frame 1')
for ds in ('clean', 'd0'):
    for name, frames in (('5°', (1, 2)), ('15°', (3, 4))):
        units09 = [new('deforming', ds, scene, f, 'carry_rule')['work_units'] for m, d, scene in D.SEQUENCES
                   if m == 'deforming' and d == ds for f in frames if tracked(saved(m, d, scene, f, 'previous'))]
        units_all = [r['work_units'] for m, d, scene in D.SEQUENCES if d == ds for f in frames
                     for r in [new(m, d, scene, f, 'carry_rule')] if fitted(r)]
        say(f'- New carry, {ds} {name}: median units on 09\'s tracked frames only {median(units09):g} (n {len(units09)}); '
            f'on every fitted frame {median(units_all):g} (n {len(units_all)})')
say('')

text = '\n'.join(out)+'\n'
(HERE/'review_results_opus_diagnostic_checks_output.md').write_text(text)
print(text)
