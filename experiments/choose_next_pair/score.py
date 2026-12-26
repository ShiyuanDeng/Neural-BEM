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


def _parts(found, true):
    """Areas: found only, true only, both."""
    a, b = polygon(found), polygon(true)
    for grid in (None, 1e-9, 1e-7, 1e-6):                 # two outlines that touch along a stretch: GEOS's overlay can fail,
        try:                                              # then the points are put on a grid of that many metres
            if grid is not None:
                a, b = (shapely.set_precision(p, grid).buffer(0) for p in (a, b))
            both = a.intersection(b).area
            break
        except shapely.errors.GEOSException:
            if grid == 1e-6:
                raise
    return max(a.area-both, 0.), max(b.area-both, 0.), both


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
