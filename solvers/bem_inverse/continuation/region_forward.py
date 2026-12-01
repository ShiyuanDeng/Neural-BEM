"""Nodal fields and their derivatives for equal-density material regions."""
from collections.abc import Mapping
from dataclasses import dataclass, replace
from time import perf_counter

import numpy as np
from scipy.linalg import lu_factor

from gpr_bem_kress.execution import execution
from gpr_bem_kress.region_transmission import build_region_muller_matrix
from ordered_boundary import OrderedBoundary2D

from . import forward as F
from .geometry import values
from ..material import MaterialUnknown
from ..physics import Prediction
from ..region_scene import RegionScene


@dataclass(frozen=True)
class RegionForwardState:
    scene: RegionScene
    observation: object
    resolution: int
    boundary: OrderedBoundary2D
    exterior: OrderedBoundary2D
    exterior_rows: np.ndarray
    wavenumbers: dict
    matrix: np.ndarray
    factors: tuple
    traces: np.ndarray


def predict_regions(scene, observation, contrast, resolution, *, context):
    """Solve for all interface traces, with sources and receivers in the unbounded exterior."""
    if contrast is not None:
        raise ValueError("RegionScene supplies the materials. Pass contrast=None.")
    if complex(observation.wavenumber).imag:
        raise ValueError("RegionScene requires a real-frequency nodal solve.")
    if context.execution.device == 'cuda':
        raise ValueError("RegionScene requires CPU assembly. Use device='cpu' or 'auto'.")

    started = perf_counter()
    boundary = scene.nodes(resolution)
    outside = tuple(interface.outside for interface in scene.interfaces)
    inside = tuple(interface.inside for interface in scene.interfaces)
    # Preserve the global trace order: all Dirichlet rows, then all normal derivatives.
    exposed = np.array([region == scene.exterior for region in outside])
    exterior = OrderedBoundary2D(tuple(curve for curve, use in zip(boundary.components, exposed) if use))
    exterior_rows = np.tile(exposed[boundary.node_component_indices], 2)
    k = float(np.real(observation.wavenumber))
    exterior_eps = scene.materials[scene.regions[scene.exterior]]
    wavenumbers = {region: k * np.sqrt(scene.materials[material] / exterior_eps)
                   for region, material in scene.regions.items()}
    geometry_done = perf_counter()

    with execution(kernels='reference', device='cpu'):
        # Build the exterior loads first so invalid antenna positions fail before assembly.
        acquisition = observation.acquisition
        _, receivers, incident = F._operators(exterior)
        receiver = receivers(exterior, acquisition.receivers, k)
        exterior_rhs = F.incident_rhs(exterior, acquisition, k, incident)
        rhs = np.zeros((2 * boundary.num_nodes, exterior_rhs.shape[1]), dtype=complex)
        rhs[exterior_rows] = exterior_rhs
        waves_done = perf_counter()

        matrix = build_region_muller_matrix(boundary, outside, inside, wavenumbers)
        matrix_done = perf_counter()
        factors = lu_factor(matrix)
        factor_done = perf_counter()
        traces, residual = F._solve(matrix, factors, rhs)
        fields = F.select_measurements(receiver.apply_state(traces[exterior_rows]), acquisition)
        if not np.isfinite(fields).all():
            raise FloatingPointError("Nonfinite scattered field for RegionScene.")

    timings = dict(geometry=geometry_done-started, waves=waves_done-geometry_done,
                   assembly=matrix_done-waves_done, factorization=factor_done-matrix_done,
                   fields=perf_counter()-factor_done)
    diagnostics = dict(solver=context.name, device='cpu', resolution=resolution, fallback=None,
                       components=boundary.num_components, total_nodes=boundary.num_nodes,
                       exterior_interfaces=exterior.component_ids, system_residual=residual,
                       nodal_geometry_reuse='off', timings_seconds=timings)
    state = RegionForwardState(scene, observation, resolution, boundary, exterior, exterior_rows,
                               wavenumbers, matrix, factors, traces)
    return Prediction(fields, diagnostics, state)


