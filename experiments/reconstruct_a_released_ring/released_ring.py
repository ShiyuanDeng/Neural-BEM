"""One released ring from the SingleTX-EISP MNIST test set: choose it by a fixed rule, release it blind, score it.

`select` scans truth maps and labels in archive order and takes the first scene that passes the ring
tests. It writes the chosen index to a sealed record outside the checkout, and one neutral input file:
the released clean row of transmitter 0, unchanged. `freeze` lists the returned maps without reading
truth. `score` runs only after that list is pushed.
Rules: docs/iterations/recover_multiple_interfaces/14_reconstruct_a_released_ring/plan.md.
"""
import argparse
import hashlib
import json
import os
import pickle
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_reconstruct_a_released_ring'
for folder in ('score_topology_cases', 'reconstruct_single_view', 'single_view_development_baselines'):
    sys.path.insert(0, str(HERE.parent/folder))
import neutral_inputs as N  # noqa: E402
import topology as T  # noqa: E402

ARCHIVE = Path('/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/mnist/mnist_test.pkl')
ARCHIVE_SHA256 = 'b9ce188bed91f439e51edb9419bcd94ca34ca4b917910a775c43b8d70afbfca8'
CASE = 'r1401'
MIN_HOLE_PIXELS, MIN_DISC_RADIUS, LABEL = 50, 3., 0
MAPS = dict(bounded_raw='bounded_raw/prediction.npz', modal_muller_slider='modal_muller_slider/prediction.npz')
NUMPY_ONLY = {('numpy', 'ndarray'), ('numpy', 'dtype'), ('numpy._core.multiarray', '_reconstruct'),
              ('numpy.core.multiarray', '_reconstruct')}


class ArraysOnly(pickle.Unpickler):
    """The archive is a third-party pickle: nothing but numpy arrays may be built from it."""

    def find_class(self, module, name):
        if (module, name) not in NUMPY_ONLY:
            raise pickle.UnpicklingError(f'{module}.{name} is not allowed in this archive.')
        return super().find_class(module, name)


def load_archive():
    digest = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    if digest != ARCHIVE_SHA256:
        raise ValueError(f'{ARCHIVE}: sha256 {digest} is not the recorded archive.')
    with ARCHIVE.open('rb') as handle:
        return ArraysOnly(handle).load()


def wall(image, peak=None):
    """Pixels at or above half the peak contrast (the image's own peak unless one is given)."""
    contrast = image-1.
    return contrast >= .5*(contrast.max() if peak is None else peak)


def ring(truth):
    """The ring tests 2 to 4 of the plan. Returns the hole mask and its sizes, or None."""
    material = truth > 1.
    enclosed = T.holes(material)
    if T.objects(material)[1] != 1 or len(enclosed) != 1:
        return None
    hole = enclosed[0]
    room = float(ndimage.distance_transform_edt(hole).max())
    strong = wall(truth)
    strong_holes = T.holes(strong)
    if (hole.sum() < MIN_HOLE_PIXELS or room < MIN_DISC_RADIUS or T.objects(strong)[1] != 1
            or len(strong_holes) != 1 or not strong_holes[0][hole].all()):
        return None
    return dict(hole=hole, hole_pixels=int(hole.sum()), inscribed_radius_pixels=room, material_pixels=int(material.sum()),
                wall_pixels=int(strong.sum()), half_peak_hole_pixels=int(strong_holes[0].sum()), peak=float(truth.max()))


def first_ring(truths, labels):
    """Index of the first scene, in archive order, with the wanted label that passes the ring tests."""
    for index in range(len(truths)):
        if int(labels[index]) == LABEL:
            found = ring(np.asarray(truths[index], float))
            if found:
                return index, found
    return None, None


def score_map(image, truth, x, y):
    """Every reported number for one returned map against the truth of the ring."""
    found = ring(truth)
    hole, strong, peak = found['hole'], wall(truth), float(truth.max()-1.)
    level_hole = T.holes(strong)[0]              # the truth's own hole at the wall level: the air and the inner skirt
    step = abs(float(x[0, 1]-x[0, 0]))
    centre = (float(x[level_hole].mean()), float(y[level_hole].mean()))
    radius = step*float(np.sqrt(level_hole.sum()/np.pi))
    out = dict(contrast_error=float(np.linalg.norm(image-truth)/np.linalg.norm(truth-1.)), map_min=float(image.min()),
               map_max=float(image.max()), true_air_pixels=int(hole.sum()), true_level_hole_pixels=int(level_hole.sum()),
               true_wall_pixels=int(strong.sum()), true_hole_centre_m=centre, true_hole_equivalent_radius_m=radius,
               mean_permittivity_in_true_hole=float(image[hole].mean()), mean_permittivity_in_true_wall=float(image[strong].mean()),
               truth_mean_permittivity_in_wall=float(truth[strong].mean()), dip=T.dip(image, hole, strong)['dip'])
    readings = dict(truth_level=(strong, wall(image, peak)), own_half_peak=(wall(truth), wall(image) if image.max() > 1. else image > 1.))
    for name, (true_mask, map_mask) in readings.items():
        matched = T.match(true_mask, map_mask)
        outcome = T.cavity_outcome(map_mask, level_hole, centre, radius, x, y)
        seen = np.zeros_like(hole)
        for candidate in T.holes(map_mask):                      # the map holes that passed, as one mask
            inside = int((candidate & level_hole).sum())
            distance = float(np.hypot(x[candidate].mean()-centre[0], y[candidate].mean()-centre[1]))
            if inside >= .5*candidate.sum() and inside >= .25*level_hole.sum() and distance <= .5*radius:
                seen |= candidate
        union = int((seen | level_hole).sum())
        out[name] = dict(objects=matched, hole_seen=outcome['cavity_true'], passing_holes=outcome['passing_holes'],
                         false_holes=outcome['false_holes'], map_hole_pixels=int(seen.sum()),
                         overlap_pixels=int((seen & level_hole).sum()), hole_iou=int((seen & level_hole).sum())/union if seen.any() else 0.,
                         air_pixels_inside_map_hole=int((seen & hole).sum()), map_wall_pixels=int(map_mask.sum()))
    return out


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(('git',)+args, capture_output=True, text=True, cwd=ROOT)


