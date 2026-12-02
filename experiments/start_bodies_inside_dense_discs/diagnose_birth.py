"""Activity 42, step 1: where the first body would be born, against the true discs, and why. No fit.

Per row, on the 24 fitting receivers, as the fit computes its first birth:
  committed       the committed first-Born score's best site and material start;
  on clean data   the same score on the clean row: is the noise the cause?
  on Born data    the same score on the first-Born field of the true scene: is the first-Born model the cause?
  each rule       the site and material of bounded_disc, exact_disc and exact_sizes, and whether any of the
                  committed score's three best separated sites is inside a true disc.
For each site: inside a true disc or not, the distance to the nearest disc's edge, and the offset from that
disc's centre along the line from the transmitter (positive: farther from it) and across it.
It reads the truth, so it is a diagnosis and never a method.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/start_bodies_inside_dense_discs/diagnose_birth.py [--rows check] [--workers 6]
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import argparse
import csv
import os
from concurrent.futures import ProcessPoolExecutor

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.start_bodies_inside_dense_discs import births as B  # noqa: E402
from experiments.start_bodies_inside_dense_discs import rows as R  # noqa: E402

SC = R.SC
SITES = ("committed", "clean", "born", "bounded_disc", "exact_disc", "exact_sizes")
FACTS = ("x", "y", "inside", "edge_distance", "along", "across", "material", "radius", "true_material", "true_radius")


def place(site, discs):
    """Where a site lies against the true discs: the nearest disc by its edge, and the offset from its centre."""
    edge = [float(np.hypot(*(site-c))-r) for c, r, _ in discs]
    nearest = int(np.argmin(edge))
    centre, radius, eps = discs[nearest]
    away = (centre-R.TRANSMITTER)/np.hypot(*(centre-R.TRANSMITTER))        # from the transmitter through the disc
    offset = site-centre
    return dict(x=float(site[0]), y=float(site[1]), inside=bool(min(edge) < 0), edge_distance=float(min(edge)),
                along=float(offset @ away), across=float(offset @ np.array([-away[1], away[0]])),
                true_material=eps, true_radius=radius)


def committed_start(amplitude, radius, background, material_bounds):
    """single_view._birth's material start for a body born in air."""
    jump = background*amplitude/(np.pi*radius**2)
    eps = background+np.clip(jump, .05*background, 1.5*background) if jump >= 0 else background-np.clip(-jump, .05*background, .75*background)
    return float(np.clip(eps, *material_bounds))


def one(job):
    from bem_inverse.bounded_inclusion import feasible_inclusion
    from bem_inverse.inclusion_score import _source_and_receivers, inclusion_score, point_response
    which, group, sid = job
    obs, bounds, background, _, _, material_bounds = R.observation(which, group, sid)
    train, _ = R.fitting_rows(obs)
    grid, wavelength, radius = R.birth_grid(obs, bounds)
    sites = grid[B.first_sites(grid, bounds, radius)]
    discs = R.discs(which, group, sid)
    data = train.scattered.reshape(-1)
    fitting = np.arange(32) % 4 != 3
    acq = SC.acquisition()
    clean = SC.clean_block(R.scenes(which)[sid], R.GROUPS[group][0], acq)[0][fitting, 0]
    # the first-Born field of the true scene: one bounce from every pixel of the truth map
    source, receivers = _source_and_receivers(train.acquisition)
    truth = R.truth(which, group, sid)
    xx, yy = np.meshgrid(acq["grid_x_m"], acq["grid_y_m"], indexing="xy")
    filled = truth > background
    pixels = np.column_stack((xx[filled], yy[filled]))
    born = point_response(float(obs.wavenumber), source, train.acquisition.strength, receivers, pixels) @ ((truth[filled]-background)*acq["pixel_m"]**2)
    out = dict(set=which, group=group, scene=sid, discs=len(discs), strongest_material=discs[0][2])
    scores = {}
    for name, row in (("committed", data), ("clean", clean), ("born", born)):
        evidence = inclusion_score(train, sites, row)
        best = int(np.argmax(evidence.raw))
        scores[name] = evidence.raw
        out.update({f"{name}_{k}": v for k, v in place(sites[best], discs).items()})
        out[f"{name}_material"] = committed_start(evidence.raw_amplitude[best], radius, background, material_bounds)
        out[f"{name}_radius"] = radius
        out[f"{name}_score"] = float(evidence.raw[best])
    # how the true centres score, and how long the peak of a clean first-Born map is along and across the line from the transmitter
    at_centres = inclusion_score(train, np.array([c for c, _, _ in discs]), data).raw
    out["best_true_centre_score"] = float(at_centres.max())
    out["sites_scoring_above_every_true_centre"] = int((scores["committed"] > at_centres.max()).sum())
    high = sites[scores["born"] >= .9*scores["born"].max()]
    peak = sites[int(np.argmax(scores["born"]))]
    away = (peak-R.TRANSMITTER)/np.hypot(*(peak-R.TRANSMITTER))
    out["born_peak_length_along"] = float(np.ptp((high-peak) @ away))
    out["born_peak_length_across"] = float(np.ptp((high-peak) @ np.array([-away[1], away[0]])))
    # the three best separated sites of the committed score
    order, kept = np.argsort(-scores["committed"]), []
    for index in order:
        if all(np.hypot(*(sites[index]-sites[j])) >= 2*radius for j in kept):
            kept.append(index)
        if len(kept) == 3:
            break
    out["three_starts_any_inside"] = any(place(sites[j], discs)["inside"] for j in kept)
    out["three_starts_inside"] = sum(place(sites[j], discs)["inside"] for j in kept)
    # the birth rules of the pool
    gains, jumps = feasible_inclusion(train, data, sites, np.full(len(sites), radius), np.full(len(sites), background), material_bounds,
                                      background, exterior=np.ones(len(sites), bool), disk=True)
    best = int(np.argmax(gains))
    out.update({f"bounded_disc_{k}": v for k, v in place(sites[best], discs).items()})
    out.update(bounded_disc_material=float(background+jumps[best]), bounded_disc_radius=radius, bounded_disc_gain=float(gains[best]))
    found = {}
    for size in B.SIZES:
        fits = grid[B.first_sites(grid, bounds, size*radius)]
        gain, material = B.exact_scan(train, data, fits, size*radius, material_bounds, background)
        best = int(np.argmax(gain))
        found[size] = (float(gain[best]), fits[best], float(material[best]))
    for name, sizes in (("exact_disc", (1,)), ("exact_sizes", B.SIZES)):
        size = max(sizes, key=lambda s: found[s][0])
        out.update({f"{name}_{k}": v for k, v in place(found[size][1], discs).items()})
        out.update({f"{name}_material": found[size][2], f"{name}_radius": size*radius, f"{name}_gain": found[size][0]})
    return out


