"""Activity 38: the worst cases the draw allows, run before the freeze. Hand-made scenes; none is a test scene.

Series: the generator's own loop (scenes.clean_block) on discs at the largest and smallest radius, two
pixels apart, at permittivity 1.5 and 3.5: two 0.39 m discs, a 0.16 m and a 0.39 m disc, and tight
clusters of three. It must converge below the order the double range allows.
Pixel solver: the step limit of this activity (scenes.GMRES) on the truth maps of those scenes, on one
0.39 m disc at contrast 4.0, BIM's limit, and on three 0.39 m discs at the wide bound's top, 5.0.
BIM itself is run on the series rows of three of them by run_bim.py --files; this script only writes
those rows, with the wide bound and no noise.

    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/check_worst_cases.py
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

FOLDER = SC.RUN/"worst_cases"
LARGE, SMALL = 0.39, 0.16                      # step 0's radius range


def cases(pixel):
    """name -> (centres, radii): every pair exactly two pixels apart, edge to edge."""
    gap = SC.MIN_GAP_PIXELS*pixel

    def ring(radius):                           # three equal discs, each two pixels from the other two
        reach = (2*radius+gap)/np.sqrt(3)
        return [[reach*np.cos(a), reach*np.sin(a)] for a in np.pi/2+2*np.pi*np.arange(3)/3], [radius]*3
    return {"two_large": ([[-(LARGE+gap/2), 0.1], [LARGE+gap/2, 0.1]], [LARGE, LARGE]),
            "small_and_large": ([[-(LARGE+gap/2), 0.1], [SMALL+gap/2, 0.1]], [LARGE, SMALL]),
            "three_large": ring(LARGE), "three_small": ring(SMALL)}


def main():
    acq = SC.acquisition()
    solver = SC.pixel_solver(acq)
    record = dict(schema="worst-cases/1", plan=SC.PLAN, note="hand-made scenes at the limits of the draw; none is a test scene",
                  radii_m=[SMALL, LARGE], smallest_gap_m=SC.MIN_GAP_PIXELS*acq["pixel_m"], forward_limit=SC.GMRES,
                  series_rule=dict(order_step=SC.ORDER_STEP, field_change=SC.FIELD_CHANGE, interface_jump=SC.INTERFACE_JUMP), series={}, pixel_solver={})

    def steps(name, image):
        before = len(solver.iterations)
        try:
            solver.predict(image-1.)
            record["pixel_solver"][name] = dict(steps=solver.iterations[-1], converged=True)
        except RuntimeError:
            record["pixel_solver"][name] = dict(steps=solver.iterations[before] if len(solver.iterations) > before else None, converged=False)
        print("pixel solver", name, record["pixel_solver"][name], flush=True)

    for name, (centres, radii) in cases(acq["pixel_m"]).items():
        for permittivity in (1.5, 3.5):
            scene = dict(geometry=name, centres_m=centres, radii_m=radii, relative_permittivity=[permittivity]*len(radii), discs=len(radii))
            key = f"{name}_at_{permittivity}"
            try:
                block, info = SC.clean_block(scene, 0.0, acq)
                record["series"][key] = dict(converged=True, **info)
            except RuntimeError as error:
                record["series"][key] = dict(converged=False, error=str(error), finite_order=SC.finite_order(acq["wavenumber_per_m"], centres, radii))
                print("series", key, record["series"][key], flush=True)
                continue
            print("series", key, record["series"][key], flush=True)
            steps(key, SC.truth_map(scene, 0.0, acq))
            if permittivity == 3.5 and name in ("two_large", "three_large"):
                SC.write_observation(FOLDER/"inputs"/f"{key}.npz", key, block[:, 0], acq, SC.WIDE, dict(kind="none", level=0.0))
    one = dict(geometry="one_large", centres_m=[[0.2, -0.1]], radii_m=[LARGE], relative_permittivity=[5.0], discs=1)
    steps("one_large_at_contrast_4.0", SC.truth_map(one, 0.0, acq))
    block, _ = SC.clean_block(one, 0.0, acq)
    SC.write_observation(FOLDER/"inputs"/"one_large_at_5.0.npz", "one_large_at_5.0", block[:, 0], acq, SC.WIDE, dict(kind="none", level=0.0))
    centres, radii = cases(acq["pixel_m"])["three_large"]
    steps("three_large_at_5.0", SC.truth_map(dict(centres_m=centres, radii_m=radii, relative_permittivity=[5.0]*3), 0.0, acq))
    SC.write_json(FOLDER/"worst_cases.json", record)
    series_ok = all(v["converged"] for v in record["series"].values())
    print("series:", "all converged" if series_ok else "A CASE FAILED", "| largest order", max(v.get("order", 0) for v in record["series"].values()),
          "| pixel solver: largest steps", max(v["steps"] or 0 for v in record["pixel_solver"].values()),
          "| not converged:", [k for k, v in record["pixel_solver"].items() if not v["converged"]])


if __name__ == "__main__":
    main()
