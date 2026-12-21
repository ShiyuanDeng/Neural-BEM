"""Activity 11: the user's tracking stop policy on activity 07's turns and 09's deformation, at contrast 4.

Plan: docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/plan.md.

Tracking fits only, both opt-in settings of ``RealOnlyPolicy``: stages 1 to 3 (``last_full_stage=3``) and the 10% loss
cut inside each (``loss_cut_exit``, ratio 0.1, from accepted step 4). Activity 07's driver (``track_turning_target_c4``)
supplies the fit wrapper, the step trace, the GPU snapshots, the noise entry rule and the base check; 09's
(``track_deforming_target_c4``) supplies the forecast. Both run unchanged. Frames, catalogs, noise files and frame-0
records are read from their saved runs and hash-checked against the records there. Every accepted state's outline is
kept, gzipped, so the shape-change form of the rule can be replayed with no fit.

The no-inheritance arm (clean sequences, frames 2-4) fits each frame under the same policy from the saved
full-schedule carry outline of the previous frame, so it inherits none of the new policy's own error. A frame's drift
is the new-policy carry's end minus this arm's end (plan, decision rule 2).

  --checks            the code and input checks (no fit), the base fit, then the two identity fits (rule off, rule on)
  --go-check COMMIT   the code check again just before production, and no code difference from the pinned COMMIT
  --list              the production slots, in run order
  --slot SLOT         one slot
"""
import argparse
from contextlib import contextmanager
from dataclasses import replace
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

from bem_inverse.io import curve_from, curve_record, digest, read, write
from experiments.benchmark import campaign as C
from experiments.comparison import check_truth_band_starts as starts
from experiments.comparison import track_turning_target as T, track_turning_target_noisy as N06
from experiments.comparison import track_turning_target_c4 as D7, track_deforming_target_c4 as D9

CONTRAST = D7.CONTRAST
CASES = D7.CASES                                  # asymmetric, hook, c_shape
RUNS = dict(turning=D9.RUN_07, deforming=C.ROOT/'results/bem/deforming_target_c4/2026-12-21')
NOISY = dict(turning=D7.CASES, deforming=D9.NOISY_CASES)
SEQUENCES = tuple((motion, data_set, scene) for motion in ('turning', 'deforming') for data_set in ('clean', 'd0')
                  for scene in (CASES if data_set == 'clean' else NOISY[motion]))
ARMS = dict(turning=('carry_rule',), deforming=('carry_rule', 'forecast_rule'))
NO_INHERITANCE = 'no_inheritance'                 # clean only, frames 2-4, from the saved full-schedule carry outline
NO_INHERITANCE_FRAMES = (2, 3, 4)
FRAMES = range(6)
STEP_DEG = (None, 5, 5, 15, 15, 45)               # 07's turn of each frame; 09's step has the same area error
# The user's policy, as settings of RealOnlyPolicy's 'full' entry; nothing else changes.
RULE = dict(last_full_stage=3, loss_cut_exit=True, loss_cut_ratio=.1, loss_cut_first_step=4)
STAGES_ONLY = dict(last_full_stage=3)             # the rule-off identity fit
STAGES = ('full_1_M11', 'full_2_M15', 'full_3_M19')
REBUILD_UNITS = 38                                # a stage cut after step k ends at that row's units + this
CHECK_SLOT = ('deforming', 'clean', 'asymmetric', 1)   # the replay's cut: stage 1, step 4 of 6
EXPECTED_CUT = dict(stage='full_1_M11', step=4)
LOSS_TOLERANCE, AREA_TOLERANCE = 1e-10, 1e-4      # identity fits against the saved trace (09's area tolerance)
# 09's production commit: solvers/, the benchmark and the reused drivers are compared with it. Only the opt-in
# change may differ under solvers/.
BASE_COMMIT = 'd0551a5fd'
OPT_IN_FILES = ('solvers/bem_inverse/checks.py', 'solvers/bem_inverse/fit_stage.py', 'solvers/bem_inverse/policy.py',
                'solvers/bem_inverse/real_only_policy.py', 'solvers/bem_inverse/stage_types.py')
