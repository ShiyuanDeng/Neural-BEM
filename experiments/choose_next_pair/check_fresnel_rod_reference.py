"""Activity 47. Geometry and blank-scan checks only, independent of the fitting code.

Run from the repository root in gf5. Optionally supply the directory containing
both original IOP .exp files to repeat the byte comparison with the CC-CSI copy.
"""
from hashlib import sha256
from itertools import combinations
import json
from math import asin, degrees, dist, hypot, pi, sqrt
from pathlib import Path
import sys

import numpy as np
import shapely


BASE = Path("results/active_sensing")
A41 = BASE / "2026-12-30_recover_fresnel_rod"
A45 = BASE / "2026-12-31_test_slider_release_on_measured_rod"
A46 = BASE / "2026-12-31_recover_coarse_rod"
OUT = BASE / "2026-12-31_check_fresnel_rod_reference"
INFO = Path("results/bem/baseline_data/csi_adapter/2026-11-18/cylinder_info/cylinder_info.json")
R = 15.0  # mm
HASHES = {}


def load(path, seal=None):
    raw = path.read_bytes()
    h = sha256(raw).hexdigest()
    if seal is not None:
        assert h == seal["sha256"][str(path.relative_to(seal["root"]))]
    HASHES[str(path)] = h
    return json.loads(raw)


