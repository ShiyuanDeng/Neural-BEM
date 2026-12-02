"""Activity 37: MR-CSI of the published CC-CSI package on neutral Fresnel row files, one transmitter each.

Each row is written as the raw-table rows the package reads, so the package places the source and the
receivers where the row has them. Its own configuration (``Pre_InvFresnel_Conf``) and ``MR_CSI_Brent``
then run with one source at the row's frequency, through ``run_mrcsi.m``. The number of iterations is the
one free setting. It reads the row file and nothing else: no truth, no scoring code. A row that fails is
recorded and gets no map.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.io import loadmat, savemat
from scipy.special import hankel1

from experiments.test_measured_fresnel_targets import fresnel_rows as R

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UPSTREAM = Path.home()/"neural_bem_external/CC-CSI"
MATLAB = "/usr/local/bin/matlab"
METHOD = "mrcsi"
C0 = 2.99792458e8                               # m/s, PhysC.c0 of the package's MaxwellFDFD toolbox
SETTINGS = dict(                                # as the package's Inv_Fresnel_II.m, but one source
    package_driver="Inv_Fresnel_II.m", polarisation="TM", sources=1, centre_mm=[0, 0, 0],
    half_width_mm=[100, 100], cell_m=1.5e-3, field_region_m=[[-3.0, 3.0], [-3.0, 3.0]],
    background_contrast_bound=1, display=False, early_stop=False,
    contrast_to_permittivity="relative_permittivity = 1 + Re(chi)",
    resampling="bilinear from the package's primary grid to the row's pixel centres; nothing clipped")
MODULES = ("experiments/test_measured_fresnel_targets/run_mrcsi.py",
           "experiments/test_measured_fresnel_targets/run_mrcsi.m",
           "experiments/test_measured_fresnel_targets/fresnel_rows.py")
PACKAGE_FILES = ("functions/MR_CSI_Brent.m", "functions/Pre_InvFresnel_Conf.m", "functions/ReadFreData.m",
                 "functions/get_chiMF.m", "functions/OrthgPro.m", "functions/back_clb.m",
                 "functions/forward_clb.m", "functions/InvInd.m")
LOG_LINE = re.compile(r"^\s*(\d+)((?:\s+[-+]?\d\.\d+e[-+]\d+){9})\s*$")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package_state():
    """The package checkout: its commit, the tracked files that differ from it, and the files used."""
    def git(*words):
        return subprocess.check_output(["git", "-C", str(UPSTREAM), *words], text=True)
    return dict(path=str(UPSTREAM), commit=git("rev-parse", "HEAD").strip(),
                changed_files=[line[3:] for line in git("status", "--porcelain", "--untracked-files=no").splitlines()],
                diff_sha256=hashlib.sha256(git("diff").encode()).hexdigest(),
                file_sha256={name: sha256(UPSTREAM/name) for name in PACKAGE_FILES})


def package_table(row):
    """One neutral row as the package's raw-table rows, and the ring radius.

    Columns as ReadFreData.m reads them: source angle, receiver angle (degrees; it puts both at
    radius*(cos, sin) of them), GHz, Re/Im total field, Re/Im incident field. The package works with
    exp(+i w t): its kernels are besselh(0, 1, -k R) = -H0^(2)(k R). So each value is the conjugate of the
    row's. The incident column is the row's unit line source; the package scales its own incident field to
    that column at the middle row of the block.
    """
    points = np.vstack([row["sources_m"], row["receivers_m"]])
    radii = np.hypot(points[:, 0], points[:, 1])
    radius = float(radii.mean())
    if np.ptp(radii) > 1e-9*radius:
        raise ValueError("The package needs the source and the receivers on one ring about the origin.")
    degrees = np.degrees(np.arctan2(points[:, 1], points[:, 0])) % 360.
    if len(np.unique(degrees[1:])) != len(degrees)-1:
        raise ValueError("Two receivers share an angle.")
    if float(row["background_relative_permittivity"]) != 1.:
        raise ValueError("The package's background is free space.")
    ghz, wavenumber = float(row["frequency_hz"])/1e9, float(row["wavenumber_per_m"])
    if abs(wavenumber-2*np.pi*ghz*1e9/C0) > 1e-9*wavenumber:
        raise ValueError("The row's wavenumber is not the free-space one the package derives from GHz.")
    distance = np.linalg.norm(row["receivers_m"]-row["sources_m"], axis=1)
    incident = complex(row["incident_strength"])*0.25j*hankel1(0, wavenumber*distance)
    total = incident+row["scattered"]
    count = len(distance)
    table = np.column_stack([np.full(count, degrees[0]), degrees[1:], np.full(count, ghz),
                             total.real, -total.imag, incident.real, -incident.imag])
    return table, radius


def permittivity_map(chi, x, y, row):
    """1 + Re(chi) at the row's pixel centres. ``chi[ix, iy]`` is at ``(x[ix], y[iy])``, both ascending."""
    sample = RegularGridInterpolator((x, y), chi.real, method="linear")     # an error outside the grid
    px, py = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")   # [row, column] as the row file says
    return 1.+sample(np.column_stack([px.ravel(), py.ravel()])).reshape(px.shape)


