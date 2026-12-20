"""Known-first-frame tracking on TG-002. Run one guarded launcher per run directory."""
import argparse
from pathlib import Path
import resource
import subprocess
from time import perf_counter

import numpy as np

from bem_inverse.continuation.geometry import FourierCurve
from bem_inverse.io import curve_from, curve_record, digest, read, write
from bem_inverse.physics import Execution, make_backend
from experiments.benchmark import campaign as C
from experiments.comparison import bem, check_truth_band_starts as starts

ANGLES = (0, 5, 10, 25, 40, 85)
CASES = ('asymmetric', 'hook')
ARMS = ('previous', 'known_turn', 'cold')
MOVES = tuple(('shift', n) for n in (1, 2, 4, 8)) + tuple(('turn', n) for n in (5, 15, 45))


def pivot_of(curve):
    point = starts.polygon(curve).centroid
    return complex(point.x, point.y)


def moved(curve, pivot, degrees=0, shift_mm=0):
    phase = np.exp(1j * np.deg2rad(degrees))
    coefficients = curve.coefficients * phase
    coefficients[curve.band] += (1-phase)*pivot + shift_mm/(1000*C.S.LENGTH)
    return FourierCurve(coefficients)


def frame_data(folder, scene, frame):
    row = C.row(f'{scene}__c13.3')
    source = starts.truth_curve(scene)
    truth = moved(source, pivot_of(source), ANGLES[frame])
    execution = Execution(device='cpu', acceleration='reference', frequency_threads=4)
    started = perf_counter()
    physics, forward = make_backend('nodal_kress', execution)
    try:
        data, check = C.generate_catalog(scene, truth, starts.CONTRAST, False, execution, physics, forward)
    finally:
        if hasattr(physics, 'close'):
            physics.close()
    write(folder/'truth.json', curve_record(truth))
    write(folder/'observations.json', data)
    check.update(scene=scene, frame=frame, angle_deg=ANGLES[frame], elapsed_s=perf_counter()-started,
                 peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 observations_sha256=digest(folder/'observations.json'), truth_sha256=digest(folder/'truth.json'),
                 source_truth_sha256=digest(C.ROOT/row['truth']), driver_sha256=digest(Path(__file__)),
                 generator_sha256=digest(Path(C.__file__)))
    if frame == 0:
        sealed = read(C.ROOT/row['data'])
        expected = np.array(sealed['observed_real']) + 1j*np.array(sealed['observed_imag'])
        actual = np.array(data['observed_real']) + 1j*np.array(data['observed_imag'])
        relative = np.linalg.norm(expected-actual, axis=0)/np.linalg.norm(expected, axis=0)
        check.update(sealed_sha256=digest(C.ROOT/row['data']), sealed_relative=relative,
                     passed=bool(check['passed'] and max(relative) <= C.QUALIFICATION_TOLERANCE
                                 and list(data['frequencies_hz']) == sealed['frequencies_hz']))
    write(folder/'qualification.json', check)
    if not check['passed']:
        raise ValueError(f'Frame failed qualification: {folder}')
    return check


def sealed_paths(scene):
    row = C.row(f'{scene}__c13.3')
    return C.ROOT/row['truth'], C.ROOT/row['data']


def check_catalog(folder):
    q = read(folder/'qualification.json')
    if not q['passed'] or any(digest(folder/f'{name}.json') != q[f'{name}_sha256']
                              for name in ('truth', 'observations')):
        raise ValueError(f'Unqualified or changed catalog in {folder}')


def observations(scene, path):
    return C.ci.observations(read(path), C.row(f'{scene}__c13.3'))


def cold_start(scene, real):
    row = C.row(f'{scene}__c13.3')
    curve = curve_from(read(C.ROOT/row['initial']))
    contrast, _ = bem.weak_start(curve, real[0], bem.solver(starts.BASE), bem.EXECUTION)
    return curve, contrast


def prediction(previous, arm, pivot, step):
    if not previous.get('usable'):
        return None
    curve = curve_from(previous['final_curve'])
    if arm == 'known_turn':
        curve = moved(curve, pivot, degrees=step)
    elif arm != 'previous':
        raise ValueError(f'Expected a tracking arm, got {arm}')
    return curve, previous['contrast']


def scores(curve, truth):
    area = starts.area_score(curve_record(curve), starts.curve_region(truth))
    rms = C.ci.symmetric_rms_distance(curve, truth.values(16384), C.S.LENGTH)
    return dict(area_error=area, rms_mm=1000*rms, passed=area <= starts.RECOVERY)


