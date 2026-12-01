"""Blind replication of the ring recovery on five more released zeros and their filled copies.

`build` draws the cohort by the activity 14 rule, makes each filled copy, adds stored 5% noise, and writes
twenty anonymous shuffled inputs. `freeze` lists the forty returned maps and the frozen cavity calls
without reading truth. `score` runs only after that list is pushed.
Rules: docs/iterations/recover_multiple_interfaces/16_replicate_ring_recovery/plan.md.
"""
import argparse
import csv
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
RUN = ROOT/'results/multiple_interfaces/2026-12-01_replicate_ring_recovery'
for folder in ('diagnose_ring_recovery', 'reconstruct_a_released_ring', 'score_topology_cases', 'reconstruct_single_view',
               'single_view_development_baselines'):
    sys.path.insert(0, str(HERE.parent/folder))
import neutral_inputs as N  # noqa: E402
import released_ring as RR  # noqa: E402
import ring_diagnostic as D  # noqa: E402

START, SCENES, FIRST_ID, NOISE = 4, 5, 1601, .05
TOPOLOGIES = D.TOPOLOGIES
PROVENANCE = ('activity 16 blind cohort on the native SingleTX-EISP MNIST acquisition: a released scene or a manufactured '
              'filled copy; identity sealed')


def next_rings(truths, labels, start=START, count=SCENES):
    """The first `count` scenes from `start`, in archive order, that pass the activity 14 tests; and the zeros passed over."""
    chosen, passed_over = [], []
    for index in range(start, len(truths)):
        if int(labels[index]) == RR.LABEL:
            if RR.ring(np.asarray(truths[index], float)):
                chosen.append(index)
                if len(chosen) == count:
                    break
            else:
                passed_over.append(index)
    return chosen, passed_over


def outcome(is_ring, call, hole_seen, map_has_hole):
    """The plan's five outcomes for one observation."""
    if is_ring:
        return 'missed' if not call else 'found' if hole_seen else 'misplaced'
    return 'false_hole' if call or map_has_hole else 'kept_solid'


