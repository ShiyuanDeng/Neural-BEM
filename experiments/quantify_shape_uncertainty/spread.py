"""The spread near one candidate (U2, plan 01 "Part C"): the band, its whole-curve multiplier, area and permittivity.

All of it follows from q and H of a candidate, without a solve. The band is that of the actual normal moves of the
family's directions. The draws check the multiplier's formula on the linear model; they say nothing about coverage.
"""
import numpy as np

from . import family as F
from .local import covariance

DRAWS, DRAW_SEED = 20_000, 20261225               # the generator starts again for each candidate
POINTWISE, MISS = 1.96, 0.05
ENOUGH = 0.945                                    # of the draws inside at the multiplier, for its formula to hold


def standard_rows(q, H, family):
    """(standard deviation of the normal move, unit rows), at 512 nodes: a draw's standardised move is ``rows @ normals``."""
    moves = F.normal_moves(q, family)[0]
    rows = np.column_stack((moves, np.zeros(len(moves))))@np.linalg.cholesky(covariance(np.asarray(H)))
    deviation = np.linalg.norm(rows, axis=1)
    return deviation, rows/deviation[:, None]


def multiplier(rows):
    """b with (U / pi) exp(-b^2 / 2) = 0.05, where U is the length of the closed curve of unit rows, last segment included.
    None where the curve is too short for the formula, as when a single direction is uncertain."""
    chords = np.linalg.norm(rows-np.roll(rows, -1, axis=0), axis=1)
    crossings = np.sum(2*np.arcsin(np.minimum(chords/2, 1)))/np.pi
    return float(np.sqrt(2*np.log(crossings/MISS))) if crossings > MISS else None


def largest_moves(rows, draws=DRAWS, seed=DRAW_SEED):
    """The largest absolute standardised normal move over the outline, one a draw."""
    normals = np.random.default_rng(seed).standard_normal((draws, rows.shape[1]))
    return np.concatenate([np.abs(part@rows.T).max(axis=1) for part in np.array_split(normals, 20)])


def held(C, g, h):
    """The standard deviation of g @ q with h @ q held exactly, every other direction free."""
    return float(np.sqrt(max(g@C@g-(g@C@h)**2/(h@C@h), 0.)))


def spread(q, H, family=F.A):
    """One JSON record of the spread at a candidate."""
    q, H = np.asarray(q, float), np.asarray(H, float)
    C, of_area, of_permittivity = covariance(H), F.log_area_gradient(q, family), np.eye(len(q))[-1]
    sd_area, sd_permittivity = (float(np.sqrt(g@C@g)) for g in (of_area, of_permittivity))
    deviation, rows = standard_rows(q, H, family)
    b, largest = multiplier(rows), largest_moves(rows)
    radius = np.sqrt(F.state(q, family).area/np.pi)
    area_held, permittivity_held = held(C, of_area, of_permittivity), held(C, of_permittivity, of_area)
    inside = None if b is None else int((largest <= b).sum())
    return dict(sd_normal_move=[float('%.5g' % v) for v in deviation], largest_sd_move=float(deviation.max()),
                mean_sd_move=float(deviation.mean()), radius=float(radius), multiplier=b,
                draws=DRAWS, draw_seed=DRAW_SEED, inside_at_multiplier=inside, multiplier_holds=None if inside is None else inside >= ENOUGH*DRAWS,
                inside_at_1_96=int((largest <= POINTWISE).sum()),
                sd_log_area=sd_area, sd_log_permittivity=sd_permittivity, half_width_log_area=POINTWISE*sd_area, full_width_log_area=2*POINTWISE*sd_area,
                correlation=float(of_area@C@of_permittivity/(sd_area*sd_permittivity)),
                sd_log_area_permittivity_held=area_held, sd_log_permittivity_area_held=permittivity_held,
                area_growth=sd_area/area_held, permittivity_growth=sd_permittivity/permittivity_held,
                sd_log_permittivity_outline_held=float(H[-1, -1]**-0.5))
