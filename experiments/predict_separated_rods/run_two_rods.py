"""Forward check of two separated rods on the measured Fresnel 2001 rows. No fit.

Compares the nodal Kress solver, called through its public entry with two curves and a
measured-pair mask, with the independent series in ``cylinder_series.py`` on the 36 x 49
measured rows of ``twodielTM_8f`` at all eight frequencies, then reports how far both are
from the measured field. Questions, conventions, row map and thresholds are fixed in
docs/iterations/recover_multiple_interfaces/02_predict_separated_rods/plan.md.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'bem_on_baseline_data')]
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
import cylinder_series as series  # noqa: E402

TABLE = Path.home()/'neural_bem_external/CC-CSI/FresnelData/The_first_opus/twodielTM_8f.txt'
TABLE_SHA256 = '324a1bf74205bba0e73e1be2fc43ca49c259d912276419cb6e421ef4b4b5e0fc'
CIRCLES = HERE/'saved_circles.json'
PLAN = 'docs/iterations/recover_multiple_interfaces/02_predict_separated_rods/plan.md'
NTX, RING, NRX = 36, 72, 49
RESOLUTIONS = (64, 128, 256)          # nodes per curve; 128 is the compared prediction
ORDER_STEP = 8                        # series order N against N + 8
THRESHOLDS = dict(series_converged=1e-12, kress_converged=1e-9, agreement=1e-8,
                  coupling_visible=1e-3, legacy_reproduced=1e-6)
CONVENTIONS = dict(old_fit=0.0, current_reader=-2.5)   # source-angle offset in degrees


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def source_positions_m(convention):
    angle = np.radians(10.*np.arange(NTX)+CONVENTIONS[convention])
    return D.TX_RADIUS_M*np.c_[np.cos(angle), np.sin(angle)]


def calibration_factors(entry, tx_m, rx_m):
    """Measured incident field over the unit line-source field, at each source's calibration row."""
    rows = entry.calibration_rows
    source, receiver = entry.sources[rows], entry.receivers[rows]
    factors = np.empty(NTX, complex)
    factors[source] = entry.incident[rows]/D.unit_field(entry.k_m, np.linalg.norm(rx_m[receiver]-tx_m[source], axis=1))
    return factors


def check_row_map(mask, frequencies, row_count):
    """Plan, 'Exact row map': every statement on every row."""
    block, slot = np.arange(NTX)[:, None], np.arange(NRX)[None, :]
    expected = (2*block+12+slot) % RING
    out = dict(rows=int(row_count), rows_expected=8*NTX*NRX, frequencies=len(frequencies),
               mask_shape=list(mask.shape), measured_pairs=int(mask.sum()))
    labels = blocks = round_trip = calibration = c_order = True
    for entry in frequencies:
        sources, receivers = entry.sources.reshape(NTX, NRX), entry.receivers.reshape(NTX, NRX)
        blocks &= bool((sources == block).all())
        labels &= bool((receivers == expected).all())
        calibration &= bool(np.array_equal(entry.calibration_rows, np.arange(NTX)*NRX+24)
                            and np.array_equal(entry.receivers[entry.calibration_rows], (2*np.arange(NTX)+36) % RING))
        file_order = np.arange(NTX*NRX)
        round_trip &= bool(np.array_equal(D.to_file_order(entry, file_order[entry.permutation]), file_order))
        c_order &= bool(np.array_equal((entry.sources*RING+entry.receivers)[entry.permutation], np.flatnonzero(mask.ravel())))
    out.update(source_blocks=blocks, receiver_labels=labels, calibration_row=calibration,
               round_trip=round_trip, c_order_is_mask_order=c_order)
    out['passes'] = bool(out['rows'] == out['rows_expected'] and len(frequencies) == 8 and mask.shape == (NTX, RING)
                         and out['measured_pairs'] == NTX*NRX and blocks and labels and calibration and round_trip and c_order)
    return out


def load_public_entry():
    import bem_inverse
    from bem_inverse import Execution, FourierCurve, Observation, PointSourceAcquisition, SeparatedCurves, make_backend
    context, forward = make_backend('nodal_kress', Execution(device='cpu'))
    return dict(module=str(Path(bem_inverse.__file__).resolve()), forward=forward, FourierCurve=FourierCurve,
                Observation=Observation, PointSourceAcquisition=PointSourceAcquisition, SeparatedCurves=SeparatedCurves)


