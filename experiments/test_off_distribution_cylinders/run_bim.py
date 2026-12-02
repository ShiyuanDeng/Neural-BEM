"""Activity 38: BIM, 10 updates, on the observation files, with the contrast limit taken from the file's range.

The frozen core of activity 12 does the work (experiments/single_view_development_baselines/classical.py:
eispy2d BornIterativeMethod, 10 updates, least squares with cutoff 0.05, started from the empty map).
Two things differ. The contrast is limited to the file's range field minus the background instead of a
fixed 0 to 0.5. And its forward solve has this activity's step limit (scenes.GMRES) instead of 40 x 10
steps; a solve that still does not converge is recorded as a numerical failure, and the row gets no map.
With the release's range and rows the maps are the saved ones, and --reproduce checks that. The locked wrapper's identity checks (release acquisition hash, noise 0 or 5%, map at most
1.5) are left out; its pins of code, settings and environment are kept.

eispy2d needs its own python; the script re-executes itself in it.
    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/run_bim.py [--throwaway] [--groups ...]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import os
import platform
import sys
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[name] = "1"
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
BASELINES = ROOT/"experiments/single_view_development_baselines"
FINAL = ROOT/"results/multiple_interfaces/2026-12-01_run_final_single_view_comparison"
PYTHON = "/home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python"
REPRODUCE = [(condition, case) for condition in ("evaluation", "evaluation_noise05") for case in ("c0710", "c0327")]
METHOD, SCHEMA = "bim", "singletx-reconstruction/1"


def load_core():
    """The frozen BIM module with its pins checked, and an adapter whose contrast limit is a parameter."""
    import json
    import numpy as np
    from experiments.single_view_development_baselines import neutral_comparators as frozen
    sys.path.insert(0, str(BASELINES))                           # the frozen module uses sibling imports
    folder = frozen.BASELINES/"classical"
    freeze = json.loads(frozen.checked(folder/"settings.json", frozen.BIM_SETTINGS))
    settings = freeze["settings"]
    for name, digest in settings["source_sha256"].items():
        frozen.checked(ROOT/name, digest)
    for path, digest in settings["external_source_sha256"].items():
        frozen.checked(path, digest)
    import classical as core
    runtime = dict(executable=sys.executable, python=platform.python_version(), numpy=np.__version__,
                   scipy=core.scipy.__version__, numba_jit=os.environ["NUMBA_DISABLE_JIT"] != "1")
    if runtime != settings["environment"]:
        raise ValueError("BIM numerical environment differs from the freeze.")

    class RangeAdapter(core.BornAdapter):
        """classical.BornAdapter with its fixed contrast limit of 0.5 replaced by the file's."""

        def __init__(self, obs, contrast_limit):
            super().__init__(obs)
            self.contrast_limit = float(contrast_limit)

        def solve(self, *, scattered_field=None, total_field=None, linear_solver=None):
            kernel = self.GS*total_field[:, 0]
            matrix = np.vstack((kernel.real, kernel.imag))
            data = scattered_field[:, 0]
            estimate = linear_solver.solve(matrix, np.r_[data.real, data.imag])
            return np.clip(estimate, 0.0, self.contrast_limit)

        def predict(self, contrast):
            from experiments.test_off_distribution_cylinders import scenes as SC
            return SC.limited_predict(self, contrast)

    pins = dict(method="eispy2d_bim", updates=core.UPDATES, relative_spectral_cutoff=core.CUTOFF,
                settings_sha256=frozen.BIM_SETTINGS, source_commit=freeze["source_commit"], runtime=runtime)
    return core, RangeAdapter, pins


def reconstruct(core, adapter_class, obs):
    """One map, the row residual after each update, and the contrast limit used."""
    import numpy as np
    low, high = (float(v) for v in obs["dataset_relative_permittivity_range"])
    background = float(obs["background_relative_permittivity"])
    if low != background:
        raise ValueError("The range must start at the background.")
    adapter = adapter_class(obs, high-background)
    forward = core.Forward(adapter)
    forward.measured = obs["scattered"].astype(complex)[:, None]
    config = core.cfg.Configuration(name=obs["case"], frequency=float(obs["frequency_hz"]), wavelength_unit=False,
                                    number_measurements=32, number_sources=1, image_size=[2., 2.],
                                    observation_radius=3., background_permittivity=1., background_conductivity=0.,
                                    perfect_dielectric=True, good_conductor=False)
    data = core.ipt.InputData(name=obs["case"], configuration=config, resolution=adapter.elements,
                              scattered_field=forward.measured, incident_field=adapter.uinc,
                              indicators=[core.rst.NUMBER_ITERATIONS, core.rst.NUMBER_EVALUATIONS])
    solver = core.bim.BornIterativeMethod(forward, core.reg.LeastSquares(cutoff=core.CUTOFF),
                                          core.stopcriteria.StopCriteria(max_iterations=core.UPDATES))
    result = solver.solve(data, adapter, print_info=False)
    image = np.asarray(result.rel_permittivity, float)
    if (int(result.number_iterations) != core.UPDATES or image.shape != (64, 64)
            or not np.all(np.isfinite(image) & (image >= low) & (image <= high))):
        raise ValueError("Invalid BIM iteration count or permittivity.")
    return image, forward.residuals, high-background, adapter.iterations