def acquisition(seals, info, originals):
    """Compare the entire files as bytes. Decode totals only for acquired keys."""
    cal = load(A41 / "calibration.json", seals[A41])
    settings = load(A45 / "settings.json", seals[A45])
    assert settings["calibration"] == str(A41 / "calibration.json")
    assert settings["raw_sha256"] == cal["raw_sha256"] == info["input"]["sha256"]
    raw = Path(cal["path"])
    records, supplements = {}, {}
    for count in (4, 8):
        path = raw.with_name(f"dielTM_dec{count}f.txt")
        body = path.read_bytes()
        assert len(body.rstrip().splitlines()) == 36 * 49 * count
        record = dict(sha256=sha256(body).hexdigest(), rows=36 * 49 * count)
        if originals:
            exp = (originals / path.with_suffix(".exp").name).read_bytes()
            header = exp.splitlines(keepends=True)[:10]
            assert all(line.startswith(b"#") for line in header)
            assert exp[len(b"".join(header)):] + b"\n" == body
            supplements[path.name] = dict(record, iop_sha256=sha256(exp).hexdigest(),
                                          header_lines=10, iop_body_plus_one_lf_matches=True)
        records[path.name] = record
    assert records[raw.name]["sha256"] == cal["raw_sha256"]
    if originals:
        (OUT / "supplements.json").write_text(json.dumps(supplements, indent=2)+"\n")

    obs = {}
    for base, name in [(A41, "observations/preset_6.json"), (A41, "observations/active_6.json"),
                       (A45, "online/late_scheduled/observations_6.json")]:
        obs[str(base / name)] = load(base / name, seals[base])
    acquired = {tuple(k) for o in obs.values() for k in o["keys"]}
    assert acquired.isdisjoint(map(tuple, cal["withheld"]))
    ghz = [2, 3, 4, 5, 6]
    assert cal["frequencies_ghz"] == ghz
    for positions, angles, radius in [("tx_m", 10*np.arange(36)-2.5, .72),
                                      ("rx_m", 5*np.arange(72), .76)]:
        np.testing.assert_allclose(np.array(cal[positions]) @ [1, 1j],
                                   radius*np.exp(1j*np.deg2rad(angles)), atol=1e-15, rtol=0)

    blank = np.empty((5, 36, 49), complex)
    scatter = {}
    for line, row in enumerate(raw.read_bytes().splitlines()):
        if not row.strip():
            continue
        i, j, f, re, im, ir, ii = row.split()
        view, slot, band = np.unravel_index(line, (36, 49, 8))
        key = int(i), int(j)
        assert key == (view+1, (2*view+12+slot) % 72+1) and int(f) == band+1
        if int(f) in ghz:
            incident = complex(float(ir), float(ii))
            blank[band-1, view, slot] = incident
            if key in acquired:
                scatter[key, int(f)] = (complex(float(re), float(im))-incident).conjugate()
    # Row 25 is the nominal opposite key. In the model, 175 and 180
    # straddle opposition. Phase symmetry tests the relative bearing only.
    np.testing.assert_array_equal(cal["opposite_rx"], (2*np.arange(36)+36) % 72+1)
    np.testing.assert_array_equal(blank[:, :, 24].conj(), np.array(cal["incident"]) @ [1, 1j])
    phase = {}
    for left, right in [(175, 180), (175, 185)]:
        ratio = blank[:, :, (left-60)//5] / blank[:, :, (right-60)//5]
        phase[f"{left}_vs_{right}"] = np.median(abs(np.angle(ratio, deg=True)), axis=1).tolist()
    factors = np.array(cal["factors"]) @ [1, 1j]
    gaps = {}
    for path, o in obs.items():
        assert o["frequencies_ghz"] == ghz and len(o["keys"]) == 6
        data = np.array([[scatter[tuple(key), g] / factors[k, key[0]-1]
                          for key in o["keys"]] for k, g in enumerate(ghz)])
        saved = np.array(o["values"]) @ [1, 1j]
        np.testing.assert_allclose(data, saved, rtol=1e-13, atol=0)
        gaps[path] = float(np.max(abs(data-saved)/abs(saved)))
    return dict(files=records, frequencies_ghz=ghz, phase_median_abs_deg=phase,
                distinct_acquired_rows=len(scatter), max_relative_error_by_file=gaps)


def shifted_disks(d):
    """Symmetric difference divided by one disk's area, in percent."""
    u = min(d/(2*R), 1.)
    return 400/pi * (asin(u) + u*sqrt(1-u*u))


def limits(centres):
    lo, hi = 0., 2*R
    for _ in range(60):
        mid = (lo+hi)/2
        if shifted_disks(mid) < 5:
            lo = mid
        else:
            hi = mid
    pairs = {}
    for a, b in combinations(centres, 2):
        d = dist(centres[a], centres[b])
        radial = abs(hypot(*centres[a])-hypot(*centres[b]))
        pairs[f"{a}_to_{b}"] = dict(offset_mm=d, translation_pct=shifted_disks(d),
                                    radial_gap_mm=radial, radial_gap_pct=shifted_disks(radial))
    return dict(translation_at_5pct_mm=hi, angle_at_30mm_deg=2*degrees(asin(hi/60)),
                concentric_radius_interval_mm=[R*sqrt(.95), R*sqrt(1.05)],
                one_mm_pct=shifted_disks(1.), pairs=pairs)


def endpoints(seals):
    for arm in ("preset", "active"):
        fit = load(A41 / f"fits/{arm}_6.json", seals[A41])
        assert fit["observations_sha256"] == HASHES[str(A41 / f"observations/{arm}_6.json")]
        score = load(A41 / f"scores/{arm}_6.json")
        stage = fit["stages"][-1]
        assert fit["valid"] and stage["valid"]
        yield f"41/{arm}", stage, score, stage["settled"]
    scores = load(A45 / "results.json")["scores"]
    assert len(scores) == 9
    for name, score in scores.items():
        rec = load(A45 / name / "return.json", seals[A45])
        end = rec["stages"][-1]
        assert rec["complete"] and end["valid"] and end["links"] == 6
        assert end["observations_sha256"] == HASHES[end["observations"]]
        yield f"45/{name}", rec, score, rec["settled"]
    rec = load(A46 / "radial_online/return.json", seals[A46])
    assert len(rec["keys"]) == 6
    score = load(A46 / "results.json")["radial_online"]
    yield "46/radial_online", rec, score, rec["stages"][-1]["settled"]


def polygon(z):
    p = shapely.Polygon(np.column_stack((z.real, z.imag)))
    assert p.is_valid and p.exterior.is_ccw
    return p


def measure(rec, centres, n):
    # Decode the frozen coefficients directly. Family C, then the extra
    # orders in replay_wider_a.py. The last value encodes material.
    q = rec["q"]
    assert len(q) == 28
    orders = [-1, -2, 2, -7, -6, -5, -4, -3, 3, 4, 5, 6]
    unit = np.exp(2j*pi*np.arange(n)/n)
    z = complex(*q[:2]) + q[2]*unit
    for k, a, b in zip(orders, q[3:-1:2], q[4:-1:2], strict=True):
        z += complex(a, b)*unit**k
    if "x" in rec:
        x = rec["x"]
        t = 2*pi*np.arange(n)/n
        radial = x[2] + sum(a*np.cos(k*t)+b*np.sin(k*t)
                            for k, (a, b) in enumerate(np.reshape(x[4:], (-1, 2)), 2))
        np.testing.assert_allclose(z, complex(*x[:2])+radial*unit, atol=1e-15, rtol=0)
    shape = polygon(400*z)  # 0.4 m per internal length unit
    centre = list(shape.centroid.coords[0])
    row = dict(centroid_mm=centre, constant_mode_mm=[400*v for v in q[:2]],
               equivalent_radius_mm=sqrt(shape.area/pi),
               size_only_lower_bound_pct=100*abs(shape.area/(pi*R**2)-1))
    for name, xy in {**centres, "aligned": centre}.items():
        disk = polygon(complex(*xy)+R*unit)
        delta = dist(centre, xy)
        missing = 100*disk.difference(shape).area/disk.area
        excess = 100*shape.difference(disk).area/disk.area
        row[name] = dict(offset_mm=delta, translation_only_pct=shifted_disks(delta),
                         missing_pct=missing, excess_pct=excess, error_pct=missing+excess)
    return row


def main(originals=None):
    OUT.mkdir(exist_ok=True)
    seals = {root: dict(load(root / "closed.json"), root=root) for root in (A41, A45, A46)}
    info = load(INFO)
    end = info["least_squares"]["from_nominal"]["end"]
    centres = dict(nominal=[0, 30], marklein=[0, 28], all_data=[end["x_mm"], end["y_mm"]])
    output = dict(frozen_utc={str(k): v["closed"] for k, v in seals.items()},
                  acquisition=acquisition(seals, info, originals),
                  centres_mm=centres, radius_mm=R, limits=limits(centres), endpoints={})
    for name, rec, saved, settled in endpoints(seals):
        low, high = (measure(rec, centres, n) for n in (16384, 65536))
        if "area_error" in saved:
            original, expected = low, {"nominal": saved["area_error"]}
        else:
            original = high
            expected = {key: saved[old]["error"] for key, old in
                        [("nominal", "published"), ("all_data", "estimated"), ("aligned", "shape")]}
        gap = max(abs(original[k]["error_pct"]-100*v) for k, v in expected.items())
        assert gap < 1e-8 and dist(original["centroid_mm"], saved["centroid_mm"]) < 1e-9
        assert abs(original["equivalent_radius_mm"]-saved["radius_mm"]) < 1e-9
        refinement = max(abs(high[k]["error_pct"]-low[k]["error_pct"])
                         for k in [*centres, "aligned"])
        high.update(settled=settled, max_saved_gap_pp=gap, max_refinement_gap_pp=refinement)
        output["endpoints"][name] = high
        print(name, *(round(high[k]["error_pct"], 4) for k in [*centres, "aligned"]))
    output["input_sha256"] = HASHES
    (OUT / "check.json").write_text(json.dumps(output, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
