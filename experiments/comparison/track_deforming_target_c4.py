"""Activity 09: track a smoothly deforming TG-002 target at contrast 4: carry, cold, forecast and capped arms.

Plan: docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target/plan.md.

The target stretches in place: about the frame-0 area centroid, by e^s along the lab x axis and e^-s along y.
Each step's area error between consecutive truths equals activity 07's turn of the same frame (5, 5, 15, 15
and 45 degrees). Activity 07's driver (``track_turning_target_c4``) supplies the fit wrapper, the step trace,
the GPU rule, the noise rule, the archive rule, the entry rule and the base check; it stays unchanged.

  --checks          the base fit, the generator check, the frame-0 control, the 15 catalogs, then the truth,
                    forecast, noise and noisy frame-0 checks, in that order
  --list            the production slots, in run order
  --slot SLOT       one slot
"""
import argparse
from contextlib import contextmanager
from dataclasses import replace
from functools import lru_cache
import hashlib
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter
import traceback

import numpy as np
from scipy.optimize import brentq

from bem_inverse.continuation.geometry import FourierCurve, resize
from bem_inverse.errors import UpdateRefused
from bem_inverse.geometry_update_methods.slider import SliderUpdate, geometry_update
from bem_inverse.io import curve_from, curve_record, digest, read, write
from bem_inverse.physics import Execution, make_backend
from experiments.benchmark import campaign as C, scenes as S
from experiments.comparison import check_truth_band_starts as starts
from experiments.comparison import track_turning_target as T, track_turning_target_noisy as N06
from experiments.comparison import track_turning_target_c4 as D7

CONTRAST = D7.CONTRAST
CASES = D7.CASES                                  # asymmetric, hook, c_shape
GIVEN = D7.GIVEN                                  # c_shape: the carry arm's frame 0 is the truth
NOISY_CASES = ('asymmetric', 'hook')              # the two cases with a fitted frame 0
TURNS = (5, 5, 15, 15, 45)                        # 07's step of each frame, in degrees
FRAMES = range(len(TURNS)+1)
ARMS = ('cold', 'previous', 'forecast', 'capped', 'forecast_capped')  # run order within a frame
NOISY_ARMS = ('previous', 'forecast', 'capped')
CAPPED = ('capped', 'forecast_capped')
FORECASTING = ('forecast', 'forecast_capped')
# An arm takes its frames before the given one from another arm (frame 0 always from carry): one outline gives no
# rate, so a forecast arm's frame 1 is its source arm's fit.
SHARED = {'forecast': ('previous', 2), 'capped': ('previous', 1), 'forecast_capped': ('capped', 2)}
# The smallest cap that keeps four accepted steps (07's first-within-5% came at 1 to 4): the fourth step's trial is
# reserved at 228 units, and 228 + 19 + the ledger's 12-unit end reserve = 259 (review note 2).
CAP_UNITS = 259
IDENTITY_TOLERANCE = 1e-4                         # capped frame 1 against carry's trace, as in the base check
FORECAST_BAND, FORECAST_SAMPLES, STORAGE = 11, 8192, 192
STEP_TOLERANCE = 1e-6                             # a step's area error against 07's turn
# The plan's forecast table: (carry %, forecast %) on consecutive truths, as printed by the geometry check before
# its functions moved here (check_deformation_geometry_output.txt, commit 50cc15c1c), to 3 decimals.
FORECAST_TABLE = {
    'asymmetric': {2: (8.223, .911), 3: (23.287, 15.361), 4: (23.287, 6.927), 5: (46.749, 25.816)},
    'hook': {2: (7.632, .485), 3: (22.567, 15.043), 4: (22.567, 2.943), 5: (61.428, 40.013)},
    'c_shape': {2: (8.549, .484), 3: (25.285, 16.751), 4: (25.285, 4.147), 5: (68.856, 44.513)}}
RUN_07 = C.ROOT/'results/bem/turning_target_c4/2026-12-20'
COMMIT_07 = 'afb93ce08'                           # 07's production code: solvers/ and the benchmark must not differ
UNCHANGED = ('solvers', 'experiments/benchmark', 'experiments/cleaned_interface/benchmark.py')  # ring, frequencies
CONTROL_SCENE = 'asymmetric'                      # base check and frame-0 control, as in 07
HERE = Path(__file__).resolve()
ACTIVITY = C.ROOT/'docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target'

case_of, row, sealed_paths = D7.case_of, D7.row, D7.sealed_paths


