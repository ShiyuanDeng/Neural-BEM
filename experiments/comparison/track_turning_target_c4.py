"""Activity 07: track a turning TG-002 target at contrast 4 from a fitted first frame, clean then 1% noise.

Plan: docs/iterations/assess_shape_tracking_ideas/07_test_tracking_a_turning_target_at_permittivity_4/plan.md.

Reuses activity 03's driver (``track_turning_target``) for the fit call, rigid motion, scores and readings,
and activity 06's (``track_turning_target_noisy``) for the noise entry rule. Both stay unchanged. Only the
functions that hard-code contrast 13.3 are written again here, with the contrast-4 rows.

  --checks          the base fit, the frame-0 control, the 15 new catalogs, the noise and truth checks, in that order
  --list            the production slots, in run order
  --slot SLOT       one slot
"""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter
import traceback

import numpy as np

from bem_inverse.io import curve_from, curve_record, digest, read, write
from bem_inverse.physics import Execution, make_backend
from experiments.benchmark import campaign as C, scenes as S
from experiments.comparison import bem, check_truth_band_starts as starts, noise as N
from experiments.comparison import track_turning_target as T, track_turning_target_noisy as N06

CONTRAST = 4.
CASES = ('asymmetric', 'hook', 'c_shape')
GIVEN = ('c_shape',)                  # the last-answer arm's frame 0 is the truth, labelled given
ANGLES = T.ANGLES                     # 0, 5, 10, 25, 40, 85 degrees
FRAMES = range(len(ANGLES))
ARMS = ('previous', 'cold')
DATA_SETS = ('clean', 'd0')           # clean, then noise draw 0
PERCENT, DRAW = 1, 0
MAX_ATTEMPTS = 119                    # the coordinator decides on a 120th attempt
CONTROL_SCENE = 'asymmetric'          # base check and frame-0 control
TRACE_FILES = ('accepted.json', 'decisions.json', 'fit_result.json')
NOISY_SAVED = C.ROOT/'results/bem/stage_scheduling/2026-11-19/noisy_tg002/warmup_n1d0'   # the noisy base check
CLEAN_RUN_03 = C.ROOT/'results/bem/turning_target/2026-12-20'                            # the truth check
HERE = Path(__file__).resolve()
ACTIVITY = C.ROOT/'docs/iterations/assess_shape_tracking_ideas/07_test_tracking_a_turning_target_at_permittivity_4'


def case_of(scene):
    return f'{scene}__c{CONTRAST:g}'


def row(scene):
    return C.row(case_of(scene))


def sealed_paths(scene):
    found = row(scene)
    return C.ROOT/found['truth'], C.ROOT/found['data']


# ---------------------------------------------------------------- data
def frame_data(folder, scene, frame):
    """Activity 03's ``frame_data`` at contrast 4: the turned truth, generated and qualified on CPU."""
    truth_path, data_path = sealed_paths(scene)
    source = curve_from(read(truth_path))
    truth = T.moved(source, T.pivot_of(source), ANGLES[frame])
    execution = Execution(device='cpu', acceleration='reference', frequency_threads=4)
    started = perf_counter()
    physics, forward = make_backend('nodal_kress', execution)
    try:
        data, check = C.generate_catalog(scene, truth, CONTRAST, False, execution, physics, forward)
    finally:
        if hasattr(physics, 'close'):
            physics.close()
    write(folder/'truth.json', curve_record(truth))
    write(folder/'observations.json', data)
    check.update(scene=scene, case=case_of(scene), contrast=CONTRAST, frame=frame, angle_deg=ANGLES[frame],
                 elapsed_s=perf_counter()-started,
                 peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 observations_sha256=digest(folder/'observations.json'), truth_sha256=digest(folder/'truth.json'),
                 source_truth_sha256=digest(truth_path), driver_sha256=digest(HERE),
                 generator_sha256=digest(Path(C.__file__)))
    if frame == 0:
        sealed = read(data_path)
        expected = np.array(sealed['observed_real']) + 1j*np.array(sealed['observed_imag'])
        actual = np.array(data['observed_real']) + 1j*np.array(data['observed_imag'])
        relative = np.linalg.norm(expected-actual, axis=0)/np.linalg.norm(expected, axis=0)
        check.update(sealed_sha256=digest(data_path), sealed_relative=relative,
                     passed=bool(check['passed'] and max(relative) <= C.QUALIFICATION_TOLERANCE
                                 and list(data['frequencies_hz']) == sealed['frequencies_hz']))
    write(folder/'qualification.json', check)
    if not check['passed']:
        raise ValueError(f'Frame failed qualification: {folder}')
    return check


