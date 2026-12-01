"""Activity 31: the learned model proposes a hole, a physics check on the measured row verifies it.

For each open row: take the released network's map; find its enclosed holes; fill them at the surrounding wall value;
solve the native pixel forward for both maps; call a cavity only if the hole lowers the misfit of the measured row by
the frozen margins. The selected map is the network's map on "cavity", else the filled map.
Two arms. `replay`: the network saw all 32 receivers and the check uses all 32. `held_out`: the network is given the
24 fit receivers plus 8 values interpolated from them, and the check uses only the 8 measured receivers it never saw.
Development on open rows only: the 40 rows of activity 19 and the 80 rows of activity 29. No fit is run.
Rules: docs/iterations/recover_multiple_interfaces/31_verify_the_learned_hole/plan.md.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-01_verify_the_learned_hole"
COHORTS = dict(open19=dict(source=RESULTS/"2026-12-01_test_the_fine_mesh", maps=RESULTS/"2026-12-01_compare_cavity_methods/maps/learned"),
               open29=dict(source=RESULTS/"2026-12-01_test_the_air_core_fit_blind", maps=RESULTS/"2026-12-01_test_the_air_core_fit_blind/maps/learned"))
ARMS = ("replay", "held_out")
HELD = np.arange(3, 32, 4)                       # the receivers our fits hold back
FIT = np.setdiff1d(np.arange(32), HELD)
ABSOLUTE, RELATIVE = .02, .10                    # the frozen gain margins of the activity 16 rule
BAND, RING = 11, 3                               # angular band of the interpolation; width in pixels of the wall ring around a hole
FROZEN = dict(open29=dict(learned=30, two_fit=24, air_core=21), open19=dict(learned=11, two_fit=11, air_core=16))    # scenes succeeding
for folder in ("single_view_development_baselines", "reconstruct_a_released_ring", "score_topology_cases", "diagnose_ring_recovery"):
    sys.path.insert(0, str(ROOT/"experiments"/folder))


def cases(cohort):
    return list(json.loads((COHORTS[cohort]["source"]/"release_manifest.json").read_text())["files"])


def read(cohort, case):
    """The acquisition and the 32 measured samples of one row, checked against its released hash. No truth."""
    source = COHORTS[cohort]["source"]
    raw = (source/"inputs"/f"{case}.npz").read_bytes()
    if hashlib.sha256(raw).hexdigest() != json.loads((source/"release_manifest.json").read_text())["files"][case]["sha256"]:
        raise ValueError(f"{case}: the observation does not match its released SHA-256.")
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}, raw


def interpolate(samples, receivers):
    """The 8 held-back samples from the 24 others, as the only values that leave no energy above the angular band.

    The receivers are 32 equal steps round a ring and every fourth is held back. A field limited to orders -BAND..BAND
    has zero discrete transform at orders 12 to 19; that gives 8 equations for the 8 missing values, with a unitary matrix."""
    angles = np.unwrap(np.arctan2(receivers[:, 1], receivers[:, 0]))
    if not np.allclose(np.diff(angles), np.diff(angles)[0], atol=1e-9) or abs(abs(np.diff(angles)[0])-2*np.pi/32) > 1e-9:
        raise ValueError("Expected 32 receivers in equal steps round the ring.")
    orders = np.arange(BAND+1, BAND+9)                                # 12..19: one of each residue modulo 8
    kernel = np.exp(-2j*np.pi*np.outer(orders, np.arange(32))/32)
    filled = np.array(samples, complex)
    filled[HELD] = np.linalg.solve(kernel[:, HELD], -kernel[:, FIT] @ filled[FIT])
    return filled


def held_out_inputs():
    """The network's input for the held-out arm: the 24 fit samples as measured, the 8 others interpolated. No truth."""
    record = {}
    for cohort in COHORTS:
        folder = RUN/"held_out_inputs"/cohort
        folder.mkdir(parents=True, exist_ok=True)
        for case in cases(cohort):
            fields, _ = read(cohort, case)
            given = fields["scattered"]
            fields["scattered"] = interpolate(given, fields["receivers_m"]).astype(given.dtype)
            np.savez(folder/f"{case}.npz", **fields)
            record[f"{cohort}/{case}"] = dict(relative_error_of_the_8_interpolated_values=float(
                np.linalg.norm(fields["scattered"][HELD]-given[HELD])/np.linalg.norm(given[HELD])))
    (RUN/"held_out_inputs.json").write_text(json.dumps(dict(band=BAND, rows=record), indent=1)+"\n")
    errors = [v["relative_error_of_the_8_interpolated_values"] for v in record.values()]
    print(f"{len(record)} inputs; interpolation error against the 8 measured values: median {np.median(errors):.4f}, largest {max(errors):.4f}")