def build(sealed):
    if ROOT in sealed.resolve().parents or sealed.exists() or (RUN/'release_manifest.json').exists():
        raise SystemExit('The cohort file must be new and outside the checkout, and no release may exist yet.')
    from classical_geometry import NativeOperator, mom
    archive = RR.load_archive()
    data, labels, shared = archive['data'], np.asarray(archive['params']['label']), N.acquisition(archive)
    sources = np.asarray(data['xy_t'], float)
    operator = NativeOperator(shared, sources)
    chosen, passed_over = next_rings(data['epsilon_gt'], labels)
    if len(chosen) != SCENES:
        raise SystemExit(f'Only {len(chosen)} scenes pass the tests. Nothing is released.')
    scenes, fields = {}, {}
    for index in chosen:
        truth = np.asarray(data['epsilon_gt'][index], float)
        block = (data['E_s_real'][index]+1j*data['E_s_imag'][index]).astype(complex)
        control, hole, strong, value = D.fill_hole(truth)
        field = operator.predict(control-1.)[1]
        dense = mom.simulate(control, x_grid=operator.x, y_grid=operator.y, tx_xy=sources, rx_xy=shared['receivers_m'],
                             frequency_ghz=float(shared['frequency_hz'])/1e9).E_scattered
        checks = dict(truth_replay_against_release=D.relative(operator.predict(truth-1.)[1], block), copy_dense_solve=D.relative(field, dense))
        if not (checks['truth_replay_against_release'] <= 1e-4 and checks['copy_dense_solve'] <= 1e-5):
            raise ValueError(f'Scene {index}: a forward check failed: {checks}')
        found = RR.ring(truth)
        scenes[str(index)] = dict(label=int(labels[index]), air_pixels=found['hole_pixels'], inscribed_radius_pixels=found['inscribed_radius_pixels'],
                                  level_hole_pixels=int(hole.sum()), wall_pixels=int(strong.sum()), peak=found['peak'], fill_value=value,
                                  checks=checks, sensitivity_to_filling=D.misfits(field, block),
                                  copy_scattered_real=field.real.tolist(), copy_scattered_imag=field.imag.tolist())
        fields[index] = dict(ring=block, copy=field)
    order = [(index, kind, level) for index in chosen for kind in ('ring', 'copy') for level in (0., NOISE)]
    secrets.SystemRandom().shuffle(order)
    observations, rows = {}, {}
    for number, (index, kind, level) in enumerate(order, FIRST_ID):
        block = fields[index][kind]
        row, noise = block[:, N.TRANSMITTER], dict(kind='none', level=0.0, note='clean field, unchanged')
        if level > 0:
            row, noise = N.noisy(block, number, level)
        observations[f'q{number}'] = dict(scene=int(index), object=kind, noise_level=level, noise=noise)
        rows[f'q{number}'] = row
    source = dict(schema='singletx-ring-replication-cohort/1', salt=secrets.token_hex(16), archive_sha256=RR.ARCHIVE_SHA256,
                  rule=dict(start=START, scenes=SCENES, label=RR.LABEL, min_hole_pixels=RR.MIN_HOLE_PIXELS, min_disc_radius_pixels=RR.MIN_DISC_RADIUS),
                  chosen=chosen, zeros_passed_over=passed_over, scenes=scenes, observations=observations)
    sealed.parent.mkdir(parents=True, exist_ok=True)
    sealed.write_text(json.dumps(source)+'\n')
    digest = D.sha_file(sealed)
    folder = RUN/'inputs'
    folder.mkdir(parents=True, exist_ok=False)
    files = {}
    for case, row in rows.items():
        noise = observations[case]['noise']
        np.savez(folder/f'{case}.npz', schema=N.INPUT_SCHEMA, case_id=case, dataset=PROVENANCE, release_sha256=digest,
                 transmitter_index=N.TRANSMITTER, scattered=row, time_convention='exp(-i w t)',
                 incident_convention='incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)',
                 grid_axis_order='relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); '
                                 'grid_x_m ascends, grid_y_m descends',
                 noise=json.dumps(noise), **shared)
        files[case] = dict(file=str((folder/f'{case}.npz').relative_to(ROOT)), sha256=D.sha_file(folder/f'{case}.npz'),
                           noise_level=observations[case]['noise_level'])
    manifest = dict(schema=N.INPUT_SCHEMA, kind='blind cohort: released scenes and manufactured filled copies, shuffled; identities sealed',
                    cohort_source_sha256=digest, native_relative_permittivity_range=[float(v) for v in shared['dataset_relative_permittivity_range']],
                    fit_receivers=D.FIT.tolist(), held_back_receivers=D.HELD.tolist(), topologies=list(TOPOLOGIES),
                    output_root=str((RUN/'cases').relative_to(ROOT)), layout='cases/<ID>/<topology>/prediction.npz', files=files)
    (RUN/'release_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    worst = {k: max(s['checks'][k] for s in scenes.values()) for k in ('truth_replay_against_release', 'copy_dense_solve')}
    print(f'{len(files)} inputs written\nmanifest sha256 {D.sha_file(RUN/"release_manifest.json")}\nworst checks {worst}')


def freeze(release_sha, receipts, calls):
    release = json.loads((RUN/'release_manifest.json').read_text())
    if D.sha_file(RUN/'release_manifest.json') != release_sha or any(D.sha_file(ROOT/f['file']) != f['sha256'] for f in release['files'].values()):
        raise ValueError('The release manifest or an input file is not the released one.')
    published, decided = receipts.read_text(), json.loads(calls.read_text())['calls']
    if set(decided) != set(release['files']) or D.sha_file(calls) not in published:
        raise ValueError('The calls file does not cover the released files or is not the one in the receipts.')
    entries = []
    for case in release['files']:
        for topology in TOPOLOGIES:
            relative_path = f'cases/{case}/{topology}/prediction.npz'
            entry = dict(case=case, topology=topology, file=relative_path, valid=False)
            try:
                entry['sha256'] = D.sha_file(RUN/relative_path)
                with np.load(RUN/relative_path, allow_pickle=False) as z:
                    image = np.asarray(z['relative_permittivity'])
                    entry.update(case_id=str(z['case_id']), wall_seconds=float(z['wall_seconds']))
                problems = [name for name, bad in (('case id', entry['case_id'] != case), ('shape', image.shape != (64, 64)),
                                                   ('non-finite map', not np.isfinite(image).all()),
                                                   ('hash not in the method receipts', entry['sha256'] not in published)) if bad]
                entry.update(valid=not problems, problems=problems)
            except Exception as error:           # a missing or unreadable map is a failure, kept
                entry.update(problems=[f'{type(error).__name__}: {error}'])
            entries.append(entry)
    record = dict(schema='ring-replication-freeze/1', release_manifest_sha256=release_sha, method_receipts_sha256=D.sha_file(receipts),
                  cavity_calls_sha256=D.sha_file(calls), cohort_source_sha256=release['cohort_source_sha256'], truth_read=False,
                  calls={case: bool(decided[case]['cavity']) for case in release['files']}, entries=entries)
    (RUN/'freeze.json').write_text(json.dumps(record, indent=1)+'\n')
    print(f'frozen {len(entries)} maps, {sum(e["valid"] for e in entries)} valid; {sum(record["calls"].values())} cavity calls of {len(record["calls"])}'
          f'\nfreeze sha256 {D.sha_file(RUN/"freeze.json")}')


def score(freeze_sha, sealed, calls):
    D.RUN = RUN                                             # the pushed-freeze lock reads this run's freeze file
    commit = D.require_pushed(freeze_sha)
    record = json.loads((RUN/'freeze.json').read_text())
    target = RUN/'cohort_source.json'
    if not target.exists():
        shutil.copyfile(sealed, target)
    if D.sha_file(target) != record['cohort_source_sha256'] or D.sha_file(calls) != record['cavity_calls_sha256']:
        raise ValueError('The cohort file or the calls file is not the frozen one.')
    from classical_geometry import NativeOperator
    source, margins = json.loads(target.read_text()), json.loads(calls.read_text())['calls']
    archive = RR.load_archive()
    data, shared = archive['data'], N.acquisition(archive)
    x, y = np.asarray(data['x_dom'], float), np.asarray(data['y_dom'], float)
    operator = NativeOperator(shared, np.asarray(data['xy_t'], float))
    entries = {(e['case'], e['topology']): e for e in record['entries']}
    rows = []
    for case, observation in source['observations'].items():
        index, is_ring = observation['scene'], observation['object'] == 'ring'
        truth = np.asarray(data['epsilon_gt'][index], float)
        control, hole, strong, _ = D.fill_hole(truth)
        air, stored = RR.ring(truth)['hole'], source['scenes'][str(index)]
        clean = ((data['E_s_real'][index]+1j*data['E_s_imag'][index]).astype(complex) if is_ring else
                 np.array(stored['copy_scattered_real'])+1j*np.array(stored['copy_scattered_imag']))
        with np.load(RUN/'inputs'/f'{case}.npz', allow_pickle=False) as z:
            given = z['scattered']
        by_topology = {}
        for topology in TOPOLOGIES:
            entry, image = entries[case, topology], np.ones_like(truth)
            if entry['valid'] and D.sha_file(RUN/entry['file']) == entry['sha256']:
                with np.load(RUN/entry['file'], allow_pickle=False) as z:
                    image = np.asarray(z['relative_permittivity'], float)
            replay = clean*0 if image.max() == 1. else operator.predict(image-1.)[1]
            scored = RR.score_map(image, truth, x, y) if is_ring else D.score_control(image, control, air, hole, strong)
            by_topology[topology] = dict(failed=not entry['valid'], scored=scored, misfit=D.misfits(replay, clean),
                                         held_back_against_given_row=D.relative(replay[D.HELD, 0], given[D.HELD]))
        call = record['calls'][case]
        selected = by_topology['outer_plus_nested' if call else 'outer_only']
        level = selected['scored']['truth_level']
        seen = bool(level.get('hole_seen')) if is_ring else False
        has_hole = bool(level['false_holes']) if not is_ring else False
        outer, nested = by_topology['outer_only'], by_topology['outer_plus_nested']
        row = dict(case=case, scene=index, object=observation['object'], noise_level=observation['noise_level'], call=call,
                   outcome=outcome(is_ring, call, seen, has_hole),
                   contrast_error_selected=selected['scored']['contrast_error'], contrast_error_always_outer=outer['scored']['contrast_error'],
                   contrast_error_nested=nested['scored']['contrast_error'],
                   held_back_outer=outer['held_back_against_given_row'], held_back_nested=nested['held_back_against_given_row'],
                   held_back_gain=outer['held_back_against_given_row']-nested['held_back_against_given_row'],
                   unseen15_outer=outer['misfit']['unseen_15_transmitters'], unseen15_nested=nested['misfit']['unseen_15_transmitters'],
                   nested_failed=nested['failed'], outer_failed=outer['failed'])
        if is_ring:
            n = nested['scored']
            row.update(nested_hole_seen=n['truth_level']['hole_seen'], nested_hole_iou=n['truth_level']['hole_iou'],
                       nested_overlap_pixels=n['truth_level']['overlap_pixels'], true_level_hole_pixels=n['true_level_hole_pixels'],
                       nested_air=n['mean_permittivity_in_true_hole'], nested_wall=n['mean_permittivity_in_true_wall'],
                       truth_wall=n['truth_mean_permittivity_in_wall'], selected_air=selected['scored']['mean_permittivity_in_true_hole'])
        else:
            n = nested['scored']
            row.update(nested_false_holes=len(n['truth_level']['false_holes']), nested_filled_region=n['mean_permittivity_in_filled_region'],
                       nested_wall=n['mean_permittivity_in_true_wall'], truth_wall=n['truth_mean_permittivity_in_wall'],
                       selected_filled_region=selected['scored']['mean_permittivity_in_filled_region'])
        row.update({f'w7_{k}': v for k, v in margins[case].items() if isinstance(v, (int, float, str, bool)) or v is None})
        rows.append(row)
    scenes = {}
    for level in (0., NOISE):
        for index in source['chosen']:
            pair = {r['object']: r for r in rows if r['scene'] == index and r['noise_level'] == level}
            scenes[f'{index}/{level}'] = dict(scene=index, noise_level=level, ring=pair['ring']['outcome'], copy=pair['copy']['outcome'],
                                              success=pair['ring']['outcome'] == 'found' and pair['copy']['outcome'] == 'kept_solid')
    by_level = {str(level): dict(scenes_succeeding=sum(s['success'] for s in scenes.values() if s['noise_level'] == level),
                                 **{name: sum(r['outcome'] == name for r in rows if r['noise_level'] == level)
                                    for name in ('found', 'misplaced', 'missed', 'kept_solid', 'false_hole')},
                                 mean_contrast_error_selected=float(np.mean([r['contrast_error_selected'] for r in rows if r['noise_level'] == level])),
                                 mean_contrast_error_always_outer=float(np.mean([r['contrast_error_always_outer'] for r in rows if r['noise_level'] == level])))
                for level in (0., NOISE)}
    (RUN/'scores').mkdir(exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with (RUN/'scores/per_observation.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(schema='ring-replication-scores/1', freeze_sha256=freeze_sha, freeze_commit=commit, chosen=source['chosen'],
                   zeros_passed_over=source['zeros_passed_over'],
                   scene_facts={k: {f: v for f, v in s.items() if not f.startswith('copy_scattered')} for k, s in source['scenes'].items()},
                   by_noise_level=by_level, scenes=scenes, observations=rows)
    (RUN/'scores/summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    print('chosen', source['chosen'], 'passed over', source['zeros_passed_over'])
    print(json.dumps(by_level, indent=1))
    for key, s in scenes.items():
        print(key, s['ring'], s['copy'], 'SUCCESS' if s['success'] else 'fail')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('build').add_argument('--sealed', type=Path, required=True)
    one = commands.add_parser('freeze')
    one.add_argument('--release-sha256', required=True)
    one.add_argument('--receipts', type=Path, required=True)
    one.add_argument('--calls', type=Path, required=True)
    two = commands.add_parser('score')
    two.add_argument('--freeze-sha256', required=True)
    two.add_argument('--sealed', type=Path, required=True)
    two.add_argument('--calls', type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.command == 'build':
        build(arguments.sealed)
    elif arguments.command == 'freeze':
        freeze(arguments.release_sha256, arguments.receipts, arguments.calls)
    else:
        score(arguments.freeze_sha256, arguments.sealed, arguments.calls)
