"""Activity 28: one pixel-map comparator on one native MNIST observation.

`bim`      the eispy2d Born iterative method of activity 07, with the contrast bound of the MNIST range, 0 to 1.5.
`learned`  the released October 2026 SingleTX-EISP network for one transmitter, with the authors' MNIST recipe. Its one
           checkpoint was trained on CYLINDER and MNIST together.
Each reads the 32 complex receiver samples and nothing else of the scene. The output map is clipped to the native
range, 1 to 2.5. Rules: docs/iterations/recover_multiple_interfaces/28_compare_cavity_methods/plan.md.
"""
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
BASE = ROOT/"experiments/single_view_development_baselines"
BASELINES = ROOT/"results/multiple_interfaces/2026-12-01_single_view_development_baselines"
PYTHON = dict(learned=Path("/home/drdeng/miniconda3/envs/up2you/bin/python"),
              bim=Path("/home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python"))
RANGE = (1., 2.5)
BIM_OPERATORS = "03a9a6d29bd52f1434eac3d4e7af7ac8ba5a60024fcf51bee4decd6e52e2cfb9"      # the frozen native operators: acquisition only
MNIST_RECIPE = "10db4cdaa1acafa4fd291839156de31718dd7992ddd1d1301ab4fa08e01b3694"       # config/mnist_noise05_N1.yaml of the release
FIELDS = "sources_m receivers_m wavenumber_per_m frequency_hz incident_strength grid_x_m grid_y_m".split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def observation(raw):
    """The acquisition fields the operators need, and the receiver samples. The scene is not in the file."""
    import numpy as np
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        if (z["schema"].item(), int(z["transmitter_index"].item())) != ("singletx-observation/1", 0):
            raise ValueError("Expected a native transmitter-0 observation.")
        if tuple(float(v) for v in z["dataset_relative_permittivity_range"]) != RANGE or float(z["background_relative_permittivity"]) != 1.:
            raise ValueError("Expected the native MNIST range 1 to 2.5 and background 1.")
        obs = {k: z[k] for k in FIELDS}
        obs["scattered"] = z["scattered"]
        case = z["case_id"].item()
    if obs["scattered"].shape != (32,) or not np.iscomplexobj(obs["scattered"]) or not np.isfinite(obs["scattered"]).all():
        raise ValueError("Expected 32 finite complex receiver samples.")
    return obs, case


def run_bim(obs, case, updates, cutoff):
    import numpy as np
    sys.path.insert(0, str(BASE))                         # the frozen activity 07 modules use sibling imports
    import classical as core

    class MnistAdapter(core.BornAdapter):
        """The activity 07 adapter with the contrast bound of this release: 0 to 1.5."""
        def solve(self, *, scattered_field=None, total_field=None, linear_solver=None):
            kernel = self.GS * total_field[:, 0]
            data = scattered_field[:, 0]
            estimate = linear_solver.solve(np.vstack((kernel.real, kernel.imag)), np.r_[data.real, data.imag])
            return np.clip(estimate, 0., RANGE[1]-1.)

    start = perf_counter()
    disc = MnistAdapter(obs)
    asset = (BASELINES/"classical/scene_free_geometry.npz").read_bytes()
    if sha(asset) != BIM_OPERATORS:
        raise ValueError("The frozen native operator asset changed.")
    with np.load(io.BytesIO(asset), allow_pickle=False) as operators:
        if (not np.array_equal(disc.phi, operators["phi_offset"])
                or not np.array_equal(disc.uinc[:, 0].reshape(disc.elements).T.ravel(), operators["E_inc_tx0"])):
            raise ValueError("This acquisition is not the frozen native one.")
    forward = core.Forward(disc)
    forward.measured = obs["scattered"].astype(complex)[:, None]
    config = core.cfg.Configuration(name=case, frequency=float(obs["frequency_hz"]), wavelength_unit=False, number_measurements=32,
                                    number_sources=1, image_size=[2., 2.], observation_radius=3., background_permittivity=1.,
                                    background_conductivity=0., perfect_dielectric=True, good_conductor=False)
    data = core.ipt.InputData(name=case, configuration=config, resolution=disc.elements, scattered_field=forward.measured,
                              incident_field=disc.uinc, indicators=[core.rst.NUMBER_ITERATIONS, core.rst.NUMBER_EVALUATIONS])
    solver = core.bim.BornIterativeMethod(forward, core.reg.LeastSquares(cutoff=cutoff), core.stopcriteria.StopCriteria(max_iterations=updates))
    result = solver.solve(data, disc, print_info=False)
    image = np.asarray(result.rel_permittivity, float)
    if int(result.number_iterations) != updates or image.shape != (64, 64) or not np.isfinite(image).all():
        raise ValueError("Invalid BIM iteration count or map.")
    _, replay = disc.predict(image-1.)                    # the data misfit of the returned map, all 32 receivers
    receipt = dict(method="eispy2d_bim_mnist_range", settings=dict(updates=updates, regularizer="eispy2d LeastSquares", relative_spectral_cutoff=cutoff,
                                                                   contrast_bounds=[0., RANGE[1]-1.], initial_field="native incident"),
                   relative_row_residual_per_update=forward.residuals,
                   final_relative_row_residual=float(np.linalg.norm(replay-forward.measured)/np.linalg.norm(forward.measured)),
                   work=dict(outer=int(result.number_iterations), forward_gmres_inner=disc.iterations), inference_seconds=perf_counter()-start,
                   runtime=dict(python=platform.python_version(), numpy=np.__version__, scipy=core.scipy.__version__))
    return image, receipt


