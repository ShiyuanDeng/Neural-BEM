"""Opt-in single-illumination reconstruction on native complex receiver measurements."""
from pathlib import Path

import numpy as np

from .bounded_inclusion import feasible_inclusion
from .continuation.forward import PointSourceAcquisition
from .continuation.geometry import FourierCurve
from .errors import TrialSolveCap
from .geometry_selection import make_update
from .inclusion_geometry import admissible_birth_sites, endpoint_bounds, rasterize_scene
from .inclusion_score import inclusion_score
from .io import write
from .physics import Execution, make_backend
from .problem import Observation
from .region_fit import fit_regions
from .region_scene import RegionInterface, RegionScene
from .region_update import prepare_update


NODES = 64
BAND = 2
EXECUTION = Execution(device="cpu", frequency_threads=1)
__all__ = ["reconstruct_single_view", "rasterize_scene"]


def _native_data(observation):
    acq = observation.acquisition
    if (not isinstance(acq, PointSourceAcquisition) or len(acq.sources) != 1 or acq.paired
            or complex(observation.wavenumber).imag or not abs(acq.strength)):
        raise ValueError("Expected one nonzero point transmitter and real-frequency scattered receiver rows.")
    measured = np.arange(len(acq.receivers)) if acq.mask is None else np.flatnonzero(acq.mask[0])
    return acq, acq.receivers[measured], observation.scattered.reshape(-1)


def _subset(observation, acq, receivers, data, rows):
    selected = PointSourceAcquisition(acq.sources, receivers[rows], strength=acq.strength,
                                      paired=False, allow_coincident_scattered=True)
    return Observation(observation.wavenumber, selected, data[rows][None, :], observation.frequency_hz,
                       observation.sigma_real_imag)


def _materials(scene):
    return tuple(key for key in scene.materials if key != scene.regions[scene.exterior])


def _measurement_tangent(context, prediction, scene):
    slider, _ = make_update("slider", 1., EXECUTION)
    ids = tuple(i.id for i in scene.interfaces)
    materials = _materials(scene)
    prepared = prepare_update(scene, ids, materials, dict.fromkeys(ids, BAND), slider)
    jac = context.region_jacobian(prediction, prepared.directions, materials)
    return jac.reshape(-1, jac.shape[-1])


def _birth(scene, parent, center, radius, amplitude, background, material_bounds=None, *, fitted_jump=None):
    if scene is None:
        outside = "exterior"
        regions = {outside: "background"}
        materials = {"background": background}
        interfaces = ()
    else:
        outside = scene.exterior
        regions = dict(scene.regions)
        materials = dict(scene.materials)
        interfaces = scene.interfaces
    name = f"body{len(interfaces) + 1}"
    material = name + "-material"
    host = materials[regions[parent]]
    # A finite initial jump makes the shape observable. All materials are refitted in log coordinates.
    jump = background*amplitude/(np.pi*radius**2)
    if fitted_jump is not None:
        epsilon = host + fitted_jump
    elif jump >= 0:
        epsilon = host + np.clip(jump, .05*host, 1.5*host)
    else:
        epsilon = host - np.clip(-jump, .05*host, .75*host)
    if material_bounds is not None:
        epsilon = np.clip(epsilon, *material_bounds)
        if epsilon == host:
            return None
    curve = FourierCurve.circle(radius, complex(*center))
    regions[name] = material
    materials[material] = float(epsilon)
    return RegionScene((*interfaces, RegionInterface(name+"-wall", curve, name, parent)),
                       regions, materials, exterior=outside)


