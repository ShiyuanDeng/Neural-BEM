"""Activity 37: GauGal on neutral Fresnel row files, one transmitter per row.

GauGal is a collaborator's regularised pixel inverse (``~/Gau-Gal``; put its ``src`` on PYTHONPATH). Its
Fresnel model object is built here from one row file instead of a measured table, then handed unchanged to
the calls its command line makes: ``paper_options``, ``build_gaussian_collocation_model``,
``reconstruct_case``, with one of its authors' 5 GHz configs. Nothing of GauGal is edited or written to.

How a row becomes GauGal's model (file and line numbers of Gau-Gal at 3ec2627):
- Field convention. GauGal's Green function is (i/4) H0^(1) (``collocation.py`` 1988-1990, ``fresnel.py``
  182-183), the exp(-i w t) convention of the row, so the row's values are passed without conjugation.
  GauGal conjugates a measured table for the same reason (``fresnel.py`` 113-122).
- Amplitude. GauGal's incident field is ``amp`` times that Green function (``fresnel.py`` 130-140,
  ``collocation.py`` 260) and its data are total minus incident, not divided by ``amp`` (``fresnel.py`` 124).
  The row is calibrated to a unit line source, so its values go with ``amp`` 1. Multiplying ``amp`` and the
  data by one number is the same scene. GauGal is not blind to that number: its fixed step multiplies a
  gradient that grows with its square, and its linear solver divides with an absolute floor (``reconstruct.py``
  168, ``collocation.py`` 1613-1615). ``--amplitude`` names the number, with no truth in any rule:
  ``unit`` 1, the row as it is; ``table`` the row's ``calibration_factor``, the scale of the table the row was
  cut from, which is what GauGal's own loader holds; ``origin`` the number that gives the incident field
  magnitude 1 at the origin.
- Receivers. GauGal keeps 360 slots per transmitter and a mask of the measured ones, which multiplies the
  prediction and the residual (``collocation.py`` 1107-1131). Here: one row of 360 slots, the row's 241 values at
  their labels, the mask true there. Positions are the row's; the 119 masked slots lie on the row's ring.
- Truth. The object needs ``nominal_truth``. It gets the background. GauGal uses it only after the solve, for
  its own scores, plot and saved file (``reconstruct.py`` 211, 269, 314); those scores mean nothing here.
- Map. GauGal renders contrast at its pixel points, ``recon[iy, ix]`` at ``(x[ix], y[iy])`` with both axes
  ascending (``fresnel.py`` 95-97, ``collocation.py`` 1965). It is sampled at the row's 64 x 64 pixel centres by
  bilinear interpolation, with 1 added.

This file reads the row and GauGal. It imports no truth and no scoring code.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import inspect
import json
import platform
import subprocess
import sys
import traceback
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

sys.dont_write_bytecode = True                   # the Gau-Gal checkout is read only, caches included

import numpy as np  # noqa: E402
from scipy.special import hankel1  # noqa: E402

from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402

METHOD = "gaugal"
AMPLITUDES = ("unit", "table", "origin", "authors")
TABLE_FACTOR_5GHZ = 22.8       # size of the incident-only factor of each measured table at 5 GHz (22.80 to 22.83)
TABLE_VIEWS = {"FoamDielIntTM": 8, "FoamDielExtTM": 8, "FoamTwinDielTM": 18}    # transmitters each config was set for
CONFIGS = {name: f"fresnel_{name}_5ghz.json" for name in ("int", "ext", "twin")}
NOT_SCORES = ("snr_db", "rrmse", "psnr", "ssim")    # GauGal's scores against the background placeholder


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def gaugal_source(name):
    """The chosen config and what identifies the GauGal code that runs."""
    import gaugal
    root = Path(gaugal.__file__).resolve().parents[2]
    path = root/"configs"/CONFIGS[name]

    def git(*words):
        return subprocess.check_output(["git", "--no-optional-locks", *words], cwd=root, text=True).strip()
    return json.loads(path.read_text()), dict(
        config_file=f"configs/{path.name}", config_sha256=sha256(path), gaugal_commit=git("rev-parse", "HEAD"),
        gaugal_tracked_changes=git("status", "--porcelain", "--untracked-files=no").splitlines(),
        gaugal_core_sha256={p.name: sha256(p) for p in sorted((root/"src/gaugal/paper2d").glob("*.py"))})


def gain(row, rule, config=None):
    """The number that multiplies the unit-source row and its source alike. Only its size matters to GauGal."""
    if rule == "unit":
        return 1.0
    if rule == "authors":
        # The config's step was set for every transmitter of its table, at the table's own scale. GauGal's data
        # term grows with the amplitude squared times the number of transmitters. So one transmitter at
        # sqrt(transmitters) times the table's scale keeps the operating point the config was made for.
        return TABLE_FACTOR_5GHZ*float(np.sqrt(TABLE_VIEWS[Path(config["input"]).stem]))
    if rule == "table":
        return complex(row["calibration_factor"])
    if rule != "origin":
        raise ValueError(f"Unknown amplitude rule {rule!r}.")
    reach = float(row["wavenumber_per_m"])*float(np.linalg.norm(row["sources_m"][0]))
    return 1.0/abs(complex(row["incident_strength"])*0.25j*hankel1(0, reach))


def build_model(row, config, device, dtype, rule="unit"):
    """GauGal's FresnelModel for the row's one transmitter. The grid follows ``build_fresnel_model``."""
    import torch
    from gaugal.paper2d.fresnel import FresnelModel, build_fresnel_model
    ghz = float(row["frequency_hz"])/1e9
    if ghz != float(config["frequency_ghz"]):
        raise ValueError("The row is not at the config's frequency.")
    wavelength = 299_792_458.0/ghz/1e9
    kb = 2.0*np.pi/wavelength
    if abs(kb-float(row["wavenumber_per_m"])) > 1e-9*kb:
        raise ValueError("GauGal's wavenumber differs from the row's.")
    n = int(config["image_size"])
    length = inspect.signature(build_fresnel_model).parameters["length"].default   # the command line passes none
    step = length/n
    pixels = np.arange(-n/2, n/2)*step
    xx, yy = np.meshgrid(pixels, pixels)

    ring = R.positions_m(1, str(row["layout_rule"]))[1]         # the 360 slots of the row's layout
    slots = row["receiver_label"]-1
    if len(set(slots.tolist())) != R.RECEIVERS or not np.allclose(ring[slots], row["receivers_m"], rtol=0, atol=1e-9):
        raise ValueError("The row's receivers are not slots of its layout rule.")
    ring[slots] = row["receivers_m"]
    data, mask = np.zeros((1, R.RING), complex), np.zeros((1, R.RING), bool)
    scale = gain(row, rule, config)
    data[0, slots], mask[0, slots] = scale*row["scattered"], True

    real = torch.float32 if dtype == torch.complex64 else torch.float64

    def to(values, kind=real):
        return torch.as_tensor(values, device=device, dtype=kind)
    return FresnelModel(
        file_name=str(row["case_id"]), frequency_ghz=ghz, wavelength=wavelength, kb=kb, length=length, nx=n, ny=n,
        dx=step, dy=step, x=to(pixels), y=to(pixels), xx=to(xx), yy=to(yy), data=to(data, dtype),
        receiver_mask=torch.as_tensor(mask, device=device), nominal_truth=to(np.zeros((n, n))),
        x_transmit=to(row["sources_m"][:, 0]), y_transmit=to(row["sources_m"][:, 1]),
        x_receive=to(ring[:, 0]), y_receive=to(ring[:, 1]), amp=complex(scale*row["incident_strength"]))


def sample_map(row, model, contrast):
    """Relative permittivity at the row's pixel centres: ``[row, column]`` at ``(grid_x_m[column], grid_y_m[row])``."""
    from scipy.interpolate import RegularGridInterpolator
    y, x = model.y.cpu().numpy().astype(float), model.x.cpu().numpy().astype(float)
    grid_y, grid_x = np.meshgrid(row["grid_y_m"], row["grid_x_m"], indexing="ij")
    image = RegularGridInterpolator((y, x), 1.0+contrast.astype(float), method="linear")(np.stack([grid_y, grid_x], -1))
    return np.clip(image, *row["relative_permittivity_range"])