UNCHANGED = ('experiments/benchmark', 'experiments/cleaned_interface/benchmark.py')
# Driver hashes the saved records carry: 07's driver, 09's driver and 03's fit wrapper (in each attempt ticket).
RECORDED = {'track_turning_target_c4.py': '62ca3a5f0dd7c9255604c6da7e2b3b9ff66c90cea549bb3473e5311a568a886b',
            'track_deforming_target_c4.py': '0fb4eefdebbe98dd99c783eb964fdfb8c2d9ca27a68a935e623b21e62f88c584',
            'track_turning_target.py': '5ac81ba2f96e16cc8cd6e2e701709b425b126b2c7efac7eff5024f1f78eda95a'}
HERE = Path(__file__).resolve()
LAUNCHER = HERE.parent/'launch_stop_rule_c4.sh'


# ---------------------------------------------------------------- the policy and the kept states
@contextmanager
def policy_settings(settings):
    """During the call, the 'full' entry policy gains ``settings`` and nothing else changes."""
    original = starts.policy

    def policy(entry):
        found = original(entry)
        return replace(found, **settings) if entry == 'full' else found
    starts.policy = policy
    try:
        yield
    finally:
        starts.policy = original


@contextmanager
def keeping_states():
    """Keep the runner's ``accepted.json`` past 03's and 07's pruning; 07 still prunes its other trace files."""
    kept, files = starts.KEPT, D7.TRACE_FILES
    starts.KEPT = (*kept, 'accepted.json')
    D7.TRACE_FILES = tuple(name for name in files if name != 'accepted.json')
    try:
        yield
    finally:
        starts.KEPT, D7.TRACE_FILES = kept, files


def compress_states(runner, root):
    """Gzip the runner's accepted states in place (lossless); return the file, its hash and the state count."""
    source = runner/'accepted.json'
    if not source.is_file():
        return None
    states = len(read(source)['states'])
    target = runner/'accepted.json.gz'
    with source.open('rb') as a, gzip.open(target, 'wb', compresslevel=9) as b:
        shutil.copyfileobj(a, b)
    with gzip.open(target, 'rb') as b:
        if hashlib.sha256(b.read()).hexdigest() != digest(source):
            raise RuntimeError(f'Compressed states differ: {target}')
    source.unlink()
    return dict(path=str(target.relative_to(root)), sha256=digest(target), states=states)


def stage_ends(root, record):
    """Each stage's stop, outcome, steps and work units at its end, from 07's stages file."""
    if not record.get('stages_file'):
        return []
    return [dict(stage=s['stage'], stop=s.get('stop'), outcome=s.get('outcome'), accepted_steps=s.get('accepted_steps'),
                 work_units=(s.get('work') or {}).get('work_units'), seconds=(s.get('work') or {}).get('seconds'))
            for s in read(root/record['stages_file'])['stages']]


def fit(root, folder, scene, arm, initial, contrast, truth_path, data_path, real, settings):
    """07's ``fit_slot`` with the given policy settings, keeping every accepted state. HEAD is in ``commit``; the
    solvers' difference from 09's production commit is hashed beside it, since HEAD moves with other commits."""
    with policy_settings(settings), keeping_states():
        record = D7.fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    runner = folder/f"attempt-{record['attempt']:03}"/'runner'
    record.update(policy_settings=settings, kept_states=compress_states(runner, root), stage_ends=stage_ends(root, record),
                  setup_s=record['elapsed_s']-record['seconds'] if record.get('seconds') is not None else None,
                  solver_diff_sha256=solver_diff_sha256())
    return record


# ---------------------------------------------------------------- inputs from the saved runs
def saved_folder(motion, data_set, scene, frame):
    return RUNS[motion]/data_set/'sequence'/scene/str(frame)


def saved_record(motion, data_set, scene, frame, arm):
    path = saved_folder(motion, data_set, scene, frame)/arm/'record.json'
    return read(path) if path.is_file() else None


def inputs(motion, data_set, scene, frame):
    """(truth path, data path, real observations) of one saved frame. Nothing is written into a saved run."""
    run = RUNS[motion]
    truth_path, clean_path = (D7.clean_paths if motion == 'turning' else D9.clean_paths)(run, scene, frame)
    if data_set == 'clean':
        return truth_path, clean_path, D7.clean_real(scene, clean_path)
    noise = D7.noise_path(run, scene, frame)
    if not noise.is_file():
        raise FileNotFoundError(f'Saved noise missing: {noise}')
    if D7.make_noise(run, scene, frame) != noise:        # checks the saved array against 07's rule; writes nothing
        raise ValueError(f'Noise path differs: {noise}')
    return truth_path, noise, D7.noisy_real(scene, noise)


