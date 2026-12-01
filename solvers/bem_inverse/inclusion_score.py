"""Single-transmitter first-Born inclusion scores at exterior points in a homogeneous bath."""
from dataclasses import dataclass

import numpy as np
from scipy.special import hankel1

from .continuation.forward import PointSourceAcquisition


@dataclass(frozen=True)
class InclusionScores:
    projected: np.ndarray
    raw: np.ndarray
    identifiable_fraction: np.ndarray
    projected_amplitude: np.ndarray
    raw_amplitude: np.ndarray
    tangent_rank: int


def _source_and_receivers(acquisition):
    if not isinstance(acquisition, PointSourceAcquisition):
        raise ValueError('The inclusion score requires point-source data.')
    if acquisition.paired:
        sources, receivers = acquisition.sources, acquisition.receivers
    elif acquisition.mask is not None:
        source_rows, receiver_rows = np.nonzero(acquisition.mask)
        sources, receivers = acquisition.sources[source_rows], acquisition.receivers[receiver_rows]
    else:
        sources = acquisition.sources
        receivers = np.tile(acquisition.receivers, (len(sources), 1))
    if np.any(sources != sources[0]):
        raise ValueError('The measured rows must come from a single transmitter location.')
    return sources[0], receivers


def _tangent_basis(tangent, rows):
    if tangent is None:
        return np.empty((2*rows, 0))
    columns = np.asarray(tangent, dtype=complex)
    if columns.ndim != 2 or columns.shape[0] != rows or not np.isfinite(columns).all():
        raise ValueError('tangent must have a finite complex column per real parameter on the measured rows.')
    matrix = np.concatenate((columns.real, columns.imag), axis=0)
    # Column scaling preserves the real span and makes rank independent of parameter units.
    scales = np.max(np.abs(matrix), axis=0)
    matrix = matrix[:, scales > 0] / scales[scales > 0]
    if not matrix.shape[1]:
        return matrix
    basis, singular, _ = np.linalg.svd(matrix, full_matrices=False)
    threshold = singular[0] * np.finfo(float).eps * max(matrix.shape)
    return basis[:, singular > threshold]


def _matched(atoms, residual, norms):
    dot = residual @ atoms
    residual_norm = np.linalg.norm(residual)
    valid = norms > 0
    amplitude = np.divide(dot, norms**2, out=np.zeros_like(dot), where=valid)
    score = np.divide(dot, residual_norm*norms, out=np.zeros_like(dot),
                      where=valid & (residual_norm > 0))
    return np.clip(score, -1., 1.), amplitude


def point_response(k, source, strength, receivers, centers):
    """Homogeneous Born fields per square metre of relative contrast, in metres."""
    source_distances = np.linalg.norm(centers - source, axis=-1)
    distances = np.linalg.norm(receivers[:, None, :] - centers[None, :, :], axis=-1)
    if np.any(source_distances == 0) or np.any(distances == 0):
        raise ValueError('Candidate centres must stay clear of measured antennas.')
    incident = strength * .25j * hankel1(0, k*source_distances)
    response = (k*k*.25j * hankel1(0, k*distances)) * incident
    if not np.isfinite(response).all():
        raise ValueError('The Born field is nonfinite at a candidate centre.')
    return response


def inclusion_score(observation, points_m, residual, tangent=None, *, contrast=1., length_unit_m=1.):
    """Score a grid of candidate centres using a single-transmitter scattered-field residual.

    points_m has shape (..., 2), in metres relative to the acquisition origin.
    length_unit_m converts acquisition coordinates to metres and its wavenumber to rad/m.
    Supply observed minus predicted complex data in measured-row order. tangent holds the
    complex field derivative on each row for each *real* shape or log-material coordinate.

    Each response is k² times the outgoing Green functions from source to centre and from
    centre to receiver, times the complex source strength. It is the homogeneous-background
    first-Born field per square metre of area times a relative-permittivity jump in air.
    The caller selects admissible exterior points. No fitted-boundary multiple scattering
    enters this proposal kernel.

    raw and projected are signed cosines for the requested contrast polarity. Projection
    removes the real column span of tangent from both residual and response. Each amplitude
    is the signed least-squares area times permittivity jump in m², independent of the
    requested polarity. identifiable_fraction is remaining over raw response norm.
    Unresolvable directions have zero projected score and amplitude.
    """
    points = np.asarray(points_m, dtype=float)
    if points.ndim < 1 or points.shape[-1] != 2 or not points.size or not np.isfinite(points).all():
        raise ValueError('Expected a nonempty array of finite (x,y) grid points in metres.')
    if not np.isrealobj(length_unit_m) or not np.isfinite(length_unit_m) or length_unit_m <= 0:
        raise ValueError('length_unit_m must be positive and finite.')
    if not np.isrealobj(contrast) or not np.isfinite(contrast) or contrast == 0:
        raise ValueError('Specify a nonzero finite real contrast polarity.')
    if complex(observation.wavenumber).imag:
        raise ValueError('The inclusion score requires a real-frequency observation.')
    k = float(np.real(observation.wavenumber)) / length_unit_m
    acquisition = observation.acquisition
    source, receivers = _source_and_receivers(acquisition)
    source, receivers = source*length_unit_m, receivers*length_unit_m
    rows = len(receivers)
    data = np.asarray(residual, dtype=complex)
    if data.shape not in ((rows,), acquisition.data_shape) or not np.isfinite(data).all():
        raise ValueError('Residual must be finite with one complex value per measured row.')
    data = data.reshape(-1)
    raw_residual = np.concatenate((data.real, data.imag))
    basis = _tangent_basis(tangent, rows)
    projected_residual = raw_residual - basis @ (basis.T @ raw_residual)
    roundoff = 8 * np.finfo(float).eps * max(2*rows, basis.shape[1])
    if np.linalg.norm(projected_residual) <= roundoff*np.linalg.norm(raw_residual):
        projected_residual.fill(0.)

    shape = points.shape[:-1]
    centers = points.reshape(-1, 2)
    raw, projected, fraction, raw_amplitude, projected_amplitude = np.empty((5, len(centers)))
    # Keep temporary response matrices small even for dense maps with many receivers.
    block_size = max(1, 131072 // rows)
    for start in range(0, len(centers), block_size):
        block = slice(start, start + block_size)
        response = point_response(k, source, acquisition.strength, receivers, centers[block])
        atoms = np.concatenate((response.real, response.imag), axis=0)
        norms = np.linalg.norm(atoms, axis=0)
        raw[block], raw_amplitude[block] = _matched(atoms, raw_residual, norms)
        remaining = atoms - basis @ (basis.T @ atoms)
        remaining_norms = np.linalg.norm(remaining, axis=0)
        remaining_norms[remaining_norms <= roundoff*norms] = 0.
        projected[block], projected_amplitude[block] = _matched(remaining, projected_residual, remaining_norms)
        fraction[block] = np.clip(np.divide(remaining_norms, norms, out=np.zeros_like(norms),
                                            where=norms > 0), 0., 1.)

    sign = np.sign(contrast)
    return InclusionScores(projected.reshape(shape)*sign, raw.reshape(shape)*sign,
                           fraction.reshape(shape), projected_amplitude.reshape(shape),
                           raw_amplitude.reshape(shape), basis.shape[1])
