"""Physical-metre geometry for proposed inclusions and single-view reconstruction images."""
from itertools import combinations

import numpy as np

from gpr_bem_kress.multicomponent import (
    MultiComponentAssemblyConfig, _component_pair_clearance, _inside_closed_polygon,
    _point_to_segment_distances, _required_pair_clearance,
)

from .continuation.geometry import FourierCurve, grid_size, integer, signed_area


def _settings(bounds_m, wavelength_m, resolution):
    box = np.asarray(bounds_m, float)
    if box.shape != (2, 2) or not np.isfinite(box).all() or np.any(box[1] <= box[0]):
        raise ValueError("Expected ordered, finite (xmin,ymin), (xmax,ymax) bounds in metres.")
    if not np.isfinite(wavelength_m) or wavelength_m <= 0:
        raise ValueError("wavelength_m must be positive and finite.")
    resolution = integer(resolution, "resolution", minimum=8)
    if resolution % 2:
        raise ValueError("Kress resolution must be even.")
    return box, resolution


def _regions_at(scene, points, polygons):
    """Classify points in outer-to-inner order, independent of interface storage order."""
    regions = np.full(len(points), scene.exterior, dtype=object)
    for interface in sorted(scene.interfaces, key=lambda i: len(scene._ancestors[i.inside])):
        polygon = polygons[interface.id]
        nearby = np.flatnonzero(np.all((points >= polygon.min(axis=0))
                                       & (points <= polygon.max(axis=0)), axis=1))
        # Bound the temporary point-by-edge arrays on large output rasters.
        chunk = max(1, 131072 // len(polygon))
        for start in range(0, len(nearby), chunk):
            rows = nearby[start:start + chunk]
            inside = _inside_closed_polygon(points[rows], polygon)
            regions[rows[inside]] = interface.inside
    return regions


def admissible_birth_sites(scene, points_m, *, bounds_m, radius_m, wavelength_m, resolution):
    """Return parent region IDs, proposed radii (m) and eligibility for an (N,2) grid.

    scene is an accepted RegionScene in metres, or None for homogeneous background.
    A proposal must fit strictly in the box and stay at least 0.01 wavelength beyond
    the nodal solver's required clearance from every existing interface.
    """
    box, resolution = _settings(bounds_m, wavelength_m, resolution)
    points = np.asarray(points_m, float)
    if points.ndim != 2 or points.shape[1] != 2 or not np.isfinite(points).all():
        raise ValueError("points_m requires a finite (N,2) array in metres.")
    if not np.isfinite(radius_m) or radius_m <= 0:
        raise ValueError("radius_m must be positive and finite.")
    base_radius = min(radius_m, wavelength_m / 5, np.min(box[1] - box[0]) / 10)
    radii = np.full(len(points), base_radius)
    box_clearance = np.minimum(points - box[0], box[1] - points).min(axis=1)
    if scene is None:
        return np.full(len(points), "exterior", dtype=object), radii, box_clearance > radii

    components = scene.nodes(resolution).components
    parents = _regions_at(scene, points, {c.component_id: c.points for c in components})
    for interface in scene.interfaces:
        area_radius = np.sqrt(signed_area(interface.curve.coefficients) / np.pi)
        radii[parents == interface.inside] = min(base_radius, 0.4 * area_radius)

    valid = box_clearance > radii
    settings = MultiComponentAssemblyConfig()
    # The circle's arc-length weights do not depend on its centre. A point-to-wall
    # distance minus the circle radius bounds the distance between both polygons.
    for radius in np.unique(radii):
        circle = FourierCurve.circle(radius).nodes(resolution)
        for component in components:
            rows = np.flatnonzero(valid & (radii == radius))
            required = _required_pair_clearance(circle, component, settings)
            for start in range(0, len(rows), 512):
                batch = rows[start:start + 512]
                distance = _point_to_segment_distances(points[batch], component.points).min(axis=1)
                valid[batch] = distance - radius - required >= wavelength_m / 100
    return parents, radii, valid


def endpoint_bounds(scene, *, bounds_m, wavelength_m, resolution):
    """Measure minimum box slack and actual minus required pair clearance in metres.

    Absent walls or pairs have None slack. Invalid nesting, a box contact or a pair
    below the wavelength margin disqualifies an endpoint.
    """
    box, resolution = _settings(bounds_m, wavelength_m, resolution)
    result = dict(ok=True, box_slack_m=None, pair_slack_m=None,
                  required_pair_slack_m=float(wavelength_m / 100), reason=None)
    if scene is None:
        return result
    box_slacks = []
    for interface in scene.interfaces:
        z = interface.curve.values(grid_size(interface.curve.band))
        points = np.column_stack((z.real, z.imag))
        box_slacks.append(np.minimum(points - box[0], box[1] - points).min())
    result["box_slack_m"] = float(min(box_slacks))
    try:
        components = scene.nodes(resolution).components
    except ValueError as exc:
        # An invalid pair can still have measurable slack. Preserve it for the receipt.
        result.update(ok=False, reason=str(exc))
        try:
            components = [i.curve.nodes(resolution, component_id=i.id) for i in scene.interfaces]
        except ValueError:
            return result
    settings = MultiComponentAssemblyConfig()
    pair_slacks = []
    for first, second in combinations(components, 2):
        distance, _, _ = _component_pair_clearance(first, second)
        pair_slacks.append(distance - _required_pair_clearance(first, second, settings))
    if pair_slacks:
        result["pair_slack_m"] = float(min(pair_slacks))
    if result["ok"] and result["box_slack_m"] <= 0:
        result.update(ok=False, reason="outside_or_touching_box")
    if result["ok"] and pair_slacks and min(pair_slacks) < result["required_pair_slack_m"]:
        result.update(ok=False, reason="insufficient_pair_clearance")
    return result


def rasterize_scene(scene, x_grid_m, y_grid_m, background):
    """Sample relative permittivity at pixel centres; axis vectors give an image [y,x]."""
    x, y = np.asarray(x_grid_m, float), np.asarray(y_grid_m, float)
    if x.ndim == y.ndim == 1:
        x, y = np.meshgrid(x, y)
    if (x.ndim != 2 or x.shape != y.shape or not np.isfinite(x).all()
            or not np.isfinite(y).all()):
        raise ValueError("Expected two finite axes or matching 2-D coordinate grids in metres.")
    if not np.isfinite(background) or background <= 0:
        raise ValueError("background permittivity must be finite and positive.")
    image = np.full(x.shape, background, dtype=float)
    if scene is None:
        return image
    polygons = {}
    for interface in scene.interfaces:
        z = interface.curve.values(grid_size(interface.curve.band))
        polygons[interface.id] = np.column_stack((z.real, z.imag))
    points = np.column_stack((x.ravel(), y.ravel()))
    regions = _regions_at(scene, points, polygons).reshape(x.shape)
    for interface in scene.interfaces:
        image[regions == interface.inside] = scene.materials[scene.regions[interface.inside]]
    return image
