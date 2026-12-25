"""A state beside the simulated object: area error and image error of the material map. Development checks only.

- Area error: missing plus excess area over the true area (the user's measure of 2 December 2026).
- Image error: the norm of the map minus the true map over the norm of the true map minus the background, with the map
  the permittivity over the background's (``experiments/rescore_blind_tests/rescore.py``), here exact from the two
  outlines as polygons of 2048 points, without pixels.
"""
import numpy as np
import shapely

from experiments.tell_missed_from_ambiguous import line_scene as S

POINTS = 2048


def polygon(state):
    z = state.points(POINTS)
    return shapely.Polygon(np.column_stack((z.real, z.imag)))


def beside(state, truth):
    found, true = polygon(state), polygon(truth)
    both = found.intersection(true).area
    missing, excess = (true.area-both)/true.area, (found.area-both)/true.area
    c, c_true = state.permittivity/S.BACKGROUND_PERMITTIVITY, truth.permittivity/S.BACKGROUND_PERMITTIVITY
    image = np.sqrt(((c-c_true)**2*both+(c-1)**2*(found.area-both)+(c_true-1)**2*(true.area-both))/((c_true-1)**2*true.area))
    return dict(area_ratio=state.area/truth.area, missing=missing, excess=excess, area_error=missing+excess, image_error=float(image),
                permittivity_ratio=state.permittivity/truth.permittivity)