def _proposal(scene, train, forward, context, grid, bounds, wavelength, radius, background, arm,
              material_bounds=None):
    residual = train.scattered.reshape(-1)
    tangent = None
    if scene is not None:
        predicted = forward(scene, train, contrast=None, resolution=NODES)
        residual = residual - predicted.prediction.reshape(-1)
        if arm == "projected":
            tangent = _measurement_tangent(context, predicted, scene)
    parents, radii, admissible = admissible_birth_sites(scene, grid, bounds_m=bounds, radius_m=radius,
                                                        wavelength_m=wavelength, resolution=NODES)
    indices = np.flatnonzero(admissible)
    if not len(indices):
        return None, dict(reason="no_admissible_location")
    exterior = scene.exterior if scene is not None else "exterior"
    outside = parents[indices] == exterior
    jumps = None
    if arm in ("feasible_point", "feasible_disk"):
        hosts = np.full(len(indices), background, dtype=float)
        if scene is not None:
            for parent in np.unique(parents[indices]):
                hosts[parents[indices] == parent] = scene.materials[scene.regions[parent]]
        scores, jumps = feasible_inclusion(train, residual, grid[indices], radii[indices], hosts,
                                           material_bounds, background, exterior=outside, disk=arm == "feasible_disk")
        amplitudes = jumps * np.pi*radii[indices]**2/background
        rank = 0
    else:
        evidence = inclusion_score(train, grid[indices], residual, tangent)
        projected = arm == "projected"
        signed = evidence.projected if projected else evidence.raw
        amplitudes = evidence.projected_amplitude if projected else evidence.raw_amplitude
        scores = np.where(outside, signed, np.abs(signed))
        if projected:
            scores = np.where(evidence.identifiable_fraction >= .20, scores, -np.inf)
        rank = evidence.tangent_rank
    best = int(np.argmax(scores))
    if scores[best] <= 0:
        return None, dict(reason="no_observable_inclusion", tangent_rank=rank)
    site = indices[best]
    record = dict(center_m=grid[site].tolist(), radius_m=float(radii[site]), parent=str(parents[site]),
                  signed_amplitude_m2=float(amplitudes[best]), score=float(scores[best]),
                  tangent_rank=rank, admissible_sites=int(len(indices)))
    fitted_jump = None
    if jumps is None:
        record["identifiable_fraction"] = float(evidence.identifiable_fraction[best])
    else:
        fitted_jump = float(jumps[best])
        record.update(feasible_material_jump=fitted_jump, predicted_fractional_loss_decrease=float(scores[best]))
    proposed = _birth(scene, parents[site], grid[site], radii[site], amplitudes[best], background,
                      material_bounds, fitted_jump=fitted_jump)
    if proposed is None:
        record["reason"] = "no_feasible_material_jump"
    return proposed, record


def _improved_accepted_endpoint(fit, observation):
    """Both stages use the same measured rows and frequency in a single-view fit."""
    if not fit.accepted:
        return False
    first, last = fit.accepted[0], fit.accepted[-1]
    last_move = next((row for row in reversed(fit.accepted) if row.get("status") == "accepted"
                      and row.get("step_length", 0.) > 0), None)
    if last_move is None or first.get("status") != "initial" or last.get("status") not in ("initial", "accepted"):
        return False
    scene = fit.scene.to_record()
    if last_move.get("scene") != scene or last.get("scene") != scene:
        return False
    for row in (first, last_move, last):
        if (row.get("frequencies_hz") != [observation.frequency_hz] or row.get("residual_status") != "evaluated"
                or row.get("loss") is None or not 0. <= row["loss"] < np.inf):
            return False
    return last["loss"] < first["loss"]


def _refine(scene, observation, bounds, wavelength, output, budget_endpoint, material_bounds=None):
    policy = dict(budget_endpoint=budget_endpoint, capped_endpoint_offered=False, capped_endpoint_accepted=False)
    try:
        fit = fit_regions(initial=scene, observations=(observation,), free_materials=_materials(scene),
                          update_modes=BAND, resolution=NODES, length_unit_m=1., origin_m=0j,
                          bounds_m=bounds, execution=EXECUTION, max_iterations=16, max_work=160,
                          output=output, material_bounds=material_bounds)
    except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
        return scene, dict(**policy, ok=False, stop_reason="fit_error", detail=str(error),
                           work_units=None, scene=scene.to_record())
    geometry = endpoint_bounds(fit.scene, bounds_m=bounds, wavelength_m=wavelength, resolution=NODES)
    if budget_endpoint == "last_accepted" and fit.stop_reason == TrialSolveCap.code and geometry["ok"]:
        policy["capped_endpoint_offered"] = bool(_improved_accepted_endpoint(fit, observation))
    ok = geometry["ok"] and (fit.stop_reason == "completed" or policy["capped_endpoint_offered"])
    record = dict(**policy, ok=bool(ok), stop_reason=fit.stop_reason, detail=fit.detail, bounds=geometry,
                  work_units=fit.work["work_units"], scene=fit.scene.to_record())
    return fit.scene, record


def _errors(scene, rows, forward):
    observed = rows.scattered.reshape(-1)
    predicted = forward(scene, rows, contrast=None, resolution=NODES).prediction.reshape(-1)
    result = []
    for group in (slice(0, None, 2), slice(1, None, 2)):
        denominator = np.linalg.norm(observed[group])
        if denominator <= 0:
            raise ValueError("A receiver selection group has zero observed norm.")
        result.append(float(np.linalg.norm(predicted[group] - observed[group])/denominator))
    return result