def clean_paths(root, scene, frame):
    """(truth path, clean catalog path) of one frame; frames 1-5 must be qualified and unchanged."""
    if frame == 0:
        return sealed_paths(scene)
    folder = root/'frames'/scene/str(frame)
    T.check_catalog(folder)
    return folder/'truth.json', folder/'observations.json'


def draw(clean, scene, frame):
    """Activity 06's noise rule for the contrast-4 case: frame 0 keeps the protocol's own seed."""
    if frame == 0:
        return N.draw_noise(clean, PERCENT, DRAW, case_of(scene))
    key = (S.CASES.index(case_of(scene)), frame)
    rng = np.random.default_rng(np.random.SeedSequence(DRAW, spawn_key=key))
    unit = rng.normal(size=clean.shape)+1j*rng.normal(size=clean.shape)
    sigma = PERCENT/100*np.linalg.norm(clean, axis=0)/np.sqrt(2*len(clean))
    return clean+sigma[None, :]*unit, sigma


def noise_path(root, scene, frame):
    return root/f'd{DRAW}'/'noise'/scene/f'{frame}.npz'


def make_noise(root, scene, frame):
    """Write one frame's noisy catalog once; an existing file is checked against its rule, never replaced."""
    _, source = clean_paths(root, scene, frame)
    data = read(source)
    clean = np.asarray(data['clean_real'])+1j*np.asarray(data['clean_imag'])
    if list(data['frequencies_hz']) != list(read(sealed_paths(scene)[1])['frequencies_hz']):
        raise ValueError(f'Frequencies differ from the sealed catalog: {source}')
    observed, sigma = draw(clean, scene, frame)
    if frame == 0 and not np.array_equal(observed, N.load(PERCENT, DRAW, case_of(scene))['observed']):
        raise ValueError('Frame 0 noise differs from the shared array')
    target = noise_path(root, scene, frame)
    if target.exists():
        if not np.array_equal(np.load(target)['observed'], observed):
            raise ValueError(f'Saved noise differs from its rule: {target}')
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.stem+'.tmp.npz')
    index = S.CASES.index(case_of(scene))
    np.savez_compressed(temporary, observed=observed, sigma_real_imag=sigma, expected_relative=PERCENT/100,
        realized_relative=np.linalg.norm(observed-clean, axis=0)/np.linalg.norm(clean, axis=0),
        draw=DRAW, case_index=index, frame=frame, spawn_key=np.array((index,) + ((frame,) if frame else ())),
        frequencies_hz=np.asarray(data['frequencies_hz']), clean_sha256=digest(source),
        clean_path=str(source.relative_to(C.ROOT)))
    temporary.replace(target)
    return target


def clean_real(scene, path):
    return C.ci.observations(read(path), row(scene))


def noisy_real(scene, path):
    """The real observations a noisy fit reads: the noisy field and its declared level per frequency."""
    with np.load(path) as saved:
        data = dict(observed_real=saved['observed'].real, observed_imag=saved['observed'].imag,
                    sigma_real_imag=saved['sigma_real_imag'], frequencies_hz=saved['frequencies_hz'].tolist())
    return C.ci.observations(data, row(scene))


# ---------------------------------------------------------------- starts
def cold_start(scene, real):
    curve = curve_from(read(C.ROOT/row(scene)['initial']))
    contrast, _ = bem.weak_start(curve, real[0], bem.solver(starts.BASE), bem.EXECUTION)
    return curve, contrast


def given(scene, truth_path):
    known = curve_from(read(truth_path))
    return dict(arm='previous', frame0='given', outcome='given', reading='given', start_area_error=0.,
                usable=True, contrast=CONTRAST, final_curve=curve_record(known), **T.scores(known, known))


