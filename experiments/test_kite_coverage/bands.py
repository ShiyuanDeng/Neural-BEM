"""Width matching and the local check in part C of the activity 15 review."""
import numpy as np
import shapely
from scipy.optimize import brentq

from experiments.expand_the_passing_range.search import SCALE
from experiments.profile_the_outline.score import S, xy

TOLERANCE_MM = .25
FIXED_WIDTH_MM = 5.660


def required_half_width(fit, points):
    """Scoring only. Distance to the fitted segments, including concave arcs."""
    return float(shapely.distance(fit.boundary, points).max())


def constant_band(fit, radius):
    return fit.buffer(radius).difference(fit.buffer(-radius))


def match_width(fit, width):
    def difference(radius):
        return constant_band(fit, radius).area / fit.length - width

    radius = brentq(difference, 0., width, xtol=1.e-10)
    error = difference(radius)
    if abs(error) > 1.e-6:
        raise ValueError('plain band width mismatch')
    return radius, width + error


def containment(band, points):
    shapely.prepare(band)
    missed = ~shapely.covers(band, points)
    worst = shapely.distance(band, points[missed]).max(initial=0.)
    return dict(hit=not missed.any(), covered=int((~missed).sum()), worst_mm=float(worst))


def standins(readings, fit, rng, band, width):
    """Repeat the reviewer's scatter and edge checks. Never feed them back to the search."""
    q = np.asarray(fit['q'])
    centre = readings.point(q, True, archived=True)
    if not centre.solved:
        raise ValueError(centre.problem)
    J = centre.J * SCALE
    eigenvalues, vectors = np.linalg.eigh(J.T @ J)
    if eigenvalues.min() <= 0:
        raise ValueError('singular local model')
    root = vectors / np.sqrt(eigenvalues)

    def candidate(z):
        return q + SCALE * (root @ z)

    def passes(state, fine=False):
        p = readings.point(state, False, fine=fine)
        return p.solved and p.S <= readings.line

    def record(index, state):
        result = dict(index=index, q=state.tolist())
        if band is not None:
            points = shapely.points(xy(1000 * S.state(state).points(1024)))
            result.update(containment(band, points))
        return result

    def group(n, kept):
        checked = band is not None
        return dict(attempts=n, passing=len(kept), width_mm=width, shapes=kept,
                    held=sum(r['hit'] for r in kept) if checked else None,
                    beyond=sum(r['worst_mm'] > TOLERANCE_MM for r in kept) if checked else None,
                    worst_mm=max((r['worst_mm'] for r in kept), default=None) if checked else None)

    draws = rng.standard_normal((150, len(q)))
    scatter, edge = [], []
    for i, z in enumerate(draws):
        state = candidate(z)
        if passes(state) and passes(state, True):
            scatter.append(record(i, state))
        if i >= 100:
            continue
        u = z / np.linalg.norm(z)
        low, high = 0., None
        trial = np.sqrt(max(readings.line - centre.S, 0.))
        for _ in range(8):
            if passes(candidate(trial * u)):
                low = trial
            else:
                high = trial
            trial = trial * 1.3 if high is None else (low + high) / 2
        if low > 0 and passes(candidate(low * u), True):
            edge.append(record(i, candidate(low * u)))
    return dict(scatter=group(150, scatter), edge=group(100, edge), calls=dict(readings.calls))
