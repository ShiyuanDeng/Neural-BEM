"""Activity 38: the released April and October CYLINDER networks on the observation files, as released.

The frozen cores of activity 12 do the work: april_run.predict (transmitter-0 network trained at 5%
noise, its own clamp of 1 to 1.6) and october.reconstruct (cylinder_noise05_N1, no clip). The locked
wrappers refuse any noise level but 0 and 5% and any acquisition file but the release's; this runner
reads the same fields with those two identity checks left out, and keeps every pin of code, weights
and settings. --reproduce reruns saved release rows and compares the maps with the saved ones.

Each release needs its own python; the script re-executes itself in it.
    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/run_networks.py --release april|october [--throwaway] [--groups ...]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import json
import os
import platform
import sys
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
BASELINES = ROOT/"experiments/single_view_development_baselines"
FINAL = ROOT/"results/multiple_interfaces/2026-12-01_run_final_single_view_comparison"
PYTHON = {"april": "/home/drdeng/miniconda3/envs/EMNerf/bin/python",
          "october": "/home/drdeng/miniconda3/envs/up2you/bin/python"}
RUNTIME = {"october": dict(python="3.10.8", numpy="1.26.4", torch="2.4.1+cu118")}
SAVED = {"april": "method/april/prediction.npz", "october": "october.npz"}          # under cases/<condition>/<case>/
REPRODUCE = [(condition, case) for condition in ("evaluation", "evaluation_noise05") for case in ("c0710", "c0327")]
SCHEMA = "singletx-reconstruction/1"


def april():
    """The April core and its pins. Returns predict(observation) -> float32 map, and the pins."""
    import numpy as np
    from experiments.single_view_development_baselines import april_prior as prior
    from experiments.single_view_development_baselines import portable_april
    prior.checked(prior.__file__, portable_april.PRIOR_SHA256)
    prior.checked(prior.CORE, prior.CORE_SHA)
    conf = prior.settings()                                      # hash-checked
    from experiments.single_view_development_baselines import april_run as core
    torch = core.torch
    if torch.__version__ != conf["torch"] or np.__version__ != conf["numpy"] or platform.python_version() != "3.9.25":
        raise ValueError("Use the pinned EMNerf numerical environment.")
    torch.set_num_threads(conf["cpu_threads"])
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    model, functions = core.load_model(conf)
    incident, phi = core.load_operators(conf)

    def predict(obs):
        # The fields april_prior.observation reads, with its acquisition checks and without its noise-level check.
        x, y = obs["grid_x_m"], obs["grid_y_m"]
        k, c = float(obs["wavenumber_per_m"]), float(obs["wave_speed_m_per_s"])
        angles = 2*np.pi*np.arange(32)/32
        if (not np.allclose(x, np.linspace(-1, 1, 64)) or not np.allclose(y, np.linspace(1, -1, 64))
                or not np.array_equal(obs["sources_m"], [[3., 0.]])
                or not np.allclose(obs["receivers_m"], 3*np.column_stack([np.cos(angles), np.sin(angles)]), atol=1e-7)
                or not np.isclose(k, 2*np.pi/.75) or not np.isclose(complex(obs["incident_strength"]), 1j*k*120*np.pi)
                or c != 3e8 or float(obs["frequency_hz"]) != 4e8 or float(obs["background_relative_permittivity"]) != 1.0):
            raise ValueError("Acquisition and April's frozen operators differ.")
        packed = (obs["scattered"], np.meshgrid(x, y), k*c, ((x[-1]-x[0])/63)**2, obs["sha256"])
        return core.predict(model, functions, conf, packed, incident, phi)

    return predict, dict(method=prior.METHOD, **prior.core_pins(conf), observation_adapter_sha256=portable_april.PRIOR_SHA256,
                         clamp=[conf["advanced"]["output_lower_limit"], conf["advanced"]["output_upper_limit"]],
                         python=platform.python_version(), numpy=np.__version__, torch=torch.__version__)


def october():
    """The October core and its pins. Returns predict(observation) -> map, and the pins."""
    import numpy as np
    from experiments.single_view_development_baselines import neutral_comparators as frozen
    sys.path.insert(0, str(BASELINES))                           # the frozen module uses sibling imports
    frozen.checked(BASELINES/"october.py", frozen.OCTOBER_ADAPTER)
    frozen.checked(frozen.BASELINES/"october/retrieval.json", frozen.OCTOBER_PROVENANCE)
    import october as core
    runtime = dict(python=platform.python_version(), numpy=np.__version__, torch=str(core.torch.__version__))
    if runtime != RUNTIME["october"]:
        raise ValueError("October numerical environment differs from the freeze.")
    core.torch.set_num_threads(1)
    core.torch.set_num_interop_threads(1)
    model, conf, settings = core.load_model()
    digest = frozen.sha(json.dumps(settings, sort_keys=True).encode())
    if digest != frozen.OCTOBER_SETTINGS:
        raise ValueError("October inference settings differ from the freeze.")

    def predict(obs):
        return core.reconstruct(model, conf, settings, obs["raw"], obs["case"])

    return predict, dict(method=core.METHOD, settings_sha256=digest, checkpoint_sha256=settings["checkpoint_sha256"],
                         release_commit=settings["release_commit"], adapter_sha256=frozen.OCTOBER_ADAPTER, clamp=None, **runtime)


def reproduce(release, predict):
    """Saved release rows through this runner: the map must equal the saved activity 12 map."""
    import numpy as np
    from experiments.test_off_distribution_cylinders import scenes as SC
    worst = 0.
    for condition, case in REPRODUCE:
        obs = SC.read_observation(FINAL/"inputs"/condition/f"{case}.npz")
        with np.load(FINAL/"cases"/condition/case/SAVED[release], allow_pickle=False) as z:
            saved = z["relative_permittivity"]
        image = predict(obs)
        same = image.dtype == saved.dtype and np.array_equal(image, saved)
        worst = max(worst, float(np.abs(image.astype(float)-saved.astype(float)).max()))
        print(release, condition, case, "identical" if same else "DIFFERENT", flush=True)
        if not same:
            raise SystemExit(f"{release}: the saved map of {condition}/{case} is not reproduced (largest difference {worst}).")
    print(f"{release}: {len(REPRODUCE)} saved release rows reproduced exactly")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--release", required=True, choices=tuple(PYTHON))
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*")
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--reproduce", action="store_true", help="rerun saved release rows instead, and compare")
    args = parser.parse_args()
    if sys.executable != PYTHON[args.release]:
        os.execv(PYTHON[args.release], [PYTHON[args.release], "-B", __file__, *sys.argv[1:]])
    import numpy as np
    from experiments.test_off_distribution_cylinders import scenes as SC
    predict, pins = {"april": april, "october": october}[args.release]()
    if args.reproduce:
        return reproduce(args.release, predict)
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    for group in args.groups or SC.NETWORK_GROUPS:
        if group not in SC.NETWORK_GROUPS:
            parser.error(f"Unknown group {group}.")
        for path in SC.input_files(run_root, group, args.only):
            folder = SC.map_folder(run_root, args.release, group, path.stem)
            if folder.exists():
                print(args.release, group, path.stem, "kept", flush=True)
                continue
            folder.mkdir(parents=True)
            started = perf_counter()
            record = dict(method=args.release, group=group, case_id=path.stem, pins=pins)
            try:
                obs = SC.read_observation(path)
                image = predict(obs)
                if image.shape != (64, 64) or not np.isfinite(image).all():
                    raise ValueError("Not a finite 64 x 64 map.")
                np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=path.stem, method=pins["method"], relative_permittivity=image)
                record.update(status="ok", input_sha256=obs["sha256"], noise_level=obs["noise_record"]["level"],
                              map_sha256=SC.file_sha(folder/"map.npz"), map_range=[float(image.min()), float(image.max())])
            except Exception as error:
                record.update(status="failed", error=f"{type(error).__name__}: {error}")
            record["seconds"] = perf_counter()-started
            SC.write_json(folder/"record.json", record)
            print(args.release, group, path.stem, record["status"], round(record["seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
