"""Predict one April TX0 image from the frozen assets at a caller-selected location."""
import platform
import resource
from pathlib import Path
from time import perf_counter

from . import april_prior as prior


PRIOR_SHA256 = "9fe82187332e844b568f7c605478fd0981b342e1f0e45417b973bd7f45f20c81"


def predict_observation(input_path, *, expected_input_sha256, release_dir=None):
    """Return the released float32 image and a cost receipt. release_dir contains model.py and model/."""
    entered = perf_counter()
    prior.checked(prior.__file__, PRIOR_SHA256)
    prior.checked(prior.CORE, prior.CORE_SHA)
    frozen = prior.settings()
    location = Path(frozen["release_directory"] if release_dir is None else release_dir).expanduser().resolve()
    settings = dict(frozen, release_directory=str(location))
    portable_sha = prior.sha(Path(__file__).read_bytes())

    # Keep the Torch import inside the timed call, as in the activity 09 wrapper.
    from . import april_run as core

    torch = core.torch
    if (torch.__version__ != settings["torch"] or core.np.__version__ != settings["numpy"]
            or platform.python_version() != "3.9.25"):
        raise ValueError("Use the pinned EMNerf numerical environment")
    torch.set_num_threads(settings["cpu_threads"])
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)

    start = perf_counter()
    model, functions = core.load_model(settings)
    incident, phi = core.load_operators(settings)
    ready = perf_counter()
    case, level, observation = prior.observation(input_path, expected_input_sha256)
    forward = perf_counter()
    image = core.predict(model, functions, settings, observation, incident, phi)
    done = perf_counter()
    receipt = {
        **prior.core_pins(frozen),
        "method": prior.METHOD,
        "observation_adapter_sha256": PRIOR_SHA256,
        "portable_runner_sha256": portable_sha,
        "release_directory": str(location),
        "source_sha256": frozen["source_sha256"],
        "case_id": case,
        "noise_level": level,
        "input_sha256": expected_input_sha256,
        "map_sha256": prior.sha(image.tobytes()),
        "device": "cpu",
        "cpu_threads": torch.get_num_threads(),
        "gpu": None,
        "python": platform.python_version(),
        "numpy": core.np.__version__,
        "torch": torch.__version__,
        "work": {"network_passes": 1, "pixels": 4096, "phi_matvecs": 1},
        "peak_memory_gib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20,
        "stop_reason": "complete",
        "wall_seconds": done - start,
        "setup_seconds": ready - start,
        "observation_to_image_seconds": done - ready,
        "model_and_conversion_seconds": done - forward,
        "direct_call_seconds": done - entered,
        "notes": "Case time includes asset checks, model and operator setup, observation and prediction. "
                 "Direct-call time also includes wrapper checks and lazy imports. Peak RSS is for this process.",
    }
    return image, receipt
