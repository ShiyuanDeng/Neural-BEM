"""Part B: one prescribed-topology fit of a known scene from one centred start, and its score.

Data are the exact series on the masked rows, without noise. The fit is the public
``fit_regions`` with its own schedule. Truth is read only here, to make the data and to score.
Scenes, starts, bands and verdict limits are fixed in
docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/plan_independent_checks.md.
"""
from region_cases import (acquisition, exact_field, geometry, layouts, load_spec, peak_memory_gib, provenance, public_entry,
                          region_scene, repository_state, wavenumber)

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

PLAN = 'docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/plan_independent_checks.md'
RESOLUTION = 128
VERDICT = dict(loss_reduction=100., boundary_mm=1.0, material_relative=0.05)


def curve_points_m(coefficients, length, count=720):
    """Points of a stored Fourier curve in metres; coefficients run from mode -B to +B."""
    coefficients = np.asarray(coefficients, complex)
    band = (len(coefficients)-1)//2
    modes = np.arange(-band, band+1)
    angle = 2*np.pi*np.arange(count)/count
    return (coefficients[None, :]*np.exp(1j*modes[None, :]*angle[:, None])).sum(axis=1)*length, band


def describe(scene_object, scene, length):
    """Per interface: centre, radius, other modes and distance to the true circle, in mm."""
    truth_centres, truth_radii = geometry(scene, 'truth')
    out = []
    for interface, centre, radius in zip(scene_object.interfaces, truth_centres, truth_radii):
        coefficients = np.asarray(interface.curve.coefficients, complex)
        points, band = curve_points_m(coefficients, length)
        fitted_centre, fitted_radius = coefficients[band]*length, abs(coefficients[band+1])*length
        others = np.delete(coefficients, [band, band+1])
        distance = np.abs(np.abs(points-complex(*centre))-radius)
        out.append(dict(id=interface.id, band=int(band),
                        centre_mm=[fitted_centre.real*1e3, fitted_centre.imag*1e3], radius_mm=fitted_radius*1e3,
                        true_centre_mm=(centre*1e3).tolist(), true_radius_mm=radius*1e3,
                        centre_error_mm=float(abs(fitted_centre-complex(*centre))*1e3),
                        radius_error_mm=float(abs(fitted_radius-radius)*1e3),
                        largest_other_mode_mm=float(np.abs(others).max()*length*1e3) if len(others) else 0.,
                        largest_distance_to_truth_mm=float(distance.max()*1e3)))
    return out