def _reciprocal_dirichlet(state):
    """Unit line sources at the receivers, loaded only on exterior-facing curves."""
    acquisition = state.observation.acquisition
    incident = F._operators(state.exterior)[2]
    wave = state.wavenumbers[state.scene.exterior]
    field, normal = incident(state.exterior, acquisition.receivers, wave)
    count = state.boundary.num_nodes
    rhs = np.zeros((2 * count, len(acquisition.receivers)), dtype=complex)
    rhs[state.exterior_rows] = np.concatenate((field, normal), axis=1).T
    traces, _ = F._solve(state.matrix, state.factors, rhs)
    return traces[:count]


def _shape_weights(state, directions):
    """Local coefficient columns in caller order, projected onto the outward normals."""
    if not isinstance(directions, Mapping):
        raise TypeError("dcoefficients must map interface IDs to coefficient directions.")
    interfaces = {interface.id: i for i, interface in enumerate(state.scene.interfaces)}
    columns = []
    for identifier, coefficients in directions.items():
        if identifier not in interfaces:
            raise ValueError(f"Unknown interface ID {identifier!r}.")
        i = interfaces[identifier]
        interface = state.scene.interfaces[i]
        coefficients = np.asarray(coefficients, dtype=complex)
        if (coefficients.ndim != 2 or coefficients.shape[0] != len(interface.curve.coefficients)
                or not np.isfinite(coefficients).all()):
            raise ValueError(f"Coefficient columns for {identifier!r} must match its stored Fourier modes and be finite.")
        curve = state.boundary.components[i]
        normals = curve.normals[:, 0] + 1j * curve.normals[:, 1]
        velocities = (values(coefficients, curve.num_nodes) * normals.conj()[:, None]).real
        jump = state.wavenumbers[interface.inside]**2 - state.wavenumbers[interface.outside]**2
        columns.append((state.boundary.component_slices[i], (jump * curve.arc_length_weights)[:, None] * velocities))
    return columns


def _shape_columns(state, weights, result, on_work):
    if not any(np.any(local) for _, local in weights):
        return
    if on_work is not None:
        on_work('reciprocal', None)
    with execution(kernels='reference', device='cpu'):
        reciprocal = _reciprocal_dirichlet(state)

    first = 0
    for nodes, local in weights:
        sources = state.traces[nodes]
        receivers = reciprocal[nodes].T
        # Keep the temporary (node, direction, source) array within about 32 MiB.
        block = max(1, (32 * 1024**2) // (16 * sources.size))
        for lo in range(0, local.shape[1], block):
            hi = min(lo + block, local.shape[1])
            weighted = local[:, lo:hi, None] * sources[:, None, :]
            fields = receivers @ weighted.reshape(len(sources), -1)
            table = fields.reshape(len(receivers), hi - lo, sources.shape[1]).transpose(2, 0, 1)
            result[..., first + lo:first + hi] = F.select_measurements(table, state.observation.acquisition)
        first += local.shape[1]


def region_jacobian(prediction, directions, free_materials, predict_shifted, on_work):
    """Bilinear B7 shape columns, then one B8 log-permittivity column per free ID."""
    state = prediction._handle
    if not isinstance(state, RegionForwardState):
        raise ValueError("A RegionScene prediction is required.")
    weights = _shape_weights(state, directions)
    scene = state.scene
    if isinstance(free_materials, str):
        raise TypeError("free_materials must be a sequence of material IDs.")
    materials = tuple(free_materials)
    if len(set(materials)) != len(materials):
        raise ValueError("Free material IDs must be unique.")
    if scene.regions[scene.exterior] in materials:
        raise ValueError("The exterior material is fixed.")
    if any(material not in scene.regions.values() for material in materials):
        raise ValueError("Free material IDs must belong to a region of this scene.")
    shape_count = sum(local.shape[1] for _, local in weights)
    result = np.zeros(prediction.prediction.shape + (shape_count + len(materials),), dtype=complex)
    _shape_columns(state, weights, result, on_work)

    step = MaterialUnknown().derivative_step
    for column, material in enumerate(materials, start=shape_count):
        shifted = dict(scene.materials)
        shifted[material] *= np.exp(step)
        candidate = replace(scene, materials=shifted)
        if on_work is not None:
            on_work('material', material)
        result[..., column] = (predict_shifted(candidate) - prediction.prediction) / step
    if not np.isfinite(result).all():
        raise FloatingPointError("Nonfinite region data Jacobian.")
    return result
