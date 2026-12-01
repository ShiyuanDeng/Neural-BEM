"""Part A: the public directional derivative against central differences of the exact series. No fit.

Directions, steps and limits are fixed in
docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/plan_independent_checks.md.
"""
from region_cases import (ROOT, D, acquisition, exact_field, geometry, layouts, load_spec, peak_memory_gib, provenance,
                          public_entry, region_scene, relative, repository_state, wavenumber)

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import numpy as np  # noqa: E402

PLAN = 'docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/plan_independent_checks.md'
STEP_LENGTH_MM, STEP_LOG = 0.02, 1e-3
JOINT_WEIGHTS = (0.3, -0.7, 0.5, 0.9, 0.4, -0.6)
MATERIAL_WEIGHTS = (1.0, -0.5)
LIMITS = dict(reference=1e-8, shape=1e-6, material=1e-4, joint_shape=1e-6, joint_mixed=1e-4, no_jump=1e-10,
              shared_material=1e-5, resolution=1e-6)
SHAPE_NAMES = ('centre x', 'centre y', 'radius')


def directions(scene, free_materials):
    """Named directions: shape = {interface index: (dx, dy, dr)} in scene units, material = {id: weight}."""
    out = []
    for index, interface in enumerate(scene['interfaces']):
        for slot, name in enumerate(SHAPE_NAMES):
            move = [0., 0., 0.]
            move[slot] = 1.
            out.append(dict(name=f'{interface["id"]}: {name}', kind='shape', shape={index: tuple(move)}, material={}))
    for name in free_materials:
        out.append(dict(name=f'material {name}', kind='material', shape={}, material={name: 1.}))
    joint = {index: JOINT_WEIGHTS[3*index:3*index+3] for index in range(len(scene['interfaces']))}
    out.append(dict(name='joint shape', kind='joint_shape', shape=joint, material={}))
    out.append(dict(name='joint shape and material', kind='joint_mixed', shape=joint,
                    material=dict(zip(free_materials, MATERIAL_WEIGHTS))))
    return out