# ---------------------------------------------------------------- geometry: the stretch and the forecast
def area_error(curve, target):
    """07's score: missing plus extra area over the target's area, unaligned."""
    return starts.area_score(curve_record(curve), starts.curve_region(target))


def centroid(curve):
    p = starts.polygon(curve, 8192)
    return complex(p.centroid.x, p.centroid.y)


def stretch(curve, s, centre):
    """x by e^s and y by e^-s about ``centre``: z -> cosh(s) z + sinh(s) conj(z), linear in the coefficients."""
    q = curve.coefficients.copy()
    q[curve.band] -= centre
    q = np.cosh(s)*q + np.sinh(s)*np.conj(q[::-1])
    q[curve.band] += centre
    return FourierCurve(q)


def turn_errors(scene):
    """07's step sizes for this case: the area error of each frame's turn, from the sealed truth."""
    truth = curve_from(read(sealed_paths(scene)[0]))
    return tuple(area_error(T.moved(truth, T.pivot_of(truth), d), truth) for d in TURNS)


@lru_cache(maxsize=None)
def path(scene):
    """(stretch s of each step, total s of each frame): each step's area error equals 07's turn of that frame."""
    truth = curve_from(read(sealed_paths(scene)[0]))
    c = centroid(truth)
    steps = tuple(brentq(lambda s: area_error(stretch(truth, s, c), truth)-target, 1e-9, 8., xtol=1e-12)
                  for target in turn_errors(scene))
    return steps, tuple(np.cumsum((0., *steps)))


def frame_truth(scene, frame):
    """Frame 0 is the sealed truth itself; frame f stretches it by the frame's total s."""
    truth = curve_from(read(sealed_paths(scene)[0]))
    if frame == 0:
        return truth
    return stretch(truth, path(scene)[1][frame], centroid(truth))


def equal_arc(curve, n):
    z = curve.values(16*n)
    s = np.r_[0, np.cumsum(abs(np.diff(np.r_[z, z[0]])))]
    u = np.linspace(0, s[-1], n, endpoint=False)
    return np.interp(u, s, np.r_[z.real, z[0].real])+1j*np.interp(u, s, np.r_[z.imag, z[0].imag])


def forecast(older, latest, band=FORECAST_BAND, samples=FORECAST_SAMPLES, storage=STORAGE):
    """08's rank 3: repeat the registered normal move from ``older`` to ``latest`` once, through the slider.

    Equal-arc samples of both; the cyclic start of ``older`` matched to ``latest`` by least point RMS; each
    matched displacement projected on the latest outward normal; that move fitted with the slider's band-11
    normal basis (normalised arclength from the latest curve's t = 0) and applied once to the latest curve on
    the CPU, with the slider's checks. Reads no truth. Returns (curve, details); the curve is None if refused.
    """
    started = perf_counter()
    a, b = equal_arc(older, samples), equal_arc(latest, samples)
    shift = int(np.argmax(np.real(np.fft.ifft(np.fft.fft(a)*np.conj(np.fft.fft(b))))))
    a = np.roll(a, -shift)
    tangent = np.roll(b, -1)-np.roll(b, 1)
    normal = -1j*tangent/abs(tangent)                           # outward for a counterclockwise outline
    move_m = np.real((b-a)*np.conj(normal))*S.LENGTH
    theta = 2*np.pi*np.arange(samples)/samples
    harmonics = np.arange(1, band+1)
    basis = np.column_stack((np.ones(samples), np.cos(np.outer(theta, harmonics)), np.sin(np.outer(theta, harmonics))))
    coefficients = np.linalg.lstsq(basis, move_m, rcond=None)[0]
    fitted = basis@coefficients
    details = dict(rule='08 rank 3: registered normal move, repeated once through the slider', band=band,
                   samples=samples, storage_band=storage, cyclic_shift=shift, coefficients_m=coefficients.tolist(),
                   move_rms_m=float(np.sqrt(np.mean(fitted**2))), move_max_m=float(np.max(abs(fitted))),
                   unfitted_rms_m=float(np.sqrt(np.mean((move_m-fitted)**2))), refused=None)
    curve = None
    try:
        settings = SliderUpdate(S.LENGTH, device='cpu')
        prepared = settings.prepare(resize(latest, storage), band, storage)
        curve, _ = geometry_update(coefficients, prepared=prepared, settings=settings)
    except (UpdateRefused, ValueError) as exc:
        details['refused'] = f'{type(exc).__name__}: {exc}'
    details['seconds'] = perf_counter()-started
    return curve, details