def reading(start, end):
    if end is None:
        return 'no usable state'
    if end > starts.RECOVERY:
        return 'miss'
    return 'held' if start <= starts.RECOVERY else 'corrected'


def corrected_range(rows):
    """Largest corrected step before the first miss or gap, skipping held steps."""
    largest = first_gap = None
    for step, record in rows:
        if record['reading'] == 'corrected':
            largest = step
        elif record['reading'] != 'held':
            first_gap = step
            break
    return dict(largest_corrected=largest, first_miss_or_gap=first_gap)


def fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real):
    # Each persistent ticket counts an attempt, including a crashed worker.
    tickets = root/'attempts'
    tickets.mkdir(parents=True, exist_ok=True)
    count = len(list(tickets.glob('*.json'))) + 1
    if count >= 200:
        raise RuntimeError('Coordinator approval required before fit 200')
    entry = 'default' if arm == 'cold' else 'full'
    ticket = dict(slot=str(folder.relative_to(root)), scene=scene, arm=arm, attempt=count,
                  commit=starts.revision(), driver_sha256=digest(Path(__file__)))
    write(tickets/f'{count:03}.json', ticket)
    attempt = folder/f'attempt-{count:03}'
    truth = curve_from(read(truth_path))
    started = perf_counter()
    start = dict(curve=curve_record(initial), contrast=contrast, **scores(initial, truth))
    provenance = dict(**ticket, start=start, entry=entry, real_data_sha256=digest(data_path),
                      truth_sha256=digest(truth_path), data_path=str(data_path.relative_to(C.ROOT)),
                      truth_path=str(truth_path.relative_to(C.ROOT)))
    write(attempt/'start.json', provenance)
    runner = attempt/'runner'
    gpu = subprocess.run(['nvidia-smi'], capture_output=True, text=True, check=True)
    (attempt/'gpu_before_fit.txt').write_text(gpu.stdout)
    result, policy = starts.one_fit(entry, initial, real, contrast, runner)
    check = starts.entry_record(initial, entry, runner) if (runner/'configuration.json').is_file() else {}
    entered = all(check.get(key) == 0 for key in ('configuration_difference', 'accepted_state_0_difference'))
    final = curve_from(result['final_curve']) if entered and result.get('final_curve') else None
    material = result.get('final_contrast')
    usable = bool(final is not None and starts.polygon(final).is_valid and material is not None
                  and np.isfinite(material) and material > 0)
    region = starts.curve_region(truth)
    stages = [dict(stage=s['stage'], accepted_steps=s['accepted_steps'], final_loss=s['final_loss'],
                   contrast=s['contrast'], area_error=starts.area_score(s['curve'], region))
              for s in result['stages']]
    if not usable and result.get('final_curve') is not None:
        write(attempt/'returned_outline.json', result['final_curve'])
    end = scores(final, truth) if usable else dict(passed=None, area_error=None, rms_mm=None)
    record = dict(**provenance, entry_check=check, stages=stages, final_curve=result.get('final_curve') if usable else None,
                  contrast=material, usable=usable, outcome=result['outcome'], detail=result['detail'],
                  start_area_error=start['area_error'], reading=reading(start['area_error'], end['area_error']),
                  physics=result['physics'], seconds_limit=policy.fit_seconds, seconds=result['fit_and_localization_seconds'],
                  elapsed_s=perf_counter()-started, peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  **end)
    removable = [p for p in runner.glob('*') if p.is_file() and p.name not in starts.KEPT]
    record['pruned_bytes'] = {p.name: p.stat().st_size for p in removable}
    write(attempt/'endpoint.json', record)
    for path in removable:
        path.unlink()
    return record


def archived_cold(scene, truth_path, data_path):
    case = f'{scene}__c13.3'
    path = starts.SAVED/'warmup'/f'{case}.json'
    if not path.is_file():
        return None
    saved = read(path)
    row = C.row(case)
    expected = dict(case=case, arm='warmup', real_data_sha256=digest(data_path),
                    initial_sha256=digest(C.ROOT/row['initial']), geometry_update=bem.GEOMETRY_UPDATE,
                    solver=bem.solver(starts.BASE), localization='none', seconds_limit=bem.FIT_SECONDS,
                    material=starts.MaterialUnknown().settings(), damping='real only')
    if any(saved.get(k) != v for k, v in expected.items()) or not saved['stages']:
        return None
    curve = curve_from(saved['stages'][-1]['curve'])
    score = scores(curve, curve_from(read(truth_path)))
    if abs(score['area_error']-saved['area_error']) > 1e-10:
        return None
    initial = curve_from(read(C.ROOT/row['initial']))
    start_area = starts.area_score(curve_record(initial), starts.curve_region(curve_from(read(truth_path))))
    return dict(arm='cold', start_area_error=start_area, reading=reading(start_area, score['area_error']),
                archive=str(path.relative_to(C.ROOT)), archive_sha256=digest(path),
                usable=True, final_curve=curve_record(curve), contrast=saved['contrast'], outcome=saved['outcome'], **score)


