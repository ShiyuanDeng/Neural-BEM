"""Exact series for line sources scattered by separate penetrable circular rods (2D, TM).

Time factor exp(-i w t), so outgoing waves are Hankel functions of the first kind.
A unit line source at s radiates u_inc(x) = (i/4) H0(k |x - s|). Rod p has centre c_p,
radius a_p and inside wavenumber k sqrt(eps_p); the field and its normal derivative
are continuous across each circle.

Outside the rods the scattered field is
    sum_p sum_{n=-N..N} A[p, n] H_n(k r_p) exp(i n theta_p),
with (r_p, theta_p) the polar coordinates about c_p. A regular wave
d J_n(k r_p) exp(i n theta_p) hitting rod p alone sends out A = R_n d and leaves
B J_n(k_p r_p) exp(i n theta_p) inside. Graf's addition theorem rewrites an outgoing
wave about a point o as regular waves about a centre c, valid for r_c < b:
    H_m(k r_o) exp(i m theta_o)
        = sum_n H_{m-n}(k b) exp(i (m-n) beta) J_n(k r_c) exp(i n theta_c),
where c - o = b (cos beta, sin beta). The source is the case m = 0 with weight i/4.

The unknowns are alpha = A H_n(k a_p), the size of each outgoing wave on its own
circle, which keeps the linear system well conditioned at high order and low frequency.

This is an independent reference: it uses only numpy and scipy.special.
"""
import numpy as np
from scipy.special import h1vp, hankel1, jv, jvp


def default_order(wavenumber, radii, permittivities):
    """A safe truncation order N (int) for these cylinders."""
    inside = np.sqrt(np.maximum(np.asarray(permittivities, float), 1.0))
    return int(np.ceil(wavenumber * np.max(np.asarray(radii, float) * inside))) + 20


def _polar(points, origins):
    """Distance and angle of each point about each origin, both shaped (P, O, 1)."""
    offset = points[:, None, :] - origins[None, :, :]
    distance = np.hypot(offset[..., 0], offset[..., 1])
    return distance[..., None], np.arctan2(offset[..., 1], offset[..., 0])[..., None]


def _outgoing(points, origins, k, n, normals=None):
    """Waves H_n(k r) exp(i n theta) about each origin, shaped (P, O, len(n)).

    With unit `normals` (P, 2), also return their derivative along the normals."""
    r, theta = _polar(points, origins)
    phase = np.exp(1j * n * theta)
    wave = hankel1(n, k * r) * phase
    if normals is None:
        return wave
    nx, ny = normals[:, None, None, 0], normals[:, None, None, 1]
    along_r = nx * np.cos(theta) + ny * np.sin(theta)
    along_theta = ny * np.cos(theta) - nx * np.sin(theta)
    return wave, k * h1vp(n, k * r) * phase * along_r + 1j * n / r * wave * along_theta


def _setup(centers, radii, permittivities, wavenumber, order):
    """Cylinder inputs as arrays (M, 2), (M,), (M,) and the truncation order."""
    centers = np.asarray(centers, float).reshape(-1, 2)
    radii = np.asarray(radii, float).ravel()
    eps = np.asarray(permittivities, float).ravel()
    if order is None:
        order = default_order(wavenumber, radii, eps)
    return centers, radii, eps, int(order)


def _outside(points, centers, radii, name):
    """Points as an array (P, 2), checked to lie strictly outside every cylinder."""
    points = np.asarray(points, float).reshape(-1, 2)
    if np.any(_polar(points, centers)[0][..., 0] <= radii):
        raise ValueError(f"every {name} must lie strictly outside every cylinder")
    return points