def run(path, output, config, source, rule):
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    record = dict(method=METHOD, case_id=path.stem)
    try:
        import torch
        from gaugal.cli import _case_settings
        from gaugal.paper2d.collocation import build_gaussian_collocation_model
        from gaugal.paper2d.reconstruct import paper_options, reconstruct_case
        from gaugal.paper2d.settings import SolverControls
        row = R.read_row(path)
        device = config.get("device", "cuda")
        if str(device).startswith("cuda") and not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is not available")
        precision = config.get("precision", "single")
        dtype = {"single": torch.complex64, "double": torch.complex128}[precision]
        gpu = torch.cuda.get_device_name(device) if str(device).startswith("cuda") else None
        record.update(input_sha256=row["sha256"], settings=dict(
            config=config, **source, device=device, precision=precision, python=platform.python_version(),
            torch=torch.__version__, gpu=gpu))
        options = paper_options(_case_settings(config), SolverControls())
        model = build_model(row, config, device, dtype, rule)
        record["model"] = dict(
            transmitters=1, receiver_slots=R.RING, receivers_in_mask=int(model.receiver_mask.sum()),
            amplitude_rule=rule, amp=[model.amp.real, model.amp.imag], conjugated=False,
            truth_placeholder="background only", pixels=model.nx, length_m=model.length,
            data_norm=float(torch.linalg.vector_norm(model.data)),
            config_values_not_used=["input", "output", "sample", "sensor_radius_m"])
        result = reconstruct_case(model, config["case"], path.stem, output/"native", options,
                                  build_gaussian_collocation_model, visualize_final=False)
        with np.load(result.prediction_path) as native:
            contrast = native["reconstruction"]
        image = sample_map(row, model, contrast)
        np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id=path.stem, method=METHOD,
                            relative_permittivity=image)
        record.update(status="ok", relative_data_residual=result.rel_data_error,
                      gaugal_result={k: v for k, v in asdict(result).items() if k not in NOT_SCORES},
                      native_peak_relative_permittivity=float(1.0+contrast.max()),
                      map_sha256=sha256(output/"map.npz"))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record["wall_seconds"] = perf_counter()-started
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record["case_id"], record["status"], record.get("relative_data_residual"), round(record["wall_seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="folder of neutral row files")
    parser.add_argument("--output", type=Path, required=True, help="one folder per row is made here")
    parser.add_argument("--config", choices=sorted(CONFIGS), required=True, help="GauGal's 5 GHz config, by target")
    parser.add_argument("--amplitude", choices=AMPLITUDES, default="unit", help="see the notes above")
    parser.add_argument("--only", nargs="*", help="case ids; default every row file")
    args = parser.parse_args()
    config, source = gaugal_source(args.config)
    paths = sorted(p for p in args.inputs.glob("*.npz") if not args.only or p.stem in args.only)
    args.output.mkdir(parents=True, exist_ok=True)
    for path in paths:
        print(*run(path, args.output/path.stem, config, source, args.amplitude), flush=True)


if __name__ == "__main__":
    main()
