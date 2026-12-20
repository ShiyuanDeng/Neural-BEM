"""Activity 06: known-first-frame tracking of a turning TG-002 target under 1% measurement noise.

Plan: docs/iterations/assess_shape_tracking_ideas/06_test_tracking_under_measurement_noise/plan.md.

Reuses activity 03's driver (``track_turning_target``) unchanged: its fit call, scores, readings and
cold start. Frames 0-4 (0, 5, 10, 25, 40 degrees) of asymmetric and hook. Frame 0's clean catalog is the
sealed TG-002 one; frames 1-4 are activity 03's qualified catalogs. Noise follows ``noise.draw_noise``:
frame 0 uses its seed (the shared n1d<draw> array), frame f uses ``SeedSequence(draw, spawn_key=(i, f))``.
Every fit is told the per-frequency noise level, as the protocol's noisy runs were.

  --checks             the base fit (centred cross against its saved record) and the data check (no fit)
  --list --draw D      the production slots of draw D, in run order
  --slot SLOT          one slot
"""
import argparse
from pathlib import Path
import sys
import traceback

import numpy as np

from bem_inverse.continuation.geometry import resize
from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as C, scenes as S
from experiments.comparison import bem, check_truth_band_starts as starts, noise as N
from experiments.comparison import track_turning_target as T

PERCENT = 1
CASES = T.CASES
FRAMES = range(5)                     # activity 03's frames 0-4; frame 5 (the 45 degree step) is left out
ARMS = ('previous', 'cold')
DRAWS = (0, 1)
LIMIT = 40                            # attempts, counted by ticket, across draws
CLEAN_RUN = C.ROOT/'results/bem/turning_target/2026-12-20'
CHECKS = ('checks/base', 'checks/data')
HERE = Path(__file__).resolve()
FIGURES = C.ROOT/'docs/iterations/assess_shape_tracking_ideas/06_test_tracking_under_measurement_noise'


def case_of(scene):
    return f'{scene}__c13.3'


def clean_paths(scene, frame):
    """(truth path, clean catalog path) of one frame."""
    if frame == 0:
        return T.sealed_paths(scene)
    folder = CLEAN_RUN/'frames'/scene/str(frame)
    T.check_catalog(folder)
    return folder/'truth.json', folder/'observations.json'


def draw(clean, number, scene, frame):
    """``noise.draw_noise`` with the frame in the seed; frame 0 keeps the protocol's own seed."""
    if frame == 0:
        return N.draw_noise(clean, PERCENT, number, case_of(scene))
    key = (S.CASES.index(case_of(scene)), frame)
    rng = np.random.default_rng(np.random.SeedSequence(number, spawn_key=key))
    unit = rng.normal(size=clean.shape)+1j*rng.normal(size=clean.shape)
    sigma = PERCENT/100*np.linalg.norm(clean, axis=0)/np.sqrt(2*len(clean))
    return clean+sigma[None, :]*unit, sigma


def noise_path(root, number, scene, frame):
    return root/f'd{number}'/'noise'/scene/f'{frame}.npz'


def make_noise(root, number, scene, frame):
    """Write one frame's noisy catalog once; an existing file is checked against its rule, never replaced."""
    _, source = clean_paths(scene, frame)
    data = read(source)
    clean = np.asarray(data['clean_real'])+1j*np.asarray(data['clean_imag'])
    if list(data['frequencies_hz']) != list(read(T.sealed_paths(scene)[1])['frequencies_hz']):
        raise ValueError(f'Frequencies differ from the sealed catalog: {source}')
    observed, sigma = draw(clean, number, scene, frame)
    if frame == 0 and not np.array_equal(observed, N.load(PERCENT, number, case_of(scene))['observed']):
        raise ValueError('Frame 0 noise differs from the shared array')
    target = noise_path(root, number, scene, frame)
    if target.exists():
        if not np.array_equal(np.load(target)['observed'], observed):
            raise ValueError(f'Saved noise differs from its rule: {target}')
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.stem+'.tmp.npz')
    np.savez_compressed(temporary, observed=observed, sigma_real_imag=sigma, expected_relative=PERCENT/100,
        realized_relative=np.linalg.norm(observed-clean, axis=0)/np.linalg.norm(clean, axis=0),
        draw=number, case_index=S.CASES.index(case_of(scene)), frame=frame,
        spawn_key=np.array((S.CASES.index(case_of(scene)),) + ((frame,) if frame else ())),
        frequencies_hz=np.asarray(data['frequencies_hz']), clean_sha256=digest(source),
        clean_path=str(source.relative_to(C.ROOT)))
    temporary.replace(target)
    return target