def run_learned(raw, case):
    import numpy as np
    sys.path.insert(0, str(BASE))
    import october
    torch = october.torch
    runtime = dict(python=platform.python_version(), numpy=np.__version__, torch=str(torch.__version__))
    if runtime != dict(python="3.10.8", numpy="1.26.4", torch="2.4.1+cu118"):
        raise ValueError("The numerical environment differs from the one frozen for this network.")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    retrieval = json.loads((october.OUTPUT/"retrieval.json").read_text())
    code = october.CACHE/"code"
    for filename, digest in retrieval["source_files_sha256"].items():
        if not filename.startswith("config/"):
            october.verified_bytes(code/filename, digest)
    recipe = code/"config/mnist_noise05_N1.yaml"          # the authors' MNIST test recipe; it names the same shared checkpoint
    october.verified_bytes(recipe, MNIST_RECIPE)
    weights = october.CACHE/retrieval["checkpoint"]["zip_member_and_extracted_path"]
    october.verified_bytes(weights, retrieval["checkpoint"]["sha256"])
    sys.path.insert(0, str(code))
    from config import configuration, parser
    from engine import load_weights, read_checkpoint, set_seed
    from model import NeRF
    args = parser(training=False).parse_args(["--config", str(recipe), "--test-noise", "0"])
    if (code/args.checkpoint).resolve() != weights.resolve():
        raise ValueError("The MNIST recipe selected a different checkpoint.")
    payload = read_checkpoint(weights)
    conf = configuration(args, payload.get("evaluation_config", payload["config"]))
    set_seed(conf.seed)
    model = NeRF(**payload["model_spec"]).eval()
    load_weights(model, payload)
    settings = dict(model_spec=payload["model_spec"], data_signature=payload["data_signature"])
    start = perf_counter()
    raw_map = october.reconstruct(model, conf, settings, raw, case)
    image = np.clip(raw_map, *RANGE)
    receipt = dict(method="singletx_october_2026_mnist_noise05_N1", release_commit=retrieval["source_commit"], recipe_sha256=MNIST_RECIPE,
                   checkpoint_sha256=retrieval["checkpoint"]["sha256"], config=conf.to_dict(), raw_map_min=float(raw_map.min()),
                   raw_map_max=float(raw_map.max()), clipped_to=list(RANGE), work=dict(forward_passes=1, pixel_queries=int(image.size)),
                   inference_seconds=perf_counter()-start, runtime=runtime)
    return image, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", required=True, choices=PYTHON)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", help="the expected observation digest")
    parser.add_argument("--output", type=Path, required=True, help="a new reconstruction NPZ file")
    parser.add_argument("--updates", type=int, default=10)
    parser.add_argument("--cutoff", type=float, default=.05)
    args = parser.parse_args()
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[key] = "1"
    if sys.executable != str(PYTHON[args.method]):
        os.execv(PYTHON[args.method], [str(PYTHON[args.method]), "-B", __file__, *sys.argv[1:]])
    start = perf_counter()
    import numpy as np
    if args.output.exists():
        raise FileExistsError(args.output)
    raw = args.input.read_bytes()
    if args.input_sha256 is not None and sha(raw) != args.input_sha256:
        raise ValueError("The observation does not match its expected SHA-256.")
    obs, case = observation(raw)
    image, receipt = run_learned(raw, case) if args.method == "learned" else run_bim(obs, case, args.updates, args.cutoff)
    image = np.clip(image, *RANGE)
    receipt.update(case_id=case, input_sha256=sha(raw), wrapper_sha256=sha(Path(__file__).read_bytes()), map_sha256=sha(image.tobytes(order="C")),
                   wall_seconds=perf_counter()-start, peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20, cpu_threads=1, gpu=None)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=args.output.parent) as tmp:
        np.savez_compressed(tmp, schema="singletx-reconstruction/1", case_id=case, method=receipt["method"], relative_permittivity=image,
                            wall_seconds=receipt["wall_seconds"], receipts_json=json.dumps(receipt, allow_nan=False))
        tmp.flush()
        os.link(tmp.name, args.output)
    print(args.output, receipt["method"], f"{receipt['wall_seconds']:.2f} s")


if __name__ == "__main__":
    main()
