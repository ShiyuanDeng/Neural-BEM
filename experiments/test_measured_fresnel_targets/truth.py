"""Activity 37: truth images from circles, and the scores of a map against them.

Only the scoring and the synthetic generator import this module. No method runner does.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import numpy as np

from experiments.test_measured_fresnel_targets.fresnel_rows import RANGE, grid_axes

# (centre x, centre y, radius, relative permittivity), metres. A later body is drawn over an earlier one.
FOAM, ROD_IN, ROD_OUT = (0., 0., .040, 1.45), (-.005, 0., .0155, 3.), (-.0555, 0., .0155, 3.)
PUBLISHED = {"FoamDielInt": (FOAM, ROD_IN), "FoamDielExt": (FOAM, ROD_OUT), "FoamTwinDiel": (FOAM, ROD_IN, ROD_OUT)}
SHIFT_LIMIT_M, SHIFT_STEP_M = .005, .0005        # the registered reading


def raster(bodies, shift=(0., 0.)):
    """Relative permittivity at the pixel centres: image[row, column] at (x[column], y[row])."""
    x, y = np.meshgrid(*grid_axes())
    image = np.ones_like(x)
    for cx, cy, radius, epsilon in bodies:
        image[(x-cx-shift[0])**2+(y-cy-shift[1])**2 < radius**2] = epsilon
    return image


def image_error(image, truth):
    """The norm of the map minus the truth, over the norm of the truth minus the background."""
    return float(np.linalg.norm(image-truth)/np.linalg.norm(truth-1.))


def area(found, true):
    """Missing plus excess support area over the true support area, in pixels."""
    size = int(true.sum())
    missing, excess = int((true & ~found).sum())/size, int((found & ~true).sum())/size
    return dict(area_error=missing+excess, missing=missing, excess=excess)


def supports(image, truth):
    """(truth support, map support) of the two area readings.

    strongest: contrast at or above half the truth's peak contrast, in truth and map alike.
    whole: every truth pixel above background; map contrast at or above half the weakest body's."""
    contrast, found = truth-1., image-1.
    peak, weakest = float(contrast.max()), float(contrast[contrast > 0].min())
    return dict(strongest=(contrast >= .5*peak, found >= .5*peak), whole=(contrast > 0, found >= .5*weakest))


def centre_of_mass(image):
    """Centre of mass of the contrast, metres; None for a background map."""
    x, y = np.meshgrid(*grid_axes())
    weight = np.clip(image-1., 0., None)
    return None if weight.sum() <= 0 else [float((weight*x).sum()/weight.sum()), float((weight*y).sum()/weight.sum())]


def registered(image, bodies):
    """Lowest image error over shifts of the circles on a lattice, and that shift in metres."""
    count = int(round(SHIFT_LIMIT_M/SHIFT_STEP_M))
    steps = SHIFT_STEP_M*np.arange(-count, count+1)
    base = raster(bodies)
    best = (image_error(image, base), 0., 0.)
    for dx in steps:
        for dy in steps:
            best = min(best, (float(np.linalg.norm(image-raster(bodies, (dx, dy)))/np.linalg.norm(base-1.)),
                              float(dx), float(dy)))
    return dict(image_error_registered=best[0], shift_m=[best[1], best[2]])


def clip(image):
    """Every map is clipped to the common material range before scoring."""
    return np.clip(np.asarray(image, float), *RANGE)


def score(image, bodies):
    """All scores of one map against the circles. The map is clipped to the range first."""
    truth, image = raster(bodies), clip(image)
    if image.shape != truth.shape or not np.isfinite(image).all():
        raise ValueError("Expected a finite map on the scoring grid.")
    row = dict(image_error=image_error(image, truth))
    for reading, (true, found) in supports(image, truth).items():
        row.update({f"{key}_{reading}": value for key, value in area(found, true).items()})
    row.update(registered(image, bodies), centre_of_mass_m=centre_of_mass(image),
               truth_centre_of_mass_m=centre_of_mass(truth))
    return row


def limits(bodies):
    """A truth against itself scores 0 and the background map scores 1, on every reading."""
    truth = raster(bodies)
    same, empty = score(truth, bodies), score(np.ones_like(truth), bodies)
    keys = ("image_error", "area_error_strongest", "area_error_whole")
    if any(same[key] for key in keys) or any(abs(empty[key]-1.) > 1e-12 for key in keys):
        raise SystemExit("The metric fails its limits on a truth.")
    return True
