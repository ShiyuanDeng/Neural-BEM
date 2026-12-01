"""Freeze the method maps of the made-up topology diagnostic, then score them against the made-up truth.

`freeze` reads no truth and no scene name: it checks the 32 returned maps against the method owner's
hashes and writes freeze.json. `score` refuses to run until that file is committed and pushed. Only
then does it copy the source file into the results, check its hash, and read truth.
Rules: docs/iterations/recover_multiple_interfaces/13_score_topology_cases/plan.md.
"""
import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_score_topology_cases'
sys.path.insert(0, str(HERE))
import topology as T  # noqa: E402

ARMS = dict(finalist=('selector', 'method/selector/prediction.npz'), bounded_raw=('bounded_raw', 'method/bounded_raw/prediction.npz'),
            april_clipped=('april_clipped', 'method/prior09/april_clipped/prediction.npz'), april=('april', 'method/april/prediction.npz'))
READ = ('finalist', 'bounded_raw', 'april_clipped')          # the finalist and its two constituents
CAVITY_SCENES = ('cavity_centred', 'cavity_offset')


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(('git',)+args, capture_output=True, text=True, cwd=ROOT)


def freeze(release_sha, receipts_sha):
    release = json.loads((RUN/'release_manifest.json').read_text())
    if sha_file(RUN/'release_manifest.json') != release_sha or sha_file(RUN/'method_receipts.json') != receipts_sha:
        raise ValueError('The release manifest or the method receipts are not the expected files.')
    receipts = json.loads((RUN/'method_receipts.json').read_text())
    packages = {(p['condition'], p['case_id']): p for p in receipts['packages']}
    entries, failures = [], []
    for condition, block in release['conditions'].items():
        for case, source in block['cases'].items():
            folder, package = RUN/'cases'/condition/case, packages[condition, case]
            manifest = json.loads((folder/'method/manifest.json').read_text())
            owner = dict(package_manifest_matches_receipts=sha_file(folder/'method/manifest.json') == package['package_manifest_sha256'],
                         input_matches_release=package['input_sha256'] == source['sha256'] == manifest['input_sha256'],
                         input_file_unchanged=sha_file(ROOT/source['file']) == source['sha256'])
            for arm, (endpoint, relative) in ARMS.items():
                entry = dict(condition=condition, case=case, arm=arm, file=f'cases/{condition}/{case}/{relative}',
                             input_sha256=source['sha256'], valid=False)
                try:
                    entry['sha256'] = sha_file(folder/relative)
                    with np.load(folder/relative, allow_pickle=False) as z:
                        image = np.asarray(z['relative_permittivity'])
                        entry.update(case_id=str(z['case_id']), method=str(z['method']), dtype=str(image.dtype),
                                     wall_seconds=float(z['wall_seconds']),
                                     map_f64_sha256=hashlib.sha256(image.astype('<f8').tobytes()).hexdigest())
                    entry['published_sha256'] = manifest['endpoints'][endpoint]['sha256']
                    problems = [name for name, bad in (
                        ('case id', entry['case_id'] != case), ('shape', image.shape != (64, 64)),
                        ('non-finite map', not np.isfinite(image).all()), ('published hash', entry['published_sha256'] != entry['sha256']),
                        ('receipt hash', package['endpoints'][endpoint]['sha256'] != entry['sha256']),
                        ('method package', not all(owner.values()))) if bad]
                    entry.update(valid=not problems, problems=problems)
                except Exception as error:      # a missing or unreadable map is a failure, kept
                    entry.update(problems=[f'{type(error).__name__}: {error}'])
                if not entry['valid']:
                    failures.append(dict(condition=condition, case=case, arm=arm, problems=entry['problems']))
                entries.append(entry)
            if package['failures'] or package['status'] != 'complete' or manifest['failures']:
                failures.append(dict(condition=condition, case=case, arm='method package', problems=[package['status'], package['failures']]))
    record = dict(schema='topology-diagnostic-freeze/1', release_manifest_sha256=release_sha, method_receipts_sha256=receipts_sha,
                  method_lock_sha256=receipts.get('method_manifest_sha256'), expected_lock_sha256=release['method_lock_sha256'],
                  source_sha256=release['source_sha256'], maps=len(entries), valid_maps=sum(e['valid'] for e in entries),
                  failures=failures, truth_read=False, entries=entries)
    (RUN/'freeze.json').write_text(json.dumps(record, indent=1)+'\n')
    print(f'frozen {record["maps"]} maps, {record["valid_maps"]} valid, {len(failures)} failures; lock matches: '
          f'{record["method_lock_sha256"] == record["expected_lock_sha256"]}')
    print('freeze sha256', sha_file(RUN/'freeze.json'))


def require_pushed(freeze_sha):
    """The lock: freeze.json must be the expected file, committed unchanged, and on the remote branch."""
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


def read_map(entry):
    path = RUN/entry['file']
    if not entry['valid'] or sha_file(path) != entry['sha256']:
        return None                                         # a failed map is scored as the background map
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z['relative_permittivity'], float)


def reading(name, true_mask, map_mask, cavity, geometry, x, y):
    matched = T.match(true_mask, map_mask)
    hole = T.cavity_outcome(map_mask, cavity, *geometry, x, y)
    return {f'{name}_{k}': v for k, v in {**matched, **hole}.items()}


