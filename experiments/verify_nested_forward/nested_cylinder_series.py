"""Exact series for line sources scattered by one circular core inside one circular host (2D, TM).

Time factor exp(-i w t), so outgoing waves are Hankel functions of the first kind.
A unit line source at s radiates u_inc(x) = (i/4) H0(k |x - s|); the exterior has wavenumber k.
The host has centre c1, radius a1 and wavenumber k_h = k sqrt(eps_host). The core has centre c2,
radius a2 and wavenumber k_c = k sqrt(eps_core); it lies strictly inside the host and may be
off-centre. The field and its normal derivative are continuous across both circles.

With (r1, theta1) the polar coordinates about c1 and (r2, theta2) about c2, the field is
    outside the host:  u_inc + sum_n A_n H_n(k r1) exp(i n theta1),
    in the host shell: sum_n C_n J_n(k_h r1) exp(i n theta1) + sum_m D_m H_m(k_h r2) exp(i m theta2),
    in the core:       sum_m E_m J_m(k_c r2) exp(i m theta2),
with orders -N..N. Near the host the source is the regular wave sum_n d_n J_n(k r1) exp(i n theta1),
d_n = (i/4) H_n(k rho) exp(-i n phi), where (rho, phi) is the source position about c1.

Graf's addition theorem moves host waves between the centres. With c2 - c1 = b (cos beta, sin beta):
    J_n(k_h r1) exp(i n theta1) = sum_m J_{n-m}(k_h b) exp(+i (n-m) beta) J_m(k_h r2) exp(i m theta2),
    H_m(k_h r2) exp(i m theta2) = sum_n J_{n-m}(k_h b) exp(-i (n-m) beta) H_n(k_h r1) exp(i n theta1).
The first holds everywhere, the second for r1 > b, so on the host circle. Both are the identity
when b = 0.

Matching both circles order by order leaves one linear system for the core's outgoing waves.
The unknowns are sizes on the circles: alpha = A H_n(k a1), gamma = C / H_n(k_h a1) (a regular
wave of high order is about 1 / H_n in size) and delta = D H_m(k_h a2). That keeps the system
well conditioned at high order and low frequency. A wall between equal materials answers with
exact zeros, never a division by zero.

This is an independent reference: it uses only numpy and scipy.special.
"""
import numpy as np
from scipy.special import h1vp, hankel1, jv, jvp


def default_order(wavenumber, host_radius, host_permittivity, core_radius, core_permittivity):
    """A safe truncation order N (int)."""
    host = host_radius * np.sqrt(max(host_permittivity, 1.0))
    core = core_radius * np.sqrt(max(core_permittivity, 1.0))
    return int(np.ceil(wavenumber * max(host, core))) + 20


def _polar(points, origin):
    """Distance and angle of each point about one origin, both shaped (P, 1)."""
    offset = points - origin
    return np.hypot(offset[:, :1], offset[:, 1:]), np.arctan2(offset[:, 1:], offset[:, :1])


def _waves(radial, slope, points, origin, k, n, normals=None):
    """Waves f_n(k r) exp(i n theta) about one origin, shaped (P, len(n)); `radial` is f.

    With unit `normals` (P, 2) and `slope` = f', also return their derivative along the normals."""
    r, theta = _polar(points, origin)
    r = np.maximum(r, 1e-200)  # a regular wave keeps its limit at its own centre
    phase = np.exp(1j * n * theta)
    wave = radial(n, k * r) * phase
    if normals is None:
        return wave
    nx, ny = normals[:, :1], normals[:, 1:]
    along_r = nx * np.cos(theta) + ny * np.sin(theta)
    along_theta = ny * np.cos(theta) - nx * np.sin(theta)
    return wave, k * slope(n, k * r) * phase * along_r + 1j * n / r * wave * along_theta


def _setup(host_center, host_radius, core_center, core_radius):
    """Centres as arrays (2,) and radii as floats, checked: the core lies strictly inside the host."""
    c1, c2 = np.asarray(host_center, float).reshape(2), np.asarray(core_center, float).reshape(2)
    a1, a2 = float(host_radius), float(core_radius)
    if not (a2 > 0 and np.hypot(*(c2 - c1)) + a2 < a1):
        raise ValueError("the core must lie strictly inside the host")
    return c1, a1, c2, a2


def _outside(points, center, radius, name):
    """Points as an array (P, 2), checked to lie strictly outside the host."""
    points = np.asarray(points, float).reshape(-1, 2)
    if np.any(_polar(points, center)[0] <= radius):
        raise ValueError(f"every {name} must lie strictly outside the host")
    return points


