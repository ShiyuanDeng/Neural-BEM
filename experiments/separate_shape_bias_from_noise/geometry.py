"""Signed errors and a conservative check for a point missed by two bands."""
from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

TAU = 2*np.pi
N = 4096
DISKS = 8192


def modes(c):
    return np.arange(len(c)) - len(c)//2


def sample(c, n=N):
    """Evaluate the Cartesian Laurent series at uniform angles, in metres."""
    if n < len(c) or len(c) % 2 != 1:
        raise ValueError("Expected symmetric orders and enough nodes")
    series = np.zeros(n, complex)
    series[modes(c)] = c
    return n*np.fft.ifft(series)


def interpolate(values, theta):
    return np.interp(theta, np.arange(len(values))*TAU/len(values), values, period=TAU)


def xy(z):
    return np.column_stack((z.real, z.imag))


def nearest(points, c):
    """Project given points to curve c and require one ordered circuit.

    The sign uses the fitted normal. A positive distance means the point
    lies inwards from its projection onto the fitted outline.
    """
    dist, idx = cKDTree(xy(sample(c))).query(xy(points))
    t = idx*TAU/N
    k = modes(c)
    derivatives = np.column_stack((c, 1j*k*c, -k*k*c))
    for step in range(7):
        z, v, a = (np.exp(1j*np.outer(t, k)) @ derivatives).T
        diff = z-points
        grad = (diff*v.conj()).real
        hess = abs(v)**2 + (diff*a.conj()).real
        if np.any(hess <= 0):
            raise ValueError("Nonpositive projection curvature")
        if step < 6:
            t -= grad/hess
    if (np.any(abs(v) == 0) or np.any(abs(grad) > 1e-10*abs(v))
            or np.any(abs(diff) > dist+1e-10)):
        raise ValueError("Unresolved projection")
    increments = np.angle(np.exp(1j*(np.roll(t, -1)-t)))
    if increments.min() < -1e-7 or abs(increments.sum()-TAU) > 1e-6:
        raise ValueError("Not one ordered circuit")
    return t, (diff*(1j*v.conj())).real/abs(v)


@dataclass
class Profile:
    error: np.ndarray       # signed mm at the fixed true points
    sd: np.ndarray          # mm interpolated at their fitted projections
    half: np.ndarray        # mm, simultaneous
    coefficients: np.ndarray
    grid_half: np.ndarray   # m at the fitted parameter nodes


def profile(points, fitted, sd, multiplier):
    t, error = nearest(points, fitted)
    local = 1000*interpolate(sd, t)
    if np.any(local <= 0) or not multiplier > 0:
        raise ValueError("Invalid width")
    return Profile(1000*error, local, multiplier*local, fitted, multiplier*sd)


def disk_gap(point, p):
    """Lower bound in mm on distance from point to the interpolated band.

    Every normal segment is in its disk. The closest uniform parameter
    node is at most pi / DISKS away. Bound the movement of both the disk
    centre (sum of absolute derivative coefficients) and its radius.
    """
    c, widths = p.coefficients, p.grid_half
    speed = np.sum(abs(modes(c)*c))
    slope = abs(np.roll(widths, -1)-widths).max()*len(widths)/TAU
    radii = interpolate(widths, np.arange(DISKS)*TAU/DISKS)
    return float(1000*((abs(sample(c, DISKS)-point)-radii).min() - (speed+slope)*np.pi/DISKS))


def paired(points, a, c):
    """Cross centres and widths at the same true samples, for diagnosis only."""
    rows = {"A": a, "C": c}
    answers = {i+j: bool(np.all(abs(p.error) <= w.half))
               for i, p in rows.items() for j, w in rows.items()}
    # Even the less severe discrepancy is large at this true point.
    shared = np.minimum(abs(a.error)-a.half, abs(c.error)-c.half)
    index = int(np.argmax(shared))
    if shared[index] > 0:
        gap = min(disk_gap(points[index], p) for p in (a, c))
        answers.update(common_miss=True, witness_index=index, gap_mm=gap, certified=gap > 1e-6)
    else:
        answers.update(common_miss=False, witness_index=None, gap_mm=None, certified=False)
    return answers
