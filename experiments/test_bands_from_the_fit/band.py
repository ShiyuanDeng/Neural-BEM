"""Local geometry and spread from a fit. No true curve or residual is needed."""
import numpy as np
import shapely

from experiments.choose_next_pair import checked_fit as K, table as T
from experiments.profile_the_outline.score import NODES, xy
from experiments.quantify_shape_uncertainty import family as F

MULTIPLIER = 4.28
SCALES = np.r_[np.full(9, .001), .02]
WAVES = np.exp(2j*np.pi*np.outer(np.arange(NODES)/NODES, F.STORED))
DIRECTIONS = F.directions(F.C)
BASIS = WAVES @ DIRECTIONS


def residual_jacobian(q, pairs):
    _, data_jac = K.fields(q, pairs, jacobian=True)
    return np.concatenate((data_jac.real, data_jac.imag), axis=0).reshape(-1, len(q)) / T.ETA


def covariance_factor(J, info):
    """Invert the ten scaled singular values without forming normal equations."""
    _, s, vt = np.linalg.svd(J * SCALES, full_matrices=False)
    ratio = float(s[-1] / s[0]) if s[0] else 0.
    info.update(singular_ratio=ratio, near_blind=ratio <= .01)
    if ratio <= 1.e-10 or not np.isfinite(s).all():
        raise ValueError('numerically blind local model')
    root = SCALES[:, None] * vt.T / s
    if not np.isfinite(root).all():
        raise ValueError('nonfinite spread')
    return root


def normal_rows(q):
    velocity = WAVES @ (1j * F.STORED * (DIRECTIONS @ q[:-1]))
    speed = np.abs(velocity)
    if not np.isfinite(speed).all() or speed.min() <= 0:
        raise ValueError('undefined normal')
    normal = -1j * velocity / speed
    moves = (normal.conj()[:, None] * BASIS).real
    return normal, np.column_stack((moves, np.zeros(NODES))), speed


def swept_band(z, offset):
    """Sweep the two half-segments independently so folds count once."""
    strips = []
    for side in (-1, 1):
        end = z + side * offset
        vertices = np.stack([xy(z), xy(np.roll(z, -1)), xy(np.roll(end, -1)), xy(end)], axis=1)
        pieces = shapely.polygons(vertices)
        crossed = ~shapely.is_valid(pieces)
        if crossed.any():
            pieces[crossed] = shapely.make_valid(pieces[crossed])
        strips.append(shapely.union_all(pieces))
    region = strips[0].union(strips[1])
    if not region.is_valid or region.is_empty or not np.isfinite(region.area):
        raise ValueError('unusable swept band')
    return region


def local_band(q, root, info):
    normal, rows, speed = normal_rows(q)
    half_mm = 1000 * MULTIPLIER * np.linalg.norm(rows @ root, axis=1)
    if not np.isfinite(half_mm).all() or half_mm.min() <= 0:
        raise ValueError('invalid normal spread')
    info.update(arc_width_mm=float(2*np.average(half_mm, weights=speed)),
                max_width_mm=float(2*half_mm.max()))
    return swept_band(1000 * (BASIS @ q[:-1]), normal * half_mm)