def _solve(c1, a1, eps_h, c2, a2, eps_c, k, sources, order):
    """Solve for every source with one factorisation.

    Returns the orders n (L,), the scales H_n(k a1), H_n(k_h a1) and H_n(k_h a2), each (L,),
    and per source (S, L): alpha = A H_n(k a1), gamma = C / H_n(k_h a1), delta = D H_n(k_h a2)
    and the core coefficients E."""
    if order is None:
        order = default_order(k, a1, eps_h, a2, eps_c)
    n = np.arange(-int(order), int(order) + 1)
    k_h, k_c = k * np.sqrt(eps_h), k * np.sqrt(eps_c)

    # Host circle, outside argument x and shell argument y. `reflect` turns a regular wave
    # outside into alpha. `cross` carries a wave through the wall, the same both ways.
    # `bounce` turns an outgoing shell wave back into a regular shell wave.
    x, y = k * a1, k_h * a1
    h_out, h_host = hankel1(n, x), hankel1(n, y)
    wall = k_h * jvp(n, y) * h_out - k * jv(n, y) * h1vp(n, x)
    reflect = -(k_h * (jvp(n, y) * jv(n, x)) - k * (jv(n, y) * jvp(n, x))) / wall * h_out
    cross = -2j / (np.pi * a1 * wall)  # from the Wronskian J H' - J' H = 2i / (pi k a)
    bounce = (k * h1vp(n, x) / h_out - k_h * h1vp(n, y) / h_host) * h_out / wall / h_host

    # Core circle, shell argument y and core argument z. `respond` turns a regular shell
    # wave into delta.
    y, z = k_h * a2, k_c * a2
    h_core = hankel1(n, y)
    wall_core = k_c * jvp(n, z) * h_core - k_h * jv(n, z) * h1vp(n, y)
    respond = -(k_c * (jvp(n, z) * jv(n, y)) - k_h * (jv(n, z) * jvp(n, y))) / wall_core * h_core * h_core

    # Graf between the centres in surface sizes: rows are orders about c1, columns about c2.
    gap = np.hypot(*(c2 - c1))
    turn = np.arctan2(c2[1] - c1[1], c2[0] - c1[0]) if gap > 0 else 0.0
    shift = n[:, None] - n[None, :]
    carry = jv(shift, k_h * gap) * h_host[:, None] / h_core[None, :]
    twist = np.exp(1j * shift * turn)
    to_host = carry / twist  # outgoing about c2 -> outgoing about c1
    to_core = (carry * twist).T  # regular about c1 -> regular about c2

    rho, phi = _polar(sources, c1)
    arriving = 0.25j * hankel1(n, k * rho) * np.exp(-1j * n * phi)  # d, shaped (S, L)
    direct = cross / h_host * arriving  # gamma when the core is absent
    inward = respond[:, None] * to_core  # gamma -> delta
    outward = bounce[:, None] * to_host  # delta -> gamma
    delta = np.linalg.solve(np.eye(len(n)) - inward @ outward, inward @ direct.T).T
    gamma = direct + delta @ outward.T
    alpha = reflect * arriving + cross * h_out / h_host * (delta @ to_host.T)
    core = -2j / (np.pi * a2 * wall_core) * h_core * (gamma @ to_core.T)
    return n, (h_out, h_host, h_core), (alpha, gamma, delta, core)


def scattered_field(host_center, host_radius, host_permittivity, core_center, core_radius, core_permittivity,
                    wavenumber, sources, receivers, order=None):
    """Scattered field outside the host, complex array (len(sources), len(receivers)), for unit line sources.

    sources (S, 2) and receivers (R, 2) lie strictly outside the host; a receiver may sit on a
    source. order = N keeps angular orders -N..N about both centres; None uses default_order(...)."""
    c1, a1, c2, a2 = _setup(host_center, host_radius, core_center, core_radius)
    sources, receivers = _outside(sources, c1, a1, "source"), _outside(receivers, c1, a1, "receiver")
    n, (h_out, _, _), (alpha, _, _, _) = _solve(
        c1, a1, host_permittivity, c2, a2, core_permittivity, wavenumber, sources, order)
    return alpha @ (_waves(hankel1, None, receivers, c1, wavenumber, n) / h_out).T


def interface_mismatch(host_center, host_radius, host_permittivity, core_center, core_radius, core_permittivity,
                       wavenumber, sources, order=None, samples=96):
    """Largest jump of the total field and of its normal derivative across each circle.

    Each jump is divided by the largest incident field (or incident normal derivative) on the
    host circle. Both sides are summed from their own region's waves at the true distances and
    angles to c1, c2 and the sources, at `samples` points per circle. Returns dict(outer_field=...,
    outer_normal_derivative=..., inner_field=..., inner_normal_derivative=...)."""
    c1, a1, c2, a2 = _setup(host_center, host_radius, core_center, core_radius)
    sources = _outside(sources, c1, a1, "source")
    k_h, k_c = wavenumber * np.sqrt(host_permittivity), wavenumber * np.sqrt(core_permittivity)
    n, (h_out, h_host, h_core), (alpha, gamma, delta, core) = _solve(
        c1, a1, host_permittivity, c2, a2, core_permittivity, wavenumber, sources, order)
    angle = 2 * np.pi * np.arange(samples) / samples
    normals = np.stack([np.cos(angle), np.sin(angle)], axis=1)
    on_host, on_core = c1 + a1 * normals, c2 + a2 * normals

    def shell(points):
        """Field and normal derivative of the host-shell waves at the points, each (S, P)."""
        regular = _waves(jv, jvp, points, c1, k_h, n, normals)
        outgoing = _waves(hankel1, h1vp, points, c2, k_h, n, normals)
        return [gamma @ (regular[i] * h_host).T + delta @ (outgoing[i] / h_core).T for i in range(2)]

    lit = [_waves(hankel1, h1vp, on_host, s, wavenumber, np.zeros(1), normals) for s in sources]
    incident = [0.25j * np.stack([one[i][:, 0] for one in lit]) for i in range(2)]
    away = _waves(hankel1, h1vp, on_host, c1, wavenumber, n, normals)
    within = _waves(jv, jvp, on_core, c2, k_c, n, normals)
    outside = [incident[i] + alpha @ (away[i] / h_out).T for i in range(2)]
    inside = [core @ within[i].T for i in range(2)]
    sides = dict(outer=zip(outside, shell(on_host)), inner=zip(shell(on_core), inside))
    return {
        f"{circle}_{name}": float(np.abs(one - other).max() / np.abs(incident[i]).max())
        for circle, pairs in sides.items()
        for i, (name, (one, other)) in enumerate(zip(("field", "normal_derivative"), pairs))
    }
