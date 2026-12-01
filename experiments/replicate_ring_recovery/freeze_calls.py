"""Replay the frozen Activity 16 endpoints once and sign an anonymous call for each input."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from bem_inverse import RegionScene, single_view
from bem_inverse.io import digest, read, write
from experiments.diagnose_ring_recovery.fit_hypothesis import training_replay
from experiments.diagnose_ring_recovery.replay_frozen_endpoints import clearance, dimensions
from experiments.reconstruct_single_view.run import read_observation
from experiments.replicate_ring_recovery.cavity_call import make_call

from experiments.replicate_ring_recovery.fit_batch import FAMILIES, HOLDOUT, SETTINGS


def reference(root, path):
    return dict(path=str(path.relative_to(root)), sha256=digest(path))


def verify_freeze(root, expected_sha):
    freeze_path = root / 'method_endpoint_freeze.json'
    if digest(freeze_path) != expected_sha:
        raise ValueError('Endpoint freeze digest mismatch.')
    frozen = read(freeze_path)
    release_path = root / 'release_manifest.json'
    if digest(release_path) != frozen['release_sha256']:
        raise ValueError('Release digest mismatch.')
    release = read(release_path)
    files = release['files']
    expected_ids = {f'q{n}' for n in range(1601, 1621)}
    if set(files) != expected_ids or release['held_back_receivers'] != HOLDOUT:
        raise ValueError('Unexpected cohort IDs or held-back group.')
    for case in files.values():
        if digest(case['file']) != case['sha256']:
            raise ValueError('Released input changed.')
    pairs = {(entry['case'], entry['topology']) for entry in frozen['entries']}
    if len(frozen['entries']) != 40 or pairs != {(case, family) for case in files for family in FAMILIES}:
        raise ValueError('Expected exactly one frozen entry for each of 40 attempts.')
    for entry in frozen['entries']:
        if entry['input_sha256'] != files[entry['case']]['sha256']:
            raise ValueError('Frozen input differs from release.')
        for key in ('map', 'result'):
            if entry.get(key + '_sha256') and digest(root / entry[key]) != entry[key + '_sha256']:
                raise ValueError(f'Frozen {key} changed.')
        if entry.get('scene_sha256'):
            scene = read(root / entry['result'])['scene']
            data = json.dumps(scene, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
            if sha256(data).hexdigest() != entry['scene_sha256']:
                raise ValueError('Frozen Fourier scene changed.')
    return frozen, release


def usable_fit(entry, result):
    if entry.get('problems'):
        return ', '.join(entry['problems'])
    if not all(entry.get(key) for key in ('map_sha256', 'scene_sha256', 'result_sha256')):
        return 'missing frozen map, scene or result'
    if result.get('settings_sha256') != SETTINGS[entry['topology']]:
        return 'settings hash differs from the pre-run plan'
    if result.get('input_sha256') != entry['input_sha256'] or result.get('case_id') != entry['case']:
        return 'input or case mismatch'
    if result.get('training_rows') != [i for i in range(32) if i not in HOLDOUT]:
        return 'training split differs from the pre-run plan'
    if result.get('status') == 'completed':
        return None
    if (result.get('status') == 'budget_stopped' and result.get('endpoint_kind') == 'last_accepted'
            and result.get('accepted_moves', 0) > 0):
        return None
    return f"ineligible fit: {result.get('status')}, {result.get('stop_reason')}"


def verify_prediction(replay, measured):
    if replay.get('status') != 'completed':
        raise ValueError('Endpoint forward did not complete.')
    field = np.asarray(replay['real']) + 1j * np.asarray(replay['imag'])
    if field.shape != measured.shape or not np.isfinite(field).all():
        raise ValueError('Forward returned invalid receiver values.')
    value = np.linalg.norm(field-measured) / np.linalg.norm(measured)
    if not np.isfinite(value) or not np.isclose(replay['relative_residual'], value, rtol=1e-12, atol=0.):
        raise ValueError('Recorded pooled relative residual differs from receiver values.')


def check_endpoint(root, entry, result, observation, summary):
    case, family = entry['case'], entry['topology']
    folder = root / 'cases' / case / family
    case_id, native, _, background, x, y = observation
    if case_id != case:
        raise ValueError('Observation case ID differs from the release.')
    scene = RegionScene.from_record(result['scene'])
    raster = single_view.rasterize_scene(scene, x, y, background)
    with np.load(root / entry['map'], allow_pickle=False) as archive:
        if str(archive['case_id']) != case or not np.array_equal(raster, archive['relative_permittivity']):
            raise ValueError('Saved scene did not reproduce its case and map exactly.')
    curves = dimensions(scene)
    pair = clearance(scene)  # RegionScene.nodes validates simplicity and directed containment.
    enclosed = bool([(i.id, i.inside, i.outside) for i in scene.interfaces] ==
                    [('outer', 'host', 'exterior'), ('inner', 'core', 'host')]
                    and pair and pair['nested'] and not pair['intersects'] and pair['slack_m'] > 0)
    summary.update(materials=dict(scene.materials), interfaces=curves, clearance=pair, valid_enclosure=enclosed,
                   raster_exactly_reproduced=True, raster_f64le_sha256=sha256(raster.astype('<f8').tobytes()).hexdigest())
    data = single_view._native_data(native)
    try:
        verify_prediction(result.get('training_replay', {}), data[2][result['training_rows']])
        summary['training_check'] = 'verified'
    except (ValueError, KeyError) as exc:
        summary['training_check'] = str(exc)
    subset = single_view._subset(native, *data, np.asarray(HOLDOUT))
    measured = subset.scattered.ravel()
    output = folder / 'held_back.json'
    if not output.exists():
        # A process interruption leaves evidence; never issue a second forward.
        with (folder / 'held_back_started.json').open('x') as handle:
            json.dump(dict(time_utc=datetime.now(timezone.utc).isoformat(), map_sha256=entry['map_sha256']), handle)
            handle.write('\n')
        field = training_replay(scene, subset)
        write(output, dict(case=case, topology=family, solver='nodal_kress', nodes_per_interface=64,
                           transmitter_index=0, receiver_rows=HOLDOUT, input_sha256=entry['input_sha256'],
                           map_sha256=entry['map_sha256'], scene_sha256=entry['scene_sha256'],
                           measured_real=measured.real, measured_imag=measured.imag, **field))
    held = read(output)
    if (held['receiver_rows'] != HOLDOUT or held['map_sha256'] != entry['map_sha256']
            or held['scene_sha256'] != entry['scene_sha256']):
        raise ValueError('Held-back receipt differs from the frozen endpoint.')
    verify_prediction(held, measured)
    summary.update(usable=True, reason='usable', held_back_relative_residual=held['relative_residual'])


def main(root, expected_sha):
    calls_path = root / 'cavity_calls.json'
    receipts_path = root / 'method_receipts.json'
    if receipts_path.exists():
        raise FileExistsError('Method receipts already published.')
    frozen, release = verify_freeze(root, expected_sha)
    by_case = {}
    for entry in frozen['entries']:
        by_case.setdefault(entry['case'], {})[entry['topology']] = entry
    calls, receipts = {}, []
    for case, families in sorted(by_case.items()):
        with np.load(release['files'][case]['file'], allow_pickle=False) as archive:
            observation = read_observation(archive)
        summaries = {}
        for family in FAMILIES:
            entry = families[family]
            folder = root / 'cases' / case / family
            dispatch = root / 'dispatch' / case / family
            try:
                result = read(root / entry['result']) if entry.get('result_sha256') else {}
                if not isinstance(result, dict):
                    result = {}
            except (ValueError, OSError):
                result = {}
            reason = usable_fit(entry, result)
            summary = dict(usable=False, reason=reason, map=entry.get('map'),
                           map_sha256=entry.get('map_sha256'), held_back_relative_residual=None)
            if reason is None:
                try:
                    check_endpoint(root, entry, result, observation, summary)
                except Exception as exc:
                    summary['reason'] = f'{type(exc).__name__}: {exc}'
            write(folder / 'endpoint_checks.json', summary)
            summaries[family] = summary
            paths = sorted(p for parent in (folder, dispatch) for p in parent.rglob('*') if p.is_file())
            receipts.append(dict(case=case, topology=family, input_sha256=entry['input_sha256'],
                                 expected_settings_sha256=SETTINGS[family], settings_sha256=result.get('settings_sha256'),
                                 map_sha256=entry.get('map_sha256'), scene_sha256=entry.get('scene_sha256'),
                                 fit_status=result.get('status', 'missing'), stop_reason=result.get('stop_reason'),
                                 accepted_moves=result.get('accepted_moves'), fit_work=result.get('fit_work'),
                                 last_accepted_work=result.get('last_accepted_work'), usable=summary['usable'],
                                 reason=summary['reason'], held_back_relative_residual=summary['held_back_relative_residual'],
                                 artifacts=[reference(root, path) for path in paths]))
        calls[case] = make_call(summaries['outer_only'], summaries['outer_plus_nested'])
    write(calls_path, dict(schema='ring-replication-cavity-calls/1', paths_relative_to=str(root),
                           release_sha256=frozen['release_sha256'], endpoint_freeze_sha256=expected_sha, calls=calls))
    write(receipts_path, dict(schema='ring-replication-method-receipts/1', paths_relative_to=str(root),
                              release=reference(root, root/'release_manifest.json'),
                              endpoint_freeze=reference(root, root/'method_endpoint_freeze.json'),
                              cavity_calls=reference(root, calls_path), entries=receipts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-root', required=True, type=Path)
    parser.add_argument('--freeze-sha256', required=True)
    args = parser.parse_args()
    main(args.run_root, args.freeze_sha256)
