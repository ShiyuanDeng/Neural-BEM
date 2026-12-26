"""Errors of a found state against the truth, and the distance of two states: area and image of the material map.

Owner: investigator-pairs. Exact areas from polygons of 512 outline points; no pixel grid.

- Area error: missing plus excess area over the true area.
- Image error: the norm of the found map minus the true map over the norm of the true map minus the background,
  where a map is the permittivity at each point of the plane.
"""
import numpy as np
import shapely

from . import scene as S

POINTS = 512
DIFFERENT = 1.3                                           # area ratio from which two states differ (E2's)


def polygon(state):
    z = state.points(POINTS)
    return shapely.Polygon(np.column_stack((z.real, z.imag)))


def _raster(a, b, cells=1200):
    """Areas of two outlines (found only, true only, both) counted on a grid of cells: the last resort, good to about 1e-3."""
    from matplotlib.path import Path
    xa, xb = (np.asarray(p.exterior.coords) for p in (a, b))
    low, high = np.minimum(xa.min(0), xb.min(0)), np.maximum(xa.max(0), xb.max(0))
    x, y = (low[k]+(np.arange(cells)+.5)*(high[k]-low[k])/cells for k in (0, 1))
    grid = np.column_stack([g.ravel() for g in np.meshgrid(x, y)])
    in_a, in_b = (Path(z).contains_points(grid) for z in (xa, xb))
    cell = np.prod(high-low)/cells**2
    return float((in_a & ~in_b).sum()*cell), float((in_b & ~in_a).sum()*cell), float((in_a & in_b).sum()*cell)


def _parts(found, true):
    """Areas: found only, true only, both.

    Exact for two simple outlines. GEOS's overlay can fail for outlines that touch along a stretch or that cross
    themselves (a state at the end of a valley need not be simple): then the outlines are repaired, and if that fails
    too the areas are counted on a grid. It never raises.
    """
    a, b = polygon(found), polygon(true)
    repairs = (lambda p: p, shapely.make_valid, lambda p: shapely.make_valid(shapely.set_precision(p, 1e-8)))
    for number, repair in enumerate(repairs):
        try:
            if number == 0 and not (a.is_valid and b.is_valid):
                continue
            x, y = repair(a), repair(b)
            both = x.intersection(y).area
            return max(x.area-both, 0.), max(y.area-both, 0.), both
        except shapely.errors.GEOSException:
            continue
    return _raster(a, b)


def errors(found, truth):
    """The errors of a valid found state against the truth."""
    excess, missing, both = _parts(found, truth)
    true_area, rise, true_rise = missing+both, found.permittivity-S.BACKGROUND_PERMITTIVITY, truth.permittivity-S.BACKGROUND_PERMITTIVITY
    image = np.sqrt((rise**2*excess+true_rise**2*missing+(rise-true_rise)**2*both)/(true_rise**2*true_area))
    return dict(area_error=float((missing+excess)/true_area), missing=float(missing/true_area), excess=float(excess/true_area),
                image_error=float(image), area_ratio=float(found.area/truth.area), permittivity_ratio=float(found.permittivity/truth.permittivity))


def differs(first, second):
    """Whether the areas of two states are 1.3 times apart or more."""
    low, high = sorted((first.area, second.area))
    return high >= DIFFERENT*low


def image_distance(first, second):
    """The norm of the difference of two maps over the mean norm of the two maps' rise above the background."""
    only_first, only_second, both = _parts(first, second)
    a, b = first.permittivity-S.BACKGROUND_PERMITTIVITY, second.permittivity-S.BACKGROUND_PERMITTIVITY
    scale = (np.sqrt(a**2*(only_first+both))+np.sqrt(b**2*(only_second+both)))/2
    return float(np.sqrt(a**2*only_first+b**2*only_second+(a-b)**2*both)/scale)