def archived_cold(scene, truth_path, data_path, root=None):
    """The saved 19 November cold fit of frame 0, if its inputs and settings match; else None.

    For the base-check case, the base check is this same fit run again, so its trace stands for this frame's.
    """
    case = case_of(scene)
    path = starts.SAVED/'warmup'/f'{case}.json'
    if not path.is_file():
        return None
    saved = read(path)
    expected = dict(case=case, arm='warmup', real_data_sha256=digest(data_path),
                    initial_sha256=digest(C.ROOT/row(scene)['initial']), geometry_update=bem.GEOMETRY_UPDATE,
                    solver=bem.solver(starts.BASE), localization='none', seconds_limit=bem.FIT_SECONDS,
                    material=starts.MaterialUnknown().settings(), damping='real only')
    if any(saved.get(k) != v for k, v in expected.items()) or not saved['stages']:
        return None
    truth = curve_from(read(truth_path))
    curve = curve_from(saved['stages'][-1]['curve'])
    score = T.scores(curve, truth)
    if abs(score['area_error']-saved['area_error']) > 1e-10:
        return None
    initial = curve_from(read(C.ROOT/row(scene)['initial']))
    start_area = starts.area_score(curve_record(initial), starts.curve_region(truth))
    record = dict(arm='cold', start_area_error=start_area, reading=T.reading(start_area, score['area_error']),
                  archive=str(path.relative_to(C.ROOT)), archive_sha256=digest(path), usable=True,
                  final_curve=curve_record(curve), contrast=saved['contrast'], outcome=saved['outcome'],
                  seconds=saved['seconds'], work_units=saved['work_units'],
                  accepted_steps=sum(s['accepted_steps'] for s in saved['stages']), trace=None, **score)
    base = None if root is None else root/'checks'/'base'/'record.json'
    if scene == CONTROL_SCENE and base is not None and base.is_file() and read(base)['passed']:
        check = read(base)
        record.update(trace=check['trace'], first_within_s=check['first_within_s'], stays_within_s=check['stays_within_s'],
                      trace_source='the base check: this fit run again, same stages, outcome and area error')
    return record


def from_cold(cold):
    """The last-answer arm's fitted frame 0: the cold arm's frame-0 endpoint, the same fit."""
    keep = ('usable', 'final_curve', 'contrast', 'area_error', 'rms_mm', 'passed', 'outcome', 'reading',
            'start_area_error', 'seconds', 'work_units', 'accepted_steps')
    return dict(arm='previous', frame0='fitted', source='cold frame 0', **{k: cold.get(k) for k in keep})


# ---------------------------------------------------------------- one fit, with its step trace
def attempts(root):
    return len(list((root/'attempts').glob('*.json')))


@contextmanager
def keeping(names):
    """Keep the runner's step records past activity 03's pruning, until the trace is written."""
    kept = starts.KEPT
    starts.KEPT = (*kept, *names)
    try:
        yield
    finally:
        starts.KEPT = kept


def step_trace(runner, truth):
    """One row per accepted state: stage, step, loss, work units, area error and seconds into the fit.

    Seconds are the runner's ledger clock. They are exact at each stage's entry (``decisions.json``) and
    exit (the stage row in ``fit_result.json``); within a stage, a step is placed by its share of the
    stage's work units.
    """
    states = read(runner/'accepted.json')['states']
    entered = {}
    for event in read(runner/'decisions.json')['decisions']:
        if event['reason'] == 'resolved stage entered':
            label = event['operation']['label']
            if label in entered:
                raise ValueError(f'Stage {label} entered twice')
            entered[label] = event['work']
    result = read(runner/'fit_result.json')
    ended = {s['stage']: s['work'] for s in result['stages'] if s.get('work')}
    last = dict(seconds=result['fit_and_localization_seconds'], work_units=result['fit_and_localization_units'])
    region = starts.curve_region(truth)
    rows = []
    for state in states:
        a = entered[state['stage']]
        b = ended.get(state['stage'], last)
        span = b['work_units']-a['work_units']
        share = min(max((state['units']-a['work_units'])/span, 0.), 1.) if span > 0 else 0.
        rows.append(dict(stage=state['stage'], iteration=state['iteration'], loss=state['loss'],
                         work_units=state['units'], maximum_stage_residual=state['maximum_stage_residual'],
                         seconds=a['seconds']+share*(b['seconds']-a['seconds']),
                         area_error=starts.area_score(state['curve'], region)))
    return rows