def run(name, output):
    output.mkdir(parents=True, exist_ok=True)
    log = (output/'run.log').open('w')

    def say(*parts):
        line = ' '.join(str(p) for p in parts)
        print(line, flush=True)
        log.write(line+'\n')
        log.flush()

    started = time.perf_counter()
    spec = load_spec()
    scene, length = spec['scenes'][name], spec['length_unit_m']
    score = dict(activity='recover_multiple_interfaces/04_fit_supplied_topology, part B', plan=PLAN, scene=name,
                 status='started', provenance=provenance(), state=repository_state(), verdict_limits=VERDICT,
                 settings=dict(resolution=RESOLUTION, frequencies_ghz=scene['fit_frequencies_ghz'], layout=scene['layout'],
                               free_materials=scene['free_materials'], data='exact series on the masked rows, no noise',
                               update_modes={i['id']: i['band'] for i in scene['interfaces']},
                               start={i['id']: i['start'] for i in scene['interfaces']},
                               start_materials=scene['start_materials'], length_unit_m=length, box_mm=spec['box_mm'],
                               fit_defaults='max_iterations=22 per stage, max_work=13412, no wall limit'))
    try:
        entry, layout = public_entry(), layouts()[scene['layout']]
        fit_regions = entry['bem_inverse'].fit_regions
        truth_centres, truth_radii = geometry(scene, 'truth')
        start_centres, start_radii = geometry(scene, 'start')
        measured = acquisition(entry, layout, length)
        observations = tuple(
            entry['Observation'](wavenumber(ghz)*length, measured,
                                 exact_field(scene, truth_centres, truth_radii, scene['truth_materials'], wavenumber(ghz), layout),
                                 ghz*1e9) for ghz in scene['fit_frequencies_ghz'])
        start = region_scene(entry, scene, start_centres, start_radii, scene['start_materials'], length)
        truth = region_scene(entry, scene, truth_centres, truth_radii, scene['truth_materials'], length)

        def residuals(scene_object):
            """Relative residual per frequency through the public forward entry, on the full catalog."""
            return [float(np.linalg.norm(np.asarray(entry['forward'](scene_object, o, contrast=None, resolution=RESOLUTION).prediction)
                                         - o.scattered)/np.linalg.norm(o.scattered)) for o in observations]

        box = np.array(spec['box_mm'])*1e-3
        tick = time.perf_counter()
        result = fit_regions(initial=start, observations=observations, free_interfaces=None,
                             free_materials=tuple(scene['free_materials']),
                             update_modes={i['id']: i['band'] for i in scene['interfaces']}, resolution=RESOLUTION,
                             length_unit_m=length, origin_m=0j, bounds_m=(tuple(box[0]), tuple(box[1])),
                             execution=entry['Execution'](device='cpu'), output=output/'fit')
        fit_seconds = time.perf_counter()-tick
        final = result.scene
        start_residuals, final_residuals, truth_residuals = residuals(start), residuals(final), residuals(truth)
        start_loss, final_loss = float(np.sum(np.square(start_residuals))), float(np.sum(np.square(final_residuals)))
        boundaries = describe(final, scene, length)
        starts = describe(start, scene, length)
        materials = {m: dict(fitted=float(final.materials[m]), truth=scene['truth_materials'][m], start=scene['start_materials'][m],
                             relative_error=float(abs(final.materials[m]-scene['truth_materials'][m])/scene['truth_materials'][m]))
                     for m in scene['free_materials']}
        trials = list(result.trials)
        statuses = [row.get('status') for row in trials]
        verdict = dict(loss_falls=bool(final_loss > 0 and start_loss/final_loss >= VERDICT['loss_reduction']),
                       boundaries_recovered={b['id']: bool(b['largest_distance_to_truth_mm'] <= VERDICT['boundary_mm'])
                                             for b in boundaries},
                       materials_recovered={m: bool(v['relative_error'] <= VERDICT['material_relative'])
                                            for m, v in materials.items()})
        verdict['scene_recovered'] = bool(verdict['loss_falls'] and all(verdict['boundaries_recovered'].values())
                                          and all(verdict['materials_recovered'].values()))
        score.update(fit=dict(stop_reason=result.stop_reason, detail=result.detail, seconds=fit_seconds, work=result.work,
                              stages=result.stages, accepted_rows=len(result.accepted), trials=len(trials),
                              trials_accepted=statuses.count('accepted'), trials_rejected=statuses.count('rejected'),
                              rejection_reasons=sorted({str(row.get('reason')) for row in trials if row.get('status') == 'rejected'})),
                     loss=dict(start=start_loss, final=final_loss, reduction=start_loss/final_loss if final_loss > 0 else None,
                               start_relative_residuals=start_residuals, final_relative_residuals=final_residuals,
                               truth_scene_relative_residuals=truth_residuals),
                     boundaries=boundaries, start_boundaries=starts, materials=materials, verdict=verdict,
                     final_scene=final.to_record(), status='completed')
        with (output/'trials.csv').open('w', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['index', 'stage', 'iteration', 'status', 'reason', 'damping', 'step_length',
                             'relative_residuals', 'materials'])
            for index, row in enumerate(trials):
                writer.writerow([index, row.get('stage'), row.get('iteration'), row.get('status'), row.get('reason'),
                                 row.get('damping'), row.get('step_length'),
                                 json.dumps(row.get('relative_residuals')),
                                 json.dumps((row.get('scene') or {}).get('materials'))])
        say(f'{name}: stop {result.stop_reason}; {statuses.count("accepted")} accepted, {statuses.count("rejected")} rejected; '
            f'{fit_seconds:.0f} s')
        say('loss start', f'{start_loss:.3e}', 'final', f'{final_loss:.3e}', 'reduction',
            f'{start_loss/final_loss:.3e}' if final_loss > 0 else 'inf')
        say('residuals start', ' '.join(f'{v:.3e}' for v in start_residuals))
        say('residuals final', ' '.join(f'{v:.3e}' for v in final_residuals))
        for before, after in zip(starts, boundaries):
            say(f'{after["id"]:12s} centre error {before["centre_error_mm"]:.3f} -> {after["centre_error_mm"]:.4f} mm, '
                f'radius error {before["radius_error_mm"]:.3f} -> {after["radius_error_mm"]:.4f} mm, '
                f'largest distance {after["largest_distance_to_truth_mm"]:.4f} mm')
        for material, value in materials.items():
            say(f'{material:8s} {value["start"]} -> {value["fitted"]:.6f} (truth {value["truth"]}), relative error {value["relative_error"]:.2e}')
        say('SCENE RECOVERED' if verdict['scene_recovered'] else 'SCENE NOT RECOVERED', json.dumps(verdict))
        return 0
    except Exception as error:   # a failed fit is still a recorded attempt
        score['status'] = 'failed'
        score['error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        say('RUN FAILED:', type(error).__name__, error)
        return 1
    finally:
        score['elapsed_seconds'] = time.perf_counter()-started
        score['peak_memory_gib'] = peak_memory_gib()
        (output/'score.json').write_text(json.dumps(score, indent=2, default=str)+'\n')
        log.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene', required=True, choices=('separated_rods', 'offset_core', 'air_cavity'))
    parser.add_argument('--output', type=Path, required=True)
    arguments = parser.parse_args()
    sys.exit(run(arguments.scene, arguments.output))
