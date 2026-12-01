"""Equal-density transmission at dimensionless k for point sources and plane waves."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from contextlib import contextmanager, nullcontext
from contextvars import copy_context
from functools import partial
import os

import numpy as np
from scipy.linalg import lu_factor, lu_solve

from gpr_bem_kress import (build_muller_system, build_exterior_receiver_operator,
                           kress_incident_trace_on_boundary)
from gpr_bem_kress import cuda_assembly
from gpr_bem_kress.execution import execution
from ordered_boundary import OrderedBoundary2D
from ordered_boundary.validation_cache import current_validation_cache, validation_cache
from .geometry_runtime import geometry_validated
from gpr_bem_kress.multicomponent import (
    MultiComponentKressSolveConfig,
    build_multicomponent_muller_system,
    build_multicomponent_exterior_receiver_operator,
    multicomponent_incident_trace_on_boundary,
)


def _operators(curve):
    if isinstance(curve, OrderedBoundary2D):
        clearance = MultiComponentKressSolveConfig().field_point_clearance(curve)
        return (build_multicomponent_muller_system,
                partial(build_multicomponent_exterior_receiver_operator, minimum_clearance=clearance),
                multicomponent_incident_trace_on_boundary)
    return build_muller_system, build_exterior_receiver_operator, kress_incident_trace_on_boundary


@dataclass(frozen=True)
class Acquisition:
    directions: np.ndarray
    receivers: np.ndarray
    mask: object = None  # optional (direction, receiver) measured-pair mask

    def __post_init__(self):
        for name in ("directions", "receivers"):
            value = np.array(getattr(self, name), dtype=float, copy=True)
            if value.ndim != 2 or value.shape[1] != 2 or len(value) == 0 or not np.isfinite(value).all():
                raise ValueError(f"{name} must be a finite, nonempty (N,2) array.")
            if name == "directions" and not np.allclose(np.linalg.norm(value, axis=1), 1, rtol=0, atol=1e-12):
                raise ValueError("Incident directions must be unit vectors.")
            value.setflags(write=False)
            object.__setattr__(self, name, value)
        object.__setattr__(self, 'mask', measurement_mask(self.mask, (len(self.directions), len(self.receivers))))

    @classmethod
    def ring(cls, illuminations, receivers, radius=10.0):
        from .geometry import integer
        illuminations = integer(illuminations, "illuminations")
        receivers = integer(receivers, "receivers")
        if not np.isfinite(radius) or radius <= 0:
            raise ValueError("Receiver radius must be positive.")
        def points(n):
            t = 2 * np.pi * np.arange(n) / n
            return np.column_stack((np.cos(t), np.sin(t)))
        return cls(points(illuminations), radius * points(receivers))

    @property
    def data_shape(self):
        if self.mask is not None:
            return (int(self.mask.sum()),)
        return (len(self.directions), len(self.receivers))


@dataclass(frozen=True)
class PointSourceAcquisition:
    """Line-source illumination, optionally retaining only paired receivers.

    Strength multiplies the outgoing Green function i H0^(1)(k r)/4.
    Coordinates and wavenumber must use the same length unit. A paired scan
    exposes only its diagonal to the inverse, never unmeasured cross pairs.
    Set allow_coincident_scattered=True for scattered-field measurements at a
    source position. The direct incident field is singular there.
    """
    sources: np.ndarray
    receivers: np.ndarray
    strength: complex = 1.0
    paired: bool = True
    mask: object = None  # explicit unpaired table only; paired behavior is unchanged
    allow_coincident_scattered: bool = False

    def __post_init__(self):
        for name in ("sources", "receivers"):
            value = np.array(getattr(self, name), dtype=float, copy=True)
            if value.ndim != 2 or value.shape[1] != 2 or not len(value) or not np.isfinite(value).all():
                raise ValueError(f"{name} must be a finite, nonempty (N,2) array.")
            value.setflags(write=False)
            object.__setattr__(self, name, value)
        if not np.isfinite(self.strength):
            raise ValueError("Source strength must be finite.")
        if self.paired and len(self.sources) != len(self.receivers):
            raise ValueError("Paired acquisition requires equally many sources and receivers.")
        if self.paired and self.mask is not None:
            raise ValueError('A measured-pair mask requires paired=False.')
        mask = measurement_mask(self.mask, (len(self.sources), len(self.receivers)))
        object.__setattr__(self, 'mask', mask)
        if not isinstance(self.allow_coincident_scattered, (bool, np.bool_)):
            raise ValueError("allow_coincident_scattered must be a boolean.")
        if not self.allow_coincident_scattered:
            coincident = np.linalg.norm(self.sources[:, None] - self.receivers[None, :], axis=-1) == 0
            if np.any(coincident if mask is None else coincident & mask):
                raise ValueError("Sources and receivers must be distinct.")

    def __getstate__(self):
        # Stage checkpoints hash pickled acquisitions. Preserve the prior default representation.
        state = vars(self).copy()
        if not self.allow_coincident_scattered:
            state.pop('allow_coincident_scattered', None)
        return state

    @property
    def data_shape(self):
        if self.mask is not None:
            return (int(self.mask.sum()),)
        return ((len(self.sources),) if self.paired
                else (len(self.sources), len(self.receivers)))


def measurement_mask(mask, shape):
    """None means all pairs; an explicit mask exposes a C-order measured vector."""
    if mask is None:
        return None
    value = np.asarray(mask)
    if value.dtype != np.bool_ or value.shape != shape or not value.any():
        raise ValueError('The measured-pair mask must be boolean, match the table, and retain at least one pair.')
    value = value.copy()
    value.setflags(write=False)
    return value


def select_measurements(table, acquisition):
    """Select measured illumination–receiver pairs, keeping any trailing parameter axes."""
    if isinstance(acquisition, PointSourceAcquisition) and acquisition.paired:
        indices = np.arange(len(acquisition.sources))
        return table[indices, indices]
    mask = getattr(acquisition, 'mask', None)
    return table if mask is None else table[mask]


def same_acquisition(first, second):
    if type(first) is not type(second):
        return False
    if not np.array_equal(first.receivers, second.receivers):
        return False
    first_mask, second_mask = getattr(first, 'mask', None), getattr(second, 'mask', None)
    if first_mask is not None or second_mask is not None:
        if not np.array_equal(first_mask, second_mask):
            return False
    if isinstance(first, PointSourceAcquisition):
        return (np.array_equal(first.sources, second.sources)
                and first.strength == second.strength and first.paired == second.paired
                and first.allow_coincident_scattered == second.allow_coincident_scattered)
    return np.array_equal(first.directions, second.directions)


def frequency_threads(threads=None):
    """Threads for independent frequency systems: SC_FREQUENCY_THREADS, default 8."""
    count = int(os.environ.get("SC_FREQUENCY_THREADS", "8") if threads is None else threads)
    if count < 1:
        raise ValueError("Frequency threads must be positive.")
    return count


@contextmanager
def ordered_calls(function, items, threads=None):
    """Deferred ``function(item)`` calls, to be consumed strictly in order (SPD-010).

    With one thread each call runs when it is consumed, exactly as a loop.
    Otherwise a thread pool starts every call; consuming one waits for it and
    re-raises its exception. A consumer that stops early cancels calls not yet
    started and discards the rest, so ledger charges and failures keep their
    serial order. Each call runs in a copy of the caller's context, so an
    active fit-local geometry-validation cache is shared (it is thread-safe).
    With one BLAS thread each solve is deterministic, so values do not depend
    on the thread count.
    """
    items = list(items)
    count = min(frequency_threads(threads), len(items))
    if count <= 1:
        yield [partial(function, item) for item in items]
        return
    pool = ThreadPoolExecutor(count)
    futures = [pool.submit(copy_context().run, function, item) for item in items]
    try:
        yield [future.result for future in futures]
    finally:
        for future in futures:
            future.cancel()
        pool.shutdown(wait=True)


@dataclass
class ForwardState:
    curve: object
    wavenumber: float
    interior_wavenumber: float
    acquisition: Acquisition
    matrix: np.ndarray
    factors: tuple
    traces: np.ndarray
    prediction: np.ndarray  # acquisition.data_shape
    system_residual: float
    backend: str = "cpu"  # "cuda", "cpu", or "cpu-fallback" after device out-of-memory


def forward_backend(selection=None):
    """Dense-system backend from SC_FORWARD_BACKEND: auto (default), cpu or cuda.

    ``auto`` (SPD-012) uses the qualified CUDA assembly (SPD-011/013) when torch
    sees a device and the CPU reference otherwise; ``cpu`` pins the reference.
    """
    value = os.environ.get("SC_FORWARD_BACKEND", "auto") if selection is None else selection
    if value not in ("auto", "cpu", "cuda"):
        raise ValueError("SC_FORWARD_BACKEND must be 'auto', 'cpu' or 'cuda'.")
    if value == "auto":
        return "cuda" if cuda_assembly.available() else "cpu"
    if value == "cuda" and not cuda_assembly.available():
        raise RuntimeError("SC_FORWARD_BACKEND=cuda, but torch sees no CUDA device.")
    return value


def _dense_system(curve, wavenumber, ki, assemble, device, fallback):
    """System matrix and LU factors; device states keep host matrices and host LU factors."""
    matrix = (cuda_assembly.build_system_matrix(curve, wavenumber, ki) if device
              else assemble(curve, wavenumber, ki).system_matrix)
    factors = cuda_assembly.DeviceFactors(matrix, fallback=fallback) if device else lu_factor(matrix)
    return (factors.host if device else matrix), factors


def _solve(matrix, factors, rhs):
    if isinstance(factors, cuda_assembly.DeviceFactors):
        solution, residual = factors.solve(rhs)
    else:
        solution = lu_solve(factors, rhs)
        residual = np.linalg.norm(matrix @ solution - rhs) / max(np.linalg.norm(rhs), np.finfo(float).tiny)
    if not np.isfinite(solution).all() or residual > 1e-10:
        raise FloatingPointError("Unqualified dense Müller solve.")
    return solution, float(residual)


def incident_rhs(curve, acquisition, k, incident):
    """Stack incident field and outward normal derivative, one column per illumination."""
    if isinstance(acquisition, PointSourceAcquisition):
        if isinstance(curve, OrderedBoundary2D):
            clearance = MultiComponentKressSolveConfig().field_point_clearance(curve)
            incident = partial(incident, minimum_clearance=clearance)
        field, normal = incident(curve, acquisition.sources, k, acquisition.strength)
        return np.vstack((field.T, normal.T))
    field = np.exp(1j * k * (curve.points @ acquisition.directions.T))
    normal = 1j * k * (curve.normals @ acquisition.directions.T) * field
    return np.vstack((field, normal))


@geometry_validated
def solve(shape, wavenumber, contrast, acquisition, nodes, *, execution_backend=None):
    """contrast=ki²/k²; geometry and all lengths are in one declared unit."""
    if not np.isfinite(wavenumber) or wavenumber <= 0 or not np.isfinite(contrast) or contrast <= 0:
        raise ValueError("Wavenumber and contrast must be positive.")
    curve = shape.nodes(nodes)
    assemble, receivers, incident = _operators(curve)
    ki = wavenumber * np.sqrt(contrast)
    # The CUDA backend covers single curves and ordered multi-component boundaries with real wavenumbers.
    selected = os.environ.get("SC_FORWARD_BACKEND", "auto") if execution_backend is None else execution_backend
    device = forward_backend(selected) == "cuda" and cuda_assembly.supported(curve, wavenumber, ki)
    if execution_backend == "cuda" and not device:
        raise ValueError("Explicit CUDA execution does not support this geometry/wavenumber.")
    fallback = device and selected == "auto"
    backend = "cuda" if device else "cpu"
    # Outside a fit cache, a CUDA solve validates its boundary once for all three builders (exact reuse).
    local = device and current_validation_cache() is None
    # Explicit scope prevents ambient acceleration/device contexts changing the model.
    with (validation_cache("cache") if local else nullcontext()), execution(kernels="reference", device="cpu"):
        try:
            matrix, factors = _dense_system(curve, wavenumber, ki, assemble, device, fallback)
        except Exception as exc:
            # Under auto, device out-of-memory falls back to the CPU reference for this solve.
            if not (fallback and cuda_assembly.out_of_memory(exc)):
                raise
            cuda_assembly.record_fallback("forward assembly")
            backend = "cpu-fallback"
            matrix, factors = _dense_system(curve, wavenumber, ki, assemble, False, False)
        receiver = receivers(curve, acquisition.receivers, wavenumber)
        rhs = incident_rhs(curve, acquisition, wavenumber, incident)
        traces, residual = _solve(matrix, factors, rhs)
        prediction = select_measurements(receiver.apply_state(traces), acquisition)
    if not np.isfinite(prediction).all():
        raise FloatingPointError("Nonfinite scattered field.")
    return ForwardState(curve, wavenumber, ki, acquisition, matrix,
                        factors, traces, prediction, residual, backend)


@geometry_validated
def shape_jacobian(state, normal_displacements):
    """Continuous Hadamard derivative with Kress traces and periodic quadrature.

    This is bilinear reciprocity, without conjugation. It is qualified against
    independently rebuilt finite differences, not claimed exact at finite N.
    """
    h = np.asarray(normal_displacements, float)
    if h.ndim != 2 or h.shape[0] != state.curve.num_nodes or not np.isfinite(h).all():
        raise ValueError("Normal displacement basis must have shape (nodes, parameters).")
    with execution(kernels="reference", device="cpu"):
        incident = _operators(state.curve)[2]
        d, n = incident(state.curve, state.acquisition.receivers, state.wavenumber)
    reciprocal, _ = _solve(state.matrix, state.factors, np.concatenate((d, n), axis=1).T)
    count = state.curve.num_nodes
    # Dense matrix products are much faster than the four-index einsum at
    # large illumination/update counts. Cap the temporary at about 32 MiB.
    sources = state.traces[:count]
    receivers = reciprocal[:count].T
    value = np.empty((sources.shape[1], receivers.shape[0], h.shape[1]), complex)
    block = max(1, (32 * 1024 ** 2) // (16 * count * sources.shape[1]))
    for start in range(0, h.shape[1], block):
        stop = min(start + block, h.shape[1])
        weighted = (h[:, start:stop, None] * state.curve.arc_length_weights[:, None, None]
                    * sources[:, None, :])
        product = receivers @ weighted.reshape(count, -1)
        value[:, :, start:stop] = product.reshape(receivers.shape[0], stop-start, sources.shape[1]).transpose(2, 0, 1)
    value *= state.interior_wavenumber ** 2 - state.wavenumber ** 2
    value = select_measurements(value, state.acquisition)
    if not np.isfinite(value).all():
        raise FloatingPointError("Nonfinite shape Jacobian.")
    return value