def sequence_slot(root, folder, scene, frame, arm):
    truth_path, data_path = sealed_paths(scene)
    known = curve_from(read(truth_path))
    pivot = pivot_of(known)
    if frame == 0 and arm != 'cold':
        return dict(arm=arm, outcome='given', reading='given', start_area_error=0., usable=True, contrast=starts.CONTRAST, final_curve=curve_record(known),
                    **scores(known, known))
    if frame:
        inputs = root/'frames'/scene/str(frame)
        check_catalog(inputs)
        truth_path, data_path = inputs/'truth.json', inputs/'observations.json'
    elif arm == 'cold':
        saved = archived_cold(scene, truth_path, data_path)
        if saved is not None:
            return saved
    real = observations(scene, data_path)
    if arm == 'cold':
        initial, contrast = cold_start(scene, real)
    else:
        previous = read(root/'sequence'/scene/str(frame-1)/arm/'record.json')
        state = prediction(previous, arm, pivot, ANGLES[frame]-ANGLES[frame-1])
        if state is None:
            return dict(arm=arm, usable=False, outcome='missing predecessor', reading='unavailable', start_area_error=None, area_error=None, passed=None)
        initial, contrast = state
    return fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)


def production_slots():
    for scene in starts.SCENES:
        for kind, value in MOVES:
            yield f'moves/{scene}/{kind}-{value}'
        yield f'plot/moves/{scene}'
    for scene in CASES:
        for frame in range(len(ANGLES)):
            if frame:
                yield f'frames/{scene}/{frame}'
            for arm in ARMS:
                yield f'sequence/{scene}/{frame}/{arm}'
            yield f'plot/{scene}/{frame}'


def execute(root, slot):
    folder = root/slot
    if (folder/'record.json').exists():
        return read(folder/'record.json')
    parts = slot.split('/')
    if slot == 'checks/frame0' or parts[0] == 'frames':
        if not (folder/'qualification.json').exists():
            scene, frame = ('asymmetric', 0) if slot == 'checks/frame0' else (parts[1], int(parts[2]))
            frame_data(folder, scene, frame)
        check_catalog(folder)
        record = read(folder/'qualification.json')
    elif slot == 'checks/base':
        truth_path, data_path = sealed_paths('cross')
        real = observations('cross', data_path)
        start, contrast = cold_start('cross', real)
        fitted = fit_slot(root, folder, 'cross', 'cold', start, contrast, truth_path, data_path, real)
        record = starts.base_check('cross__c13.3', fitted)
        record.update(seconds=fitted['seconds'], elapsed_s=fitted['elapsed_s'], peak_process_rss_kib=fitted['peak_process_rss_kib'])
    elif parts[0] == 'moves':
        _, scene, move = parts
        kind, n = move.split('-')
        truth_path, data_path = sealed_paths(scene)
        truth = curve_from(read(truth_path))
        start = moved(truth, pivot_of(truth), degrees=-int(n) if kind == 'turn' else 0,
                      shift_mm=int(n) if kind == 'shift' else 0)
        record = fit_slot(root, folder, scene, move, start, starts.CONTRAST, truth_path, data_path,
                          observations(scene, data_path))
    elif parts[0] == 'sequence':
        _, scene, frame, arm = parts
        record = sequence_slot(root, folder, scene, int(frame), arm)
    else:
        from experiments.comparison.plot_turning_target import plot
        plot(root, parts[1], None if parts[1] == 'moves' else int(parts[2]))
        record = dict(rendered=True)
    write(folder/'record.json', record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--list', action='store_true')
    action.add_argument('--slot')
    action.add_argument('--base-and-frame-check', action='store_true')
    args = parser.parse_args()
    root = args.run_dir.resolve()
    if args.list:
        print('\n'.join(production_slots()))
        return
    checks = ('checks/frame0', 'checks/base')
    for slot in checks if args.base_and_frame_check else [args.slot]:
        if slot not in (*checks, *production_slots()):
            parser.error('Unknown slot')
        if slot not in checks and not all(read(root/check/'record.json')['passed'] for check in checks):
            raise RuntimeError('Both base and frame-zero checks must pass')
        record = execute(root, slot)
        if slot in checks and not record['passed']:
            raise RuntimeError(f'{slot} failed; see its record')


if __name__ == '__main__':
    main()