def run_one(core, adapter_class, pins, path, folder, group=None):
    """One observation file into one folder: map.npz if BIM finished, and record.json either way."""
    import numpy as np
    from experiments.test_off_distribution_cylinders import scenes as SC
    folder.mkdir(parents=True)
    started = perf_counter()
    record = dict(method=METHOD, group=group, case_id=path.stem, pins=pins, forward_limit=SC.GMRES, numerical_failure=False)
    try:
        obs = SC.read_observation(path)
        image, residuals, limit, steps = reconstruct(core, adapter_class, obs)
        np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=path.stem, method=pins["method"], relative_permittivity=image)
        record.update(status="ok", input_sha256=obs["sha256"], contrast_limit=limit, stop_reason=f"fixed_{core.UPDATES}_updates",
                      relative_row_residual_per_update=residuals, forward_steps=steps, map_sha256=SC.file_sha(folder/"map.npz"),
                      map_range=[float(image.min()), float(image.max())])
    except Exception as error:
        record.update(status="failed", error=f"{type(error).__name__}: {error}",
                      numerical_failure=isinstance(error, RuntimeError) and "Forward GMRES failed" in str(error))
    record["seconds"] = perf_counter()-started
    SC.write_json(folder/"record.json", record)
    return record


def reproduce(core, adapter_class):
    """Saved release rows through this runner: with the release's range the map must equal the saved one."""
    import numpy as np
    from experiments.test_off_distribution_cylinders import scenes as SC
    for condition, case in REPRODUCE:
        obs = SC.read_observation(FINAL/"inputs"/condition/f"{case}.npz")
        with np.load(FINAL/"cases"/condition/case/"bim.npz", allow_pickle=False) as z:
            saved = z["relative_permittivity"]
        image, _, limit, _ = reconstruct(core, adapter_class, obs)
        same = np.array_equal(image, saved)
        print("bim", condition, case, "limit", limit, "identical" if same else "DIFFERENT", flush=True)
        if not same:
            raise SystemExit(f"bim: the saved map of {condition}/{case} is not reproduced (largest difference {np.abs(image-saved).max()}).")
    print(f"bim: {len(REPRODUCE)} saved release rows reproduced exactly")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*")
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--reproduce", action="store_true", help="rerun saved release rows instead, and compare")
    parser.add_argument("--files", nargs="*", type=Path, help="hand-made observation files instead of a run folder (worst cases)")
    parser.add_argument("--output", type=Path, help="with --files: one folder per file is made here")
    args = parser.parse_args()
    if sys.executable != PYTHON:
        os.execv(PYTHON, [PYTHON, "-B", __file__, *sys.argv[1:]])
    from experiments.test_off_distribution_cylinders import scenes as SC
    core, adapter_class, pins = load_core()
    if args.reproduce:
        return reproduce(core, adapter_class)
    if args.files:
        for path in args.files:
            record = run_one(core, adapter_class, pins, path, args.output/path.stem)
            print(METHOD, path.stem, record["status"], "largest forward solve", max(record.get("forward_steps", [0])), "steps",
                  "numerical failure" if record["numerical_failure"] else "", flush=True)
        return
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    for group in args.groups or SC.FIT_GROUPS:
        if group not in SC.FIT_GROUPS:
            parser.error(f"Unknown group {group}.")
        for path in SC.input_files(run_root, group, args.only):
            folder = SC.map_folder(run_root, METHOD, group, path.stem)
            if folder.exists():
                print(METHOD, group, path.stem, "kept", flush=True)
                continue
            record = run_one(core, adapter_class, pins, path, folder, group)
            print(METHOD, group, path.stem, record["status"], round(record["seconds"], 2),
                  "numerical failure" if record["numerical_failure"] else "", flush=True)


if __name__ == "__main__":
    main()