def noisy_real(scene, path):
    """The real observations a fit reads: the noisy field and its declared noise level per frequency."""
    with np.load(path) as saved:
        data = dict(observed_real=saved['observed'].real, observed_imag=saved['observed'].imag,
                    sigma_real_imag=saved['sigma_real_imag'], frequencies_hz=saved['frequencies_hz'].tolist())
    return C.ci.observations(data, C.row(case_of(scene)))


def attempts(root):
    return len(list((root/'attempts').glob('*.json')))


def fit(root, folder, scene, arm, initial, contrast, truth_path, data_path, real):
    if attempts(root) >= LIMIT:
        raise RuntimeError(f'The plan allows {LIMIT} attempts; ask the coordinator')
    record = T.fit_slot(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    return entry_after_cleanup(record, folder, initial)


def entry_after_cleanup(record, folder, initial):
    """Admit an entry changed only by the policy's declared noise cleanup.

    Under declared noise, ``RealOnlyPolicy`` crops the stored curve to ``cleanup_band`` (64) and pads it
    back before every full-catalog stage, the first included. Activity 03's entry test asks the first
    accepted state to equal the start exactly, so a band-192 start loses its tiny high harmonics and reads
    as "no usable state". Here the runner must still have received the exact start, and its first state
    must equal that start after the crop, exactly. The outline the fit returned is then scored.
    """
    check = record.get('entry_check') or {}
    if record.get('usable') or check.get('configuration_difference') != 0:
        return record
    attempt = folder/f"attempt-{record['attempt']:03}"
    state_path, outline_path = attempt/'runner'/'entry_state.json', attempt/'returned_outline.json'
    if not state_path.is_file() or not outline_path.is_file():
        return record
    band = starts.policy('full').cleanup_band
    cleaned = resize(resize(initial, band), check['stored_band'])
    difference = starts.gap(curve_from(read(state_path)['curve']), cleaned)
    record['entry_after_noise_cleanup'] = dict(cleanup_band=band, difference=difference,
        removed_above_band=starts.gap(cleaned, resize(initial, check['stored_band'])))
    final, material = curve_from(read(outline_path)), record.get('contrast')
    if difference != 0 or not (starts.polygon(final).is_valid and material is not None
                               and np.isfinite(material) and material > 0):
        return record
    end = T.scores(final, curve_from(read(C.ROOT/record['truth_path'])))
    record.update(usable=True, final_curve=read(outline_path), entry_rule='exact start after the noise cleanup crop',
                  reading=T.reading(record['start_area_error'], end['area_error']), **end)
    write(attempt/'endpoint_after_cleanup_rule.json', record)
    return record


def rescore(root, slot):
    """Apply the cleanup entry rule to a slot already fitted, from its saved files. No fit."""
    folder = root/slot
    record = read(folder/'record.json')
    initial = curve_from(read(folder/f"attempt-{record['attempt']:03}"/'start.json')['start']['curve'])
    write(folder/'record_before_cleanup_rule.json', record)
    record = entry_after_cleanup(record, folder, initial)
    record['rescored_by'] = dict(rule='entry_after_cleanup', noisy_driver_sha256=digest(HERE), refit=False)
    write(folder/'record.json', record)
    return record


def residual(record, real):
    """Final relative residual per frequency, against the realised noise. A check only."""
    if not record.get('usable'):
        return None
    _, values, info = bem.final_fields(real, curve_from(record['final_curve']), record['contrast'],
                                       bem.solver(starts.BASE), bem.EXECUTION)
    return dict(relative=values.tolist(), **info)


def start_state(root, number, scene, frame):
    """The previous arm's start: its own last returned outline and contrast, untouched."""
    previous = read(root/f'd{number}'/'sequence'/scene/str(frame-1)/'previous'/'record.json')
    return T.prediction(previous, 'previous', None, 0)


def sequence_slot(root, number, scene, frame, arm):
    folder = root/f'd{number}'/'sequence'/scene/str(frame)/arm
    truth_path, _ = clean_paths(scene, frame)
    if frame == 0 and arm == 'previous':
        known = curve_from(read(truth_path))
        return dict(arm=arm, outcome='given', reading='given', start_area_error=0., usable=True,
                    contrast=starts.CONTRAST, final_curve=T.curve_record(known), **T.scores(known, known))
    data_path = make_noise(root, number, scene, frame)
    real = noisy_real(scene, data_path)
    if arm == 'cold':
        initial, contrast = T.cold_start(scene, real)
    else:
        state = start_state(root, number, scene, frame)
        if state is None:
            return dict(arm=arm, usable=False, outcome='missing predecessor', reading='unavailable',
                        start_area_error=None, area_error=None, passed=None)
        initial, contrast = state
    record = fit(root, folder, scene, arm, initial, contrast, truth_path, data_path, real)
    with np.load(data_path) as saved:
        realized = saved['realized_relative'].tolist()
    record.update(draw=number, frame=frame, angle_deg=T.ANGLES[frame], noise_percent=PERCENT,
                  noise_sha256=digest(data_path), realized_noise_relative=realized,
                  noise_declared=[o.sigma_real_imag for o in real], noisy_driver_sha256=digest(HERE),
                  final_residual=residual(record, real))
    return record


def data_check(root):
    """No fit: the eight frame catalogs are qualified, and draw 0's frame-0 noise is the shared array."""
    rows = []
    for scene in CASES:
        for frame in FRAMES:
            truth, source = clean_paths(scene, frame)
            path = make_noise(root, 0, scene, frame)
            with np.load(path) as saved:
                realized = saved['realized_relative']
                observed = saved['observed']
            rows.append(dict(scene=scene, frame=frame, clean=str(source.relative_to(C.ROOT)),
                             clean_sha256=digest(source), truth_sha256=digest(truth), noise=str(path.relative_to(C.ROOT)),
                             realized_min=float(realized.min()), realized_max=float(realized.max()),
                             equals_shared=bool(np.array_equal(observed, N.load(PERCENT, 0, case_of(scene))['observed']))
                             if frame == 0 else None))
    passed = all(r['equals_shared'] for r in rows if r['frame'] == 0) and all(
        .005 < r['realized_min'] and r['realized_max'] < .015 for r in rows)
    return dict(passed=bool(passed), rows=rows, noisy_driver_sha256=digest(HERE))


def base_check(root, folder):
    truth_path, data_path = T.sealed_paths('cross')
    real = T.observations('cross', data_path)
    start, contrast = T.cold_start('cross', real)
    fitted = fit(root, folder, 'cross', 'cold', start, contrast, truth_path, data_path, real)
    record = starts.base_check('cross__c13.3', fitted)
    record.update(seconds=fitted['seconds'], elapsed_s=fitted['elapsed_s'],
                  peak_process_rss_kib=fitted['peak_process_rss_kib'], noisy_driver_sha256=digest(HERE))
    return record


def production_slots(number):
    for scene in CASES:
        for frame in FRAMES:
            for arm in ARMS:
                yield f'd{number}/sequence/{scene}/{frame}/{arm}'
        yield f'd{number}/plot/{scene}'


def plot(root, number, scene):
    """Refresh the slide; a failed figure never stops the fits."""
    try:
        sys.path.insert(0, str(FIGURES))
        from plot_slide_sequence import plot as render
        render(root, number, scene)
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
    elif slot == 'checks/data':
        record = data_check(root)
    elif parts[1] == 'sequence':
        _, _, scene, frame, arm = parts
        record = sequence_slot(root, int(parts[0][1:]), scene, int(frame), arm)
    else:
        record = plot(root, int(parts[0][1:]), parts[2])
    write(folder/'record.json', record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    parser.add_argument('--draw', type=int, choices=DRAWS, default=0)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--list', action='store_true')
    action.add_argument('--slot')
    action.add_argument('--checks', action='store_true')
    action.add_argument('--rescore', help='apply the cleanup entry rule to a fitted slot; no fit')
    args = parser.parse_args()
    root = args.run_dir.resolve()
    if args.rescore:
        print(rescore(root, args.rescore)['reading'])
        return
    if args.list:
        print('\n'.join(production_slots(args.draw)))
        return
    known = (*CHECKS, *(s for d in DRAWS for s in production_slots(d)))
    for slot in CHECKS if args.checks else [args.slot]:
        if slot not in known:
            parser.error('Unknown slot')
        if slot not in CHECKS and not all(read(root/c/'record.json')['passed'] for c in CHECKS):
            raise RuntimeError('Both checks must pass first')
        record = execute(root, slot)
        if slot in CHECKS and not record['passed']:
            raise RuntimeError(f'{slot} failed; see its record')


if __name__ == '__main__':
    main()