def share(rows, key):
    return float(np.mean([r[key] for r in rows])) if rows else None


def summary(rows):
    out = {}
    for group in R.GROUPS:
        part = [r for r in rows if r["group"] == group]
        block = dict(rows=len(part))
        for name in SITES:
            block[name] = dict(inside=int(sum(r[f"{name}_inside"] for r in part)),
                               inside_by_discs={str(c): int(sum(r[f"{name}_inside"] for r in part if r["discs"] == c)) for c in (1, 2, 3)},
                               median_edge_distance=float(np.median([r[f"{name}_edge_distance"] for r in part])),
                               median_along=float(np.median([r[f"{name}_along"] for r in part])),
                               median_abs_across=float(np.median([abs(r[f"{name}_across"]) for r in part])),
                               median_material=float(np.median([r[f"{name}_material"] for r in part])),
                               median_true_material=float(np.median([r[f"{name}_true_material"] for r in part])),
                               median_radius=float(np.median([r[f"{name}_radius"] for r in part])),
                               median_true_radius=float(np.median([r[f"{name}_true_radius"] for r in part])))
        block["three_starts_any_inside"] = int(sum(r["three_starts_any_inside"] for r in part))
        block["median_sites_scoring_above_every_true_centre"] = float(np.median([r["sites_scoring_above_every_true_centre"] for r in part]))
        block["median_best_true_centre_score"] = float(np.median([r["best_true_centre_score"] for r in part]))
        block["median_committed_score"] = float(np.median([r["committed_score"] for r in part]))
        block["median_born_peak_length_along"] = float(np.median([r["born_peak_length_along"] for r in part]))
        block["median_born_peak_length_across"] = float(np.median([r["born_peak_length_across"] for r in part]))
        out[group] = block
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", choices=tuple(R.SETS), default="development")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(one, [(args.rows, g, s) for g, s in R.every_row(args.rows)], chunksize=4))
    folder = R.RUN/"birth"/args.rows
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    out = dict(schema="birth-diagnosis/1", plan=R.PLAN, rows=args.rows,
               note="first birth site of each rule against the true discs; no fit; lengths in metres", by_group=summary(rows))
    SC.write_json(folder/"summary.json", out)
    for group, block in out["by_group"].items():
        print(f"\n{group}: rows with the first site inside a true disc, of {block['rows']} (by discs 1, 2, 3)")
        for name in SITES:
            b = block[name]
            print(f"   {name:13s} {b['inside']:3d} {list(b['inside_by_discs'].values())} | edge {b['median_edge_distance']:+.3f} m | along {b['median_along']:+.3f}, across {b['median_abs_across']:.3f}"
                  f" | material {b['median_material']:.2f} (truth {b['median_true_material']:.2f}) | radius {b['median_radius']:.2f} (truth {b['median_true_radius']:.2f})")
        print(f"   three starts, any inside: {block['three_starts_any_inside']} | sites above every true centre, median {block['median_sites_scoring_above_every_true_centre']:.0f}"
              f" | score at the best true centre {block['median_best_true_centre_score']:.2f} against the peak's {block['median_committed_score']:.2f}"
              f" | peak of a first-Born map: {block['median_born_peak_length_along']:.2f} m along, {block['median_born_peak_length_across']:.2f} m across")


if __name__ == "__main__":
    main()
