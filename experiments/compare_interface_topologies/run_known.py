"""Train, freeze and score the preregistered three-by-three synthetic topology comparison."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import traceback
from types import SimpleNamespace

if __name__ == "__main__":
    for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[variable] = "1"

import numpy as np
from scipy.constants import c as LIGHT_SPEED

from bem_inverse import (Execution, FourierCurve, Observation, PointSourceAcquisition,
                         RegionInterface, RegionScene, fit_regions, make_backend)
from experiments.predict_separated_rods import cylinder_series
from experiments.verify_nested_forward import nested_cylinder_series
from experiments.compare_interface_topologies.comparison import score_whole_views, simplest_supported
from experiments.compare_interface_topologies.known_checks import check_endpoint


ROOT = Path(__file__).resolve().parents[2]
FAMILIES = ("disk", "siblings", "nested")
TRAIN = (0, 1, 3, 4, 6, 7)
HOLDOUT = (2, 5)
FREQUENCY = 3_000_000_000
K = 2 * np.pi * FREQUENCY / LIGHT_SPEED
UNIT = .05
NODES = 96
BOX = ((-.075, -.075), (.075, .075))
NOISE = .001
MIN_GAIN = .01
UNCERTAINTY = 2 * NOISE / (1 - NOISE)
ADEQUACY = .03

# Each tuple gives centre x, centre y, radius (mm), and relative permittivity.
TRUTHS = {
    "disk": ((2., -3., 23., 2.4),),
    "siblings": ((0., -35., 16., 2.8), (0., 35., 15., 2.4)),
    "nested": ((0., 0., 40., 1.45), (-3., 4., 15.5, 3.)),
}
STARTS = {
    "disk": ((0., 0., 30., 2.),),
    "siblings": ((0., -32., 15., 2.), (0., 32., 15., 2.)),
    "nested": ((0., 0., 38., 1.6), (0., 0., 13., 2.3)),
}
IDS = {"disk": ("body",), "siblings": ("lower", "upper"), "nested": ("host", "core")}
COMPARISONS = {"ordered": [("disk", "siblings"), ("disk", "nested")],
               "peers": [("siblings", "nested")]}
TRAIN_FILES = ("training.json", "fit/configuration.json", "fit/accepted.json", "fit/checkpoint.json",
               "fit/result.json", "endpoint.json")


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes():
    """Pin the run, the exact references and the implementation used by the nine fits."""
    here = Path(__file__).resolve().parent
    files = [Path(__file__).resolve(), here/"known_checks.py", here/"comparison.py",
             Path(cylinder_series.__file__), Path(nested_cylinder_series.__file__)]
    for package in ("bem_inverse", "gpr_bem_kress", "ordered_boundary"):
        files.extend(sorted((ROOT/"solvers"/package).rglob("*.py")))
    return {str(path.relative_to(ROOT)): sha256(path) for path in files}


def initial_scene(model):
    materials = {"air": 1.}
    regions = {"exterior": "air"}
    interfaces = []
    for name, (x, y, radius, epsilon) in zip(IDS[model], STARTS[model]):
        material = name + "-material"
        materials[material] = epsilon
        regions[name] = material
        outside = "host" if model == "nested" and name == "core" else "exterior"
        curve = FourierCurve.circle(radius*.001/UNIT, complex(x, y)*.001/UNIT)
        interfaces.append(RegionInterface(name + "-wall", curve, name, outside))
    return RegionScene(tuple(interfaces), regions, materials, exterior="exterior")


def view_mask(views):
    relative_steps = (np.arange(32)[None, :] - 4*np.asarray(views)[:, None]) % 32
    relative_degrees = relative_steps*(360/32)
    return (relative_degrees >= 60) & (relative_degrees <= 300)


def row_keys(truth, views):
    return tuple(("synthetic_"+truth, FREQUENCY, source, int(receiver))
                 for source, selected in zip(views, view_mask(views))
                 for receiver in np.flatnonzero(selected))


def observation(truth, views):
    """Generate the measured receiver rows of each requested source independently."""
    angles = 2*np.pi*np.arange(32)/32
    receivers = 1.67*np.column_stack((np.cos(angles), np.sin(angles)))
    source_indices = 4*np.asarray(views)
    sources = receivers[source_indices]
    mask = view_mask(views)
    shape = np.array(TRUTHS[truth])
    centres, radii, eps = shape[:, :2]*.001, shape[:, 2]*.001, shape[:, 3]
    if truth == "nested":
        order = nested_cylinder_series.default_order(K, radii[0], eps[0], radii[1], eps[1]) + 8
        series = nested_cylinder_series.scattered_field
        scene_args = (centres[0], radii[0], eps[0], centres[1], radii[1], eps[1])
    else:
        order = cylinder_series.default_order(K, radii, eps) + 8
        series = cylinder_series.scattered_field
        scene_args = (centres, radii, eps)
    values = []
    for source, position, selected in zip(views, sources, mask):
        clean = series(*scene_args, K, position[None, :], receivers[selected], order=order)[0]
        seed = 20261201 + 100*FAMILIES.index(truth) + source
        rng = np.random.Generator(np.random.PCG64(seed))
        perturbation = rng.standard_normal(len(clean)) + 1j*rng.standard_normal(len(clean))
        values.extend(clean + perturbation*(NOISE*np.linalg.norm(clean)/np.linalg.norm(perturbation)))
    acquisition = PointSourceAcquisition(sources/UNIT, receivers/UNIT, paired=False, mask=mask)
    return Observation(K*UNIT, acquisition, np.asarray(values), FREQUENCY), row_keys(truth, views)


def train(output, truth, model):
    if (output/"frozen.json").exists():
        raise ValueError("The nine endpoints have already been frozen.")
    run = output/"train"/truth/model
    run.mkdir(parents=True, exist_ok=False)  # one attempt per slot; preserve partial or failed runs
    try:
        recorded_sources = source_hashes()
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        obs, keys = observation(truth, TRAIN)
        write_json(run/"training.json", dict(truth=truth, sources=TRAIN, keys=keys,
                   observed={"real": obs.scattered.real.tolist(), "imag": obs.scattered.imag.tolist()}))
        scene = initial_scene(model)
        execution = Execution(device="cpu", frequency_threads=1)
        try:
            result = fit_regions(initial=scene, observations=(obs,), free_interfaces=None,
                free_materials=tuple(scene.regions[name] for name in IDS[model]), update_modes=1,
                resolution=NODES, length_unit_m=UNIT, origin_m=0j, bounds_m=BOX, execution=execution,
                max_iterations=22, max_work=240, max_seconds=None, output=run/"fit")
        except Exception:
            # An exception after an accepted step may leave only the atomic solver receipts.
            (run/"failure.txt").write_text(traceback.format_exc())
            accepted = read_json(run/"fit/accepted.json")
            if not accepted:
                raise
            last = accepted[-1]
            checkpoint = read_json(run/"fit/checkpoint.json") or {}
            work = max((last["work"], checkpoint.get("work", last["work"])),
                       key=lambda item: item["work_units"])
            saved = dict(scene=last["scene"], stop_reason="fit_exception", accepted=accepted,
                         stages=checkpoint.get("stages", []), work=work, work_is_lower_bound=True)
            write_json(run/"interrupted.json", saved)
            result = SimpleNamespace(**dict(saved, scene=RegionScene.from_record(last["scene"])))
        try:
            context, forward = make_backend("nodal_kress", execution)
            try:
                checks = check_endpoint(family=model, result=result, initial=scene, observations=(obs,),
                    source_ids=TRAIN, forward=forward, resolution=NODES, length_unit_m=UNIT,
                    origin_m=0j, bounds_m=BOX, noise_floor=NOISE)
            finally:
                context.close()
        except Exception:
            (run/"check_failure.txt").write_text(traceback.format_exc())
            checks = dict(eligible=False, fit_ok=False, bounds_ok=False, effective_family=model,
                          reasons=["Training endpoint checks raised an exception; see check_failure.txt."])
        write_json(run/"endpoint.json", dict(truth=truth, model=model, scene=result.scene.to_record(),
            stop_reason=result.stop_reason, stages=result.stages, work=result.work, checks=checks))
        if recorded_sources != source_hashes():
            raise ValueError("Source files changed while training this endpoint.")
        manifest = dict(version=1, truth=truth, model=model, sources=list(TRAIN), commit=commit,
                        source_sha256=recorded_sources, files=training_hashes(run))
        write_json(run/"manifest.json", manifest)
    except Exception:
        (run/"runner_failure.txt").write_text(traceback.format_exc())
        raise


def training_hashes(run):
    files = list(TRAIN_FILES)
    if (run/"interrupted.json").is_file():
        files.remove("fit/result.json")
        files.extend(["interrupted.json", "failure.txt"])
        if (run/"fit/result.json").is_file():
            files.append("fit/result.json")
    if (run/"check_failure.txt").is_file():
        files.append("check_failure.txt")
    return {p: sha256(run/p) for p in files}


def verified_training(output):
    """Verify and read all nine training endpoints before touching any held-out data."""
    sources = source_hashes()
    snapshots, endpoints = {}, {}
    for truth in FAMILIES:
        inputs = set()
        endpoints[truth] = {}
        for model in FAMILIES:
            run = output/"train"/truth/model
            manifest = read_json(run/"manifest.json")
            if (manifest["version"] != 1 or (manifest["truth"], manifest["model"]) != (truth, model)
                    or manifest["sources"] != list(TRAIN) or manifest["source_sha256"] != sources):
                raise ValueError(f"Unexpected training manifest or source change at {run}.")
            hashes = training_hashes(run)
            if hashes != manifest["files"]:
                raise ValueError(f"Training artifact hash mismatch at {run}.")
            data = read_json(run/"training.json")
            if (data["truth"] != truth or data["sources"] != list(TRAIN)
                    or tuple(map(tuple, data["keys"])) != row_keys(truth, TRAIN)):
                raise ValueError(f"Incorrect training split at {run}.")
            inputs.add(hashes["training.json"])
            fit = read_json(run/("interrupted.json" if "interrupted.json" in hashes else "fit/result.json"))
            configuration = read_json(run/"fit/configuration.json")
            endpoint = read_json(run/"endpoint.json")
            if (configuration["initial"] != initial_scene(model).to_record()
                    or (endpoint["truth"], endpoint["model"]) != (truth, model)
                    or endpoint["scene"] != fit["scene"] or endpoint["stop_reason"] != fit["stop_reason"]
                    or endpoint["stages"] != fit["stages"] or endpoint["work"] != fit["work"]
                    or fit["accepted"] != read_json(run/"fit/accepted.json")
                    or (fit["accepted"] and fit["accepted"][-1]["scene"] != endpoint["scene"])):
                raise ValueError(f"Endpoint disagrees with its fit or prescribed start at {run}.")
            endpoints[truth][model] = endpoint
            snapshots[f"{truth}/{model}"] = {**hashes, "manifest.json": sha256(run/"manifest.json")}
        if len(inputs) != 1:
            raise ValueError(f"The three {truth} fits did not use identical training observations.")
    return snapshots, endpoints


def freeze(output):
    snapshots, _ = verified_training(output)
    bundle = dict(version=1, training_views=list(TRAIN), heldout_views=list(HOLDOUT), files=snapshots)
    path = output/"frozen.json"
    if path.exists():
        if read_json(path) != bundle:
            raise ValueError("Existing freeze disagrees with the verified training endpoints.")
        return
    write_json(path, bundle)


def score(output):
    if (output/"scores.json").exists():
        raise FileExistsError("Held-out scores already exist at this output root.")
    frozen = read_json(output/"frozen.json")
    snapshots, endpoints = verified_training(output)
    expected = dict(version=1, training_views=list(TRAIN), heldout_views=list(HOLDOUT), files=snapshots)
    if frozen != expected:
        raise ValueError("The training files do not match the frozen nine-endpoint manifest.")
    context, forward = make_backend("nodal_kress", Execution(device="cpu", frequency_threads=1))
    outcomes = {}
    disk_control = True
    try:
        for truth in FAMILIES:
            obs, keys = observation(truth, HOLDOUT)
            if tuple(keys) != row_keys(truth, HOLDOUT):
                raise ValueError("Held-out row IDs differ from the acquisition mask.")
            observed = dict(zip(keys, obs.scattered))
            predictions = {}
            failures = {}
            for model, endpoint in endpoints[truth].items():
                candidate = RegionScene.from_record(endpoint["scene"])
                try:
                    fields = np.asarray(forward(candidate, obs, contrast=None, resolution=NODES).prediction)
                    if fields.shape != (len(keys),) or not np.isfinite(fields).all():
                        raise ValueError("Invalid held-out field shape or value.")
                    predictions[model] = dict(zip(keys, fields))
                except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
                    failures[model] = str(error)
            scores = score_whole_views(observed, predictions, heldout_keys=keys) if predictions else {}
            views = tuple(dict.fromkeys(key[:3] for key in keys))
            margins = {edge: {view: dict(min_gain=MIN_GAIN, uncertainty=UNCERTAINTY) for view in views}
                       for edges in COMPARISONS.values() for edge in edges}
            checks = {}
            for model, endpoint in endpoints[truth].items():
                flags = endpoint["checks"]
                checks[model] = dict(fit_ok=flags["eligible"] and flags["fit_ok"],
                    bounds_ok=flags["bounds_ok"], adequate=model in scores and all(
                        s["relative_l2"] <= ADEQUACY for s in scores[model].values()),
                    effective_family=flags["effective_family"])
            decision = simplest_supported(scores, comparisons=COMPARISONS, margins=margins,
                                           fit_checks=checks, control=disk_control)
            outcomes[truth] = dict(decision=decision, fit_checks=checks, prediction_failures=failures,
                scores={model: [dict(view=view, **metric) for view, metric in rows.items()]
                        for model, rows in scores.items()},
                rows=[dict(key=key, observed=[observed[key].real, observed[key].imag],
                           predictions={m: [p[key].real, p[key].imag] for m, p in predictions.items()})
                      for key in keys])
            if truth == "disk":
                disk_control = decision["status"] == "supported" and decision["selected"] == "disk"
    finally:
        context.close()
    write_json(output/"scores.json", dict(frozen_sha256=sha256(output/"frozen.json"),
               min_gain=MIN_GAIN, uncertainty=UNCERTAINTY, adequacy=ADEQUACY, truths=outcomes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("train", "freeze", "score"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--output", type=Path, required=True, help="Shared root of the nine training cells")
        if name == "train":
            cmd.add_argument("--truth", choices=FAMILIES, required=True)
            cmd.add_argument("--model", choices=FAMILIES, required=True)
    args = parser.parse_args()
    if args.command == "train":
        train(args.output, args.truth, args.model)
    elif args.command == "freeze":
        freeze(args.output)
    else:
        score(args.output)


if __name__ == "__main__":
    main()