def solvers_state():
    def run(*args):
        return subprocess.run(args, capture_output=True, text=True, cwd=ROOT).stdout.strip()
    return dict(commit=run('git', 'rev-parse', 'HEAD'), branch=run('git', 'branch', '--show-current'),
                solvers_uncommitted=run('git', 'status', '--porcelain', '--', 'solvers').splitlines(),
                experiment_uncommitted=run('git', 'status', '--porcelain', '--', str(HERE.relative_to(ROOT))).splitlines())


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    log = (output/'run.log').open('w')

    def say(*parts):
        line = ' '.join(str(p) for p in parts)
        print(line, flush=True)
        log.write(line+'\n')
        log.flush()

    started = time.perf_counter()
    circles = json.loads(CIRCLES.read_text())
    permittivity = float(circles['relative_permittivity'])
    summary = dict(activity='recover_multiple_interfaces/02_predict_separated_rods', plan=PLAN, status='started',
                   provenance=provenance(), state=solvers_state(),
                   versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__),
                   settings=dict(resolutions=list(RESOLUTIONS), compared_resolution=128, order_step=ORDER_STEP,
                                 thresholds=THRESHOLDS, length_unit_m=D.LENGTH_M, relative_permittivity=permittivity,
                                 source_angle_offset_deg=CONVENTIONS, source_radius_m=D.TX_RADIUS_M,
                                 receiver_radius_m=D.RX_RADIUS_M, execution='Execution(device="cpu"), one BLAS thread',
                                 series_reference='order N + 8, N = cylinder_series.default_order'))

    def write_summary():
        summary['elapsed_seconds'] = time.perf_counter()-started
        summary['peak_memory_gib'] = peak_memory_gib()
        (output/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')

    try:
        mask, frequencies, digest = D.read_table(TABLE)
        rows = sum(len(f.file_rows) for f in frequencies)
        summary['inputs'] = dict(table=str(TABLE), table_sha256=digest, table_sha256_expected=TABLE_SHA256,
                                 table_sha256_matches=digest == TABLE_SHA256, circles=str(CIRCLES.relative_to(ROOT)),
                                 circles_sha256=hashlib.sha256(CIRCLES.read_bytes()).hexdigest(),
                                 frequencies_ghz=[f.frequency_hz/1e9 for f in frequencies])
        if digest != TABLE_SHA256:
            raise ValueError('The measured table is not the declared file.')
        checks = summary['checks'] = dict(row_map=check_row_map(mask, frequencies, rows))
        say('row map passes:', checks['row_map']['passes'])

        rx_m = D.receiver_positions_m()
        tx_m = {name: source_positions_m(name) for name in CONVENTIONS}
        if not np.array_equal(tx_m['current_reader'], D.source_positions_m()):
            raise ValueError('current_reader does not match csi_data.source_positions_m().')
        factors = {name: [calibration_factors(f, tx_m[name], rx_m) for f in frequencies] for name in CONVENTIONS}
        reader_factor_difference = max(relative(mine, f.factors) for mine, f in zip(factors['current_reader'], frequencies))
        calibration_distance = {name: [float(v) for v in np.unique(np.round(np.linalg.norm(
            rx_m[(2*np.arange(NTX)+36) % RING]-tx_m[name], axis=1), 12))] for name in CONVENTIONS}
        factor_change = [relative(a, b) for a, b in zip(factors['current_reader'], factors['old_fit'])]
        summary['calibration'] = dict(
            rule='measured incident / ((i/4) H0(k d)) at row 24 of each source block, one factor per source and frequency',
            reader_factors_reproduced=reader_factor_difference, calibration_distance_m=calibration_distance,
            factor_relative_change_current_reader_vs_old_fit=factor_change,
            direct_field_evaluations_per_frequency=NTX, coincident_pairs=0)
        if reader_factor_difference > 1e-13:
            raise ValueError('calibration_factors does not reproduce csi_data factors.')

        entry = load_public_entry()
        summary['public_entry'] = dict(
            module=entry['module'],
            call='make_backend("nodal_kress", Execution(device="cpu")); forward(SeparatedCurves((c1, c2)), '
                 'observation, contrast=3.0, resolution=N).prediction')
        length = D.LENGTH_M
        scenes = {}
        for name, scene in circles['scenes'].items():
            centres, radii = np.array(scene['centres_mm'])*1e-3, np.array(scene['radii_mm'])*1e-3
            curves = tuple(entry['FourierCurve'].circle(r/length, complex(*c)/length) for c, r in zip(centres, radii))
            scenes[name] = dict(centres=centres, radii=radii, curves=entry['SeparatedCurves'](curves),
                                saved=scene['provenance']['saved_relative_misfit_1_to_8_ghz'])
        acquisitions = {name: entry['PointSourceAcquisition'](tx_m[name]/length, rx_m/length, paired=False, mask=mask)
                        for name in CONVENTIONS}

        agreement, residuals, saved_fields, seconds = [], [], {}, {n: [] for n in RESOLUTIONS}
        series_seconds, orders = [], []
        for convention in CONVENTIONS:
            for scene_name, scene in scenes.items():
                for index, f in enumerate(frequencies):
                    ghz = f.frequency_hz/1e9
                    source = f.sources[f.permutation]
                    measured = (f.total-f.incident)[f.permutation]            # measured units, C order
                    factor = factors[convention][index][source]
                    eps = np.full(2, permittivity)
                    order = series.default_order(f.k_m, scene['radii'], eps)
                    tick = time.perf_counter()
                    args = (scene['centres'], scene['radii'], eps, f.k_m, tx_m[convention], rx_m)
                    low = series.scattered_field(*args, order=order)[mask]
                    series_seconds.append(time.perf_counter()-tick)
                    reference = series.scattered_field(*args, order=order+ORDER_STEP)[mask]
                    isolated = series.scattered_field(*args, order=order+ORDER_STEP, coupled=False)[mask]
                    observation = entry['Observation'](f.k_m*length, acquisitions[convention], measured/factor, f.frequency_hz)
                    kress = {}
                    for nodes in RESOLUTIONS:
                        tick = time.perf_counter()
                        kress[nodes] = np.asarray(entry['forward'](scene['curves'], observation, contrast=permittivity,
                                                                   resolution=nodes).prediction)
                        seconds[nodes].append(time.perf_counter()-tick)
                        if kress[nodes].shape != (NTX*NRX,):
                            raise ValueError(f'Unexpected prediction shape {kress[nodes].shape}.')
                    orders.append(order)
                    row = dict(convention=convention, scene=scene_name, frequency_ghz=ghz, series_order=order,
                               series_change=relative(low, reference),
                               kress_change_64_vs_256=relative(kress[64], kress[256]),
                               kress_change_128_vs_256=relative(kress[128], kress[256]),
                               agreement_kress128_vs_series=relative(kress[128], reference),
                               agreement_kress256_vs_series=relative(kress[256], reference),
                               coupling_effect=relative(isolated, reference))
                    agreement.append(row)
                    if convention == 'old_fit':                               # measured units
                        residual = dict(kress128=relative(factor*kress[128], measured), series=relative(factor*reference, measured))
                        saved = scene['saved'][index]
                    else:                                                     # unit-source units
                        residual = dict(kress128=relative(kress[128], measured/factor), series=relative(reference, measured/factor))
                        saved = None
                    residuals.append(dict(convention=convention, scene=scene_name, frequency_ghz=ghz,
                                          residual_kress128=residual['kress128'], residual_series=residual['series'],
                                          saved_legacy_residual=saved,
                                          difference_from_saved=None if saved is None else abs(residual['kress128']-saved)))
                    key = f'{convention}__{scene_name}__{int(ghz)}ghz'
                    saved_fields[key+'__kress128'], saved_fields[key+'__series'] = kress[128], reference
                    saved_fields[key+'__measured'], saved_fields[key+'__factor'] = measured, factor
                    say(f'{convention:15s} {scene_name:8s} {ghz:.0f} GHz  agreement {row["agreement_kress128_vs_series"]:.2e}'
                        f'  kress 128|256 {row["kress_change_128_vs_256"]:.2e}  series {row["series_change"]:.2e}'
                        f'  coupling {row["coupling_effect"]:.2e}  residual {residual["kress128"]:.4f}')

        def worst(key):
            return max(row[key] for row in agreement)
        checks['series_converged'] = dict(worst=worst('series_change'), threshold=THRESHOLDS['series_converged'],
                                          passes=bool(worst('series_change') <= THRESHOLDS['series_converged']))
        checks['kress_converged'] = dict(worst_128_vs_256=worst('kress_change_128_vs_256'),
                                         worst_64_vs_256=worst('kress_change_64_vs_256'),
                                         threshold=THRESHOLDS['kress_converged'],
                                         passes=bool(worst('kress_change_128_vs_256') <= THRESHOLDS['kress_converged']))
        checks['agreement'] = dict(worst=worst('agreement_kress128_vs_series'), threshold=THRESHOLDS['agreement'],
                                   cases=len(agreement), failing_cases=sum(
                                       row['agreement_kress128_vs_series'] > THRESHOLDS['agreement'] for row in agreement),
                                   passes=bool(worst('agreement_kress128_vs_series') <= THRESHOLDS['agreement']))
        coupling = [row['coupling_effect'] for row in agreement]
        checks['coupling_visible'] = dict(smallest=min(coupling), largest=max(coupling),
                                          threshold=THRESHOLDS['coupling_visible'],
                                          passes=bool(max(coupling) >= THRESHOLDS['coupling_visible']))
        legacy = [row['difference_from_saved'] for row in residuals if row['difference_from_saved'] is not None]
        checks['legacy_reproduced'] = dict(worst=max(legacy), values=len(legacy), threshold=THRESHOLDS['legacy_reproduced'],
                                           passes=bool(max(legacy) <= THRESHOLDS['legacy_reproduced']))
        summary['step_passes'] = bool(all(checks[name]['passes'] for name in
                                          ('row_map', 'series_converged', 'kress_converged', 'agreement')))
        summary['timings'] = dict(solver_calls=sum(len(v) for v in seconds.values()),
                                  solver_seconds_median={str(n): float(np.median(v)) for n, v in seconds.items()},
                                  solver_seconds_total=float(sum(sum(v) for v in seconds.values())),
                                  series_seconds_median=float(np.median(series_seconds)),
                                  series_orders=sorted(set(orders)))
        for name, rows_out in (('agreement.csv', agreement), ('residuals.csv', residuals)):
            with (output/name).open('w', newline='') as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows_out[0]))
                writer.writeheader()
                writer.writerows(rows_out)
        np.savez_compressed(output/'predictions.npz', mask=mask, **saved_fields)
        summary['status'] = 'completed'
        for name in ('row_map', 'series_converged', 'kress_converged', 'agreement', 'coupling_visible', 'legacy_reproduced'):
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