def within(rows, limit=starts.RECOVERY):
    """First seconds within the limit, and the seconds after which every later step stays within it."""
    first = next((r['seconds'] for r in rows if r['area_error'] <= limit), None)
    settled = None
    for r in reversed(rows):
        if r['area_error'] > limit:
            break
        settled = r['seconds']
    return dict(first_within_s=first, stays_within_s=settled)


def gpu_compute():
    """Compute processes on the GPU now: (all of them, those other than this driver). Graphics are not listed."""
    out = subprocess.run(['nvidia-smi', '--query-compute-apps=pid,process_name,used_memory', '--format=csv,noheader'],
                         capture_output=True, text=True, check=True).stdout
    rows = [line.strip() for line in out.splitlines() if line.strip()]
    return rows, [r for r in rows if r.split(',')[0].strip() != str(os.getpid())]


def stage_details(result):
    """Each stage's outline, seconds and work snapshot, which activity 03's record drops."""
    keep = ('stage', 'M', 'K_geometry', 'outcome', 'stop', 'accepted_steps', 'initial_loss', 'final_loss', 'seconds',
            'work', 'entry_contrast', 'contrast', 'curve')
    return [{k: s[k] for k in keep if k in s} for s in result.get('stages', [])]


def fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real):
    """Activity 03's ``fit_slot``, then the step trace, the stage details, the work units and the GPU snapshots.

    The GPU was the fit's alone if no compute process other than this driver's own is in either snapshot.
    """
    if attempts(root) >= MAX_ATTEMPTS:
        raise RuntimeError(f'Attempt {MAX_ATTEMPTS+1} needs the coordinator; the plan allows {MAX_ATTEMPTS}')
    before = gpu_compute()
    with keeping(TRACE_FILES):
        record = T.fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    after = gpu_compute()
    attempt = folder/f"attempt-{record['attempt']:03}"
    runner = attempt/'runner'
    try:
        rows = step_trace(runner, curve_from(read(truth_path)))
        write(attempt/'trace.json', dict(rows=rows, seconds='exact at stage edges, by work units within a stage'))
        record.update(trace=str((attempt/'trace.json').relative_to(root)), **within(rows))
    except Exception:
        record.update(trace=None, trace_error=traceback.format_exc())
    result = read(runner/'fit_result.json') if (runner/'fit_result.json').is_file() else {}
    write(attempt/'stages.json', dict(stages=stage_details(result)))
    alone = not before[1] and not after[1]
    record.update(case=case_of(scene), work_units=result.get('fit_and_localization_units'),
                  accepted_steps=sum(s['accepted_steps'] for s in record['stages']),
                  stages_file=str((attempt/'stages.json').relative_to(root)), driver_pid=os.getpid(),
                  gpu_compute_before=before[0], gpu_compute_after=after[0], gpu_others_before=before[1],
                  gpu_others_after=after[1], gpu_alone=alone, gpu_shared=not alone, c4_driver_sha256=digest(HERE))
    for name in TRACE_FILES:
        path = runner/name
        if path.is_file():
            record['pruned_bytes'][name] = path.stat().st_size
            path.unlink()
    write(attempt/'endpoint.json', record)
    return record


# ---------------------------------------------------------------- slots
def sequence_folder(root, data_set, scene, frame, arm):
    return root/data_set/'sequence'/scene/str(frame)/arm


def sequence_slot(root, data_set, scene, frame, arm):
    folder = sequence_folder(root, data_set, scene, frame, arm)
    truth_path, clean_path = clean_paths(root, scene, frame)
    if frame == 0 and arm == 'previous':
        if scene in GIVEN:
            return given(scene, truth_path)
        return from_cold(read(sequence_folder(root, data_set, scene, 0, 'cold')/'record.json'))
    if data_set == 'clean':
        data_path, real = clean_path, clean_real(scene, clean_path)
        if frame == 0 and arm == 'cold':
            saved = archived_cold(scene, truth_path, data_path, root)
            if saved is not None:
                return saved
    else:
        data_path = make_noise(root, scene, frame)
        real = noisy_real(scene, data_path)
    if arm == 'cold':
        initial, contrast = cold_start(scene, real)
    else:
        previous = read(sequence_folder(root, data_set, scene, frame-1, arm)/'record.json')
        state = T.prediction(previous, 'previous', None, 0)
        if state is None:
            return dict(arm=arm, usable=False, outcome='missing predecessor', reading='unavailable',
                        start_area_error=None, area_error=None, passed=None)
        initial, contrast = state
    record = fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    if data_set != 'clean':
        record = N06.entry_after_cleanup(record, folder, initial)
        with np.load(data_path) as saved:
            realized = saved['realized_relative'].tolist()
        declared = [o.sigma_real_imag for o in real]
        record.update(noise_percent=PERCENT, draw=DRAW, noise_sha256=digest(data_path),
                      realized_noise_relative=realized, noise_declared=declared)
        if frame == 0 and arm == 'cold':
            record['noisy_base_check'] = noisy_base_check(scene, record, declared)
    record.update(data_set=data_set, frame=frame, angle_deg=ANGLES[frame])
    return record