def saved_digests(motion, data_set, scene, frame):
    """The data hashes the saved fits of this frame recorded."""
    found = set()
    for path in saved_folder(motion, data_set, scene, frame).glob('*/record.json'):
        value = read(path).get('real_data_sha256')
        if value:
            found.add(value)
    return found


# ---------------------------------------------------------------- slots
def sequence_folder(root, motion, data_set, scene, frame, arm):
    return root/motion/data_set/'sequence'/scene/str(frame)/arm


def own(root, motion, data_set, scene, frame, arm):
    return read(sequence_folder(root, motion, data_set, scene, frame, arm)/'record.json')


def labels(motion, scene, frame):
    out = dict(motion=motion, frame=frame, step_deg=STEP_DEG[frame])
    if motion == 'turning':
        out['angle_deg'] = D7.ANGLES[frame]
    else:
        out.update(D9.labels(scene, frame))
    return out


def arms(motion, data_set, frame):
    """The arms of one frame, in run order: carry, forecast (09), then the no-inheritance arm (clean, frames 2-4)."""
    return ARMS[motion]+((NO_INHERITANCE,) if data_set == 'clean' and frame in NO_INHERITANCE_FRAMES else ())


def unavailable(arm, why='missing predecessor'):
    return dict(arm=arm, usable=False, outcome=why, reading='unavailable', start_area_error=None, area_error=None,
                passed=None)


def frame0(motion, data_set, scene, arm):
    """Frame 0 of every arm is the saved carry record's frame 0 (the cold fit's endpoint, or c_shape's given truth)."""
    path = saved_folder(motion, data_set, scene, 0)/'previous'/'record.json'
    return dict(read(path), arm=arm, shared_with='saved carry frame 0', shared_record=str(path.relative_to(C.ROOT)),
                shared_sha256=digest(path))


def repeats(root, record, check):
    """Whether a production fit repeats a check fit row for row (stage, step, units, loss, area error)."""
    ours = read(root/record['trace'])['rows'] if record.get('trace') else []
    path = root/'checks'/check/'record.json'
    theirs = read(root/read(path)['trace'])['rows'] if path.is_file() and read(path).get('trace') else []
    key = ('stage', 'iteration', 'work_units', 'loss', 'area_error')
    return dict(check=check, same=bool(ours) and [tuple(r[k] for k in key) for r in ours] ==
                [tuple(r[k] for k in key) for r in theirs], rows=len(ours), check_rows=len(theirs))