def select(sealed):
    if ROOT in sealed.resolve().parents or sealed.exists() or (RUN/'release_manifest.json').exists():
        raise SystemExit('The sealed record must be new and outside the checkout, and no release may exist yet.')
    from classical_geometry import NativeOperator
    archive = load_archive()
    data, labels = archive['data'], np.asarray(archive['params']['label'])
    index, found = first_ring(data['epsilon_gt'], labels)
    if index is None:
        raise SystemExit('No scene passes the ring tests. Nothing is released.')
    shared, truth = N.acquisition(archive), np.asarray(data['epsilon_gt'][index], float)
    block = (data['E_s_real'][index]+1j*data['E_s_imag'][index]).astype(complex)
    replay = NativeOperator(shared, np.asarray(data['xy_t'], float)).predict(truth-1.)[1]
    forward = float(np.linalg.norm(replay-block)/np.linalg.norm(block))
    if not forward <= 1e-4:
        raise ValueError(f'The pixel forward model misses the released block by {forward:.3g}.')
    record = dict(schema='singletx-ring-specimen/1', salt=secrets.token_hex(16), archive_sha256=ARCHIVE_SHA256, index=int(index),
                  label=int(labels[index]), rule=dict(label=LABEL, min_hole_pixels=MIN_HOLE_PIXELS, min_disc_radius_pixels=MIN_DISC_RADIUS),
                  zeros_scanned_before_it=int((labels[:index] == LABEL).sum()), truth_forward_check=forward,
                  **{k: v for k, v in found.items() if k != 'hole'})
    sealed.parent.mkdir(parents=True, exist_ok=True)
    sealed.write_text(json.dumps(record, indent=1)+'\n')
    folder = RUN/'inputs'
    folder.mkdir(parents=True, exist_ok=False)
    path = folder/f'{CASE}.npz'
    np.savez(path, schema=N.INPUT_SCHEMA, case_id=CASE, dataset='SingleTX-EISP MNIST test, released clean field',
             release_sha256=ARCHIVE_SHA256, transmitter_index=N.TRANSMITTER, scattered=block[:, N.TRANSMITTER],
             time_convention='exp(-i w t)',
             incident_convention='incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)',
             grid_axis_order='relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); '
                             'grid_x_m ascends, grid_y_m descends',
             noise=json.dumps(dict(kind='none', level=0.0, note='the released clean scattered field, unchanged')), **shared)
    manifest = dict(schema=N.INPUT_SCHEMA, kind='one released scene; the case name carries no meaning', archive_sha256=ARCHIVE_SHA256,
                    sealed_specimen_sha256=sha_file(sealed), transmitter_index=N.TRANSMITTER, noise_level=0.0,
                    native_relative_permittivity_range=[float(v) for v in shared['dataset_relative_permittivity_range']],
                    case=CASE, file=str(path.relative_to(ROOT)), sha256=sha_file(path),
                    output_root=str((RUN/'cases'/CASE).relative_to(ROOT)), maps=MAPS)
    (RUN/'release_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'released {path.relative_to(ROOT)}\ninput sha256 {manifest["sha256"]}\nmanifest sha256 {sha_file(RUN/"release_manifest.json")}')
    print(f'truth-forward check {forward:.3g}')


def freeze(release_sha, receipts):
    release = json.loads((RUN/'release_manifest.json').read_text())
    if sha_file(RUN/'release_manifest.json') != release_sha or sha_file(ROOT/release['file']) != release['sha256']:
        raise ValueError('The release manifest or the input file is not the released one.')
    published = receipts.read_text()
    entries = []
    for arm, relative in MAPS.items():
        path, entry = RUN/'cases'/CASE/relative, dict(arm=arm, file=f'cases/{CASE}/{relative}', valid=False)
        try:
            entry['sha256'] = sha_file(path)
            with np.load(path, allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'])
                entry.update(case_id=str(z['case_id']), method=str(z['method']), dtype=str(image.dtype), wall_seconds=float(z['wall_seconds']),
                             map_f64_sha256=hashlib.sha256(image.astype('<f8').tobytes()).hexdigest())
            problems = [name for name, bad in (('case id', entry['case_id'] != CASE), ('shape', image.shape != (64, 64)),
                                               ('non-finite map', not np.isfinite(image).all()),
                                               ('hash not in the method receipts', entry['sha256'] not in published)) if bad]
            entry.update(valid=not problems, problems=problems)
        except Exception as error:               # a missing or unreadable map is a failure, kept
            entry.update(problems=[f'{type(error).__name__}: {error}'])
        entries.append(entry)
    record = dict(schema='released-ring-freeze/1', release_manifest_sha256=release_sha, input_sha256=release['sha256'],
                  method_receipts=str(receipts.resolve().relative_to(ROOT)), method_receipts_sha256=sha_file(receipts),
                  sealed_specimen_sha256=release['sealed_specimen_sha256'], truth_read=False, entries=entries)
    (RUN/'freeze.json').write_text(json.dumps(record, indent=1)+'\n')
    print(f'frozen {len(entries)} maps, {sum(e["valid"] for e in entries)} valid\nfreeze sha256 {sha_file(RUN/"freeze.json")}')


def require_pushed(freeze_sha):
    if sha_file(RUN/'freeze.json') != freeze_sha:
        raise PermissionError('freeze.json is not the expected file.')
    relative = str((RUN/'freeze.json').relative_to(ROOT))
    if git('ls-files', '--error-unmatch', relative).returncode or git('status', '--porcelain', '--', relative).stdout.strip():
        raise PermissionError('freeze.json is not committed unchanged.')
    commit = git('log', '-1', '--format=%H', '--', relative).stdout.strip()
    git('fetch', '--quiet', 'origin', 'organised')
    if git('merge-base', '--is-ancestor', commit, 'origin/organised').returncode:
        raise PermissionError('The freeze commit is not pushed.')
    return commit


def score(freeze_sha, sealed):
    commit = require_pushed(freeze_sha)
    record = json.loads((RUN/'freeze.json').read_text())
    target = RUN/'specimen.json'
    if not target.exists():
        shutil.copyfile(sealed, target)
    if sha_file(target) != record['sealed_specimen_sha256']:
        raise ValueError('The specimen record is not the sealed one.')
    specimen = json.loads(target.read_text())
    archive = load_archive()
    truth = np.asarray(archive['data']['epsilon_gt'][specimen['index']], float)
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    maps = {}
    for entry in record['entries']:
        image = np.ones_like(truth)                               # a failed map is scored as the background map
        if entry['valid'] and sha_file(RUN/entry['file']) == entry['sha256']:
            with np.load(RUN/entry['file'], allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'], float)
        maps[entry['arm']] = dict(failed=not entry['valid'], wall_seconds=entry.get('wall_seconds'), **score_map(image, truth, x, y))
    (RUN/'scores').mkdir(exist_ok=True)
    summary = dict(schema='released-ring-scores/1', freeze_sha256=freeze_sha, freeze_commit=commit, specimen=specimen, maps=maps)
    (RUN/'scores/summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    print(json.dumps({k: v for k, v in specimen.items() if k != 'salt'}))
    for arm, s in maps.items():
        print(f"{arm}: error {s['contrast_error']:.3f}; hole {s['mean_permittivity_in_true_hole']:.3f}, wall {s['mean_permittivity_in_true_wall']:.3f} "
              f"(truth wall {s['truth_mean_permittivity_in_wall']:.3f}), dip {s['dip']}")
        for name in ('truth_level', 'own_half_peak'):
            r = s[name]
            print(f"   {name}: hole seen {r['hole_seen']}, map hole {r['map_hole_pixels']} px, overlap {r['overlap_pixels']} of "
                  f"{s['true_level_hole_pixels']} px, iou {r['hole_iou']:.2f}, air inside {r['air_pixels_inside_map_hole']} of "
                  f"{s['true_air_pixels']}, false holes {[h['pixels'] for h in r['false_holes']]}, "
                  f"objects {r['objects']['found']}/{r['objects']['true_objects']} false {r['objects']['false']} wall iou {r['objects']['iou']:.2f}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('select').add_argument('--sealed', type=Path, required=True)
    one = commands.add_parser('freeze')
    one.add_argument('--release-sha256', required=True)
    one.add_argument('--receipts', type=Path, required=True, help="the method owner's receipts file, holding the map hashes")
    two = commands.add_parser('score')
    two.add_argument('--freeze-sha256', required=True)
    two.add_argument('--sealed', type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.command == 'select':
        select(arguments.sealed)
    elif arguments.command == 'freeze':
        freeze(arguments.release_sha256, arguments.receipts)
    else:
        score(arguments.freeze_sha256, arguments.sealed)
