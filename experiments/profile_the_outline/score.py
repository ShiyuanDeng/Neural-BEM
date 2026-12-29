"""Score the region of disagreement only after the four profile sets are frozen."""
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import shapely
from scipy.spatial import cKDTree

from experiments.choose_next_pair import scene as S
from experiments.quantify_shape_uncertainty import family as F

NODES = 8192


def samples(coefficients, n):
    band = len(coefficients)//2
    modes = np.arange(-band, band+1)
    return np.exp(2j*np.pi*np.outer(np.arange(n)/n, modes)) @ coefficients


def xy(z):
    return np.column_stack((z.real, z.imag))


def separation(curves, coefficients, residuals):
    # A sampled distance to a vertex may overstate the distance to the curve.
    # Subtract the maximum travel to the nearest sampled parameter.
    trees = [cKDTree(c) for c in curves]
    margin = np.pi/NODES * (np.abs(coefficients) @ np.abs(F.STORED))

    def lower(i, j):
        return trees[j].query(curves[i][::32])[0].max()-margin[j]

    widest, closest = None, None
    for i, j in combinations(range(len(curves)), 2):
        mm = float(1000*max(lower(i, j), lower(j, i)))
        if mm <= 4:
            continue
        gap = np.linalg.norm(residuals[i]-residuals[j], axis=1)
        pair = dict(indices=[i, j], lower_mm=mm, gap=gap.tolist(), max_gap=float(max(gap)))
        if widest is None or mm > widest['lower_mm']:
            widest = pair
        if closest is None or pair['max_gap'] < closest['max_gap']:
            closest = pair
    return dict(widest_found=widest, closest_predictions=closest,
                poor_discrimination=closest is not None and closest['max_gap'] <= 2)


def score(name, states, readings):
    coefficients = np.array([S.state(np.array(s['q'])).coefficients for s in states])
    curves = [xy(samples(c, NODES)) for c in coefficients]
    polygons = [shapely.Polygon(c) for c in curves]
    if not all(p.is_valid for p in polygons):
        raise ValueError('invalid scoring polygon')
    residuals = []
    for state in states:
        points = [readings.point(np.array(state['q']), False, fine, archived='mm' not in state) for fine in (False, True)]
        if any(p.S > readings.line for p in points):
            raise ValueError('endpoint failed replay')
        residuals.append([p.r for p in points])
    ambiguity = separation(curves, coefficients, np.asarray(residuals))
    truth = json.loads((Path('development_results/TG-002/inputs')/name/'truth.json').read_text())
    z = samples(S.LENGTH*(np.array(truth['real'])+1j*np.array(truth['imag'])), 4096)
    points = shapely.points(xy(z))
    outer = shapely.union_all(polygons)
    inner = shapely.intersection_all(polygons)
    shapely.prepare(outer)
    shapely.prepare(inner)
    outside = ~shapely.covers(outer, points)
    inside = shapely.contains(inner, points)
    miss = outside | inside
    worst = max((shapely.distance(poly.boundary, points[mask]).max(initial=0.)
                 for poly, mask in ((outer, outside), (inner, inside)) if mask.any()), default=0.)
    return dict(shapes=len(states), hit=not miss.any(), covered=int((~miss).sum()),
                fraction=float((~miss).mean()), worst_mm=float(1000*worst),
                mean_width_mm=1000*(outer.area-inner.area)/polygons[0].length, **ambiguity)
