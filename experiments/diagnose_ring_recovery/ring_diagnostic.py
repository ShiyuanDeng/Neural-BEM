"""Diagnose the lost hole of MNIST test scene 3: a filled control, two supplied topologies, held-back receivers.

`build` makes the matched solid, checks it, and writes two neutral inputs: the released row of the ring
and the control's row. `freeze` lists the four returned maps without reading truth. `score` runs only
after that list is pushed; it replays every map with the release's pixel forward model.
Rules: docs/iterations/recover_multiple_interfaces/15_diagnose_ring_recovery/plan.md.
"""
import argparse
import hashlib
import json
import os
import secrets
import shutil
import sys
from pathlib import Path

for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_diagnose_ring_recovery'
for folder in ('reconstruct_a_released_ring', 'score_topology_cases', 'reconstruct_single_view', 'single_view_development_baselines'):
    sys.path.insert(0, str(HERE.parent/folder))
import neutral_inputs as N  # noqa: E402
import released_ring as RR  # noqa: E402
import topology as T  # noqa: E402

SCENE = 3
RING, CONTROL = 'r1401', 'f1501'
RING_INPUT = RR.RUN/'inputs'/f'{RING}.npz'
RING_INPUT_SHA256 = '3e8d7737ccd8ed62417ec7198bf62a3d221b21506f6679058684b9fc83ba12f0'
TOPOLOGIES = ('outer_only', 'outer_plus_nested')
HELD = np.arange(3, 32, 4)                                  # transmitter 0's held-back receivers
FIT = np.setdiff1d(np.arange(32), HELD)
MARGIN_ABSOLUTE, MARGIN_RELATIVE = .02, .1


def fill_hole(truth):
    """The matched solid: the hole enclosed by the half-peak wall, filled with the wall's mean value."""
    strong = RR.wall(truth)
    hole = T.holes(strong)[0]
    value = float(truth[strong].mean())
    control = truth.copy()
    control[hole] = value
    if (not np.array_equal(control[~hole], truth[~hole]) or control.max() != truth.max() or T.objects(control > 1.)[1] != 1
            or T.holes(control > 1.) or T.holes(RR.wall(control))):
        raise ValueError('The filled control is not one solid object with the outer digit unchanged.')
    return control, hole, strong, value


def prefer_nested(outer, nested):
    """The nested fit is preferred only if it lowers the held-back misfit by both margins."""
    gain = outer-nested
    return bool(gain > MARGIN_ABSOLUTE and gain > MARGIN_RELATIVE*outer)


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def misfits(predicted, target):
    """Replay misfit against an input's own clean fields, (32, 16) each."""
    return dict(tx0_held_back=relative(predicted[HELD, 0], target[HELD, 0]), tx0_fit_rows=relative(predicted[FIT, 0], target[FIT, 0]),
                tx0_all=relative(predicted[:, 0], target[:, 0]), unseen_15_transmitters=relative(predicted[:, 1:], target[:, 1:]))


def score_control(image, control, air, hole, strong):
    """A map of the filled control: every hole is false; values are read on the ring's pixels."""
    out = dict(contrast_error=float(np.linalg.norm(image-control)/np.linalg.norm(control-1.)),
               map_min=float(image.min()), map_max=float(image.max()),
               mean_permittivity_in_former_air=float(image[air].mean()), mean_permittivity_in_filled_region=float(image[hole].mean()),
               mean_permittivity_in_true_wall=float(image[strong].mean()), truth_fill_value=float(control[hole].mean()),
               truth_mean_permittivity_in_wall=float(control[strong].mean()))
    peak = float(control.max()-1.)
    for name, true_mask, map_mask in (('truth_level', RR.wall(control), RR.wall(image, peak)),
                                      ('own_half_peak', RR.wall(control), RR.wall(image) if image.max() > 1. else image > 1.)):
        found = T.match(true_mask, map_mask)
        out[name] = dict(objects=found, false_holes=[dict(pixels=int(h.sum()), inside_filled_region=int((h & hole).sum()))
                                                     for h in T.holes(map_mask)])
    return out


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def scene(archive):
    data = archive['data']
    truth = np.asarray(data['epsilon_gt'][SCENE], float)
    block = (data['E_s_real'][SCENE]+1j*data['E_s_imag'][SCENE]).astype(complex)
    return truth, block, N.acquisition(archive), np.asarray(data['xy_t'], float)


