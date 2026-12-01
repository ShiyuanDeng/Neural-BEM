"""A1–A4 for prescribed equal-density material regions at one real frequency."""
from time import perf_counter

import numpy as np
from scipy.linalg import lu_factor

from gpr_bem_kress.execution import execution
from gpr_bem_kress.region_transmission import build_region_muller_matrix
from ordered_boundary import OrderedBoundary2D

from . import forward as F
from ..physics import Prediction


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
    return Prediction(fields, diagnostics, scene)
