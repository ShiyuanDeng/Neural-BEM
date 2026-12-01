"""Attainable first-Born receiver gain for a finite, material-bounded birth."""
import numpy as np

from .inclusion_score import _source_and_receivers, point_response


def _disk_rule():
    # dA/(pi R²) is uniform in squared fractional radius and angle.
    radial, weights = np.polynomial.legendre.leggauss(3)
    angle = 2*np.pi*np.arange(12)/12
    circle = np.column_stack((np.cos(angle), np.sin(angle)))
    offsets = np.sqrt((1+radial)/2)[:, None, None] * circle[None, :, :]
    return offsets.reshape(-1, 2), np.repeat(weights/24, 12)


def feasible_inclusion(observation, residual, centers, radii, hosts, material_bounds, background, *, exterior, disk):
    """Return the fractional loss decrease and the attaining absolute-permittivity jump per site.

    The single-frequency response uses the homogeneous background even for a birth
    inside a fitted body. Actual selection uses a new nonlinear solve.
    """
    centers, radii, hosts = (np.asarray(v, float) for v in (centers, radii, hosts))
    exterior = np.asarray(exterior, dtype=bool)
    low, high = material_bounds
    if (centers.ndim != 2 or centers.shape[1] != 2 or hosts.shape != radii.shape
            or exterior.shape != radii.shape or radii.shape != (len(centers),) or not np.isfinite(centers).all()
            or not np.all(np.isfinite(radii) & (radii > 0))
            or not np.isfinite([low, high, background]).all() or not 0 < low < high
            or not low <= background <= high or not np.all((hosts >= low) & (hosts <= high))):
        raise ValueError("Expected physical centers, positive radii and bounded host materials.")
    acquisition = observation.acquisition
    source, receivers = _source_and_receivers(acquisition)
    residual = np.asarray(residual, complex).reshape(-1)
    if residual.shape != (len(receivers),) or not np.isfinite(residual).all():
        raise ValueError("Expected a finite residual per fitting receiver.")
    if np.imag(observation.wavenumber):
        raise ValueError("Bounded inclusion requires a real wavenumber.")
    k = float(np.real(observation.wavenumber))
    offsets, weights = _disk_rule() if disk else (np.zeros((1, 2)), np.ones(1))
    step = max(1, 131072 // (len(offsets)*len(receivers)))
    gains = np.zeros(len(centers))
    jumps = np.zeros(len(centers))
    energy = np.vdot(residual, residual).real
    if not energy:
        return gains, jumps
    for start in range(0, len(centers), step):
        block = slice(start, start+step)
        r = radii[block]
        samples = centers[block, None, :] + r[:, None, None]*offsets
        field = point_response(k, source, acquisition.strength, receivers, samples.reshape(-1, 2))
        atom = (field.reshape(len(receivers), len(r), -1) @ weights) * (np.pi*r**2/background)
        correlation = (residual.conj() @ atom).real
        squared_norm = (np.abs(atom)**2).sum(axis=0)
        jump = np.divide(correlation, squared_norm, out=np.zeros_like(correlation), where=squared_norm > 0)
        jump = np.clip(jump, np.where(exterior[block], 0., low-hosts[block]), high-hosts[block])
        jumps[block] = jump
        gains[block] = np.maximum(0., jump*(2*correlation-jump*squared_norm)/energy)
    return gains, jumps
