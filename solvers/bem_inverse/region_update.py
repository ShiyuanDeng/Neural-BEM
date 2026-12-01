"""B6 slider directions and C10 finite trials for a prescribed region topology."""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

import numpy as np

from gpr_bem_kress.multicomponent import MultiComponentKressSolveConfig, _validate_exterior_points
from ordered_boundary import OrderedBoundary2D

from . import checks
from .continuation.geometry import integer, resize
from .errors import UpdateRefused
from .geometry_update_methods import slider as slider_method
from .material import MaterialUnknown
from .region_scene import RegionScene, _coefficient_record


def _ordered_ids(values, known, name):
    if isinstance(values, str) or not isinstance(values, Sequence):
        raise ValueError(f"{name} must be an ordered sequence of IDs.")
    values = tuple(values)
    if not all(isinstance(value, str) and value in known for value in values):
        raise ValueError(f"{name} contains an unknown ID.")
    if len(set(values)) != len(values):
        raise ValueError(f"{name} must contain unique IDs.")
    return values


def normalize_selection(scene, free_interfaces, free_materials, update_modes):
    """Resolve user-selected interface and material IDs and shape bands once per fit."""
    if not isinstance(scene, RegionScene):
        raise TypeError("A region fit requires a RegionScene.")
    ids = tuple(i.id for i in scene.interfaces)
    free = ids if free_interfaces is None else _ordered_ids(free_interfaces, ids, "free_interfaces")
    materials = _ordered_ids(free_materials, scene.materials, "free_materials")
    if scene.regions[scene.exterior] in materials:
        raise ValueError("The exterior material must stay fixed.")
    if set(materials) - set(scene.regions.values()):
        raise ValueError("A free material must be assigned to a region.")
    if isinstance(update_modes, Mapping):
        if set(update_modes) != set(free):
            raise ValueError("update_modes must specify exactly the free interface IDs.")
        bands = {key: integer(update_modes[key], "update_modes", minimum=0) for key in free}
    else:
        band = integer(update_modes, "update_modes", minimum=0)
        bands = dict.fromkeys(free, band)
    return free, materials, bands


def prepare_storage(scene, free_interfaces, bands):
    """Extend each free curve once for the requested slider band; preserve every stored mode."""
    selected = set(free_interfaces)
    interfaces = []
    for interface in scene.interfaces:
        if interface.id in selected and interface.curve.band < bands[interface.id] + 1:
            curve = resize(interface.curve, bands[interface.id] + 1)
            interface = replace(interface, curve=curve)
        interfaces.append(interface)
    return replace(scene, interfaces=tuple(interfaces))


@dataclass
class PreparedRegionUpdate:
    scene: RegionScene
    slider: slider_method.SliderUpdate
    spaces: dict
    slices: dict
    free_materials: tuple
    shape_count: int

    @property
    def directions(self):
        """Local B6 coefficient columns, in the same ID order used by B7 and C10."""
        return {key: space.derivatives for key, space in self.spaces.items()}

    @property
    def labels(self):
        shape = tuple((key, name) for key, space in self.spaces.items() for name in space.labels)
        return shape + tuple((key, "log_permittivity") for key in self.free_materials)

    def checked(self, step):
        step = np.asarray(step, dtype=float)
        if step.shape != (self.shape_count + len(self.free_materials),) or not np.isfinite(step).all():
            raise ValueError("Expected one finite update per active shape and material coordinate.")
        return step

    def bound(self, step, config, material=MaterialUnknown()):
        """Apply existing harmonic or physical bounds, followed by the log-material limits."""
        bounded = self.checked(step).copy()
        shape = bounded[:self.shape_count]
        if config.step_control == "coefficient":
            for key, space in self.spaces.items():
                block = shape[self.slices[key]]
                bounds = config.bounds(space.orders)
                np.clip(block, -bounds, bounds, out=block)
        elif config.step_control == "physical":
            largest = max((self.slider.measure(space, shape[self.slices[key]])["maximum_normal_m"]
                           for key, space in self.spaces.items()), default=0.)
            if largest > config.physical_step_bound_m:
                shape *= config.physical_step_bound_m / largest
        else:
            raise ValueError(f"Unknown shape step control {config.step_control!r}.")
        for column in range(self.shape_count, len(bounded)):
            bounded[column] = material.bound(bounded[column])
        return bounded


