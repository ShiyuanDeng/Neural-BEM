"""Activity 37, after the scores: where does each method put its dense region, seen from the transmitter?

A diagnostic written after the measured rows were scored. It is not part of the frozen reading rule and
changes no score. It reads saved maps and records only; no solve.

For each map: the contrast-weighted centre of the pixels at or above half the map's own peak contrast.
That centre is given relative to a reference point (the published rod of FoamDielInt, or a synthetic
scene's body), split into "downstream" (along the line from the transmitter through the box centre,
positive away from the transmitter) and "across". For the fit, the densest fitted body's own centre is
given the same way, from its record.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models.measured_rows import write_json
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as T

MINIMUM_PEAK_CONTRAST = .3


def dense_centre(image):
    grid_x, grid_y = R.grid_axes()
    x, y = np.meshgrid(grid_x, grid_y)
    contrast = T.clip(image)-1.
    if contrast.max() < MINIMUM_PEAK_CONTRAST:
        return None, float(1+contrast.max())
    weight = np.where(contrast >= .5*contrast.max(), contrast, 0.)
    return np.array([(weight*x).sum(), (weight*y).sum()])/weight.sum(), float(1+contrast.max())


def split(offset, source):
    away = -source/np.linalg.norm(source)
    return dict(downstream_mm=float(1e3*offset@away), across_mm=float(1e3*offset@np.array([-away[1], away[0]])))


def rows(inputs, maps, methods, cases, reference):
    out = {}
    for method in methods:
        out[method] = {}
        for case in cases:
            source = R.read_row(inputs/f"{case}.npz")["sources_m"][0]
            path = maps/method/case/"map.npz"
            if not path.is_file():
                continue
            centre, peak = dense_centre(np.load(path)["relative_permittivity"])
            entry = dict(peak_relative_permittivity=peak)
            if centre is not None:
                entry.update(split(centre-reference, source))
            record = maps/method/case/"record.json"
            bodies = json.loads(record.read_text()).get("bodies") if record.is_file() else None
            if bodies:
                densest = max(bodies, key=lambda body: body["relative_permittivity"])
                entry["densest_body"] = dict(relative_permittivity=densest["relative_permittivity"], radius_mm=1e3*densest["radius_m"],
                                             **split(np.array(densest["centre_m"])-reference, source))
            out[method][case] = entry
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True, help="the run folder, with inputs/, maps/ and synthetic/")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rod = np.array(T.PUBLISHED["FoamDielInt"][-1][:2], float)
    assert np.allclose(rod, (-.005, 0.)), "the last published body of FoamDielInt is expected to be the rod"
    measured = rows(args.run/"inputs", args.run/"maps", ("boundary_fit", "mrcsi", "bim", "gaugal", "network_april"),
                    [f"FoamDielInt_tx{k:02d}" for k in range(1, 9)], rod)
    synthetic = rows(args.run/"synthetic/inputs", args.run/"synthetic/maps", ("boundary_fit", "mrcsi_i2048", "bim_u10_c0.02", "gaugal"),
                     ("one_disk_tx01", "one_disk_tx04"), np.array([.018, -.012]))
    summary = {method: dict(downstream_mm=[min(v), max(v)], across_mm_largest=max(abs(e["across_mm"]) for e in found.values() if "across_mm" in e))
               for method, found in measured.items() if (v := [e["downstream_mm"] for e in found.values() if "downstream_mm" in e])}
    write_json(args.output, dict(note=__doc__.strip().splitlines()[0], reference=dict(FoamDielInt="the published rod centre",
               one_disk="the synthetic disk's centre"), FoamDielInt_summary=summary, FoamDielInt=measured, synthetic_one_disk=synthetic))
    for method, value in summary.items():
        print(f"{method:14s} downstream {value['downstream_mm'][0]:+.1f} to {value['downstream_mm'][1]:+.1f} mm, across up to {value['across_mm_largest']:.1f} mm")
    for method, found in synthetic.items():
        print("one disk", method, {case: (round(e.get("downstream_mm", float("nan")), 1), round(e.get("across_mm", float("nan")), 1)) for case, e in found.items()})
    fit = [e["densest_body"] for e in measured["boundary_fit"].values()]
    print("fit, densest body: downstream %.1f to %.1f mm, across up to %.1f mm, radius %.1f to %.1f mm, permittivity %.2f to %.2f" % (
        min(b["downstream_mm"] for b in fit), max(b["downstream_mm"] for b in fit), max(abs(b["across_mm"]) for b in fit),
        min(b["radius_mm"] for b in fit), max(b["radius_mm"] for b in fit),
        min(b["relative_permittivity"] for b in fit), max(b["relative_permittivity"] for b in fit)))


if __name__ == "__main__":
    main()