def launch(job):
    cohort, case = job
    output = RUN/"maps_held_out"/cohort/f"{case}.npz"
    if output.exists():
        return dict(cohort=cohort, case=case, returncode=None, note="exists; not rerun")
    done = subprocess.run([sys.executable, "-B", str(ROOT/"experiments/compare_cavity_methods/pixel_methods.py"), "--method", "learned", "--input",
                           str(RUN/"held_out_inputs"/cohort/f"{case}.npz"), "--output", str(output)], cwd=ROOT, capture_output=True, text=True)
    return dict(cohort=cohort, case=case, returncode=done.returncode, stderr=done.stderr[-800:])


def held_out_maps(workers):
    """The released network on the held-out inputs, once each."""
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(launch, [(cohort, case) for cohort in COHORTS for case in cases(cohort)]))
    (RUN/"launch_held_out.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"{len(records)} runs, {sum(r['returncode'] == 0 for r in records)} returned 0, {sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def proposal(image):
    """The enclosed holes of a map at half its own peak, and the same map with each hole filled at its surrounding wall value."""
    import released_ring as RR
    import topology as T
    wall = RR.wall(image) if image.max() > 1. else np.zeros_like(image, bool)
    holes = T.holes(wall)
    filled = image.copy()
    for hole in holes:
        ring = ndimage.binary_dilation(hole, iterations=RING) & wall
        filled[hole] = image[ring].mean() if ring.any() else image[wall].mean()
    return holes, filled


def decide(image, operator, measured, rows):
    """The call for one map: does its hole lower the misfit of these measured receivers by the frozen margins?"""
    holes, filled = proposal(image)
    out = dict(holes=len(holes), hole_pixels=int(sum(h.sum() for h in holes)), largest_hole_pixels=int(max((h.sum() for h in holes), default=0)))
    if not holes:
        return dict(out, cavity=False, reason="the map shows no enclosed hole"), image

    def misfit(candidate):
        field = operator.predict(candidate-1.)[1][:, 0]
        return float(np.linalg.norm(field[rows]-measured[rows])/np.linalg.norm(measured[rows]))
    with_hole, without = misfit(image), misfit(filled)
    gain = without-with_hole
    margins = dict(absolute_gain=gain-ABSOLUTE, relative_gain=gain-RELATIVE*without)
    cavity = bool(margins["absolute_gain"] > 0 and margins["relative_gain"] > 0)
    failed = [k for k, v in margins.items() if not v > 0]
    return dict(out, cavity=cavity, misfit_with_hole=with_hole, misfit_filled=without, gain=gain, margins=margins,
                reason="both gain tests passed" if cavity else "; ".join(f"{k} failed" for k in failed)), (image if cavity else filled)


def check():
    """Both arms on every open row: the call and the selected map. No truth is read."""
    from classical_geometry import NativeOperator
    calls = {}
    for cohort, where in COHORTS.items():
        for case in cases(cohort):
            fields, _ = read(cohort, case)
            operator, measured = NativeOperator(fields), fields["scattered"].astype(complex)
            for arm, path, rows in (("replay", where["maps"]/f"{case}.npz", np.arange(32)),
                                    ("held_out", RUN/"maps_held_out"/cohort/f"{case}.npz", HELD)):
                with np.load(path, allow_pickle=False) as z:
                    image = np.asarray(z["relative_permittivity"], float)
                call, selected = decide(image, operator, measured, rows)
                folder = RUN/"selected"/arm/cohort
                folder.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(folder/f"{case}.npz", relative_permittivity=selected, network_map=image)
                calls[f"{arm}/{cohort}/{case}"] = call
    (RUN/"calls.json").write_text(json.dumps(dict(schema="learned-hole-check/1", absolute=ABSOLUTE, relative=RELATIVE, ring_pixels=RING, band=BAND,
                                                  calls=calls), indent=1)+"\n")
    for arm in ARMS:
        mine = [v for k, v in calls.items() if k.startswith(arm+"/")]
        print(arm, "rows", len(mine), "with a proposed hole", sum(v["holes"] > 0 for v in mine), "called cavity", sum(v["cavity"] for v in mine))


def score():
    """Outcomes against the open truth, at the learned model's locked reading and at the strict one, beside the frozen counts."""
    from experiments.compare_cavity_methods import compare as C
    from experiments.test_seeded_hole import seeded_hole as S
    calls = json.loads((RUN/"calls.json").read_text())["calls"]
    table = []
    for cohort, where in COHORTS.items():
        S.SOURCE = where["source"]
        rows_in = S.observations()
        truths, grid_x, grid_y = S.truth_of(sorted({r["scene"] for r in rows_in.values()}))
        for case, o in rows_in.items():
            is_ring, truth = o["object"] == "ring", truths[o["scene"]]
            for arm in ARMS:
                call = calls[f"{arm}/{cohort}/{case}"]
                with np.load(RUN/"selected"/arm/cohort/f"{case}.npz", allow_pickle=False) as z:
                    chosen, network = np.asarray(z["relative_permittivity"], float), np.asarray(z["network_map"], float)
                for method, image, decided in (("checked", chosen, call["cavity"]), ("network_alone", network, None)):
                    seen = C.read_map(image, is_ring, truth, grid_x, grid_y)["truth_level"]
                    for size in C.SIZES:
                        shows = seen["shows_hole"] if is_ring else (seen["holes"] if size == "any" else seen["ring_sized_holes"]) > 0
                        says = shows if decided is None else (decided and shows if is_ring else decided or shows)
                        table.append(dict(cohort=cohort, arm=arm, method=method, size=size, case=case, scene=o["scene"], object=o["object"],
                                          noise_level=o["noise_level"], call=decided, ring_found=bool(is_ring and says), copy_hole=bool((not is_ring) and says),
                                          proposed_holes=call["holes"], gain=call.get("gain"), misfit_filled=call.get("misfit_filled"),
                                          margin_absolute=(call.get("margins") or {}).get("absolute_gain"),
                                          margin_relative=(call.get("margins") or {}).get("relative_gain"), reason=call["reason"]))
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    summary = dict(schema="learned-hole-check-score/1", frozen_scenes_succeeding=FROZEN, primary="size ring_sized, the learned model's locked reading; "
                   "size any is the strict rule our curve methods are held to", results={})
    for cohort in COHORTS:
        for arm in ARMS:
            for method in ("checked", "network_alone"):
                for size in C.SIZES:
                    mine = [r for r in table if (r["cohort"], r["arm"], r["method"], r["size"]) == (cohort, arm, method, size)]
                    entry = {}
                    for tag, noisy in (("clean", False), ("noisy", True)):
                        part = [r for r in mine if (r["noise_level"] > 0) == noisy]
                        rings = {r["scene"]: r["ring_found"] for r in part if r["object"] == "ring"}
                        holes = {r["scene"]: r["copy_hole"] for r in part if r["object"] == "copy"}
                        entry[tag] = dict(rings_found=sum(rings.values()), copy_holes=sum(holes.values()), scenes_succeeding=sum(rings[s] and not holes[s] for s in rings),
                                          scenes=len(rings), failing_scenes=sorted(s for s in rings if not (rings[s] and not holes[s])))
                    entry["scenes_succeeding"] = entry["clean"]["scenes_succeeding"]+entry["noisy"]["scenes_succeeding"]
                    summary["results"][f"{cohort}/{arm}/{method}/{size}"] = entry
        base = summary["results"][f"{cohort}/replay/network_alone/ring_sized"]["scenes_succeeding"]
        if base != FROZEN[cohort]["learned"]:
            raise SystemExit(f"{cohort}: the network alone reads {base} scenes succeeding, not the frozen {FROZEN[cohort]['learned']}.")
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    for key, e in summary["results"].items():
        print(f"{key:44s} scenes {e['scenes_succeeding']:2d}  rings {e['clean']['rings_found']}/{e['noisy']['rings_found']}  copy holes {e['clean']['copy_holes']}/{e['noisy']['copy_holes']}")
    print("frozen scenes succeeding:", FROZEN)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inputs", "maps", "check", "score"))
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    {"inputs": held_out_inputs, "maps": lambda: held_out_maps(args.workers), "check": check, "score": score}[args.command]()
