"""Why three reference rows missed the self-check in attempt 1 of Part A. Series only, no solver.

For the three failing directions it halves the step four times and prints how the
difference between successive estimates shrinks. A factor near 16 per halving means the
error of the one-step Richardson estimate is truncation in step^4, not rounding; a second
Richardson step then removes it (factor near 64 until rounding takes over).
"""
from region_cases import exact_field, geometry, layouts, load_spec, wavenumber

import argparse  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from check_directional_derivative import STEP_LENGTH_MM, STEP_LOG  # noqa: E402

FAILING = (('air_cavity', 10, 'host-wall: radius', dict(shape={0: (0., 0., 1.)}, material={})),
           ('air_cavity', 10, 'material plastic', dict(shape={}, material={'plastic': 1.})),
           ('separated_rods', 8, 'rod-0: radius', dict(shape={0: (0., 0., 1.)}, material={})))


def main(output):
    spec, tables = load_spec(), layouts()
    length, report = spec['length_unit_m'], []
    for name, ghz, label, direction in FAILING:
        scene = spec['scenes'][name]
        layout, k, materials = tables[scene['layout']], wavenumber(ghz), scene['truth_materials']
        centres, radii = geometry(scene, 'truth')

        def field(t):
            moved_c, moved_r, moved_m = centres.copy(), radii.copy(), dict(materials)
            for index, (dx, dy, dr) in direction['shape'].items():
                moved_c[index] += t*length*np.array([dx, dy])
                moved_r[index] += t*length*dr
            for material, weight in direction['material'].items():
                moved_m[material] = materials[material]*np.exp(t*weight)
            return exact_field(scene, moved_c, moved_r, moved_m, k, layout)

        step = STEP_LENGTH_MM*1e-3/length if direction['shape'] else STEP_LOG
        central = [(field(step/2**j)-field(-step/2**j))/(2*step/2**j) for j in range(6)]
        once = [(4*central[j+1]-central[j])/3 for j in range(5)]
        twice = [(16*once[j+1]-once[j])/15 for j in range(4)]
        scale = np.linalg.norm(twice[1])
        gap_once = [float(np.linalg.norm(once[j]-once[j+1])/scale) for j in range(4)]
        gap_twice = [float(np.linalg.norm(twice[j]-twice[j+1])/scale) for j in range(3)]
        report.append(dict(scene=name, frequency_ghz=ghz, direction=label, first_step=step,
                           one_richardson_step_gaps=gap_once, ratios_once=[gap_once[j]/gap_once[j+1] for j in range(3)],
                           two_richardson_steps_gaps=gap_twice, ratios_twice=[gap_twice[j]/gap_twice[j+1] for j in range(2)],
                           attempt_1_self_check=gap_once[0], attempt_2_self_check=float(np.linalg.norm(once[1]-twice[0])/scale)))
        print(f'{name:15s} {ghz:2d} GHz  {label:20s} one step: ' + ' '.join(f'{g:.1e}' for g in gap_once)
              + '  ratios ' + ' '.join(f'{r:.1f}' for r in report[-1]['ratios_once'])
              + ' | two steps: ' + ' '.join(f'{g:.1e}' for g in gap_twice))
    output.mkdir(parents=True, exist_ok=True)
    (output/'reference_diagnosis.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args().output)