def build(sealed):
    if ROOT in sealed.resolve().parents or sealed.exists() or (RUN/'release_manifest.json').exists():
        raise SystemExit('The source file must be new and outside the checkout, and no release may exist yet.')
    from classical_geometry import NativeOperator, mom
    truth, block, shared, sources = scene(RR.load_archive())
    control, hole, strong, value = fill_hole(truth)
    operator = NativeOperator(shared, sources)
    checks = dict(truth_replay_against_release=relative(operator.predict(truth-1.)[1], block), truth_replay_limit=1e-4)
    field = operator.predict(control-1.)[1]
    dense = mom.simulate(control, x_grid=operator.x, y_grid=operator.y, tx_xy=sources, rx_xy=shared['receivers_m'],
                         frequency_ghz=float(shared['frequency_hz'])/1e9).E_scattered
    checks.update(control_dense_solve=relative(field, dense), control_dense_limit=1e-5)
    if not (checks['truth_replay_against_release'] <= 1e-4 and checks['control_dense_solve'] <= 1e-5):
        raise ValueError(f'A forward check failed: {checks}')
    source = dict(schema='singletx-filled-control/1', salt=secrets.token_hex(16), archive_sha256=RR.ARCHIVE_SHA256, scene=SCENE,
                  note='Manufactured matched solid. Truth and all 16 transmitters: scoring only.', fill_value=value,
                  filled_pixels=int(hole.sum()), air_pixels=int(RR.ring(truth)['hole'].sum()), wall_pixels=int(strong.sum()),
                  checks=checks, sensitivity=misfits(field, block), relative_permittivity=control.tolist(),
                  scattered_real=field.real.tolist(), scattered_imag=field.imag.tolist())
    sealed.parent.mkdir(parents=True, exist_ok=True)
    sealed.write_text(json.dumps(source)+'\n')
    digest = sha_file(sealed)
    folder = RUN/'inputs'
    folder.mkdir(parents=True, exist_ok=False)
    if sha_file(RING_INPUT) != RING_INPUT_SHA256:
        raise ValueError('The activity 14 input is not the released one.')
    shutil.copyfile(RING_INPUT, folder/f'{RING}.npz')
    np.savez(folder/f'{CONTROL}.npz', schema=N.INPUT_SCHEMA, case_id=CONTROL,
             dataset='manufactured filled control on the native SingleTX-EISP MNIST acquisition, simulated clean field',
             release_sha256=digest, transmitter_index=N.TRANSMITTER, scattered=field[:, N.TRANSMITTER], time_convention='exp(-i w t)',
             incident_convention='incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)',
             grid_axis_order='relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); '
                             'grid_x_m ascends, grid_y_m descends',
             noise=json.dumps(dict(kind='none', level=0.0, note='the clean simulated field, unchanged')), **shared)
    manifest = dict(schema=N.INPUT_SCHEMA, kind='diagnostic pair on one open scene', control_source_sha256=digest,
                    native_relative_permittivity_range=[float(v) for v in shared['dataset_relative_permittivity_range']],
                    fit_receivers=FIT.tolist(), held_back_receivers=HELD.tolist(), topologies=list(TOPOLOGIES),
                    output_root=str((RUN/'cases').relative_to(ROOT)), layout='cases/<case>/<topology>/prediction.npz',
                    cases={case: dict(file=str((folder/f'{case}.npz').relative_to(ROOT)), sha256=sha_file(folder/f'{case}.npz'))
                           for case in (RING, CONTROL)})
    (RUN/'release_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(manifest['cases'], indent=1), f'\nmanifest sha256 {sha_file(RUN/"release_manifest.json")}\nchecks {checks}')


def freeze(release_sha, receipts):
    release = json.loads((RUN/'release_manifest.json').read_text())
    if sha_file(RUN/'release_manifest.json') != release_sha or any(sha_file(ROOT/c['file']) != c['sha256'] for c in release['cases'].values()):
        raise ValueError('The release manifest or an input file is not the released one.')
    published, entries = receipts.read_text(), []
    for case in release['cases']:
        for topology in TOPOLOGIES:
            relative_path = f'cases/{case}/{topology}/prediction.npz'
            entry = dict(case=case, topology=topology, file=relative_path, valid=False)
            try:
                entry['sha256'] = sha_file(RUN/relative_path)
                with np.load(RUN/relative_path, allow_pickle=False) as z:
                    image = np.asarray(z['relative_permittivity'])
                    entry.update(case_id=str(z['case_id']), method=str(z['method']), wall_seconds=float(z['wall_seconds']),
                                 map_f64_sha256=hashlib.sha256(image.astype('<f8').tobytes()).hexdigest())
                problems = [name for name, bad in (('case id', entry['case_id'] != case), ('shape', image.shape != (64, 64)),
                                                   ('non-finite map', not np.isfinite(image).all()),
                                                   ('hash not in the method receipts', entry['sha256'] not in published)) if bad]
                entry.update(valid=not problems, problems=problems)
            except Exception as error:           # a missing or unreadable map is a failure, kept
                entry.update(problems=[f'{type(error).__name__}: {error}'])
            entries.append(entry)
    record = dict(schema='ring-diagnostic-freeze/1', release_manifest_sha256=release_sha, method_receipts=str(receipts.resolve().relative_to(ROOT)),
                  method_receipts_sha256=sha_file(receipts), control_source_sha256=release['control_source_sha256'], truth_read=False,
                  entries=entries)
    (RUN/'freeze.json').write_text(json.dumps(record, indent=1)+'\n')
    print(f'frozen {len(entries)} maps, {sum(e["valid"] for e in entries)} valid\nfreeze sha256 {sha_file(RUN/"freeze.json")}')


def require_pushed(freeze_sha):
    """The lock: freeze.json must be the expected file, committed unchanged, and on the remote branch."""
    relative_path = str((RUN/'freeze.json').relative_to(ROOT))
    if (sha_file(RUN/'freeze.json') != freeze_sha or RR.git('ls-files', '--error-unmatch', relative_path).returncode
            or RR.git('status', '--porcelain', '--', relative_path).stdout.strip()):
        raise PermissionError('freeze.json is not the expected file, committed unchanged.')
    commit = RR.git('log', '-1', '--format=%H', '--', relative_path).stdout.strip()
    RR.git('fetch', '--quiet', 'origin', 'organised')
    if RR.git('merge-base', '--is-ancestor', commit, 'origin/organised').returncode:
        raise PermissionError('The freeze commit is not pushed.')
    return commit


def score(freeze_sha, sealed):
    commit = require_pushed(freeze_sha)
    record = json.loads((RUN/'freeze.json').read_text())
    target = RUN/'filled_control.json'
    if not target.exists():
        shutil.copyfile(sealed, target)
    if sha_file(target) != record['control_source_sha256']:
        raise ValueError('The control source is not the sealed one.')
    from classical_geometry import NativeOperator
    source = json.loads(target.read_text())
    archive = RR.load_archive()
    truth, block, shared, sources = scene(archive)
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    control, hole, strong, value = fill_hole(truth)
    air = RR.ring(truth)['hole']
    control_field = np.array(source['scattered_real'])+1j*np.array(source['scattered_imag'])
    if not np.array_equal(control, np.array(source['relative_permittivity'])):
        raise ValueError('The stored control is not the fill of the scene.')
    operator = NativeOperator(shared, sources)
    truths = {RING: (truth, block), CONTROL: (control, control_field)}
    maps = {}
    for entry in record['entries']:
        reference, fields = truths[entry['case']]
        image = np.ones_like(truth)                          # a failed map is scored as the background map
        if entry['valid'] and sha_file(RUN/entry['file']) == entry['sha256']:
            with np.load(RUN/entry['file'], allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'], float)
        scored = RR.score_map(image, truth, x, y) if entry['case'] == RING else score_control(image, control, air, hole, strong)
        replay = fields*0 if image.max() == 1. else operator.predict(image-1.)[1]
        maps.setdefault(entry['case'], {})[entry['topology']] = dict(failed=not entry['valid'], wall_seconds=entry.get('wall_seconds'),
                                                                     replay_misfit=misfits(replay, fields), **scored)
    preference = {}
    for case, by_topology in maps.items():
        outer, nested = (by_topology[t]['replay_misfit']['tx0_held_back'] for t in TOPOLOGIES)
        preference[case] = dict(outer_only=outer, outer_plus_nested=nested, gain=outer-nested, nested_preferred=prefer_nested(outer, nested))
    two_level = np.where(strong, value, 1.)
    stand_in = dict(wall_value=value, contrast_error=float(np.linalg.norm(two_level-truth)/np.linalg.norm(truth-1.)),
                    replay_misfit=misfits(operator.predict(two_level-1.)[1], block))
    summary = dict(schema='ring-diagnostic-scores/1', freeze_sha256=freeze_sha, freeze_commit=commit, scene=SCENE, fill_value=value,
                   filled_pixels=int(hole.sum()), air_pixels=int(air.sum()), wall_pixels=int(strong.sum()), checks=source['checks'],
                   sensitivity_of_fields_to_filling=misfits(control_field, block),
                   margins=dict(absolute=MARGIN_ABSOLUTE, relative=MARGIN_RELATIVE), preference=preference,
                   two_level_stand_in=stand_in, maps=maps)
    (RUN/'scores').mkdir(exist_ok=True)
    (RUN/'scores/summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    print('sensitivity', summary['sensitivity_of_fields_to_filling'], '\ntwo-level stand-in', stand_in, '\npreference', json.dumps(preference, indent=1))
    for case, by_topology in maps.items():
        for topology, s in by_topology.items():
            r = s['truth_level']
            hole_text = (f"hole seen {r['hole_seen']} map hole {r['map_hole_pixels']} overlap {r['overlap_pixels']}/{s['true_level_hole_pixels']} "
                         f"air {s['mean_permittivity_in_true_hole']:.3f}" if case == RING else
                         f"false holes {r['false_holes']} former air {s['mean_permittivity_in_former_air']:.3f}")
            print(f"{case} {topology}: error {s['contrast_error']:.3f} wall {s['mean_permittivity_in_true_wall']:.3f} {hole_text} "
                  f"objects {r['objects']['found']}/{r['objects']['true_objects']} false {r['objects']['false']} | misfit {s['replay_misfit']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('build').add_argument('--sealed', type=Path, required=True)
    one = commands.add_parser('freeze')
    one.add_argument('--release-sha256', required=True)
    one.add_argument('--receipts', type=Path, required=True)
    two = commands.add_parser('score')
    two.add_argument('--freeze-sha256', required=True)
    two.add_argument('--sealed', type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.command == 'build':
        build(arguments.sealed)
    elif arguments.command == 'freeze':
        freeze(arguments.release_sha256, arguments.receipts)
    else:
        score(arguments.freeze_sha256, arguments.sealed)
