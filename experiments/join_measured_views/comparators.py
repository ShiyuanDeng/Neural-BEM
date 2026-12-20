"""Plan 05 of assess_shape_tracking_ideas: the comparators on all views of a block at once.

Each function takes the row files of one block and writes ``record.json`` and ``map.npz`` into a new folder. It reads the
row files and nothing else: no truth, no scoring code, no measured table. A run that fails is recorded and gets no map;
nothing is raised.

- MR-CSI: activity 37's wrapper of the CC-CSI package (``run_mrcsi.py``) with every view of the block in one call, through
  ``run_mrcsi_views.m``. The package's own configuration and ``MR_CSI_Brent`` are unchanged; the number of sources is the
  only difference from the one-row driver.
- BIM: activity 37's eispy2d Born iterative method (``run_bim.py``) with one source per row. Each row keeps its own
  operator of activity 37, so its own source and receivers; the least squares of an update takes every row at once.
  ``bim`` starts a fresh one-thread process of the python that has eispy2d's needs, so any python can call it.
- GauGal: its own Fresnel solver (``~/Gau-Gal``; put its ``src`` on PYTHONPATH) with one transmitter per row, through
  activity 37's row adapter (``run_gaugal.py``) and one of its authors' config files as it is. Only the data, their
  frequency and the source scale come from the rows. The scale is activity 37's rule for the transmitters given: the size
  of the rows' table factor times sqrt(transmitters of the config's table / rows given), so the table's own factor when
  every view is given.

Plan: docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.comparators mrcsi --rows DIR/FoamDielInt_tx*.npz \
        --output DIR --iterations 2048 --threads 4
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.comparators bim --rows DIR/FoamDielInt_tx*.npz \
        --output DIR --updates 10 --cutoff 0.02
    PYTHONPATH=solvers:.:$HOME/Gau-Gal/src python -m experiments.join_measured_views.comparators gaugal \
        --rows DIR/FoamDielInt_tx*.npz --output DIR --config configs/fresnel_int_5ghz.json --label "what this config is"
"""
import argparse
import json
import os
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
SCHEMA = "fresnel-reconstruction/1"
BIM_PYTHON = "/home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python"     # has numba and statsmodels, eispy2d's needs
ONE_THREAD = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS")
SHARED = ("table_sha256", "layout_rule", "frequency_hz", "wavenumber_per_m", "incident_strength", "calibration_factor",
          "background_relative_permittivity", "relative_permittivity_range", "sampling_box_m", "grid_x_m", "grid_y_m")


def block_rows(paths):
    """The rows of one block, in the order given: one table, one frequency, one grid, each transmitter once."""
    rows = [R.read_row(path) for path in paths]
    labels = [int(row["transmitter_label"]) for row in rows]
    if not rows or len(set(labels)) != len(labels):
        raise ValueError("Expected the rows of one block, each transmitter once.")
    differ = [key for key in SHARED if any(not np.array_equal(row[key], rows[0][key]) for row in rows)]
    if differ:
        raise ValueError(f"The rows are not one block: they differ in {differ}.")
    return rows


def write_map(output, record, image):
    """The map on the rows' grid, and its range and hash into the record."""
    np.savez_compressed(output/"map.npz", schema=SCHEMA, case_id="+".join(record["cases"])[:120], method=record["method"],
                        relative_permittivity=image)
    record.update(map_range=[float(image.min()), float(image.max())], map_sha256=M.sha256(output/"map.npz"))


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


class BornViews:
    """eispy2d's operator interface on several rows: activity 37's ``BornAdapter`` of each row, side by side.

    A field is an array with one column per row, in row order. A row's column goes through that row's own operator, so
    each source keeps its own receivers. Only ``solve`` joins the rows: one real contrast per pixel, fitted to both
    quadratures of every row at once. With one row, every call is activity 37's.
    """

    def __init__(self, parts):
        self.parts, self.elements, self.contrast_bounds = parts, parts[0].elements, parts[0].contrast_bounds
        self.uinc = np.hstack([part.uinc for part in parts])

    def incident_field(self, resolution, configuration):
        return self.uinc.copy()

    def predict(self, contrast):
        total, scattered = zip(*(part.predict(contrast) for part in self.parts))
        return np.hstack(total), np.hstack(scattered)

    def solve(self, *, scattered_field=None, total_field=None, linear_solver=None):
        kernel = np.vstack([part.GS*total_field[:, s] for s, part in enumerate(self.parts)])
        data = scattered_field.T.ravel()                             # row after row, as the kernel
        matrix = np.vstack((kernel.real, kernel.imag))
        estimate = linear_solver.solve(matrix, np.r_[data.real, data.imag])
        return np.clip(estimate, *self.contrast_bounds)

    def contrast_image(self, coefficients, resolution):
        return np.reshape(coefficients, self.elements)

    def total_image(self, field, resolution):
        return field

    def scattered_field(self, contrast, total_field):
        return np.hstack([part.scattered_field(contrast, total_field[:, [s]]) for s, part in enumerate(self.parts)])


