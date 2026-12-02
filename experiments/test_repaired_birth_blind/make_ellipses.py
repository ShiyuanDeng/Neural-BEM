"""Activity 44: the ellipse rows. Separated ellipses on the release's acquisition, made with the finer pixel solver.

One set of 72 geometries, 24 each with one, two and three ellipses, reused in the set's two groups: the
control, and every body's permittivity raised by 1.0. Per body, in this order, from
default_rng([seed, 44, geometry]): the equivalent radius (the discs' range, so the areas are the discs'),
the axis ratio (1.5 to 2.0), the angle of the long axis, the centre x and then y (so that the body's
bounding box stays inside the discs' extent), the permittivity (1.001 to 1.5). Every two bodies are at
least two pixels apart, edge to edge; a scene that breaks this is drawn again whole.

The clean field of all 16 transmitters comes from fine_solver.block at the validated grid; the noise is
the release's rule, one draw per geometry from default_rng([seed, 44, geometry, 1]), shared by both
groups. The input files are written by activity 38's write_observation, unchanged, so they have the
fields and the data set label of the disc rows and name neither their set nor their group. The truth map
follows the discs' rule: a node of the 64 x 64 grid takes the permittivity of the body it lies in.

Nothing is written until every scene of both groups has been computed. If a draw finds no separated scene
in 1,000 tries, or a solve does not converge, the script stops with no input file on disk.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/make_ellipses.py [--throwaway] [--workers N]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import argparse
import os
from concurrent.futures import ProcessPoolExecutor

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_repaired_birth_blind import pipeline as P  # noqa: E402

SC = P.configure("ellipses")
from experiments.test_repaired_birth_blind import ellipses as EL  # noqa: E402
from experiments.test_repaired_birth_blind import fine_solver as FS  # noqa: E402

if (EL.PERMITTIVITY, EL.MIN_GAP_PIXELS, EL.TRIES, EL.COUNTS, EL.STREAM) != (SC.PERMITTIVITY, SC.MIN_GAP_PIXELS, SC.TRIES, SC.COUNTS, P.ELLIPSE_STREAM):
    raise SystemExit("The ellipse draw's constants are not the discs'.")

def _solve(job):
    scene, shift, factor = job
    return FS.block(EL.bodies(scene), np.asarray(scene["relative_permittivity"])+shift, factor)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true", help="the test run's three geometries, from the throwaway seed")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    freeze = SC.require_freeze(run_root)
    if (run_root/"inputs").exists():
        raise SystemExit(f"{run_root/'inputs'} exists: a set of scenes is made once.")
    factor = FS.chosen_factor()
    if freeze is not None and freeze["ellipses"]["forward"]["validation_sha256"] != SC.file_sha(FS.VALIDATION):
        raise SystemExit("The validation of the finer solver changed since the freeze.")
    seed, per_count = SC.seed_and_count(args.throwaway)
    acq, ranges = SC.acquisition(), SC.control_ranges()
    scenes = EL.geometries(seed, per_count, ranges, acq["pixel_m"])
    keys = [(scene, group) for scene in scenes for group in SC.GROUPS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:    # a solve that does not converge raises, and nothing is written
        solved = list(pool.map(_solve, [(scene, SC.GROUPS[group][0], factor) for scene, group in keys]))
    inputs, truth_dir = run_root/"inputs", run_root/"truth_scoring_only"
    files, observations, truths = {group: {} for group in SC.GROUPS}, [], []
    for (scene, group), (block, steps) in zip(keys, solved):
        sid, (shift, level) = SC.scene_id(scene["geometry"]), SC.GROUPS[group]
        row, added, std = SC.noisy_row(block, EL.noise_draw(seed, scene["geometry"]), level)
        noise = dict(kind="additive complex Gaussian, the release's definition", level=level, per_component_std=std,
                     scale="level * rms of the clean scattered field over all 32 receivers and 16 transmitters of the scene / sqrt(2)",
                     seed=[seed, P.ELLIPSE_STREAM, scene["geometry"], 1],
                     generator="numpy default_rng, standard_normal((2, 32, 16)), column 0 kept; one draw per geometry, shared by every group")
        observations.append((group, sid, row, noise))
        truths.append((group, sid, dict(relative_permittivity=EL.truth_map(scene, shift, acq), clean_block=block, added_noise_tx0=added)))
        scene.setdefault("groups", {})[group] = dict(forward_steps=max(steps), noise_std=std,
                                                     relative_permittivity=(np.array(scene["relative_permittivity"])+shift).tolist(),
                                                     noise_over_clean_row=float(np.linalg.norm(added)/np.linalg.norm(block[:, 0])))
    for scene in scenes:
        print(SC.scene_id(scene["geometry"]), scene["discs"], "ellipses", "tries", scene["attempts"], "steps", [scene["groups"][g]["forward_steps"] for g in SC.GROUPS], flush=True)
    for group, sid, row, noise in observations:
        digest = SC.write_observation(inputs/group/f"{sid}.npz", sid, row, acq, SC.WIDE, noise)
        files[group][sid] = dict(file=f"{group}/{sid}.npz", sha256=digest, scattered_norm=float(np.linalg.norm(row)))
    for group, sid, arrays in truths:
        (truth_dir/group).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(truth_dir/group/f"{sid}.npz", **arrays)
    SC.write_json(truth_dir/"scenes.json", dict(
        schema="ellipse-scenes/1", plan=SC.PLAN, seed=seed, per_count=per_count, stream=P.ELLIPSE_STREAM,
        ranges=dict(radius_m=list(ranges["radius_m"]), extent_m=ranges["extent_m"], axis_ratio=list(EL.RATIO)),
        groups={g: dict(permittivity_shift=s, noise_level=n) for g, (s, n) in SC.GROUPS.items()},
        forward=dict(solver="fine_solver.block: the release's kind of volume solve on a finer grid", factor=factor, cells=64*factor,
                     sub_points_per_cell=FS.SUB, forward_limit=SC.GMRES, validation_sha256=SC.file_sha(FS.VALIDATION)),
        scenes=scenes))
    SC.write_json(inputs/"manifest.json", dict(schema=SC.SCHEMA, plan=SC.PLAN, seed=seed, set="ellipses", geometries=len(scenes),
                                               bounds=dict(wide=list(SC.WIDE)), groups=files))
    print(f"{len(scenes)} geometries, {sum(len(v) for v in files.values())} input files in {inputs}")


if __name__ == "__main__":
    main()
