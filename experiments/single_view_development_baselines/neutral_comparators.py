"""Run frozen October SingleTX or classical BIM on one native TX0 observation."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import resource
import sys
import tempfile
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASELINES = ROOT / "results/multiple_interfaces/2026-12-01_single_view_development_baselines"
PYTHON = {
    "october": Path("/home/drdeng/miniconda3/envs/up2you/bin/python"),
    "bim": Path("/home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python"),
}
OCTOBER_ADAPTER = "35419946444367b0e8e65f618ec0b11b72d6772685ef26187ec346ce81543551"
OCTOBER_PROVENANCE = "8dc8f9f5d769aa3278ff3e40578155f170457da7714f0906a032e4912f6583a0"
OCTOBER_SETTINGS = "0a57f5bde738b0dfa1a5763ab64ef398256fcf65b71af22d9899a432a8d8f069"
BIM_SETTINGS = "51411b63d5e01a01a596bfdc0963d457d3d63237ef292ec510bc2c24bc6b7397"
BIM_OPERATORS = "03a9a6d29bd52f1434eac3d4e7af7ac8ba5a60024fcf51bee4decd6e52e2cfb9"
ACQUISITION_SHA256 = "1ac7fb29022193f14fa3be40aeb4367034610938e6cfd0bacaf1441893d3d292"
ACQUISITION_FIELDS = """schema release_sha256 transmitter_index sources_m receivers_m wavenumber_per_m
    frequency_hz wave_speed_m_per_s incident_strength incident_convention time_convention
    background_relative_permittivity sampling_box_m grid_x_m grid_y_m grid_axis_order
    dataset_relative_permittivity_range""".split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, expected):
    data = Path(path).read_bytes()
    if expected is not None and sha(data) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return data


def observation(raw):
    import numpy as np

    keys = set(ACQUISITION_FIELDS) | {"case_id", "noise", "scattered", "dataset"}
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        if set(z.files) != keys or len(z.files) != len(keys):
            raise ValueError("Expected exactly the neutral observation fields")
        obs = {k: z[k] for k in ACQUISITION_FIELDS}
        case = z["case_id"].item()
        noise = json.loads(z["noise"].item())["level"]
        field = z["scattered"]
    if not isinstance(case, str) or not case or isinstance(noise, bool) or noise not in (0., 0.05):
        raise ValueError("Expected a case ID and a clean or stored 5% observation")
    if field.shape != (32,) or not np.iscomplexobj(field) or not np.isfinite(field).all():
        raise ValueError("Expected 32 finite complex receiver samples")
    # Pin all shared native fields, including coordinate arrays and convention
    # strings. Scalar/list JSON makes this comparison independent of NPZ packing.
    geometry = {}
    for key, value in obs.items():
        if key == "incident_strength":
            strength = complex(value.item())
            geometry[key] = [strength.real, strength.imag]
        elif value.dtype.kind == "U":
            geometry[key] = value.item()
        elif value.dtype.kind in "fiu":
            geometry[key] = value.astype(np.float64).tolist()
        else:
            raise ValueError(f"Invalid acquisition field {key}")
    encoded = json.dumps(geometry, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if sha(encoded.encode("ascii")) != ACQUISITION_SHA256:
        raise ValueError("Observation differs from the frozen SingleTX acquisition")
    obs["scattered"] = field
    return obs, case, noise


def run_october(raw, case):
    checked(HERE / "october.py", OCTOBER_ADAPTER)
    checked(BASELINES / "october/retrieval.json", OCTOBER_PROVENANCE)
    import october

    runtime = dict(python=platform.python_version(), numpy=october.np.__version__, torch=str(october.torch.__version__))
    if runtime != dict(python="3.10.8", numpy="1.26.4", torch="2.4.1+cu118"):
        raise ValueError("October numerical environment differs from the freeze")
    october.torch.set_num_threads(1)
    october.torch.set_num_interop_threads(1)
    model, conf, settings = october.load_model()
    if sha(json.dumps(settings, sort_keys=True).encode()) != OCTOBER_SETTINGS:
        raise ValueError("October inference settings differ from the freeze")
    start = perf_counter()
    image = october.reconstruct(model, conf, settings, raw, case)
    receipt = dict(method=october.METHOD, method_commit=settings["adapter_commit"], settings_sha256=OCTOBER_SETTINGS,
                   checkpoint_sha256=settings["checkpoint_sha256"], release_commit=settings["release_commit"],
                   release_receipt_sha256=OCTOBER_PROVENANCE, frozen_runner_sha256=OCTOBER_ADAPTER,
                   work=dict(forward_passes=1, pixel_queries=image.size), stop_reason="completed",
                   runtime=runtime, inference_seconds=perf_counter() - start)
    return image, receipt


def run_bim(obs, case):
    import numpy as np

    folder = BASELINES / "classical"
    freeze = json.loads(checked(folder / "settings.json", BIM_SETTINGS))
    settings = freeze["settings"]
    for name, digest in settings["source_sha256"].items():
        checked(ROOT / name, digest)
    for path, digest in settings["external_source_sha256"].items():
        checked(path, digest)
    asset = checked(folder / "scene_free_geometry.npz", BIM_OPERATORS)
    import classical as core

    runtime = dict(executable=sys.executable, python=platform.python_version(), numpy=np.__version__,
                   scipy=core.scipy.__version__, numba_jit=os.environ["NUMBA_DISABLE_JIT"] != "1")
    if runtime != settings["environment"]:
        raise ValueError("BIM numerical environment differs from the freeze")
    start = perf_counter()
    disc = core.BornAdapter(obs)
    with np.load(io.BytesIO(asset), allow_pickle=False) as operators:
        if (not np.array_equal(disc.phi, operators["phi_offset"]) or
                not np.array_equal(disc.uinc[:, 0].reshape(disc.elements).T.ravel(), operators["E_inc_tx0"])):
            raise ValueError("Constructed BIM operators differ from the frozen native asset")
    forward = core.Forward(disc)
    forward.measured = obs["scattered"].astype(complex)[:, None]
    config = core.cfg.Configuration(name=case, frequency=float(obs["frequency_hz"]), wavelength_unit=False,
                                    number_measurements=32, number_sources=1, image_size=[2., 2.],
                                    observation_radius=3., background_permittivity=1., background_conductivity=0.,
                                    perfect_dielectric=True, good_conductor=False)
    data = core.ipt.InputData(name=case, configuration=config, resolution=disc.elements,
                              scattered_field=forward.measured, incident_field=disc.uinc,
                              indicators=[core.rst.NUMBER_ITERATIONS, core.rst.NUMBER_EVALUATIONS])
    solver = core.bim.BornIterativeMethod(forward, core.reg.LeastSquares(cutoff=core.CUTOFF),
                                          core.stopcriteria.StopCriteria(max_iterations=core.UPDATES))
    result = solver.solve(data, disc, print_info=False)
    image = np.asarray(result.rel_permittivity, float)
    if (int(result.number_iterations) != core.UPDATES or image.shape != (64, 64)
            or not np.all(np.isfinite(image) & (image >= 1.) & (image <= 1.5))):
        raise ValueError("Invalid BIM iteration count or permittivity")
    receipt = dict(method="eispy2d_bim", method_commit=freeze["source_commit"], settings_sha256=BIM_SETTINGS,
                   operator_asset_sha256=BIM_OPERATORS, receiver_matrix_sha256=sha(disc.GS.tobytes()),
                   work=dict(outer=int(result.number_iterations), forward_gmres_inner=disc.iterations),
                   stop_reason="fixed_10_updates", runtime=runtime, inference_seconds=perf_counter() - start)
    return image, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", required=True, choices=PYTHON)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", help="Check the caller's expected observation digest before inference")
    parser.add_argument("--output", type=Path, required=True, help="New reconstruction NPZ file")
    args = parser.parse_args()
    python = PYTHON[args.method]
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[key] = "1"
    if sys.executable != str(python):
        os.execv(python, [str(python), "-B", __file__, *sys.argv[1:]])
    start = perf_counter()
    import numpy as np

    sys.path.insert(0, str(HERE))  # frozen modules use sibling imports
    if args.output.exists():
        raise FileExistsError(args.output)
    raw = checked(args.input, args.input_sha256)
    obs, case, level = observation(raw)
    if args.method == "october":
        image, receipt = run_october(raw, case)
    else:
        image, receipt = run_bim(obs, case)
    receipt.update(case_id=case, noise_level=level, input_sha256=sha(raw), native_acquisition_sha256=ACQUISITION_SHA256,
                   wrapper_sha256=sha(Path(__file__).read_bytes()), map_sha256=sha(image.tobytes(order="C")),
                   wall_seconds=perf_counter() - start, peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,
                   cpu_threads=1, gpu=None, notes="Case wall time includes numerical imports, input, asset checks, setup "
                   "and inference. Peak RSS is the worker process high-water mark.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=args.output.parent) as tmp:
        np.savez_compressed(tmp, schema="singletx-reconstruction/1", case_id=case, method=receipt["method"],
                            method_commit=receipt["method_commit"], relative_permittivity=image,
                            wall_seconds=receipt["wall_seconds"], receipts_json=json.dumps(receipt, allow_nan=False))
        tmp.flush()
        os.link(tmp.name, args.output)  # publish a complete output, preserving any concurrent winner
    print(args.output, sha(args.output.read_bytes()))


if __name__ == "__main__":
    main()