def score(freeze_sha, sealed):
    freeze_commit = require_pushed(freeze_sha)
    record = json.loads((RUN/'freeze.json').read_text())
    target = RUN/'manufactured_source.json'
    if not target.exists():
        shutil.copyfile(sealed, target)
    if sha_file(target) != record['source_sha256']:
        raise ValueError('The source file is not the one the inputs were built from.')
    import manufactured_scenes as M
    source = json.loads(target.read_text())
    with np.load(next((RUN/'inputs/clean').glob('*.npz')), allow_pickle=False) as z:
        x, y = np.meshgrid(z['grid_x_m'], z['grid_y_m'])
    entries = {(e['condition'], e['case'], e['arm']): e for e in record['entries']}
    scene_of = {case: c['scene'] for case, c in source['cases'].items()}
    case_of = {scene: case for case, scene in scene_of.items()}
    truths = {case: np.array(c['relative_permittivity'], float) for case, c in source['cases'].items()}
    rows = []
    for condition in sorted({e['condition'] for e in record['entries']}):
        maps = {(case, arm): read_map(entries[condition, case, arm]) for case in truths for arm in ARMS}
        for case, truth in truths.items():
            scene = M.SCENES[scene_of[case]]
            rebuilt, cavity = M.raster(scene, x, y)
            if not np.array_equal(rebuilt, truth):
                raise ValueError(f'{case}: the stored truth is not the raster of its geometry.')
            has_cavity = scene['cavity'] is not None
            geometry = (scene['cavity']['centre'], scene['cavity']['radius']) if has_cavity else (None, None)
            wall = truth > 1.
            for arm in ARMS:
                image, failed = maps[case, arm], maps[case, arm] is None
                image = np.ones_like(truth) if failed else image
                row = dict(condition=condition, case=case, scene=scene_of[case], arm=arm, failed=failed,
                           wall_seconds=entries[condition, case, arm].get('wall_seconds'),
                           contrast_error=float(np.linalg.norm(image-truth)/np.linalg.norm(truth-1.)),
                           map_min=float(image.min()), map_max=float(image.max()),
                           mean_permittivity_in_true_material=float(image[wall].mean()))
                if arm == 'finalist':
                    row['finalist_choice'] = '+'.join(a for a in ('bounded_raw', 'april_clipped')
                                                      if maps[case, a] is not None and np.array_equal(image, maps[case, a]))
                row.update(reading('actual', wall, T.map_support(image, truth), cavity if has_cavity else None, geometry, x, y))
                row.update(reading('half_peak', T.half_peak(truth), T.half_peak(image), cavity if has_cavity else None, geometry, x, y))
                if has_cavity:                               # recovered values in the cavity and the wall, and the control's
                    control = maps[case_of['solid'], arm]
                    control = np.ones_like(truth) if control is None else control
                    row.update(mean_permittivity_in_cavity=float(image[cavity].mean()), mean_permittivity_in_wall=float(image[wall].mean()),
                               dip=T.dip(image, cavity, wall)['dip'],
                               control_mean_permittivity_same_cavity_pixels=float(control[cavity].mean()),
                               control_mean_permittivity_same_wall_pixels=float(control[wall].mean()),
                               control_dip=T.dip(control, cavity, wall)['dip'])
                rows.append(row)
    scores = RUN/'scores'
    scores.mkdir(exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with (scores/'per_map.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(schema='topology-diagnostic-scores/1', freeze_sha256=freeze_sha, freeze_commit=freeze_commit,
                   source_sha256=record['source_sha256'], case_of_scene=case_of, data_checks={c['scene']: c['checks'] for c in source['cases'].values()},
                   failures=record['failures'], rows=rows)
    (scores/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    for row in rows:
        if row['arm'] in READ:
            cavity = ('' if row['scene'] not in CAVITY_SCENES else
                      f" cavity {'TRUE' if row['actual_cavity_true'] else 'missed'} eps cav/wall {row['mean_permittivity_in_cavity']:.3f}/"
                      f"{row['mean_permittivity_in_wall']:.3f} dip {row['dip']:.2f} (control {row['control_dip']:.2f})")
            print(f"{row['condition']:8s} {row['scene']:15s} {row['arm']:13s} objects {row['actual_found']}/{row['actual_true_objects']} "
                  f"false {row['actual_false']} false holes {[h['pixels'] for h in row['actual_false_holes']]}{cavity} "
                  f"| half-peak objects {row['half_peak_found']}/{row['half_peak_true_objects']} false {row['half_peak_false']} "
                  f"cavity {row['half_peak_cavity_true']} | err {row['contrast_error']:.3f} {row.get('finalist_choice', '')}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    one = commands.add_parser('freeze')
    one.add_argument('--release-sha256', required=True)
    one.add_argument('--receipts-sha256', required=True)
    two = commands.add_parser('score')
    two.add_argument('--freeze-sha256', required=True)
    two.add_argument('--sealed', type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.command == 'freeze':
        freeze(arguments.release_sha256, arguments.receipts_sha256)
    else:
        score(arguments.freeze_sha256, arguments.sealed)
