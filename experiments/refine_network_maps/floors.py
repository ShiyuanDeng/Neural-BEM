"""Activity 36, step 0: what a piecewise scene can reach, from the truth alone. No fit, no map is drawn.

For each open scene: how many distinct values the truth holds, and the lowest image error of a piecewise-constant
stand-in with perfect shapes: one material per connected object, two nested materials, and (CYLINDER) the truth with
the solver's 2.6-pixel gap along every shared edge. Rules:
docs/iterations/recover_multiple_interfaces/36_refine_network_maps_with_the_boundary_fit/plan.md.
"""
import csv
import json

import numpy as np
from scipy import ndimage

from experiments.diagnose_cylinder_misses import diagnose as D
from experiments.rescore_blind_tests import rescore as S          # also puts the ring helpers on the path

RUN = D.RESULTS/"2026-12-02_refine_network_maps"
GAP_PIXELS, GATE, LEVELS = 2.6, .05, 24


def levels(truth):
    """Candidate bounding levels: every distinct value of a piecewise truth, or evenly spaced quantiles of a graded one."""
    values = np.unique(truth[truth > 1.])
    return values if len(values) <= LEVELS else np.quantile(values, np.linspace(0, 1, LEVELS, endpoint=False))


def pieces(mask, truth, image):
    """Give each connected piece of `mask` its own mean."""
    labels, count = ndimage.label(mask)
    for k in range(1, count+1):
        image[labels == k] = truth[labels == k].mean()


def one_material(truth):
    best = np.inf
    for level in levels(truth):
        image = np.ones_like(truth)
        pieces(truth >= level, truth, image)
        best = min(best, D.image_error(image, truth))
    return float(best)


def two_materials(truth):
    best, candidates = np.inf, levels(truth)
    for i, low in enumerate(candidates):
        for high in candidates[i+1:]:
            image = np.ones_like(truth)
            pieces((truth >= low) & (truth < high), truth, image)
            pieces(truth >= high, truth, image)
            best = min(best, D.image_error(image, truth))
    return float(min(best, one_material(truth)))


def gap(truth):
    """The truth with the solver's gap carved along every edge that two cylinders share."""
    found, carve = D.cylinders(truth), np.zeros(truth.shape, bool)
    for i, cylinder in enumerate(found):
        others = np.zeros(truth.shape, bool)
        for j, other in enumerate(found):
            if j != i:
                others |= other["mask"]
        if others.any():
            carve |= cylinder["mask"] & (ndimage.distance_transform_edt(~others) <= GAP_PIXELS/2)
    image = truth.copy()
    image[carve] = 1.
    return float(D.image_error(image, truth))


def main():
    import neutral_inputs as N
    import ring_diagnostic as RD
    rows = []
    # CYLINDER: the 64 open scenes
    with (D.RUN/"per_row.csv").open() as handle:
        saved = [r for r in csv.DictReader(handle) if r["condition"] == "clean"]
    with (D.RESULTS/"2026-12-02_revise_the_cylinder_search/per_row.csv").open() as handle:
        group = {r["case"]: r["group"] for r in csv.DictReader(handle)}
    data = N.load_archive()["data"]                                # truth of the 64 open scenes only
    for r in saved:
        truth = np.asarray(data["epsilon_gt"][int(r["case"][1:])], float)
        rows.append(dict(data="cylinder", scene=r["case"], group=group[r["case"]], object="scene", distinct_values=len(np.unique(truth[truth > 1.])),
                         one_material=one_material(truth), two_materials=two_materials(truth), gap=gap(truth),
                         network_image_error=float(r["april_image_error"])))
    del data
    # MNIST: the 20 open zeros of activity 29, ring and filled copy
    with (S.RUN/"per_row.csv").open() as handle:
        learned = [r for r in csv.DictReader(handle) if r["cohort"] == "a29" and r["arm"] == "learned" and float(r["noise_level"]) == 0]
    archive = S.RR.load_archive()                                  # hash-checked; the open scenes of activity 29 only
    for r in learned:
        truth = np.asarray(archive["data"]["epsilon_gt"][int(r["scene"])], float)
        target = truth if r["object"] == "ring" else RD.fill_hole(truth)[0]
        rows.append(dict(data="mnist", scene=r["scene"], group=r["object"], object=r["object"], distinct_values=len(np.unique(target[target > 1.])),
                         one_material=one_material(target), two_materials=two_materials(target), gap=None, network_image_error=float(r["image_error"])))
    del archive
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN/"floors.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    mean = lambda values: float(np.mean(values))  # noqa: E731
    summary = dict(schema="piecewise-floors/1", gate=f"the lowest floor is at least {GATE} below the network's mean image error", sets={})
    for name, keep in (("cylinder, all 64 scenes", lambda r: r["data"] == "cylinder"),
                       ("cylinder, several touching", lambda r: r["data"] == "cylinder" and r["group"] == "several, some touching"),
                       ("mnist, rings", lambda r: r["data"] == "mnist" and r["object"] == "ring"),
                       ("mnist, filled copies", lambda r: r["data"] == "mnist" and r["object"] == "copy")):
        part = [r for r in rows if keep(r)]
        floors = dict(one_material=mean([r["one_material"] for r in part]), two_materials=mean([r["two_materials"] for r in part]))
        if part[0]["gap"] is not None:
            floors["gap"] = mean([r["gap"] for r in part])
        network = mean([r["network_image_error"] for r in part])
        held = {k: v for k, v in floors.items() if k != "two_materials" or not name.startswith("cylinder")}
        summary["sets"][name] = dict(scenes=len(part), distinct_values_median=float(np.median([r["distinct_values"] for r in part])),
                                     distinct_values_range=[int(min(r["distinct_values"] for r in part)), int(max(r["distinct_values"] for r in part))],
                                     floors=floors, network_mean_image_error=network, lowest_floor=min(held.values()),
                                     passes_gate=bool(min(held.values()) <= network-GATE))
    (RUN/"floors.json").write_text(json.dumps(summary, indent=1)+"\n")
    for name, b in summary["sets"].items():
        print(f"{name:28s} scenes {b['scenes']:2d} distinct values median {b['distinct_values_median']:.0f} range {b['distinct_values_range']} | floors "
              + ", ".join(f"{k} {v:.3f}" for k, v in b["floors"].items()) + f" | network {b['network_mean_image_error']:.3f} | gate {'passes' if b['passes_gate'] else 'FAILS'}")


if __name__ == "__main__":
    main()
