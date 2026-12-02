"""Activity 38: make the observation files of every group from the seed, and the scoring-only truth.

Per geometry: the exact series field of all 16 transmitters in each group, the release's noise from
one draw shared by the groups, and transmitter 0's row. Two more inputs repeat the control rows: the
same row with the release's range (locked diagnostics) and the pixel solver's row with the same noise
(twin rows). The main set is made once, after the committed freeze. --throwaway makes the three
geometries of the test run from another seed.

Nothing is written until every scene of every group has been computed. If a draw finds no separated
scene in 1,000 tries, or a series does not converge, the script stops with no input file on disk: the
run stops there, and a new rule is frozen before any method sees a row.

    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/make_scenes.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true", help="the test run's three geometries, from the throwaway seed")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    if (run_root/"inputs").exists():
        raise SystemExit(f"{run_root/'inputs'} exists: a set of scenes is made once.")
    seed, per_count = SC.seed_and_count(args.throwaway)
    acq, ranges = SC.acquisition(), SC.control_ranges()
    pixel_solver = SC.pixel_solver(acq)
    scenes = SC.geometries(seed, per_count, ranges, acq["pixel_m"])
    inputs, truth_dir = run_root/"inputs", run_root/"truth_scoring_only"
    files = {group: {} for group in (*SC.GROUPS, *SC.VARIANTS)}
    observations, truths = [], []                                # written only after the last scene is computed

    def keep(group, sid, row, bounds, noise):
        observations.append((group, sid, row, bounds, noise))

    for scene in scenes:
        sid, draw = SC.scene_id(scene["geometry"]), SC.noise_draw(seed, scene["geometry"])
        scene["groups"] = {}
        for group, (shift, level) in SC.GROUPS.items():
            block, series = SC.clean_block(scene, shift, acq)
            row, added, std = SC.noisy_row(block, draw, level)
            noise = dict(kind="additive complex Gaussian, the release's definition", level=level, per_component_std=std,
                         scale="level * rms of the clean scattered field over all 32 receivers and 16 transmitters of the scene / sqrt(2)",
                         seed=[seed, SC.ACTIVITY, scene["geometry"], 1],
                         generator="numpy default_rng, standard_normal((2, 32, 16)), column 0 kept; one draw per geometry, shared by every group")
            keep(group, sid, row, SC.WIDE, noise)
            truth = SC.truth_map(scene, shift, acq)
            extra = {}
            if group == "control":
                keep("control_locked", sid, row, SC.LOCKED, noise)
                pixel_row = pixel_solver.predict(truth-acq["background_relative_permittivity"])[1][:, 0]
                keep("control_twin", sid, pixel_row+added, SC.WIDE,
                     dict(noise, note="the pixel solver's clean row of the same truth map, with the control row's noise array"))
                extra = dict(pixel_clean_tx0=pixel_row)
            truths.append((group, sid, dict(relative_permittivity=truth, clean_block=block, added_noise_tx0=added, **extra)))
            scene["groups"][group] = dict(series=series, noise_std=std, relative_permittivity=(np.array(scene["relative_permittivity"])+shift).tolist(),
                                          noise_over_clean_row=float(np.linalg.norm(added)/np.linalg.norm(block[:, 0])))
        print(sid, scene["discs"], "discs", "tries", scene["attempts"], "orders", [scene["groups"][g]["series"]["order"] for g in SC.GROUPS], flush=True)
    for group, sid, row, bounds, noise in observations:
        digest = SC.write_observation(inputs/group/f"{sid}.npz", sid, row, acq, bounds, noise)
        files[group][sid] = dict(file=f"{group}/{sid}.npz", sha256=digest, scattered_norm=float(np.linalg.norm(row)))
    for group, sid, arrays in truths:
        (truth_dir/group).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(truth_dir/group/f"{sid}.npz", **arrays)
    SC.write_json(truth_dir/"scenes.json", dict(schema="off-distribution-scenes/1", plan=SC.PLAN, seed=seed, per_count=per_count,
                                                ranges=dict(radius_m=list(ranges["radius_m"]), extent_m=ranges["extent_m"]),
                                                groups={g: dict(permittivity_shift=s, noise_level=n) for g, (s, n) in SC.GROUPS.items()},
                                                scenes=scenes))
    SC.write_json(inputs/"manifest.json", dict(schema=SC.SCHEMA, plan=SC.PLAN, seed=seed, geometries=len(scenes),
                                               bounds=dict(wide=list(SC.WIDE), control_locked=list(SC.LOCKED)), groups=files))
    print(f"{len(scenes)} geometries, {sum(len(v) for v in files.values())} input files in {inputs}")


if __name__ == "__main__":
    main()