def sequence_slot(root, motion, data_set, scene, frame, arm):
    folder = sequence_folder(root, motion, data_set, scene, frame, arm)
    if frame == 0:
        return dict(frame0(motion, data_set, scene, arm), data_set=data_set, **labels(motion, scene, 0))
    if arm == 'forecast_rule' and frame == 1:          # one outline gives no rate: frame 1 is the carry fit
        source = sequence_folder(root, motion, data_set, scene, 1, 'carry_rule')/'record.json'
        return dict(read(source), arm=arm, shared_with='carry_rule', shared_record=str(source.relative_to(root)),
                    data_set=data_set, **labels(motion, scene, 1))
    truth_path, data_path, real = inputs(motion, data_set, scene, frame)
    extra = {}
    if arm == 'carry_rule':
        state = T.prediction(own(root, motion, data_set, scene, frame-1, arm), 'previous', None, 0)
        if state is None:
            return dict(unavailable(arm), data_set=data_set, **labels(motion, scene, frame))
        initial, contrast = state
    elif arm == 'forecast_rule':
        older, latest = (own(root, motion, data_set, scene, f, arm) for f in (frame-2, frame-1))
        if not (older.get('usable') and latest.get('usable')):
            return dict(unavailable(arm), data_set=data_set, **labels(motion, scene, frame))
        guess, details = D9.forecast(curve_from(older['final_curve']), curve_from(latest['final_curve']))
        details.update(older_curve_sha256=D9.digest_curve(older['final_curve']),
                       latest_curve_sha256=D9.digest_curve(latest['final_curve']), fallback=guess is None)
        initial = guess if guess is not None else curve_from(latest['final_curve'])
        contrast = latest['contrast']
        folder.mkdir(parents=True, exist_ok=True)
        write(folder/'forecast.json', dict(details, start=curve_record(initial), contrast=contrast))
        extra = dict(forecast_seconds=details['seconds'], forecast_fallback=guess is None,
                     forecast_move_rms_m=details['move_rms_m'], forecast_refused=details['refused'])
    elif arm == NO_INHERITANCE:
        if data_set != 'clean' or frame not in NO_INHERITANCE_FRAMES:
            raise ValueError(f'{arm} runs on clean frames {NO_INHERITANCE_FRAMES} only')
        path = saved_folder(motion, data_set, scene, frame-1)/'previous'/'record.json'
        state = T.prediction(read(path), 'previous', None, 0)
        if state is None:
            return dict(unavailable(arm, 'no usable saved full-schedule state'), data_set=data_set,
                        **labels(motion, scene, frame))
        initial, contrast = state
        extra = dict(start_from='saved full-schedule carry, previous frame', start_record=str(path.relative_to(C.ROOT)),
                     start_record_sha256=digest(path))
    else:
        raise ValueError(f'Unknown arm {arm!r}')
    record = fit(root, folder, scene, arm, initial, contrast, truth_path, data_path, real, RULE)
    record.update(extra)
    if (motion, data_set, scene, frame) == CHECK_SLOT and arm == 'carry_rule':
        record['repeats_rule_on_check'] = repeats(root, record, 'rule_on')
    if data_set != 'clean':
        record = N06.entry_after_cleanup(record, folder, initial)
        with np.load(data_path) as saved:
            realized = saved['realized_relative'].tolist()
        record.update(noise_percent=D7.PERCENT, draw=D7.DRAW, noise_sha256=digest(data_path),
                      realized_noise_relative=realized, noise_declared=[o.sigma_real_imag for o in real])
    record.update(data_set=data_set, d11_driver_sha256=digest(HERE), **labels(motion, scene, frame))
    return record


# ---------------------------------------------------------------- checks
def git(*args):
    return subprocess.run(['git', *args], cwd=C.ROOT, capture_output=True, text=True, check=True).stdout


def solver_diff_sha256():
    """The hash of ``git diff`` of the working tree's solvers/ against 09's production commit."""
    return hashlib.sha256(git('diff', BASE_COMMIT, '--', 'solvers').encode()).hexdigest()


def code_check(root):
    """No fit. Under solvers/ only the opt-in files differ from 09's production commit, the benchmark and every
    imported experiments module do not differ, and the reused drivers hash as their saved records say."""
    solver_files = [f for f in git('diff', '--name-only', BASE_COMMIT, '--', 'solvers').split() if f]
    modules = sorted({str(Path(m.__file__).resolve().relative_to(C.ROOT)) for name, m in sys.modules.items()
                      if name.startswith('experiments.') and getattr(m, '__file__', None)} - {str(HERE.relative_to(C.ROOT))})
    changed = [f for f in git('diff', '--name-only', BASE_COMMIT, '--', *UNCHANGED, *modules).split() if f]
    hashes = {name: digest(HERE.parent/name) for name in RECORDED}
    passed = (set(solver_files) <= set(OPT_IN_FILES) and not changed
              and all(hashes[n] == RECORDED[n] for n in RECORDED))
    return dict(passed=bool(passed), base_commit=BASE_COMMIT, solver_files_changed=solver_files,
                allowed_solver_files=list(OPT_IN_FILES), solver_diff_sha256=solver_diff_sha256(),
                imported_experiments_modules=modules, unchanged_paths_changed=changed, driver_hashes=hashes,
                recorded_hashes=RECORDED, head=git('rev-parse', 'HEAD').strip(), d11_driver_sha256=digest(HERE))