def last_iteration(log_text):
    """The package's last printed iteration: its data cost FS, state cost FD and their regularised sum."""
    for line in reversed(log_text.splitlines()):
        found = LOG_LINE.match(line)
        if found:
            values = [float(v) for v in found.group(2).split()]
            return dict(iteration=int(found.group(1)), data_cost_FS=values[0], state_cost_FD=values[1],
                        regularised_cost=values[3])
    return None


def run(job):
    path, output, iterations, threads, work = job
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    record = dict(method=METHOD, case_id=path.stem, settings=dict(SETTINGS, iterations=iterations, threads=threads))
    try:
        row = R.read_row(path)
        record.update(input_sha256=row["sha256"], source_sha256={name: sha256(ROOT/name) for name in MODULES},
                      source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
        record["settings"]["package"] = package_state()
        table, radius = package_table(row)
        record["settings"].update(frequency_ghz=float(table[0, 2]), ring_radius_m=radius,
                                  source_angle_deg=float(table[0, 0]), receivers=len(table))
        with tempfile.TemporaryDirectory(dir=work, prefix=path.stem+"_") as folder:
            savemat(Path(folder)/"job.mat", dict(
                rawdat=table, ring_radius_m=radius, frequency_ghz=float(table[0, 2]), iterations=float(iterations),
                threads=float(threads), upstream=str(UPSTREAM), result=str(Path(folder)/"result.mat")))
            command = [MATLAB, "-batch", f"restoredefaultpath; addpath('{HERE}'); run_mrcsi('{folder}/job.mat')"]
            with (output/"matlab.log").open("w") as log:
                code = subprocess.run(command, cwd=folder, stdout=log, stderr=subprocess.STDOUT).returncode
            log_text = (output/"matlab.log").read_text(errors="replace")
            if code or not (Path(folder)/"result.mat").is_file():
                raise RuntimeError(f"MATLAB exit code {code}; end of its log:\n"+"\n".join(log_text.splitlines()[-25:]))
            result = loadmat(Path(folder)/"result.mat", squeeze_me=True)
        chi, x, y = result["chi"], result["grid_x_primary_m"], result["grid_y_primary_m"]
        if chi.shape != (len(x), len(y)) or not np.isfinite(chi).all() or not np.isfinite(result["data_cost"]):
            raise ValueError("The package's contrast is not a finite array on its grid.")
        if not np.allclose(result["source_m"], row["sources_m"][0], rtol=0, atol=1e-9):
            raise ValueError("The package's source is not at the row's source.")
        image = permittivity_map(chi, x, y, row)
        np.savez_compressed(output/"package_contrast.npz", chi=chi, chi_initial=result["chi_initial"],
                            grid_x_m=x, grid_y_m=y, order="chi[ix, iy] is at (grid_x_m[ix], grid_y_m[iy])")
        np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id=path.stem, method=METHOD,
                            relative_permittivity=image)
        record["settings"].update(matlab_version=str(result["matlab_version"]), threads=int(result["threads"]),
                                  package_grid=[int(n) for n in result["Ninv"]],
                                  package_grid_x_m=[float(x[0]), float(x[-1])],
                                  package_grid_y_m=[float(y[0]), float(y[-1])])
        record.update(status="ok", data_residual=float(np.sqrt(result["data_cost"])),
                      data_residual_is="|measured - Phi * contrast source| / |measured|, final contrast source",
                      data_cost_FS=float(result["data_cost"]), package_last_iteration=last_iteration(log_text),
                      package_seconds=float(result["package_seconds"]),
                      map_range=[float(image.min()), float(image.max())],
                      map_sha256=sha256(output/"map.npz"))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["case_id"], record["status"], round(record["wall_seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="folder of neutral row files")
    parser.add_argument("--output", type=Path, required=True, help="the method folder; <case> is made in it")
    parser.add_argument("--iterations", type=int, required=True, help="MR-CSI iterations (pars.itenum)")
    parser.add_argument("--only", nargs="*", help="case ids; default every row file")
    parser.add_argument("--workers", type=int, default=1, help="rows at once, one MATLAB each")
    parser.add_argument("--threads", type=int, default=4, help="MATLAB compute threads per row")
    parser.add_argument("--work", type=Path, help="folder for the temporary job files; default the system's")
    args = parser.parse_args()
    paths = sorted(p for p in args.inputs.glob("*.npz") if not args.only or p.stem in args.only)
    args.output.mkdir(parents=True, exist_ok=True)
    if args.work:
        args.work.mkdir(parents=True, exist_ok=True)
    jobs = [(p.resolve(), args.output.resolve()/p.stem, args.iterations, args.threads, args.work) for p in paths]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for done in pool.map(run, jobs):
            print(*done, flush=True)


if __name__ == "__main__":
    main()
