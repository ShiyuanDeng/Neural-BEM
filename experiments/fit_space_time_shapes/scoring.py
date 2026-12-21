"""Readings added to the toy's two error measures. Only scoring reads the truth; no fit calls this module.

The overall boundary error is the toy's ``bdry_err`` (methods.py). The toy's ``side_err`` splits only
the distances from the true points to the stored curve, so it can miss an extra lobe of the stored
curve. ``two_sided_sides`` gives the same two-way error as ``bdry_err`` on each side (plan review,
must-fix 2); the toy's split is kept and labelled one-way.

The toy's measures take the distance to the nearest sample point, 256 on the stored curve and 512 on
the truth. So a perfect fit does not score zero: a unit circle against itself scores 0.0061.
``curve_error`` is the same two-way error with distances to the polygon through the sample points,
which removes that floor. It is reported beside the E1 score, never in its place.
"""
import numpy as np

from .methods import K, bdry_err, proj, side_err
from .toy_slider import evalc, tnodes

SIDES = ('facing', 'far')


def two_sided_sides(x, zt, toward=1j):
    """Two-sided rms distance on the side facing ``toward`` and on the far side, and what was empty.

    A true point belongs to the facing side when its outward normal points towards the antennas. A
    point of the stored curve belongs to the side of its nearest true point. On each side the two
    directional mean squares are combined as in ``bdry_err``. A side with no stored point has no
    two-sided error: its value is NaN and its name is returned in the list of empty sides.
    """
    z = evalc(x, K, tnodes(256))[0]
    zs = zt[::4]
    D = np.abs(z[:, None] - zs[None, :])
    tang = np.roll(zs, -1) - np.roll(zs, 1); nu = -1j*tang/np.abs(tang)
    lit = np.real(np.conj(toward)*nu) > 0
    to_stored, to_truth, owner = D.min(axis=0), D.min(axis=1), lit[D.argmin(axis=1)]
    values, empty = [], []
    for name, true_side, stored_side in zip(SIDES, (lit, ~lit), (owner, ~owner)):
        if not true_side.any() or not stored_side.any():
            values.append(np.nan); empty.append(name)
        else:
            values.append(np.sqrt(0.5*(np.mean(to_stored[true_side]**2) + np.mean(to_truth[stored_side]**2))))
    return values[0], values[1], empty


def to_polygon(points, polygon):
    """Distance from each point to the closed polygon through ``polygon``."""
    start, step = polygon[None, :], (np.roll(polygon, -1) - polygon)[None, :]
    along = np.clip(np.real((points[:, None] - start)*np.conj(step))/np.abs(step)**2, 0.0, 1.0)
    return np.abs(points[:, None] - start - along*step).min(axis=1)


def curve_error(x, zt):
    """``bdry_err`` with distances to the two polygons instead of to their corner points: no sampling floor."""
    z = evalc(x, K, tnodes(1024))[0]                  # finer than the toy's 256 and 512, so the chords sag less
    return float(np.sqrt(0.5*(np.mean(to_polygon(z, zt)**2) + np.mean(to_polygon(zt, z)**2))))


def frame_errors(P, X):
    """Every per-frame reading of one set of returned frame curves."""
    two_sided = [two_sided_sides(X[f], P.dense(fr)) for f, fr in enumerate(P.frames)]
    one_way = np.array([side_err(X[f], P.dense(fr)) for f, fr in enumerate(P.frames)])
    return dict(error=P.errs(X).tolist(),
                error_without_floor=[curve_error(X[f], P.dense(fr)) for f, fr in enumerate(P.frames)],
                facing=[v[0] for v in two_sided], far=[v[1] for v in two_sided],
                empty_sides=[v[2] for v in two_sided],
                facing_one_way=one_way[:, 0].tolist(), far_one_way=one_way[:, 1].tolist())


def compressed_error(P, X, Z):
    """Per-frame error of the curves rebuilt from their least-squares fit in the time functions Z.

    The returned frame curves are what a method is scored on. The slider and the restore step move
    each frame a little outside the time functions, so this compressed score is reported apart.
    """
    return P.errs(proj(X, Z)).tolist()


def complex_numbers_stored(method, frames, groups=1, time_terms=None):
    """Complex Fourier entries a result holds: 17 per stored curve, or 17 per time term for the table."""
    entries = 2*K + 1
    return entries*(groups if method == 'static' else time_terms if method == 'table' else frames)