def go_check(root, pinned):
    """Just before production: the code check again, no code difference from the pinned commit (solvers, benchmark,
    imported experiments modules, this driver and its launcher, working tree included), and the solvers as they were
    when the checks ran. Written once per launch under checks/code_at_go/."""
    from datetime import datetime, timezone
    record = code_check(root)
    pinned = git('rev-parse', '--verify', f'{pinned}^{{commit}}').strip()
    paths = ['solvers', *UNCHANGED, *record['imported_experiments_modules'], str(HERE.relative_to(C.ROOT)),
             str(LAUNCHER.relative_to(C.ROOT))]
    differ = [f for f in git('diff', '--name-only', pinned, '--', *paths).split() if f]
    checked = read(root/'checks'/'code'/'record.json')
    record.update(check='code_at_go', pinned_commit=pinned, differ_from_pinned=differ,
                  checks_solver_diff_sha256=checked['solver_diff_sha256'],
                  same_solvers_as_checks=record['solver_diff_sha256'] == checked['solver_diff_sha256'],
                  passed=bool(record['passed'] and not differ
                              and record['solver_diff_sha256'] == checked['solver_diff_sha256']))
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H%M%SZ')
    write(root/'checks'/'code_at_go'/f'{stamp}.json', record)
    return record


def input_check(root):
    """No fit. Every frame's catalog or noise file is the one the saved fits read; every frame 0 is usable."""
    rows = []
    for motion, data_set, scene in SEQUENCES:
        zero = saved_record(motion, data_set, scene, 0, 'previous')
        rows.append(dict(motion=motion, data_set=data_set, scene=scene, frame=0,
                         usable=bool(zero and zero.get('usable')), source='saved carry frame 0'))
        for frame in FRAMES[1:]:
            try:
                _, data_path, real = inputs(motion, data_set, scene, frame)
                ours, error = digest(data_path), None
            except Exception as exc:
                ours, error, real = None, f'{type(exc).__name__}: {exc}', ()
            found = saved_digests(motion, data_set, scene, frame)
            rows.append(dict(motion=motion, data_set=data_set, scene=scene, frame=frame, data_sha256=ours, error=error,
                             saved_sha256=sorted(found), frequencies=len(real),
                             same=bool(ours is not None and found == {ours})))
    passed = all(r['usable'] if r['frame'] == 0 else r['same'] for r in rows)
    return dict(passed=bool(passed), rows=rows, d11_driver_sha256=digest(HERE))


def identity_fit(root, folder, settings):
    """The check frame's carried fit from the saved carry frame-0 outline, under ``settings``."""
    motion, data_set, scene, frame = CHECK_SLOT
    truth_path, data_path, real = inputs(motion, data_set, scene, frame)
    initial, contrast = T.prediction(saved_record(motion, data_set, scene, 0, 'previous'), 'previous', None, 0)
    return fit(root, folder, scene, 'carry_rule', initial, contrast, truth_path, data_path, real, settings)


def compare_rows(ours, theirs):
    """Rows paired in order: same (stage, step, units), and the largest loss and area-error differences."""
    key = ('stage', 'iteration', 'work_units')
    same = len(ours) == len(theirs) and all(tuple(a[k] for k in key) == tuple(b[k] for k in key)
                                            for a, b in zip(ours, theirs))
    loss = max((abs(a['loss']-b['loss'])/max(abs(b['loss']), np.finfo(float).tiny) for a, b in zip(ours, theirs)),
               default=None)
    area = max((abs(a['area_error']-b['area_error']) for a, b in zip(ours, theirs)), default=None)
    bitwise = same and all(a['loss'] == b['loss'] and a['area_error'] == b['area_error'] for a, b in zip(ours, theirs))
    return dict(same_rows=same, rows=len(ours), saved_rows=len(theirs), largest_relative_loss_difference=loss,
                largest_area_difference=area, bitwise=bitwise,
                passed=bool(same and loss is not None and loss <= LOSS_TOLERANCE and area <= AREA_TOLERANCE))


def saved_check_trace():
    motion, data_set, scene, frame = CHECK_SLOT
    saved = saved_record(motion, data_set, scene, frame, 'previous')
    rows = read(RUNS[motion]/saved['trace'])['rows']
    ends = {s['stage']: s for s in read(RUNS[motion]/saved['stages_file'])['stages']}
    return saved, rows, ends