def bim_views(rows, updates, cutoff):
    """``run_bim.reconstruct`` with one source per row: the map, the residual over all rows after each update, and the
    inner forward iterations of each update, row by row."""
    from experiments.test_measured_fresnel_targets import run_bim as B
    first, name = rows[0], "+".join(str(row["case_id"]) for row in rows)
    low, high = (float(v) for v in first["relative_permittivity_range"])
    background = float(first["background_relative_permittivity"])
    adapter = BornViews([B.BornAdapter(row, (low-background, high-background)) for row in rows])
    measured = np.stack([row["scattered"].astype(complex) for row in rows], axis=1)
    forward = B.Forward(adapter, measured)
    side = np.ptp(np.asarray(first["sampling_box_m"], float), axis=0)
    # eispy2d keeps these as labels; the geometry that is used is the adapter's.
    config = B.cfg.Configuration(name=name, frequency=float(first["frequency_hz"]), wavelength_unit=False,
                                 number_measurements=len(measured), number_sources=len(rows),
                                 image_size=[float(side[1]), float(side[0])],
                                 observation_radius=float(np.linalg.norm(first["receivers_m"], axis=1).mean()),
                                 background_permittivity=background, background_conductivity=0.,
                                 perfect_dielectric=True, good_conductor=False)
    data = B.ipt.InputData(name=name, configuration=config, resolution=adapter.elements, scattered_field=measured,
                           incident_field=adapter.uinc, indicators=[B.rst.NUMBER_ITERATIONS, B.rst.NUMBER_EVALUATIONS])
    solver = B.bim.BornIterativeMethod(forward, B.reg.LeastSquares(cutoff=cutoff),
                                       B.stopcriteria.StopCriteria(max_iterations=updates))
    result = solver.solve(data, adapter, print_info=False)
    image = np.asarray(result.rel_permittivity, float)
    if (int(result.number_iterations) != updates or image.shape != adapter.elements
            or not np.all(np.isfinite(image) & (image >= low) & (image <= high))):
        raise ValueError("Invalid update count or permittivity.")
    return image, forward.residuals, [[part.iterations[update] for part in adapter.parts] for update in range(updates)]