def _solve(centers, radii, eps, k, sources, order, coupled):
    """Solve for every source with one factorisation.

    Returns the orders n (L,), the surface scale H_n(k a_p) (M, L), the scaled outgoing
    coefficients alpha (S, M, L) and the inside coefficients B (S, M, L)."""
    n = np.arange(-order, order + 1)
    count, size = len(radii), len(n)
    k_in = k * np.sqrt(eps)[:, None]
    x, y = k * radii[:, None], k_in * radii[:, None]
    scale = hankel1(n, x)
    denominator = k_in * jvp(n, y) * scale - k * jv(n, y) * h1vp(n, x)
    # alpha = response * d: the single-cylinder R_n times the surface scale.
    response = -(k_in * (jvp(n, y) * jv(n, x)) - k * (jv(n, y) * jvp(n, x))) / denominator * scale
    regular = 0.25j * _outgoing(centers, sources, k, -n).transpose(1, 0, 2)  # Graf, m = 0
    shift = n[None, :] - n[:, None]  # m - n, rows n and columns m
    transfer = np.zeros((count, size, count, size), complex)  # outgoing (q, m) -> regular (p, n)
    for p, q in np.ndindex(count, count):
        if p == q:
            continue
        gap, turn = (part[0, 0, 0] for part in _polar(centers[[p]], centers[[q]]))
        if gap <= radii[p] + radii[q]:
            raise ValueError("cylinders overlap or touch")
        if coupled:
            transfer[p, :, q, :] = hankel1(shift, k * gap) * np.exp(1j * shift * turn) / scale[q]
    system = np.eye(count * size) - (response[:, :, None, None] * transfer).reshape(count * size, -1)
    right = (response * regular).reshape(len(sources), -1).T
    alpha = np.linalg.solve(system, right).T.reshape(regular.shape)
    regular = regular + np.einsum("pnqm,sqm->spn", transfer, alpha)
    # Continuity plus the Wronskian J H' - J' H = 2i / (pi k a) gives B from d.
    inside = regular * (-2j / (np.pi * radii[:, None])) / denominator
    return n, scale, alpha, inside


def scattered_field(centers, radii, permittivities, wavenumber, sources, receivers, order=None, coupled=True):
    """Scattered field, complex array of shape (len(sources), len(receivers)), for unit line sources.

    centers (M, 2); radii (M,); permittivities (M,); sources (S, 2) and receivers (R, 2)
    are exterior points. order = N keeps angular orders -N..N on every cylinder; None
    uses default_order(...). coupled=False switches off the interaction between
    cylinders (sum of isolated cylinders)."""
    centers, radii, eps, order = _setup(centers, radii, permittivities, wavenumber, order)
    sources = _outside(sources, centers, radii, "source")
    receivers = _outside(receivers, centers, radii, "receiver")
    n, scale, alpha, _ = _solve(centers, radii, eps, wavenumber, sources, order, coupled)
    return np.einsum("sqm,rqm->sr", alpha, _outgoing(receivers, centers, wavenumber, n) / scale)


def interface_mismatch(centers, radii, permittivities, wavenumber, sources, order=None, samples=64):
    """Largest jump of the total field and of its normal derivative across the circles.

    Each jump is divided by the largest incident field (or incident normal derivative)
    on the circles. The outside value is the incident wave plus every outgoing wave,
    taken at the true distances to the sources and cylinder centres; the inside value
    is the inside series. Returns dict(field=..., normal_derivative=...)."""
    centers, radii, eps, order = _setup(centers, radii, permittivities, wavenumber, order)
    sources = _outside(sources, centers, radii, "source")
    n, scale, alpha, inside = _solve(centers, radii, eps, wavenumber, sources, order, True)
    angle = 2 * np.pi * np.arange(samples) / samples
    normals = np.stack([np.cos(angle), np.sin(angle)], axis=1)
    phase = np.exp(1j * n * angle[:, None])
    jump, incident_size = np.zeros(2), np.zeros(2)
    for p in range(len(radii)):
        points = centers[p] + radii[p] * normals
        incident = _outgoing(points, sources, wavenumber, np.zeros(1), normals)
        outgoing = _outgoing(points, centers, wavenumber, n, normals)
        y = wavenumber * np.sqrt(eps[p]) * radii[p]
        within = jv(n, y) * phase, y / radii[p] * jvp(n, y) * phase
        for i in range(2):  # 0: field, 1: normal derivative
            direct = 0.25j * incident[i][:, :, 0].T
            outer = direct + np.einsum("sqm,xqm->sx", alpha, outgoing[i] / scale)
            inner = inside[:, p, :] @ within[i].T
            jump[i] = max(jump[i], np.abs(outer - inner).max())
            incident_size[i] = max(incident_size[i], np.abs(direct).max())
    return dict(field=jump[0] / incident_size[0], normal_derivative=jump[1] / incident_size[1])