# ---------------------------------------------------------------- data
def frame_data(folder, scene, frame):
    """07's ``frame_data`` on the stretched truth: generated and qualified on the CPU reference."""
    truth_path, _ = sealed_paths(scene)
    truth = frame_truth(scene, frame)
    execution = Execution(device='cpu', acceleration='reference', frequency_threads=4)
    started = perf_counter()
    physics, forward = make_backend('nodal_kress', execution)
    try:
        data, check = C.generate_catalog(scene, truth, CONTRAST, False, execution, physics, forward)
    finally:
        if hasattr(physics, 'close'):
            physics.close()
    folder.mkdir(parents=True, exist_ok=True)
    write(folder/'truth.json', curve_record(truth))
    write(folder/'observations.json', data)
    steps, totals = path(scene)
    check.update(scene=scene, case=case_of(scene), contrast=CONTRAST, frame=frame, stretch_s=totals[frame],
                 step_s=steps[frame-1] if frame else None, elapsed_s=perf_counter()-started,
                 peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 observations_sha256=digest(folder/'observations.json'), truth_sha256=digest(folder/'truth.json'),
                 source_truth_sha256=digest(truth_path), driver_sha256=digest(HERE),
                 generator_sha256=digest(Path(C.__file__)))
    if frame == 0:                                # 07's frame-0 control: the regenerated catalog is the sealed one
        _, data_path = sealed_paths(scene)
        sealed = read(data_path)
        expected = np.array(sealed['observed_real'])+1j*np.array(sealed['observed_imag'])
        actual = np.array(data['observed_real'])+1j*np.array(data['observed_imag'])
        relative = np.linalg.norm(expected-actual, axis=0)/np.linalg.norm(expected, axis=0)
        check.update(sealed_sha256=digest(data_path), sealed_relative=relative.tolist(),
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


def make_noise(root, scene, frame):
    """07's noise rule unchanged: frame f gets the same unit draw as 07's frame f, scaled to this frame's field."""
    return D7.make_noise(root, scene, frame)


# ---------------------------------------------------------------- the capped policy
@contextmanager
def capped():
    """During the call, the full-catalog policy has ``fit_units=CAP_UNITS`` and nothing else changed."""
    original = starts.policy

    def policy(entry):
        found = original(entry)
        return replace(found, fit_units=CAP_UNITS) if entry == 'full' else found
    starts.policy = policy
    try:
        yield
    finally:
        starts.policy = original


# ---------------------------------------------------------------- slots
def sequence_folder(root, data_set, scene, frame, arm):
    return root/data_set/'sequence'/scene/str(frame)/arm


def own(root, data_set, scene, frame, arm):
    return read(sequence_folder(root, data_set, scene, frame, arm)/'record.json')


def unavailable(arm, why='missing predecessor'):
    return dict(arm=arm, usable=False, outcome=why, reading='unavailable', start_area_error=None, area_error=None,
                passed=None)


def reused_noisy_cold(root, scene):
    """07's noisy frame-0 cold fit, if its noise, data, settings and declared noise match this run's frame 0."""
    folder07 = RUN_07/'d0'/'sequence'/scene/'0'/'cold'
    path07, noise07 = folder07/'record.json', RUN_07/'d0'/'noise'/scene/'0.npz'
    reasons = []
    if not path07.is_file() or not noise07.is_file():
        return None, ['07 record or noise file missing']
    saved = read(path07)
    ours = make_noise(root, scene, 0)
    with np.load(noise07) as a, np.load(ours) as b:
        if not np.array_equal(a['observed'], b['observed']) or not np.array_equal(a['sigma_real_imag'], b['sigma_real_imag']):
            reasons.append('noise array differs')
    declared = [o.sigma_real_imag for o in D7.noisy_real(scene, ours)]
    expected = dict(arm='cold', entry='default', usable=True, real_data_sha256=digest(noise07), noise_sha256=digest(noise07),
                    truth_sha256=digest(sealed_paths(scene)[0]), seconds_limit=starts.policy('default').fit_seconds,
                    noise_percent=D7.PERCENT, draw=D7.DRAW)
    reasons += [f'{k} differs' for k, v in expected.items() if saved.get(k) != v]
    if saved.get('noise_declared') != declared:
        reasons.append('declared noise differs')
    if not (saved.get('noisy_base_check') or {}).get('passed'):
        reasons.append("07's noisy base check did not pass")
    if reasons:
        return None, reasons
    record = dict(saved, reused_from=str(path07.relative_to(C.ROOT)), reused_sha256=digest(path07),
                  trace_root=str(RUN_07.relative_to(C.ROOT)))
    return record, []


def labels(scene, frame):
    steps, totals = path(scene)
    return dict(frame=frame, stretch_s=totals[frame], step_s=None if frame == 0 else steps[frame-1],
                turn_of_07_deg=None if frame == 0 else TURNS[frame-1],
                step_area_error=None if frame == 0 else turn_errors(scene)[frame-1])


def shared(root, data_set, scene, frame, arm):
    """A frame the arm takes from another: carry's frame 0, or its source arm's later frame, labelled."""
    source = 'previous' if frame == 0 else SHARED[arm][0]
    folder = sequence_folder(root, data_set, scene, frame, source)
    return dict(read(folder/'record.json'), arm=arm, shared_with=source,
                shared_record=str((folder/'record.json').relative_to(root)))


def identity_check(root, data_set, scene, record):
    """Capped frame 1 starts where carry's frame 1 does, so its trace must be carry's cut short (review note 3):
    the same accepted rows (stage, step, work units), area errors within 1e-4, and the cap's stop."""
    carry = own(root, data_set, scene, 1, 'previous')
    ours = read(root/record['trace'])['rows'] if record.get('trace') else []
    theirs = read(root/carry['trace'])['rows'] if carry.get('trace') else []
    last = ours[-1]['work_units'] if ours else None
    prefix = [r for r in theirs if last is not None and r['work_units'] <= last]
    key = ('stage', 'iteration', 'work_units')
    same = bool(ours) and len(prefix) == len(ours) and all(
        tuple(a[k] for k in key) == tuple(b[k] for k in key) for a, b in zip(ours, prefix))
    largest = max((abs(a['area_error']-b['area_error']) for a, b in zip(ours, prefix)), default=None)
    passed = same and largest is not None and largest <= IDENTITY_TOLERANCE and record.get('outcome') == 'TRIAL_SOLVE_CAP'
    return dict(passed=bool(passed), rows=len(ours), carry_rows_up_to_stop=len(prefix), same_rows=same,
                largest_area_difference=largest, tolerance=IDENTITY_TOLERANCE, outcome=record.get('outcome'),
                carry_record=str((sequence_folder(root, data_set, scene, 1, 'previous')/'record.json').relative_to(root)))


def sequence_slot(root, data_set, scene, frame, arm):
    folder = sequence_folder(root, data_set, scene, frame, arm)
    truth_path, clean_path = clean_paths(root, scene, frame)
    if arm in SHARED and frame < SHARED[arm][1]:
        return dict(shared(root, data_set, scene, frame, arm), data_set=data_set, **labels(scene, frame))
    if data_set == 'clean':
        data_path, real = clean_path, D7.clean_real(scene, clean_path)
    else:
        data_path = make_noise(root, scene, frame)
        real = D7.noisy_real(scene, data_path)
    if frame == 0:
        if arm == 'previous':
            if scene in GIVEN:
                return dict(D7.given(scene, truth_path), data_set=data_set, **labels(scene, 0))
            return dict(D7.from_cold(own(root, data_set, scene, 0, 'cold')), data_set=data_set, **labels(scene, 0))
        if data_set == 'clean':
            saved = D7.archived_cold(scene, truth_path, data_path, root)
        else:
            saved, reasons = reused_noisy_cold(root, scene)
        if saved is not None:
            return dict(saved, data_set=data_set, **labels(scene, 0))
    extra = {}
    if arm == 'cold':
        initial, contrast = D7.cold_start(scene, real)
    elif arm in FORECASTING:
        older, latest = own(root, data_set, scene, frame-2, arm), own(root, data_set, scene, frame-1, arm)
        if not (older.get('usable') and latest.get('usable')):
            return dict(unavailable(arm), data_set=data_set, **labels(scene, frame))
        guess, details = forecast(curve_from(older['final_curve']), curve_from(latest['final_curve']))
        details.update(older_curve_sha256=digest_curve(older['final_curve']),
                       latest_curve_sha256=digest_curve(latest['final_curve']), fallback=guess is None)
        initial = guess if guess is not None else curve_from(latest['final_curve'])
        contrast = latest['contrast']
        folder.mkdir(parents=True, exist_ok=True)
        write(folder/'forecast.json', dict(details, start=curve_record(initial), contrast=contrast))
        extra = dict(forecast_seconds=details['seconds'], forecast_fallback=guess is None,
                     forecast_move_rms_m=details['move_rms_m'], forecast_refused=details['refused'])
    else:
        state = T.prediction(own(root, data_set, scene, frame-1, arm), 'previous', None, 0)
        if state is None:
            return dict(unavailable(arm), data_set=data_set, **labels(scene, frame))
        initial, contrast = state
    if arm in CAPPED:
        with capped():
            record = D7.fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    else:
        record = D7.fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    record.update(fit_units=CAP_UNITS if arm in CAPPED else starts.policy(record.get('entry', 'full')).fit_units, **extra)
    if arm == 'capped' and frame == 1:
        record['identity_check'] = identity_check(root, data_set, scene, record)
    if data_set != 'clean':
        record = N06.entry_after_cleanup(record, folder, initial)
        with np.load(data_path) as saved:
            realized = saved['realized_relative'].tolist()
        declared = [o.sigma_real_imag for o in real]
        record.update(noise_percent=D7.PERCENT, draw=D7.DRAW, noise_sha256=digest(data_path),
                      realized_noise_relative=realized, noise_declared=declared)
        if frame == 0 and arm == 'cold':
            record['noisy_base_check'] = D7.noisy_base_check(scene, record, declared)
    record.update(data_set=data_set, d09_driver_sha256=digest(HERE), **labels(scene, frame))
    return record


def digest_curve(record):
    return hashlib.sha256(np.asarray(curve_from(record).coefficients).tobytes()).hexdigest()


# ---------------------------------------------------------------- checks (no fit, except the base check)
def base_check(root, folder):
    record = D7.base_check(root, folder)
    record['d09_driver_sha256'] = digest(HERE)
    return record


def generator_check(root):
    """The catalog generator is 07's, and nothing under solvers/ or the benchmark differs from 07's production code."""
    rows = []
    for scene in CASES:
        for frame in FRAMES[1:]:
            q = RUN_07/'frames'/scene/str(frame)/'qualification.json'
            rows.append(dict(scene=scene, frame=frame, generator_sha256_07=read(q)['generator_sha256']))
    ours = digest(Path(C.__file__))
    same = subprocess.run(['git', 'diff', '--quiet', COMMIT_07, '--', *UNCHANGED], cwd=C.ROOT).returncode == 0
    return dict(passed=bool(all(r['generator_sha256_07'] == ours for r in rows) and same), generator_sha256=ours,
                rows=rows, unchanged_since=COMMIT_07, unchanged_paths=list(UNCHANGED), unchanged=same,
                d09_driver_sha256=digest(HERE))


def truth_check(root):
    """Valid frames that keep frame 0's area and centroid; each step's area error equals 07's turn of that frame."""
    rows = []
    for scene in CASES:
        first = starts.polygon(frame_truth(scene, 0), 8192)
        previous = frame_truth(scene, 0)
        for frame in FRAMES[1:]:
            path_ = root/'frames'/scene/str(frame)/'truth.json'
            truth = curve_from(read(path_))
            p = starts.polygon(truth, 8192)
            step = area_error(truth, previous)
            a07, b07 = (curve_from(read(RUN_07/'frames'/scene/str(f)/'truth.json')) if f else frame_truth(scene, 0)
                        for f in (frame-1, frame))
            turn = area_error(b07, a07)
            rows.append(dict(scene=scene, frame=frame, valid=bool(p.is_valid), area_ratio=p.area/first.area,
                             centroid_shift=abs(complex(p.centroid.x-first.centroid.x, p.centroid.y-first.centroid.y)),
                             step_area_error=step, turn_area_error_07=turn, difference=step-turn,
                             equals_rule=bool(np.array_equal(truth.coefficients, frame_truth(scene, frame).coefficients))))
            previous = truth
    passed = all(r['valid'] and abs(r['area_ratio']-1) <= 1e-9 and r['centroid_shift'] <= 1e-9
                 and abs(r['difference']) <= STEP_TOLERANCE and r['equals_rule'] for r in rows)
    return dict(passed=bool(passed), rows=rows, d09_driver_sha256=digest(HERE))


def forecast_check(root):
    """No fit: the forecast on consecutive truths repeats the plan's table to its 3 printed decimals (in percent),
    and starts closer than carrying on frames 2 and 4 of every case."""
    rows = []
    for scene in CASES:
        frames = [frame_truth(scene, f) for f in FRAMES]
        for frame in FRAMES[2:]:
            guess, details = forecast(frames[frame-2], frames[frame-1])
            carry = area_error(frames[frame-1], frames[frame])
            ahead = None if guess is None else area_error(guess, frames[frame])
            table = FORECAST_TABLE[scene][frame]
            rows.append(dict(scene=scene, frame=frame, carry=carry, forecast=ahead, table_percent=table,
                             repeats_table=ahead is not None and (round(100*carry, 3), round(100*ahead, 3)) == table,
                             seconds=details['seconds'], refused=details['refused']))
    passed = all(r['repeats_table'] for r in rows) and all(
        r['forecast'] < r['carry'] for r in rows if r['frame'] in (2, 4))
    return dict(passed=bool(passed), rows=rows, d09_driver_sha256=digest(HERE))


def noise_check(root):
    """No fit: draw 0's frame-0 noise is the shared array, and every frame's realised level is near 1%."""
    rows = []
    for scene in NOISY_CASES:
        for frame in FRAMES:
            path_ = make_noise(root, scene, frame)
            with np.load(path_) as saved:
                realized, observed = saved['realized_relative'], saved['observed']
            rows.append(dict(scene=scene, frame=frame, noise=str(path_.relative_to(C.ROOT)), noise_sha256=digest(path_),
                             realized_min=float(realized.min()), realized_max=float(realized.max()),
                             equals_shared=bool(np.array_equal(observed, D7.N.load(D7.PERCENT, D7.DRAW, case_of(scene))['observed']))
                             if frame == 0 else None))
    passed = all(r['equals_shared'] for r in rows if r['frame'] == 0) and all(
        .005 < r['realized_min'] and r['realized_max'] < .015 for r in rows)
    return dict(passed=bool(passed), rows=rows, d09_driver_sha256=digest(HERE))


def noisy_frame0_check(root):
    """No fit: whether 07's noisy frame-0 cold fits are reused. A refusal is allowed: that frame is fitted (2 fits)."""
    rows = []
    for scene in NOISY_CASES:
        record, reasons = reused_noisy_cold(root, scene)
        rows.append(dict(scene=scene, reused=record is not None, reasons=reasons,
                         area_error=None if record is None else record['area_error']))
    return dict(passed=True, rows=rows, reused=all(r['reused'] for r in rows), d09_driver_sha256=digest(HERE))


CHECKS = {'checks/generator': generator_check, 'checks/truths': truth_check, 'checks/forecast': forecast_check,
          'checks/noise': noise_check, 'checks/noisy_frame0': noisy_frame0_check}


def check_slots():
    yield 'checks/base'
    yield 'checks/generator'
    yield 'checks/frame0'
    for scene in CASES:
        for frame in FRAMES[1:]:
            yield f'frames/{scene}/{frame}'
    yield from ('checks/truths', 'checks/forecast', 'checks/noise', 'checks/noisy_frame0')


def production_slots():
    """Clean: every arm on every frame. Noisy: the carry and forecast arms, after frame 0's cold record (07's fit)."""
    for data_set, cases, arms in (('clean', CASES, ARMS), ('d0', NOISY_CASES, NOISY_ARMS)):
        for scene in cases:
            for frame in FRAMES:
                for arm in (('cold', *arms) if data_set == 'd0' and frame == 0 else arms):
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
    elif slot in CHECKS:
        record = CHECKS[slot](root)
    elif slot == 'checks/frame0' or parts[0] == 'frames':
        if not (folder/'qualification.json').exists():
            scene, frame = (CONTROL_SCENE, 0) if slot == 'checks/frame0' else (parts[1], int(parts[2]))
            frame_data(folder, scene, frame)
        T.check_catalog(folder)
        record = read(folder/'qualification.json')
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
        record = execute(root, slot)
        if slot in checks and not record['passed']:
            raise RuntimeError(f'{slot} failed; see its record')
        if not (record.get('identity_check') or {}).get('passed', True):
            raise RuntimeError(f'Identity check failed at {slot}: a code fault; the run stops for the coordinator')
        if 'noisy_base_check' in record and not record['noisy_base_check']['passed'] and not D7.cleared(root, slot):
            raise RuntimeError(f'Noisy base check failed at {slot}; the noisy half waits for the coordinator')


if __name__ == '__main__':
    main()