def bim_here(paths, output, updates, cutoff):
    """The work of ``bim``, in this process and in the folder ``bim`` made. The process must have started with one thread."""
    paths, output = [Path(path) for path in paths], Path(output)
    started = perf_counter()
    record = dict(method="bim_views", cases=[path.stem for path in paths])
    try:
        if any(os.environ.get(name) != "1" for name in ONE_THREAD):
            raise RuntimeError("BIM must start with one thread. Call bim(), which starts such a process.")
        import resource
        from experiments.test_measured_fresnel_targets import run_bim as B
        rows = block_rows(paths)
        record.update(input_sha256=[row["sha256"] for row in rows],
                      source_sha256={name: M.sha256(ROOT/name) for name in (MODULES[0], *B.MODULES)},
                      source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                      settings=dict(B.settings(updates, cutoff, rows[0]), sources=len(rows),
                                    frequency_ghz=float(rows[0]["frequency_hz"])/1e9,
                                    transmitter_labels=[int(row["transmitter_label"]) for row in rows],
                                    receivers_per_source=[len(row["receivers_m"]) for row in rows],
                                    joined="one least squares per update over every row; each row its own operator"))
        image, residuals, inner = bim_views(rows, updates, cutoff)
        write_map(output, record, image)
        record.update(status="ok", stop_reason=f"fixed_{updates}_updates", work=dict(outer=updates, forward_gmres_inner=inner),
                      relative_residual_per_update=residuals,
                      peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(solve_seconds=perf_counter()-started,
                  notes="solve_seconds covers reading the rows, building the operators and solving, as activity 37's time. "
                        "wall_seconds is the whole call, with the start of the process and its imports.")
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")


def bim(paths, output, updates=10, cutoff=0.02):
    """BIM on every given row at once. 10 updates and cutoff 0.02 are activity 37's.

    The work runs in a fresh process of the python that has eispy2d's needs, started with one thread, as each row of
    activity 37 had. So any python can call this, and the caller's environment stays as it was.
    """
    paths, output = [Path(path).resolve() for path in paths], Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    try:
        command = [BIM_PYTHON, "-m", "experiments.join_measured_views.comparators", "bim", "--here", "--output", str(output),
                   "--updates", str(int(updates)), "--cutoff", repr(float(cutoff)), "--rows", *map(str, paths)]
        env = dict(os.environ, PYTHONPATH=f"{ROOT/'solvers'}:{ROOT}", PYTHONDONTWRITEBYTECODE="1",
                   **dict.fromkeys(ONE_THREAD, "1"))
        with (output/"bim.log").open("w") as log:
            code = subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
        if not (output/"record.json").is_file():
            last = (output/"bim.log").read_text(errors="replace").splitlines()[-25:]
            raise RuntimeError(f"The BIM process wrote no record; exit code {code}; end of its log:\n"+"\n".join(last))
        record = json.loads((output/"record.json").read_text())
    except Exception:
        record = dict(method="bim_views", cases=[path.stem for path in paths], status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["status"], round(record["wall_seconds"], 1)


def gaugal_model(rows, config, device, dtype):
    """GauGal's ``FresnelModel`` with one transmitter per row, in row order, and the scale the rows are given.

    Each row goes through activity 37's ``build_model`` as it is stored, at the rows' own frequency; the one-transmitter
    models are then stacked on their common ring of 360 receiver slots. The scale multiplies the data and the source
    alike. It is activity 37's rule for the transmitters given here: GauGal's data term grows with the scale squared
    times the number of transmitters, and the config was set for every transmitter of its table at the table's scale.
    """
    import torch
    from dataclasses import replace
    from experiments.test_measured_fresnel_targets import run_gaugal as G
    parts = [G.build_model(row, dict(config, frequency_ghz=float(row["frequency_hz"])/1e9), device, dtype, "unit")
             for row in rows]
    first = parts[0]
    if any(part.amp != first.amp or not torch.equal(part.x_receive, first.x_receive)
           or not torch.equal(part.y_receive, first.y_receive) for part in parts):
        raise ValueError("The rows must share one source strength and one ring of receiver slots.")
    table = Path(config["input"]).stem
    if table != Path(R.TARGETS[str(rows[0]["target"])]["file"]).stem:
        raise ValueError("The config was made for another table than the rows'.")
    scale = abs(complex(rows[0]["calibration_factor"]))*float(np.sqrt(G.TABLE_VIEWS[table]/len(rows)))

    def stack(name):
        return torch.cat([getattr(part, name) for part in parts])
    name = f"{rows[0]['target']}_{first.frequency_ghz:g}GHz_{len(rows)}tx"
    model = replace(first, file_name=name, data=scale*stack("data"), receiver_mask=stack("receiver_mask"),
                    x_transmit=stack("x_transmit"), y_transmit=stack("y_transmit"), amp=complex(scale*first.amp))
    return model, scale


def gaugal(paths, output, config, label):
    """GauGal's Fresnel solver on every given row at once, with one of its authors' config files as it is.

    ``config`` is the file's path inside the GauGal checkout, such as ``configs/fresnel_int_5ghz.json``. ``label`` says in
    words what the config is to these rows; it goes into the record.
    """
    paths, output = [Path(path) for path in paths], Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    record = dict(method="gaugal_views", cases=[path.stem for path in paths], label=str(label))
    try:
        import platform
        import torch
        import gaugal as package
        from gaugal.cli import _case_settings
        from gaugal.paper2d.collocation import build_gaussian_collocation_model
        from gaugal.paper2d.reconstruct import paper_options, reconstruct_case
        from gaugal.paper2d.settings import SolverControls
        from experiments.test_measured_fresnel_targets import run_gaugal as G
        checkout = Path(package.__file__).resolve().parents[2]
        file = (checkout/config).resolve()
        values = json.loads(file.read_text())
        status = ["git", "--no-optional-locks", "status", "--porcelain", "--ignored", "--", str(file)]
        if checkout not in file.parents or subprocess.check_output(status, cwd=checkout, text=True).strip():
            raise ValueError(f"{config} is not a committed, unchanged file of the GauGal checkout.")
        # What identifies the GauGal code is activity 37's; its config entries are replaced by the file given here.
        source = dict(G.gaugal_source("int")[1], config_file=str(file.relative_to(checkout)), config_sha256=G.sha256(file))
        rows = block_rows(paths)
        device, precision = values.get("device", "cuda"), values.get("precision", "single")
        if str(device).startswith("cuda") and not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is not available")
        dtype = {"single": torch.complex64, "double": torch.complex128}[precision]
        gpu = torch.cuda.get_device_name(device) if str(device).startswith("cuda") else None
        names = (MODULES[0], "experiments/test_measured_fresnel_targets/run_gaugal.py",
                 "experiments/test_measured_fresnel_targets/fresnel_rows.py")
        record.update(input_sha256=[row["sha256"] for row in rows], source_sha256={name: M.sha256(ROOT/name) for name in names},
                      source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                      settings=dict(config=values, **source, device=device, precision=precision,
                                    python=platform.python_version(), torch=torch.__version__, gpu=gpu))
        options = paper_options(_case_settings(values), SolverControls())
        model, scale = gaugal_model(rows, values, device, dtype)
        record["model"] = dict(
            transmitters=len(rows), transmitter_labels=[int(row["transmitter_label"]) for row in rows],
            receiver_slots=R.RING, receivers_in_mask=int(model.receiver_mask.sum()), frequency_ghz=model.frequency_ghz,
            config_frequency_ghz=float(values["frequency_ghz"]),
            amplitude_rule="size of the rows' table factor * sqrt(transmitters of the config's table / rows given)",
            table_factor_size=abs(complex(rows[0]["calibration_factor"])),
            config_table_transmitters=G.TABLE_VIEWS[Path(values["input"]).stem], scale=scale,
            amp=[model.amp.real, model.amp.imag], conjugated=False, truth_placeholder="background only",
            pixels=model.nx, length_m=model.length, data_norm=float(torch.linalg.vector_norm(model.data)),
            config_values_not_used=["input (its table's name only)", "output", "sample", "sensor_radius_m",
                                    "frequency_ghz (the rows' is used)"])
        result = reconstruct_case(model, values["case"], model.file_name, output/"native", options,
                                  build_gaussian_collocation_model, visualize_final=False)
        with np.load(result.prediction_path) as native:
            contrast = native["reconstruction"]
        write_map(output, record, G.sample_map(rows[0], model, contrast))
        record.update(status="ok", relative_data_residual=result.rel_data_error,
                      gaugal_result={key: value for key, value in vars(result).items() if key not in G.NOT_SCORES},
                      native_peak_relative_permittivity=float(1.0+contrast.max()))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["status"], round(record["wall_seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("method", choices=("mrcsi", "bim", "gaugal"))
    parser.add_argument("--rows", nargs="+", type=Path, required=True, help="the row files of one block, in view order")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--iterations", type=int, default=2048, help="MR-CSI")
    parser.add_argument("--threads", type=int, default=4, help="MR-CSI")
    parser.add_argument("--updates", type=int, default=10, help="BIM: fixed number of Born updates")
    parser.add_argument("--cutoff", type=float, default=0.02, help="BIM: relative spectral cutoff of the least squares")
    parser.add_argument("--here", action="store_true", help="BIM, internal: this is the process that bim() started")
    parser.add_argument("--config", help="GauGal: its authors' config file, a path inside its checkout")
    parser.add_argument("--label", help="GauGal: what the config is to these rows, in words, for the record")
    args = parser.parse_args()
    if args.method == "bim" and args.here:
        return bim_here(args.rows, args.output, args.updates, args.cutoff)      # the rows in the order bim() was given
    if args.method == "gaugal" and not (args.config and args.label):
        parser.error("GauGal needs --config and --label.")
    rows = sorted(args.rows)
    done = (mrcsi(rows, args.output, args.iterations, args.threads) if args.method == "mrcsi"
            else bim(rows, args.output, args.updates, args.cutoff) if args.method == "bim"
            else gaugal(rows, args.output, args.config, args.label))
    print(*done, flush=True)


if __name__ == "__main__":
    main()