def base_check(root, folder):
    """The cold fit of asymmetric__c4 must repeat its saved 19 November stages, outcome and area error."""
    truth_path, data_path = sealed_paths(CONTROL_SCENE)
    real = clean_real(CONTROL_SCENE, data_path)
    start, contrast = cold_start(CONTROL_SCENE, real)
    fitted = fit_slot(root, folder, CONTROL_SCENE, 'cold', start, contrast, truth_path, data_path, real)
    record = starts.base_check(case_of(CONTROL_SCENE), fitted)
    record.update({k: fitted.get(k) for k in ('seconds', 'elapsed_s', 'peak_process_rss_kib', 'work_units',
                                              'accepted_steps', 'outcome', 'first_within_s', 'stays_within_s',
                                              'gpu_shared', 'gpu_others', 'trace')})
    return record


def noisy_base_check(scene, record, declared):
    """A fresh noisy frame-0 cold fit against the saved 19 November one: stages, outcome, area error within 1e-4,
    settings and declared noise."""
    path = NOISY_SAVED/f'{case_of(scene)}.json'
    saved = read(path)
    labels = [s['stage'].replace('warmup_025_real', 'warmup_real') for s in saved['stages']]
    found = [s['stage'] for s in record.get('stages') or []]
    settings = dict(case=case_of(scene), noise_draw=DRAW, geometry_update=bem.GEOMETRY_UPDATE,
                    solver=bem.solver(starts.BASE), localization='none', seconds_limit=bem.FIT_SECONDS,
                    material=starts.MaterialUnknown().settings(), damping='real only',
                    initial_sha256=digest(C.ROOT/row(scene)['initial']))
    same_settings = all(saved.get(k) == v for k, v in settings.items())
    same_noise = bool(np.array_equal(np.asarray(saved['noise_sigma_declared']), np.asarray(declared)))
    end = record.get('area_error')
    difference = None if end is None else end-saved['area_error']
    passed = bool(labels == found and saved['outcome'] == record.get('outcome') and difference is not None
                  and abs(difference) <= 1e-4 and same_settings and same_noise)
    return dict(saved=str(path.relative_to(C.ROOT)), saved_sha256=digest(path), saved_stages=labels, stages=found,
                same_stages=labels == found, saved_outcome=saved['outcome'], outcome=record.get('outcome'),
                same_outcome=saved['outcome'] == record.get('outcome'), area_error=end,
                saved_area_error=saved['area_error'], area_error_difference=difference, same_settings=same_settings,
                same_declared_noise=same_noise, saved_seconds=saved['seconds'], seconds=record.get('seconds'),
                passed=passed)


def cleared(root, slot):
    """True if the coordinator cleared this slot's failed noisy base check, in ``coordinator_decisions.json``."""
    path = root/'coordinator_decisions.json'
    return path.is_file() and slot in read(path).get('cleared_noisy_base_checks', {})


def noisy_half_paused(root):
    """The first noisy frame-0 cold record whose base check failed and is not cleared, or None.

    A failure waits for the coordinator; a cleared one is a disclosed mismatch.
    """
    for scene in CASES:
        path = sequence_folder(root, 'd0', scene, 0, 'cold')/'record.json'
        if path.is_file() and not (read(path).get('noisy_base_check') or {}).get('passed') \
                and not cleared(root, str(path.parent.relative_to(root))):
            return path
    return None


def truth_check(root):
    """No fit: the contrast-4 frame truths equal activity 03's byte for byte (same truth file, same pivot)."""
    rows = []
    for scene in T.CASES:
        for frame in FRAMES[1:]:
            ours, theirs = root/'frames'/scene/str(frame)/'truth.json', CLEAN_RUN_03/'frames'/scene/str(frame)/'truth.json'
            rows.append(dict(scene=scene, frame=frame, sha256=digest(ours), activity03_sha256=digest(theirs),
                             equal=digest(ours) == digest(theirs)))
    return dict(passed=all(r['equal'] for r in rows), rows=rows, c4_driver_sha256=digest(HERE))