def prepare_update(scene, free_interfaces, free_materials, bands, slider):
    """B6. Prepare the achieved slider directions on each observable free interface."""
    by_id = {interface.id: interface for interface in scene.interfaces}
    spaces, slices = {}, {}
    offset = 0
    for key in free_interfaces:
        interface = by_id[key]
        inside = scene.materials[scene.regions[interface.inside]]
        outside = scene.materials[scene.regions[interface.outside]]
        if inside == outside:
            continue
        space = slider.prepare(interface.curve, bands[key], interface.curve.band)
        spaces[key] = space
        slices[key] = slice(offset, offset + len(space.orders))
        offset += len(space.orders)
    return PreparedRegionUpdate(scene, slider, spaces, slices, tuple(free_materials), offset)


def validate_scene(scene, *, resolution, observations, domain_box=None):
    """Check all final loops, their adjacency, and the exterior antennas before a solve."""
    for interface in scene.interfaces:
        if not checks.inside_box(interface.curve, domain_box):
            raise ValueError(f"Interface {interface.id!r} leaves the geometry domain.")
    boundary = scene.nodes(resolution)
    exterior = OrderedBoundary2D(tuple(component for component, interface in
                                       zip(boundary.components, scene.interfaces)
                                       if interface.outside == scene.exterior))
    clearance = MultiComponentKressSolveConfig().field_point_clearance(exterior)
    acquisitions = [obs.acquisition for obs in observations]
    for name in ("sources", "receivers"):
        arrays = [getattr(a, name) for a in acquisitions if hasattr(a, name)]
        if arrays:
            points = np.unique(np.concatenate(arrays), axis=0)
            _validate_exterior_points(points, exterior, name=name, minimum_clearance=clearance)


def build_trial(prepared, step, *, resolution, observations, domain_box=None):
    """C10. Return the full attempted record, candidate and any geometry refusal detail."""
    step = prepared.checked(step)
    base = prepared.scene
    record = base.to_record()
    rows = {row["id"]: row for row in record["interfaces"]}
    curves, refusals = {}, []
    for key, space in prepared.spaces.items():
        block = step[prepared.slices[key]]
        if not np.any(block):
            continue
        try:
            candidate, _ = slider_method.geometry_update(block, prepared=space, settings=prepared.slider)
            curves[key] = candidate
            coefficients = candidate.coefficients
        except UpdateRefused as exc:
            # Keep the attempted Fourier coefficients even if this loop folds or reverses.
            coefficients = space.curve.coefficients + space.derivatives @ block
            refusals.append(f"Interface {key!r}: {exc}")
        rows[key]["coefficients"] = _coefficient_record(coefficients)

    for key, increment in zip(prepared.free_materials, step[prepared.shape_count:]):
        with np.errstate(over="ignore", under="ignore"):
            epsilon = float(base.materials[key] * np.exp(increment))
        record["materials"][key] = epsilon
        if not np.isfinite(epsilon) or epsilon <= 0:
            refusals.append(f"Material {key!r} has invalid trial permittivity.")
    if refusals:
        return record, None, " ".join(refusals)
    try:
        interfaces = tuple(replace(i, curve=curves[i.id]) if i.id in curves else i
                           for i in base.interfaces)
        candidate = replace(base, interfaces=interfaces, materials=record["materials"])
        validate_scene(candidate, resolution=resolution, observations=observations, domain_box=domain_box)
    except ValueError as exc:
        return record, None, str(exc)
    return record, candidate, None