def rule_off_check(root, folder):
    """Stages 1-3 only, rule off: the saved full-schedule trace exactly, up to the end of stage 3, then the end."""
    record = identity_fit(root, folder, STAGES_ONLY)
    saved, rows, ends = saved_check_trace()
    expected = [r for r in rows if r['stage'] in STAGES]
    ours = read(root/record['trace'])['rows'] if record.get('trace') else []
    comparison = compare_rows(ours, expected)
    stages = [s['stage'] for s in record['stage_ends']]
    end_units = ends[STAGES[-1]]['work']['work_units']
    passed = (comparison['passed'] and stages == list(STAGES) and record.get('outcome') == 'COMPLETED_SCHEDULE'
              and record.get('work_units') == end_units)
    return dict(record, check=dict(comparison, stages=stages, outcome=record.get('outcome'),
                                   work_units=record.get('work_units'), saved_stage3_end_units=end_units,
                                   saved_record=str((saved_folder(*CHECK_SLOT)/'previous'/'record.json').relative_to(C.ROOT))),
                passed=bool(passed))


def rule_on_check(root, folder):
    """The full policy: identical rows up to the replay's cut, where stage 1 ends with the loss cut."""
    record = identity_fit(root, folder, RULE)
    saved, rows, ends = saved_check_trace()
    ours = read(root/record['trace'])['rows'] if record.get('trace') else []
    stage, step = EXPECTED_CUT['stage'], EXPECTED_CUT['step']
    expected = [r for r in rows if r['stage'] == stage and r['iteration'] <= step]
    first = [r for r in ours if r['stage'] == stage]
    comparison = compare_rows(first, expected)
    end = next((s for s in record['stage_ends'] if s['stage'] == stage), {})
    cut_units = expected[-1]['work_units']+REBUILD_UNITS if expected else None
    passed = (comparison['passed'] and end.get('stop') == 'small_loss_cut' and end.get('accepted_steps') == step
              and end.get('work_units') == cut_units)
    return dict(record, check=dict(comparison, expected_cut=EXPECTED_CUT, stage_end=end, expected_end_units=cut_units,
                                   saved_stage_steps=ends[stage]['accepted_steps']),
                passed=bool(passed))


CHECKS = {'checks/code': code_check, 'checks/inputs': input_check}
FITTED_CHECKS = {'checks/base': D7.base_check, 'checks/rule_off': rule_off_check, 'checks/rule_on': rule_on_check}


def check_slots():
    yield from ('checks/code', 'checks/inputs', 'checks/base', 'checks/rule_off', 'checks/rule_on')


def production_slots():
    """Sequence by sequence; frames in order; within a frame, carry, forecast, then no inheritance."""
    for motion, data_set, scene in SEQUENCES:
        for frame in FRAMES:
            for arm in arms(motion, data_set, frame):
                yield f'{motion}/{data_set}/sequence/{scene}/{frame}/{arm}'


def fit_slots():
    """The production slots that run a fit: frames 1-5 of carry, frames 2-5 of forecast, clean frames 2-4 of no
    inheritance."""
    return [s for s in production_slots() if int(s.split('/')[4]) > (1 if s.endswith('forecast_rule') else 0)]


def execute(root, slot):
    folder = root/slot
    if (folder/'record.json').exists():
        return read(folder/'record.json')
    parts = slot.split('/')
    if slot in CHECKS:
        record = CHECKS[slot](root)
    elif slot in FITTED_CHECKS:
        record = FITTED_CHECKS[slot](root, folder)
        record['d11_driver_sha256'] = digest(HERE)
    else:
        motion, data_set, _, scene, frame, arm = parts
        record = sequence_slot(root, motion, data_set, scene, int(frame), arm)
    write(folder/'record.json', record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--list', action='store_true')
    action.add_argument('--slot')
    action.add_argument('--checks', action='store_true')
    action.add_argument('--go-check', metavar='COMMIT')
    args = parser.parse_args()
    root = args.run_dir.resolve()
    if args.go_check:
        record = go_check(root, args.go_check)
        if not record['passed']:
            raise RuntimeError('The code check before production failed; see checks/code_at_go/')
        return
    if args.list:
        print('\n'.join(production_slots()))
        return
    checks = tuple(check_slots())
    for slot in checks if args.checks else [args.slot]:
        if slot not in (*checks, *production_slots()):
            parser.error('Unknown slot')
        if slot not in checks and not all(read(root/c/'record.json')['passed'] for c in checks):
            raise RuntimeError('Every check must pass first')
        record = execute(root, slot)
        if slot in checks and not record['passed']:
            raise RuntimeError(f'{slot} failed; see its record')


if __name__ == '__main__':
    main()
