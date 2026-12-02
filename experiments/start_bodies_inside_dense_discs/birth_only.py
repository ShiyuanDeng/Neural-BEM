"""Activity 42: how much of a scene the three-size exact birth solves by itself, before any fit. No fit.

For every row: the first body the exact_sizes rule would place, drawn as a map and scored against the truth.
Every scene here is exact circles and the rule scans exact circles, so on a one-disc row this birth alone
can be close to the answer. This measures that match; it reads the truth and is never a method.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/start_bodies_inside_dense_discs/birth_only.py [--rows check]
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import argparse
import os
from concurrent.futures import ProcessPoolExecutor

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.start_bodies_inside_dense_discs import births as B  # noqa: E402
from experiments.start_bodies_inside_dense_discs import rows as R  # noqa: E402

SC = R.SC


def one(job):
    from bem_inverse import single_view as SV
    from experiments.test_off_distribution_cylinders.score import score_map
    which, group, sid = job
    obs, bounds, background, x, y, material_bounds = R.observation(which, group, sid)
    train, _ = R.fitting_rows(obs)
    grid, wavelength, radius = R.birth_grid(obs, bounds)
    scene, record = B.propose("exact_sizes", None, train, None, grid, bounds, wavelength, radius, background, material_bounds)
    image = np.asarray(SV.rasterize_scene(scene, x, y, background), float)
    return group, R.scenes(which)[sid]["discs"], score_map(image, R.truth(which, group, sid))["image_error"], record.get("predicted_fractional_loss_decrease", 0.)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", choices=tuple(R.SETS), default="development")
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=6) as pool:
        found = list(pool.map(one, [(args.rows, g, s) for g, s in R.every_row(args.rows)], chunksize=4))
    out = dict(schema="birth-only/1", plan=R.PLAN, rows=args.rows,
               note="image error of the first body the exact_sizes rule would place, before any fit; the share of the row's energy it explains beside it",
               by_group={g: {str(c): dict(image_error=float(np.mean([e for a, d, e, _ in found if a == g and d == c])),
                                          explained=float(np.mean([s for a, d, _, s in found if a == g and d == c]))) for c in (1, 2, 3)} for g in R.GROUPS})
    SC.write_json(R.RUN/"birth"/args.rows/"birth_only.json", out)
    for group, block in out["by_group"].items():
        print(group, {c: (round(v["image_error"], 3), round(v["explained"], 3)) for c, v in block.items()})


if __name__ == "__main__":
    main()
