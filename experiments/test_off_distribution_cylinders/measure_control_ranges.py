"""Activity 38, step 0: the control group's radius range and extent, measured on the 64 open release scenes.

No fit, no network, no forward solve, and no scene of this activity exists yet. It reads the truth of
the 64 open CYLINDER scenes through the committed hash-checked loader, as activity 34 did, and nothing
of any other scene. It also saves the release's acquisition (grid, receivers, transmitters, strength),
which belongs to no scene, so that the new scenes sit on the release's own arrays.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_off_distribution_cylinders/measure_control_ranges.py
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import sys

import numpy as np
from scipy import ndimage

from experiments.diagnose_cylinder_misses.diagnose import cylinders, sets
from experiments.test_off_distribution_cylinders import scenes as SC

PERCENTILES = (0, 5, 25, 50, 75, 95, 100)
EXTENT_CAP_M = 1.0


def isolated(truth, x, y, pixel):
    """Each true cylinder that touches no other: equivalent radius, centre and reach, in metres.

    Two cylinders touch when their pixels are 8-neighbours, the rule of activity 34."""
    found = cylinders(truth)
    grown = [ndimage.binary_dilation(c["mask"], structure=np.ones((3, 3), bool)) for c in found]
    out = []
    for i, c in enumerate(found):
        if any((grown[i] & other["mask"]).any() for j, other in enumerate(found) if j != i):
            continue
        rows, columns = np.nonzero(c["mask"])
        radius = float(np.sqrt(c["mask"].sum()*pixel**2/np.pi))
        cx, cy = float(x[columns].mean()), float(y[rows].mean())
        out.append(dict(radius_m=radius, centre_m=[cx, cy], reach_m=max(abs(cx), abs(cy))+radius,
                        pixels=int(c["mask"].sum()), value=c["value"]))
    return out, len(found)


def main():
    import neutral_inputs as N
    groups, cohort = sets()
    index = {case: int(case[1:]) for g in groups.values() for case in g["cases"]}
    if set(cohort["final"]["reserve"]) & set(index.values()) or len(index) != 64:
        raise SystemExit("The open cases are not 64 scenes outside the reserve.")
    archive = N.load_archive()                                      # hash-checked; truth is read for the 64 open scenes only
    data, shared = archive["data"], N.acquisition(archive)
    truths = {case: np.asarray(data["epsilon_gt"][i], float) for case, i in sorted(index.items())}
    all_sources = np.asarray(data["xy_t"], float)
    del data, archive
    x, y = shared["grid_x_m"], shared["grid_y_m"]
    pixel = float(x[1]-x[0])
    if all_sources.shape != (16, 2) or not np.array_equal(all_sources[[0]], shared["sources_m"]):
        raise SystemExit("Expected 16 transmitters with transmitter 0 first.")
    SC.write_json(SC.RUN/"acquisition.json", dict(
        source="experiments/reconstruct_single_view/neutral_inputs.py: acquisition() of the hash-checked archive; no scene is read",
        archive_sha256=N.ARCHIVE_SHA256, all_sources_m=all_sources.tolist(), receivers_m=shared["receivers_m"].tolist(),
        grid_x_m=x.tolist(), grid_y_m=y.tolist(), sampling_box_m=shared["sampling_box_m"].tolist(),
        wavenumber_per_m=float(shared["wavenumber_per_m"]), frequency_hz=float(shared["frequency_hz"]),
        wave_speed_m_per_s=float(shared["wave_speed_m_per_s"]),
        incident_strength=[complex(shared["incident_strength"]).real, complex(shared["incident_strength"]).imag],
        background_relative_permittivity=float(shared["background_relative_permittivity"])))

    kept, total, per_scene = [], 0, {}
    for case, truth in truths.items():
        mine, count = isolated(truth, x, y, pixel)
        kept += mine
        total += count
        per_scene[case] = dict(true_cylinders=count, isolated=len(mine))
    radii, reach = np.array([c["radius_m"] for c in kept]), np.array([c["reach_m"] for c in kept])
    low, high = (round(float(np.percentile(radii, p)), 2) for p in (5, 95))
    extent = min(EXTENT_CAP_M, round(float(np.percentile(reach, 95)), 2))
    record = dict(
        schema="control-ranges/1", plan=SC.PLAN,
        rule=dict(cylinders="connected regions of one material value (diagnose.cylinders), in the 64 open scenes, that touch no other cylinder (8-neighbours)",
                  radius="radius of the circle with the cylinder's pixel area; range = 5th to 95th percentile, rounded to 0.01 m",
                  extent="95th percentile of max(|x|, |y|) of the centre plus the radius, rounded to 0.01 m, capped at 1.0 m"),
        scenes_read=len(truths), reserve_read=False, cylinders_in_those_scenes=total, isolated_cylinders=len(kept),
        radius_range_m=[low, high], extent_m=extent, pixel_m=pixel,
        radius_percentiles_m={str(p): float(np.percentile(radii, p)) for p in PERCENTILES},
        reach_percentiles_m={str(p): float(np.percentile(reach, p)) for p in PERCENTILES},
        isolated_by_scene=per_scene)
    if not (0 < low < high and high < extent <= EXTENT_CAP_M):
        raise SystemExit(f"The measured ranges do not make a scene rule: {record['radius_range_m']}, {extent}.")
    SC.write_json(SC.RUN/"control_ranges.json", record)
    print(f"scenes {len(truths)}; cylinders {total}; isolated {len(kept)}")
    print("radius percentiles (m):", {p: round(v, 3) for p, v in record["radius_percentiles_m"].items()})
    print("reach percentiles (m):", {p: round(v, 3) for p, v in record["reach_percentiles_m"].items()})
    print(f"control: radius {low} to {high} m, extent {extent} m; pixel {pixel:.5f} m")


if __name__ == "__main__":
    sys.exit(main())