def reconstruct_single_view(observation, *, bounds_m, background=1., arm="projected", output=None,
                            budget_endpoint="completed_only", material_bounds=None):
    """Recover a permittivity scene in metres from exactly one transmitter.

    A centred homogeneous box is the initial image. After each deterministic field-map
    update, one nonlinear region fit is permitted. Receiver indices refer to the native
    measured row order, including a collocated scattered-field receiver when present.
    A rejected update returns the last accepted reconstruction with an explicit reason.
    With budget_endpoint="last_accepted", a work-limited fit may offer its last
    accepted scene when it has reduced the measured loss and passes the geometry checks.
    """
    bounded = arm in ("bounded_raw", "feasible_point", "feasible_disk")
    if not bounded and arm not in ("projected", "raw", "one"):
        raise ValueError("Unknown single-view reconstruction arm.")
    if bounded:
        interval = np.asarray(material_bounds, dtype=float)
        if (budget_endpoint != "last_accepted" or interval.shape != (2,) or not np.isfinite(interval).all()
                or not 0 < interval[0] < interval[1] or not interval[0] <= background <= interval[1]):
            raise ValueError("Bounded arms require last_accepted and a positive material interval containing background.")
        material_bounds = tuple(map(float, interval))
    elif material_bounds is not None:
        raise ValueError("Choose a bounded arm to use material_bounds.")
    if budget_endpoint not in ("completed_only", "last_accepted"):
        raise ValueError("Unknown budget_endpoint. Choose completed_only or last_accepted.")
    bounds = np.asarray(bounds_m, float)
    if (bounds.shape != (2, 2) or not np.all(np.isfinite(bounds)) or np.any(bounds[1] <= bounds[0])
            or not np.isfinite(background) or background <= 0):
        raise ValueError("Expected finite ordered 2D physical bounds and a positive background.")
    acq, receivers, data = _native_data(observation)
    rows = np.arange(len(data))
    train_rows = rows[rows % 4 != 3]
    select_rows = rows[rows % 4 == 3]
    if len(select_rows) < 4:
        raise ValueError("Need at least four selection rows across the two receiver groups.")
    train = _subset(observation, acq, receivers, data, train_rows)
    selection = _subset(observation, acq, receivers, data, select_rows)
    if any(np.linalg.norm(data[select_rows[j::2]]) == 0 for j in (0, 1)):
        raise ValueError("Each selection group requires nonzero observed energy.")
    wavelength = 2*np.pi/float(observation.wavenumber)
    radius = min(wavelength/5, min(bounds[1]-bounds[0])/10)
    axes = [np.linspace(low, high, 49) for low, high in zip(*bounds)]
    grid = np.stack(np.meshgrid(*axes), axis=-1).reshape(-1, 2)
    target = None if output is None else Path(output)
    if target is not None:
        target.mkdir(parents=True, exist_ok=True)
        if any(target.iterdir()):
            raise FileExistsError(f"Refusing to replace single-view receipts in {target}.")
    context, forward = make_backend("nodal_kress", EXECUTION)
    result = dict(arm=arm, budget_endpoint=budget_endpoint, start="centred_homogeneous_box", background=float(background),
                  training_rows=train_rows.tolist(), selection_rows=select_rows.tolist(),
                  attempts=[], refit=None, scene=None, work_units=0, status="interface_limit")
    if bounded:
        result["material_bounds"] = list(material_bounds)
    scene = None
    previous = [1., 1.]
    try:
        for index in range(1 if arm == "one" else 3):
            row = dict(update=index+1, accepted=False, previous_selection_errors=previous)
            result["attempts"].append(row)
            proposed, row["proposal"] = _proposal(scene, train, forward, context, grid, bounds,
                                                  wavelength, radius, background, arm, material_bounds)
            if proposed is None:
                result["status"] = row["proposal"]["reason"]
                break
            fit_dir = None if target is None else target/f"update_{index+1}"
            candidate, row["fit"] = _refine(proposed, train, bounds, wavelength, fit_dir, budget_endpoint, material_bounds)
            if not row["fit"]["ok"]:
                result["status"] = "ineligible_update"
                break
            errors = _errors(candidate, selection, forward)
            row.update(selection_errors=errors, gains=[a-b for a, b in zip(previous, errors)],
                       required_gains=[max(.02, .10*a) for a in previous])
            if not all(g > limit for g, limit in zip(row["gains"], row["required_gains"])):
                result["status"] = "insufficient_receiver_gain"
                break
            row["accepted"] = True
            row["fit"]["capped_endpoint_accepted"] = row["fit"]["capped_endpoint_offered"]
            scene, previous = candidate, errors
        if scene is not None:
            fit_dir = None if target is None else target/"all_rows"
            refined, result["refit"] = _refine(scene, observation, bounds, wavelength, fit_dir, budget_endpoint, material_bounds)
            if result["refit"]["ok"]:
                result["refit"]["capped_endpoint_accepted"] = result["refit"]["capped_endpoint_offered"]
                scene = refined
            result["scene"] = scene.to_record()
    finally:
        context.close()
    fits = [row["fit"] for row in result["attempts"] if "fit" in row]
    if result["refit"] is not None:
        fits.append(result["refit"])
    result["work_units"] = sum(f["work_units"] or 0 for f in fits)
    result["work_is_lower_bound"] = any(f["work_units"] is None for f in fits)
    if target is not None:
        write(target/"inference.json", result)
    return result