def reference_derivative(field, direction, length):
    """Central differences of the exact field along a direction, with two Richardson steps, and a self-check.

    Attempt 1 used one Richardson step and compared its two levels. Three rows missed the 1e-8
    limit; ``diagnose_reference.py`` shows that gap falls 16 times per halving, so it was truncation
    in step^4. The same three differences now take a second Richardson step, which removes that
    term. The self-check is the distance from the better one-step estimate to the final one.
    """
    step = STEP_LENGTH_MM*1e-3/length if direction['shape'] else STEP_LOG

    def central(t):
        return (field(direction, t)-field(direction, -t))/(2*t)

    coarse, middle, fine = central(step), central(step/2), central(step/4)
    first, second = (4*middle-coarse)/3, (4*fine-middle)/3
    best = (16*second-first)/15
    return best, relative(second, best) if np.linalg.norm(best) else 0.0


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    log = (output/'run.log').open('w')

    def say(*parts):
        line = ' '.join(str(p) for p in parts)
        print(line, flush=True)
        log.write(line+'\n')
        log.flush()

    started = time.perf_counter()
    spec = load_spec()
    length = spec['length_unit_m']
    summary = dict(activity='recover_multiple_interfaces/04_fit_supplied_topology, part A', plan=PLAN, status='started',
                   provenance=provenance(), state=repository_state(),
                   settings=dict(limits=LIMITS, step_length_mm=STEP_LENGTH_MM, step_log_permittivity=STEP_LOG,
                                 joint_weights=JOINT_WEIGHTS, material_weights=MATERIAL_WEIGHTS, resolution=128,
                                 reference='central differences of the exact series at three steps with two Richardson steps (attempt 2)'))
    rows = []
    try:
        entry, tables = public_entry(), layouts()
        context, forward = entry['context'], entry['forward']
        summary['public_entry'] = dict(module=entry['module'], call='ctx.directional_derivative(prediction, '
                                       'dcoefficients={interface_id: [0, dcentre, dradius]}, dlog_permittivity={material_id: w})')

        def solver_derivative(prediction, scene, direction):
            increments = {scene['interfaces'][index]['id']: np.array([0, complex(move[0], move[1]), move[2]], complex)
                          for index, move in direction['shape'].items()}
            return np.asarray(context.directional_derivative(prediction, dcoefficients=increments,
                                                             dlog_permittivity=dict(direction['material'])))

        def case(label, scene, materials, free, regions=None, kinds=None):
            """All directions of one scene at its check frequencies. Returns {(ghz, name): solver derivative}."""
            layout = tables[scene['layout']]
            centres, radii = geometry(scene, 'truth')
            columns = {}
            for ghz in scene['check_frequencies_ghz']:
                k = wavenumber(ghz)

                def field(direction, t, k=k):
                    moved_c, moved_r, moved_m = centres.copy(), radii.copy(), dict(materials)
                    for index, (dx, dy, dr) in direction['shape'].items():
                        moved_c[index] += t*length*np.array([dx, dy])
                        moved_r[index] += t*length*dr
                    for name, weight in direction['material'].items():
                        moved_m[name] = materials[name]*np.exp(t*weight)
                    return exact_field(scene, moved_c, moved_r, moved_m, k, layout, regions)

                base = exact_field(scene, centres, radii, materials, k, layout, regions)
                observation = entry['Observation'](k*length, acquisition(entry, layout, length), base, ghz*1e9)
                predictions = {nodes: forward(region_scene(entry, scene, centres, radii, materials, length, regions),
                                              observation, contrast=None, resolution=nodes) for nodes in (128, 256)}
                forward_error = relative(np.asarray(predictions[128].prediction), base)
                for direction in directions(scene, free):
                    if kinds and direction['kind'] not in kinds:
                        continue
                    exact, self_error = reference_derivative(field, direction, length)
                    solved = solver_derivative(predictions[128], scene, direction)
                    fine = solver_derivative(predictions[256], scene, direction) if direction['shape'] else None
                    columns[ghz, direction['name']] = solved
                    scale = float(np.linalg.norm(exact))
                    rows.append(dict(case=label, frequency_ghz=ghz, direction=direction['name'], kind=direction['kind'],
                                     reference_norm=scale, solver_norm=float(np.linalg.norm(solved)),
                                     reference_self_error=self_error,
                                     error=relative(solved, exact) if scale > 0 else None,
                                     change_128_vs_256=None if fine is None or not np.linalg.norm(fine) else relative(solved, fine),
                                     forward_error=forward_error))
                    say(f'{label:15s} {ghz:3.0f} GHz  {direction["name"]:28s} error '
                        f'{rows[-1]["error"] if rows[-1]["error"] is not None else float("nan"):.2e}'
                        f'  reference {self_error:.1e}  |d| {scale:.2e}')
            return columns

        scenes = spec['scenes']
        for name, scene in scenes.items():
            case(name, scene, scene['truth_materials'], scene['free_materials'])

        # No jump: the core has its own material ID at the host's value. Its shape must be invisible.
        core = scenes['offset_core']
        regions = dict(core['regions'], core='core-foam')
        materials = dict(air=1.0, foam=core['truth_materials']['foam'])
        materials['core-foam'] = materials['foam']
        columns = case('no_jump_core', core, materials, ['core-foam'], regions=regions, kinds=('shape', 'material'))
        no_jump = []
        for ghz in core['check_frequencies_ghz']:
            host = np.linalg.norm(columns[ghz, 'host-wall: radius'])
            no_jump += [float(np.linalg.norm(columns[ghz, f'core-wall: {slot}'])/host) for slot in SHAPE_NAMES]

        # Shared material: one 'rod' column against the sum of two separately named materials.
        pair = scenes['separated_rods']
        split_regions = dict(pair['regions'], **{'rod-0': 'rod-a', 'rod-1': 'rod-b'})
        split_materials = {'air': 1.0, 'rod-a': pair['truth_materials']['rod'], 'rod-b': pair['truth_materials']['rod']}
        shared = case('rods_shared', pair, pair['truth_materials'], ['rod'], kinds=('material',))
        split = case('rods_split', pair, split_materials, ['rod-a', 'rod-b'], regions=split_regions, kinds=('material',))
        shared_error = [relative(split[ghz, 'material rod-a']+split[ghz, 'material rod-b'], shared[ghz, 'material rod'])
                        for ghz in pair['check_frequencies_ghz']]

        def worst(kind, key='error', cases=None):
            values = [row[key] for row in rows if row['kind'] == kind and row[key] is not None
                      and (cases is None or row['case'] in cases) and not (key == 'error' and row['case'] == 'no_jump_core'
                                                                         and row['direction'].startswith('core-wall'))]
            return (max(values), len(values)) if values else (None, 0)

        checks = summary['checks'] = {}
        value = max(row['reference_self_error'] for row in rows if row['reference_norm'] > 0)
        checks['A1_reference'] = dict(worst=value, limit=LIMITS['reference'], passes=bool(value <= LIMITS['reference']))
        for key, kind in (('A2_shape', 'shape'), ('A3_material', 'material'), ('A4_joint_shape', 'joint_shape'),
                          ('A5_joint_mixed', 'joint_mixed')):
            value, count = worst(kind)
            checks[key] = dict(worst=value, cases=count, limit=LIMITS[kind], passes=bool(value <= LIMITS[kind]))
        checks['A6_no_jump'] = dict(worst=max(no_jump), cases=len(no_jump), limit=LIMITS['no_jump'],
                                    passes=bool(max(no_jump) <= LIMITS['no_jump']))
        checks['A7_shared_material'] = dict(worst=max(shared_error), cases=len(shared_error), limit=LIMITS['shared_material'],
                                            passes=bool(max(shared_error) <= LIMITS['shared_material']))
        changes = [row['change_128_vs_256'] for row in rows if row['change_128_vs_256'] is not None]
        checks['A8_resolution'] = dict(worst=max(changes), cases=len(changes), limit=LIMITS['resolution'],
                                       passes=bool(max(changes) <= LIMITS['resolution']))
        required = ('A1_reference', 'A2_shape', 'A3_material', 'A4_joint_shape', 'A5_joint_mixed', 'A6_no_jump',
                    'A7_shared_material')
        summary['required_checks'] = list(required)
        summary['part_a_passes'] = bool(all(checks[name]['passes'] for name in required))
        summary['worst_forward_error'] = max(row['forward_error'] for row in rows)
        summary['status'] = 'completed'
        for name in (*required, 'A8_resolution'):
            say(f'check {name}: {"PASS" if checks[name]["passes"] else "FAIL"}  worst {checks[name]["worst"]:.2e}'
                f'  limit {checks[name]["limit"]:.0e}')
        say('PART A PASS' if summary['part_a_passes'] else 'PART A FAIL')
        return 0
    except Exception as error:   # a failed run is still a recorded run
        summary['status'] = 'failed'
        summary['error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        say('RUN FAILED:', type(error).__name__, error)
        return 1
    finally:
        if rows:
            with (output/'derivatives.csv').open('w', newline='') as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        summary['elapsed_seconds'] = time.perf_counter()-started
        summary['peak_memory_gib'] = peak_memory_gib()
        (output/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
        log.close()


if __name__ == '__main__':
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    sys.exit(run(parser.parse_args().output))
