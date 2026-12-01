"""Forward check of nested material regions against independent series. No fit, no measured field.

Calls the nodal Kress solver through its public entry with a ``RegionScene`` and a measured-pair
mask, on the row layout of the measured ``FoamDielIntTM`` table (8 views x 241 receivers, 2-10 GHz),
and compares with ``nested_cylinder_series.py`` for a concentric coating, an offset core and an air
cavity. Transparent limits and the two-rod scenes of activity 02 are checked as well. Questions,
layout, scenes and limits are fixed in
docs/iterations/recover_multiple_interfaces/03_verify_nested_forward/plan.md.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'predict_separated_rods'), str(HERE.parent/'bem_on_baseline_data')]
from csi_runtime import ROOT, provenance, peak_memory_gib  # noqa: E402  first: pins BLAS threads before numpy loads

import argparse  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import numpy as np  # noqa: E402
import scipy  # noqa: E402

import csi_data as D  # noqa: E402
import cylinder_series as rods  # noqa: E402
import nested_cylinder_series as nested  # noqa: E402
import run_two_rods as two  # noqa: E402  reader and layout of activity 02

TABLE = Path.home()/'neural_bem_external/CC-CSI/FresnelData/The_second_opus/FoamDielIntTM.txt'
TABLE_SHA256 = 'fc12518b4ecdac3baa183717d8bc14bf9f464ce05744d2ae842bd50cc89b3a6b'
SCENES = HERE/'scenes.json'
PLAN = 'docs/iterations/recover_multiple_interfaces/03_verify_nested_forward/plan.md'
NTX, RING, NRX, RADIUS_M = 8, 360, 241, 1.67
RESOLUTIONS = (64, 128, 256)          # nodes per curve; 128 is the compared prediction
ORDER_STEP = 8                        # series order N against N + 8
LIMITS = dict(series_converged=1e-12, kress_converged=1e-9, agreement=1e-8, transparent=1e-8,
              inner_wall_visible=1e-3, region_vs_separated=1e-10, two_rods=1e-8)
relative = two.relative


def ring(count, step_deg):
    angle = np.radians(step_deg*np.arange(count))
    return RADIUS_M*np.c_[np.cos(angle), np.sin(angle)]


def read_layout(path):
    """Label columns only. Returns the mask, the frequencies in GHz, the hash and the layout check."""
    raw = path.read_bytes()
    labels = np.loadtxt(path, usecols=(0, 1, 2))
    source, receiver = labels[:, 0].astype(int)-1, labels[:, 1].astype(int)-1
    frequencies = np.unique(labels[:, 2])
    tx, rx = ring(NTX, 45.), ring(RING, 1.)
    check = dict(rows=int(len(labels)), rows_expected=9*NTX*NRX, frequencies=len(frequencies))
    mask, blocks, aperture, c_order, same = None, True, True, True, True
    for ghz in frequencies:
        rows = labels[:, 2] == ghz
        s, r = source[rows], receiver[rows]
        blocks &= bool(len(s) == NTX*NRX and (s.reshape(NTX, NRX) == np.arange(NTX)[:, None]).all())
        offset = (r-45*s) % RING
        aperture &= bool(((offset >= 60) & (offset <= 300)).all()
                         and all(sorted(row) == list(range(60, 301)) for row in offset.reshape(NTX, NRX)))
        c_order &= bool((np.diff(s*RING+r) > 0).all())
        table = np.zeros((NTX, RING), bool)
        table[s, r] = True
        same &= mask is None or bool(np.array_equal(mask, table))
        mask = table if mask is None else mask
    coincident = np.linalg.norm(tx[:, None]-rx[None, :], axis=-1) == 0
    check.update(source_blocks=blocks, aperture_60_to_300=aperture, file_order_is_c_order=c_order,
                 same_pairs_every_frequency=same, mask_shape=list(mask.shape), measured_pairs=int(mask.sum()),
                 coincident_positions=int(coincident.sum()), coincident_measured=int((coincident & mask).sum()),
                 coincident_are_slots_45s=bool(np.array_equal(np.argwhere(coincident), np.c_[np.arange(NTX), 45*np.arange(NTX)])))
    check['passes'] = bool(check['rows'] == check['rows_expected'] and len(frequencies) == 9 and blocks and aperture
                           and c_order and same and mask.shape == (NTX, RING) and check['measured_pairs'] == NTX*NRX
                           and check['coincident_positions'] == NTX and check['coincident_measured'] == 0
                           and check['coincident_are_slots_45s'])
    return mask, [float(g) for g in frequencies], hashlib.sha256(raw).hexdigest(), check, tx, rx


def load_public_entry():
    import bem_inverse
    from bem_inverse import (Execution, FourierCurve, Observation, PointSourceAcquisition, RegionInterface, RegionScene,
                             SeparatedCurves, make_backend)
    _, forward = make_backend('nodal_kress', Execution(device='cpu'))
    return dict(module=str(Path(bem_inverse.__file__).resolve()), forward=forward, FourierCurve=FourierCurve,
                Observation=Observation, PointSourceAcquisition=PointSourceAcquisition, RegionInterface=RegionInterface,
                RegionScene=RegionScene, SeparatedCurves=SeparatedCurves)


def state():
    def run(*args):
        return subprocess.run(args, capture_output=True, text=True, cwd=ROOT).stdout.strip()
    return dict(commit=run('git', 'rev-parse', 'HEAD'), branch=run('git', 'branch', '--show-current'),
                solvers_uncommitted=run('git', 'status', '--porcelain', '--', 'solvers').splitlines(),
                last_solver_commit=run('git', 'log', '-1', '--format=%H', '--', 'solvers'))


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    log = (output/'run.log').open('w')

    def say(*parts):
        line = ' '.join(str(p) for p in parts)
        print(line, flush=True)
        log.write(line+'\n')
        log.flush()

    started = time.perf_counter()
    spec = json.loads(SCENES.read_text())
    materials, length = spec['materials'], D.LENGTH_M
    summary = dict(activity='recover_multiple_interfaces/03_verify_nested_forward', plan=PLAN, status='started',
                   provenance=provenance(), state=state(),
                   versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__),
                   settings=dict(resolutions=list(RESOLUTIONS), compared_resolution=128, order_step=ORDER_STEP, limits=LIMITS,
                                 length_unit_m=length, ring_radius_m=RADIUS_M, materials=materials,
                                 execution='Execution(device="cpu"), one BLAS thread',
                                 series_reference='order N + 8, N = default_order of each series'))

    def write_summary():
        summary['elapsed_seconds'] = time.perf_counter()-started
        summary['peak_memory_gib'] = peak_memory_gib()
        (output/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')

    try:
        mask, frequencies, digest, layout, tx, rx = read_layout(TABLE)
        summary['inputs'] = dict(table=str(TABLE), table_sha256=digest, table_sha256_matches=digest == TABLE_SHA256,
                                 columns_read='source label, receiver label, GHz (no field value is read)',
                                 scenes=str(SCENES.relative_to(ROOT)), scenes_sha256=hashlib.sha256(SCENES.read_bytes()).hexdigest(),
                                 frequencies_ghz=frequencies)
        if digest != TABLE_SHA256:
            raise ValueError('The layout table is not the declared file.')
        checks = summary['checks'] = dict(row_layout=layout)
        say('row layout passes:', layout['passes'])

        entry = load_public_entry()
        summary['public_entry'] = dict(module=entry['module'], call='make_backend("nodal_kress", Execution(device="cpu")); '
                                       'forward(RegionScene(...), observation, contrast=None, resolution=N).prediction')
        circle = entry['FourierCurve'].circle

        def curve(centre_m, radius_m):
            return circle(radius_m/length, complex(*centre_m)/length)

        def solve(scene, observation, nodes, contrast=None):
            tick = time.perf_counter()
            result = entry['forward'](scene, observation, contrast=contrast, resolution=nodes)
            return np.asarray(result.prediction), time.perf_counter()-tick, result.diagnostics

        acquisition = entry['PointSourceAcquisition'](tx/length, rx/length, paired=False, mask=mask)
        host_centre, host_radius = np.array(spec['host']['centre_mm'])*1e-3, spec['host']['radius_mm']*1e-3
        core_radius = spec['core_radius_mm']*1e-3
        rows, fields, seconds, residuals, references = [], {}, {n: [] for n in RESOLUTIONS}, [], {}
        example_timings = None
        for name, scene in spec['nested'].items():
            core_centre = np.array(scene['core_centre_mm'])*1e-3
            eps_host, eps_core = materials[scene['host']], materials[scene['core']]
            region_scene = entry['RegionScene'](
                interfaces=(entry['RegionInterface']('shell', curve(host_centre, host_radius), inside='host', outside='outside'),
                            entry['RegionInterface']('core-wall', curve(core_centre, core_radius), inside='core', outside='host')),
                regions={'outside': 'air', 'host': scene['host'], 'core': scene['core']},
                materials=materials, exterior='outside')
            for ghz in frequencies:
                k = 2*np.pi*ghz*1e9/D.C0
                geometry = (host_centre, host_radius, eps_host, core_centre, core_radius, eps_core, k, tx, rx)
                order = nested.default_order(k, host_radius, eps_host, core_radius, eps_core)
                low = nested.scattered_field(*geometry, order=order)[mask]
                reference = nested.scattered_field(*geometry, order=order+ORDER_STEP)[mask]
                observation = entry['Observation'](k*length, acquisition, reference, ghz*1e9)   # data slot is not used
                kress = {}
                for nodes in RESOLUTIONS:
                    kress[nodes], elapsed, diagnostics = solve(region_scene, observation, nodes)
                    seconds[nodes].append(elapsed)
                    residuals.append(float(diagnostics['system_residual']))
                    if kress[nodes].shape != (NTX*NRX,):
                        raise ValueError(f'Unexpected prediction shape {kress[nodes].shape}.')
                    if name == 'offset_core' and ghz == frequencies[-1] and nodes == 256:
                        example_timings = {key: float(value) for key, value in diagnostics.get('timings_seconds', {}).items()}
                row = dict(layout='2005 FoamDielIntTM rows', scene=name, role=scene['role'], frequency_ghz=ghz, series_order=order,
                           series_change=relative(low, reference),
                           kress_change_64_vs_256=relative(kress[64], kress[256]),
                           kress_change_128_vs_256=relative(kress[128], kress[256]),
                           agreement_kress128_vs_series=relative(kress[128], reference),
                           agreement_kress256_vs_series=relative(kress[256], reference),
                           lone_vs_series=None, lone_vs_solver=None, core_effect=None, offset_effect=None,
                           region_vs_separated=None)
                host_alone = rods.scattered_field([host_centre], [host_radius], [eps_host], k, tx, rx,
                                                  order=rods.default_order(k, [host_radius], [eps_host])+ORDER_STEP)[mask]
                if scene['role'] == 'transparent':
                    centre, radius, eps = ((host_centre, host_radius, eps_host) if scene['lone'] == 'host'
                                           else (core_centre, core_radius, eps_core))
                    lone_series = rods.scattered_field([centre], [radius], [eps], k, tx, rx,
                                                       order=rods.default_order(k, [radius], [eps])+ORDER_STEP)[mask]
                    lone_solver, _, _ = solve(curve(centre, radius), observation, 128, contrast=eps)
                    row.update(lone_vs_series=relative(kress[128], lone_series), lone_vs_solver=relative(kress[128], lone_solver))
                else:
                    row['core_effect'] = relative(host_alone, reference)
                    references[name, ghz] = reference
                    if name == 'offset_core':
                        row['offset_effect'] = relative(references['coated', ghz], reference)
                rows.append(row)
                fields[f'{name}__{int(ghz)}ghz__kress128'], fields[f'{name}__{int(ghz)}ghz__series'] = kress[128], reference
                say(f'{name:13s} {ghz:4.0f} GHz  agreement {row["agreement_kress128_vs_series"]:.2e}'
                    f'  kress 128|256 {row["kress_change_128_vs_256"]:.2e}  series {row["series_change"]:.2e}'
                    + (f'  lone series {row["lone_vs_series"]:.2e}  lone solver {row["lone_vs_solver"]:.2e}'
                       if scene['role'] == 'transparent' else f'  core effect {row["core_effect"]:.2e}'))

        # The two-rod scenes of activity 02, on the 2001 rows with the old-fit layout.
        mask01, table01, digest01 = D.read_table(two.TABLE)
        if digest01 != two.TABLE_SHA256:
            raise ValueError('The two-rod table is not the declared file.')
        fitted = json.loads(two.CIRCLES.read_text())['scenes']['fitted']
        centres, radii = np.array(fitted['centres_mm'])*1e-3, np.array(fitted['radii_mm'])*1e-3
        tx01, rx01 = two.source_positions_m('old_fit'), D.receiver_positions_m()
        acquisition01 = entry['PointSourceAcquisition'](tx01/length, rx01/length, paired=False, mask=mask01)
        curves01 = tuple(curve(c, r) for c, r in zip(centres, radii))
        for name in ('two_rods_equal', 'two_rods_unequal'):
            names = spec['two_rods'][name]
            eps = np.array([materials[m] for m in names])
            region_scene = entry['RegionScene'](
                interfaces=tuple(entry['RegionInterface'](f'rod-{i}', c, inside=f'rod-{i}', outside='outside')
                                 for i, c in enumerate(curves01)),
                regions={'outside': 'air', 'rod-0': names[0], 'rod-1': names[1]}, materials=materials, exterior='outside')
            for f in table01:
                ghz = f.frequency_hz/1e9
                order = rods.default_order(f.k_m, radii, eps)
                low = rods.scattered_field(centres, radii, eps, f.k_m, tx01, rx01, order=order)[mask01]
                reference = rods.scattered_field(centres, radii, eps, f.k_m, tx01, rx01, order=order+ORDER_STEP)[mask01]
                observation = entry['Observation'](f.k_m*length, acquisition01, reference, f.frequency_hz)
                kress = {}
                for nodes in RESOLUTIONS:
                    kress[nodes], elapsed, diagnostics = solve(region_scene, observation, nodes)
                    residuals.append(float(diagnostics['system_residual']))
                row = dict(layout='2001 twodielTM_8f rows, old_fit', scene=name, role='two_rods', frequency_ghz=ghz,
                           series_order=order, series_change=relative(low, reference),
                           kress_change_64_vs_256=relative(kress[64], kress[256]),
                           kress_change_128_vs_256=relative(kress[128], kress[256]),
                           agreement_kress128_vs_series=relative(kress[128], reference),
                           agreement_kress256_vs_series=relative(kress[256], reference),
                           lone_vs_series=None, lone_vs_solver=None, core_effect=None, offset_effect=None,
                           region_vs_separated=None)
                if name == 'two_rods_equal':
                    separated, _, _ = solve(entry['SeparatedCurves'](curves01), observation, 128, contrast=float(eps[0]))
                    row['region_vs_separated'] = relative(kress[128], separated)
                rows.append(row)
                fields[f'{name}__{int(ghz)}ghz__kress128'], fields[f'{name}__{int(ghz)}ghz__series'] = kress[128], reference
                say(f'{name:16s} {ghz:2.0f} GHz  agreement {row["agreement_kress128_vs_series"]:.2e}'
                    f'  kress 128|256 {row["kress_change_128_vs_256"]:.2e}  series {row["series_change"]:.2e}'
                    + (f'  vs SeparatedCurves {row["region_vs_separated"]:.2e}' if name == 'two_rods_equal' else ''))

        def worst(key, select=lambda row: True):
            values = [row[key] for row in rows if select(row) and row[key] is not None]
            return max(values), len(values)

        def limit_check(key, limit, select=lambda row: True):
            value, count = worst(key, select)
            return dict(worst=value, cases=count, limit=LIMITS[limit], passes=bool(value <= LIMITS[limit]))

        checks['series_converged'] = limit_check('series_change', 'series_converged')
        checks['kress_converged'] = limit_check('kress_change_128_vs_256', 'kress_converged')
        checks['kress_converged']['worst_64_vs_256'] = worst('kress_change_64_vs_256')[0]
        checks['agreement'] = limit_check('agreement_kress128_vs_series', 'agreement', lambda row: row['role'] == 'agreement')
        checks['agreement']['by_scene'] = {name: worst('agreement_kress128_vs_series', lambda row, n=name: row['scene'] == n)[0]
                                           for name in ('coated', 'offset_core', 'air_cavity')}
        for name, key in (('core_is_host', 'transparent_core_is_host'), ('host_is_air', 'transparent_host_is_air')):
            against_series = limit_check('lone_vs_series', 'transparent', lambda row, n=name: row['scene'] == n)
            against_solver = limit_check('lone_vs_solver', 'transparent', lambda row, n=name: row['scene'] == n)
            checks[key] = dict(against_one_rod_series=against_series, against_lone_curve_solver=against_solver,
                               against_nested_series=worst('agreement_kress128_vs_series', lambda row, n=name: row['scene'] == n)[0],
                               passes=bool(against_series['passes'] and against_solver['passes']))
        core = [row['core_effect'] for row in rows if row['core_effect'] is not None]
        offset = [row['offset_effect'] for row in rows if row['offset_effect'] is not None]
        checks['inner_wall_visible'] = dict(core_effect_smallest=min(core), core_effect_largest=max(core),
                                            offset_effect_smallest=min(offset), offset_effect_largest=max(offset),
                                            limit=LIMITS['inner_wall_visible'],
                                            passes=bool(max(core) >= LIMITS['inner_wall_visible']
                                                        and max(offset) >= LIMITS['inner_wall_visible']))
        equal = limit_check('agreement_kress128_vs_series', 'two_rods', lambda row: row['scene'] == 'two_rods_equal')
        separated = limit_check('region_vs_separated', 'region_vs_separated')
        unequal = limit_check('agreement_kress128_vs_series', 'two_rods', lambda row: row['scene'] == 'two_rods_unequal')
        checks['two_rods_equal'] = dict(against_separated_curves=separated, against_series=equal,
                                        passes=bool(separated['passes'] and equal['passes']))
        checks['two_rods_unequal'] = unequal
        required = ('row_layout', 'series_converged', 'kress_converged', 'agreement', 'transparent_core_is_host',
                    'transparent_host_is_air', 'two_rods_equal', 'two_rods_unequal')
        summary['step_passes'] = bool(all(checks[name]['passes'] for name in required))
        summary['required_checks'] = list(required)
        summary['timings'] = dict(nested_solver_calls=sum(len(v) for v in seconds.values()),
                                  nested_seconds_median={str(n): float(np.median(v)) for n, v in seconds.items()},
                                  nested_seconds_total=float(sum(sum(v) for v in seconds.values())),
                                  largest_system_residual=max(residuals), solver_calls_with_residual=len(residuals),
                                  offset_core_10ghz_256_nodes_timings_seconds=example_timings)
        with (output/'agreement.csv').open('w', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(output/'predictions.npz', mask_2005=mask, mask_2001=mask01, **fields)
        summary['status'] = 'completed'
        for name in (*required, 'inner_wall_visible'):
            say(f'check {name}: {"PASS" if checks[name]["passes"] else "FAIL"}')
        say('STEP PASS' if summary['step_passes'] else 'STEP FAIL')
        return 0
    except Exception as error:   # a failed run is still a recorded run
        summary['status'] = 'failed'
        summary['error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        say('RUN FAILED:', type(error).__name__, error)
        return 1
    finally:
        write_summary()
        log.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    sys.exit(run(parser.parse_args().output))
