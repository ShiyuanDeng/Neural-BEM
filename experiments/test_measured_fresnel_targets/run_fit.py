"""Activity 37: the committed single-view boundary fit on neutral Fresnel row files.

One call of ``reconstruct_single_view`` per row, with the settings fixed in the plan. It reads the
row file and nothing else: no truth, no scoring code. A row that fails is recorded and gets no map.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import os
import resource
import subprocess
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
METHOD = "boundary_fit"
SETTINGS = dict(arm="bounded_raw", budget_endpoint="last_accepted", background=1.0,
                material_bounds=list(R.RANGE), bounds_m=R.BOX_M.tolist())
# The plain fit is the solver's own loop. The others are activity 35's loop with its switches: P keeps an
# endpoint pressed to the wall limit, B looks one body ahead after a refusal by the held-out rule.
VARIANTS = {"plain": (), "P": ("pressed",), "B": ("look_ahead",), "PB": ("pressed", "look_ahead")}
SEARCH = "experiments/revise_cylinder_search/search.py"
MODULES = ("experiments/test_measured_fresnel_targets/run_fit.py",
           "experiments/test_measured_fresnel_targets/fresnel_rows.py",
           "solvers/bem_inverse/single_view.py", "solvers/bem_inverse/inclusion_score.py",
           "solvers/bem_inverse/inclusion_geometry.py", "solvers/bem_inverse/region_fit.py",
           "solvers/bem_inverse/bounded_inclusion.py", "solvers/bem_inverse/region_update.py",
           "solvers/bem_inverse/region_scene.py")


def source_hashes(variant="plain"):
    names = MODULES if variant == "plain" else (*MODULES, SEARCH)
    return {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}


def method_name(variant):
    return METHOD if variant == "plain" else f"{METHOD}_{variant}"


def reconstruct(observation, variant, receipts):
    """One row's fit under a variant. The plain variant writes the solver's receipts; the others return theirs."""
    if variant == "plain":
        from bem_inverse.single_view import reconstruct_single_view
        return reconstruct_single_view(observation, bounds_m=R.BOX_M, background=1.0, arm=SETTINGS["arm"],
                                       budget_endpoint=SETTINGS["budget_endpoint"], material_bounds=R.RANGE,
                                       output=receipts)
    from experiments.revise_cylinder_search.search import reconstruct as search
    result = search(observation, bounds_m=R.BOX_M, background=1.0, material_bounds=R.RANGE,
                    **{switch: True for switch in VARIANTS[variant]})
    receipts.mkdir(parents=True)
    (receipts/"inference.json").write_text(json.dumps(result, indent=1, allow_nan=False)+"\n")
    return result


def bodies(scene):
    """Each body of a fitted scene: area-equivalent radius, centre, material, and what it sits in."""
    from bem_inverse.continuation.geometry import signed_area
    out = []
    for interface in scene.interfaces:
        coefficients = interface.curve.coefficients
        centre = coefficients[len(coefficients)//2]            # modes run -band..band; mode 0 is the centre
        out.append(dict(inside=interface.inside, outside=interface.outside,
                        nested=interface.outside != scene.exterior,
                        radius_m=float(np.sqrt(signed_area(coefficients)/np.pi)),
                        centre_m=[float(centre.real), float(centre.imag)],
                        relative_permittivity=float(scene.materials[scene.regions[interface.inside]])))
    return out


def run(job):
    path, output, variant = Path(job[0]), Path(job[1]), job[2]
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    method = method_name(variant)
    record = dict(method=method, case_id=path.stem, settings=dict(SETTINGS, switches=list(VARIANTS[variant])))
    try:
        from bem_inverse.region_scene import RegionScene
        from bem_inverse.single_view import rasterize_scene
        row = R.read_row(path)
        record.update(input_sha256=row["sha256"], source_sha256=source_hashes(variant),
                      source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
        result = reconstruct(R.observation(row), variant, output/"receipts")
        scene = None if result["scene"] is None else RegionScene.from_record(result["scene"])
        x, y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
        image = rasterize_scene(scene, x, y, 1.0)
        np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id=path.stem, method=method,
                            relative_permittivity=image)
        record.update(status="ok", fit_status=result["status"], work_units=result["work_units"],
                      accepted_updates=sum(bool(a["accepted"]) for a in result["attempts"]),
                      selection_errors=[a.get("selection_errors") for a in result["attempts"]],
                      bodies=[] if scene is None else bodies(scene),
                      map_sha256=hashlib.sha256((output/"map.npz").read_bytes()).hexdigest())
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started,
                  peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["case_id"], record["status"], record.get("fit_status"), round(record["wall_seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="folder of neutral row files")
    parser.add_argument("--output", type=Path, required=True, help="the maps folder; <method>/<case> is made in it")
    parser.add_argument("--variant", choices=tuple(VARIANTS), default="plain")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--only", nargs="*", help="case ids; default every row file")
    args = parser.parse_args()
    paths = sorted(p for p in args.inputs.glob("*.npz") if not args.only or p.stem in args.only)
    folder = args.output/method_name(args.variant)
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(str(p), str(folder/p.stem), args.variant) for p in paths]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for done in pool.map(run, jobs):
            print(*done, flush=True)


if __name__ == "__main__":
    main()