def noise_check(root):
    """No fit: draw 0's frame-0 noise is the shared array, and every frame's realised level is near 1%."""
    rows = []
    for scene in CASES:
        for frame in FRAMES:
            path = make_noise(root, scene, frame)
            with np.load(path) as saved:
                realized, observed = saved['realized_relative'], saved['observed']
            rows.append(dict(scene=scene, frame=frame, noise=str(path.relative_to(C.ROOT)), noise_sha256=digest(path),
                             realized_min=float(realized.min()), realized_max=float(realized.max()),
                             equals_shared=bool(np.array_equal(observed, N.load(PERCENT, DRAW, case_of(scene))['observed']))
                             if frame == 0 else None))
    passed = all(r['equals_shared'] for r in rows if r['frame'] == 0) and all(
        .005 < r['realized_min'] and r['realized_max'] < .015 for r in rows)
    return dict(passed=bool(passed), rows=rows, c4_driver_sha256=digest(HERE))


def check_slots():
    yield 'checks/base'
    yield 'checks/frame0'
    for scene in CASES:
        for frame in FRAMES[1:]:
            yield f'frames/{scene}/{frame}'
    yield 'checks/noise'
    yield 'checks/truths'


def production_slots():
    for data_set in DATA_SETS:
        for scene in CASES:
            for frame in FRAMES:
                for arm in (('cold', 'previous') if frame == 0 else ARMS):
                    yield f'{data_set}/sequence/{scene}/{frame}/{arm}'
            yield f'plot/{data_set}/{scene}'


def plot(root, data_set, scene):
    """Refresh the case's figures; a failed figure never stops the fits."""
    try:
        sys.path.insert(0, str(ACTIVITY))
        from plot_tracking import plot as render
        render(root, data_set, scene)
        return dict(rendered=True)
    except Exception:
        return dict(rendered=False, error=traceback.format_exc())


def execute(root, slot):
    folder = root/slot
    if (folder/'record.json').exists():
        return read(folder/'record.json')
    parts = slot.split('/')
    if slot == 'checks/base':
        record = base_check(root, folder)
    elif slot == 'checks/frame0' or parts[0] == 'frames':
        if not (folder/'qualification.json').exists():
            scene, frame = (CONTROL_SCENE, 0) if slot == 'checks/frame0' else (parts[1], int(parts[2]))
            frame_data(folder, scene, frame)
        T.check_catalog(folder)
        record = read(folder/'qualification.json')
    elif slot == 'checks/noise':
        record = noise_check(root)
    elif slot == 'checks/truths':
        record = truth_check(root)
    elif parts[1] == 'sequence':
        data_set, _, scene, frame, arm = parts
        record = sequence_slot(root, data_set, scene, int(frame), arm)
    else:
        record = plot(root, parts[1], parts[2])
    write(folder/'record.json', record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--list', action='store_true')
    action.add_argument('--slot')
    action.add_argument('--checks', action='store_true')
    args = parser.parse_args()
    root = args.run_dir.resolve()
    if args.list:
        print('\n'.join(production_slots()))
        return
    checks = tuple(check_slots())
    for slot in checks if args.checks else [args.slot]:
        if slot not in (*checks, *production_slots()):
            parser.error('Unknown slot')
        if slot not in checks and not all(read(root/c/'record.json')['passed'] for c in checks):
            raise RuntimeError('Every check must pass first')
        noisy = slot.startswith('d0/') or slot.startswith('plot/d0/')
        if noisy and noisy_half_paused(root):
            raise RuntimeError(f'Noisy base check failed at {noisy_half_paused(root)}; the noisy half waits for the coordinator')
        record = execute(root, slot)
        if slot in checks and not record['passed']:
            raise RuntimeError(f'{slot} failed; see its record')
        if 'noisy_base_check' in record and not record['noisy_base_check']['passed'] and not cleared(root, slot):
            raise RuntimeError(f'Noisy base check failed at {slot}; the noisy half waits for the coordinator')


if __name__ == '__main__':
    main()
