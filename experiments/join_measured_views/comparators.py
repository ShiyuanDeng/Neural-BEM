"""Plan 05 of assess_shape_tracking_ideas: a comparator on all views of a block at once.

MR-CSI: activity 37's wrapper of the CC-CSI package (``run_mrcsi.py``) with every view of the block in one
call, through ``run_mrcsi_views.m``. The package's own configuration and ``MR_CSI_Brent`` are unchanged; the
number of sources is the only difference from the one-row driver. It reads row files and nothing else: no
truth, no scoring code. A run that fails is recorded and gets no map.
Plan: docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.comparators mrcsi --rows DIR/FoamDielInt_tx*.npz \
        --output DIR --iterations 2048 --threads 4
"""
import argparse
import json
import subprocess
import tempfile
import traceback
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.io import loadmat, savemat

from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import run_mrcsi as M

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODULES = ("experiments/join_measured_views/comparators.py", "experiments/join_measured_views/run_mrcsi_views.m",
           *M.MODULES)


def mrcsi(paths, output, iterations=2048, threads=4, work=None):
    """MR-CSI on every given row at once. The rows must share a frequency, a ring and a grid."""
    paths, output = [Path(path) for path in paths], Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    record = dict(method="mrcsi_views", cases=[path.stem for path in paths],
                  settings=dict(M.SETTINGS, sources=len(paths), iterations=iterations, threads=threads))
    try:
        rows = [R.read_row(path) for path in paths]
        tables, radii = zip(*(M.package_table(row) for row in rows))
        table = np.vstack(tables)
        if np.ptp(radii) > 1e-9*radii[0] or len(np.unique(table[:, 2])) != 1:
            raise ValueError("The rows must share one ring and one frequency.")
        record.update(input_sha256=[row["sha256"] for row in rows], source_sha256={name: M.sha256(ROOT/name) for name in MODULES},
                      source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
        record["settings"].update(package=M.package_state(), frequency_ghz=float(table[0, 2]), ring_radius_m=float(radii[0]),
                                  source_angles_deg=[float(t[0, 0]) for t in tables], receivers_per_source=[len(t) for t in tables])
        with tempfile.TemporaryDirectory(dir=work, prefix="mrcsi_views_") as folder:
            savemat(Path(folder)/"job.mat", dict(
                rawdat=table, sources=float(len(paths)), ring_radius_m=float(radii[0]), frequency_ghz=float(table[0, 2]),
                iterations=float(iterations), threads=float(threads), upstream=str(M.UPSTREAM), result=str(Path(folder)/"result.mat")))
            command = [M.MATLAB, "-batch", f"restoredefaultpath; addpath('{HERE}'); run_mrcsi_views('{folder}/job.mat')"]
            with (output/"matlab.log").open("w") as log:
                code = subprocess.run(command, cwd=folder, stdout=log, stderr=subprocess.STDOUT).returncode
            log_text = (output/"matlab.log").read_text(errors="replace")
            if code or not (Path(folder)/"result.mat").is_file():
                raise RuntimeError(f"MATLAB exit code {code}; end of its log:\n"+"\n".join(log_text.splitlines()[-25:]))
            result = loadmat(Path(folder)/"result.mat", squeeze_me=True)
        chi, x, y = result["chi"], result["grid_x_primary_m"], result["grid_y_primary_m"]
        if chi.shape != (len(x), len(y)) or not np.isfinite(chi).all() or not np.isfinite(result["data_cost"]):
            raise ValueError("The package's contrast is not a finite array on its grid.")
        placed = np.atleast_2d(result["source_m"])
        if not np.allclose(placed, np.vstack([row["sources_m"][0] for row in rows]), rtol=0, atol=1e-9):
            raise ValueError("The package's sources are not at the rows' sources.")
        image = M.permittivity_map(chi, x, y, rows[0])
        np.savez_compressed(output/"package_contrast.npz", chi=chi, chi_initial=result["chi_initial"],
                            grid_x_m=x, grid_y_m=y, order="chi[ix, iy] is at (grid_x_m[ix], grid_y_m[iy])")
        np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id="+".join(record["cases"])[:120],
                            method=record["method"], relative_permittivity=image)
        record["settings"].update(matlab_version=str(result["matlab_version"]), threads=int(result["threads"]),
                                  package_grid=[int(n) for n in result["Ninv"]])
        record.update(status="ok", data_residual=float(np.sqrt(result["data_cost"])), data_cost_FS=float(result["data_cost"]),
                      package_last_iteration=M.last_iteration(log_text), package_seconds=float(result["package_seconds"]),
                      map_range=[float(image.min()), float(image.max())], map_sha256=M.sha256(output/"map.npz"))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["status"], round(record["wall_seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("method", choices=("mrcsi",))
    parser.add_argument("--rows", nargs="+", type=Path, required=True, help="the row files of one block, in view order")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--iterations", type=int, default=2048)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    print(*mrcsi(sorted(args.rows), args.output, args.iterations, args.threads), flush=True)


if __name__ == "__main__":
    main()
