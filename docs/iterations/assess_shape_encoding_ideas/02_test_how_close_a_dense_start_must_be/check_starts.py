"""List the starts of activity 02 from the truth curves alone. No solver, no fit.

For each of the nine contrast-13.3 misses: the truth's Fourier band, the
equal-area disc, and the truth cut to bands 3, 4 and 8. Each cut is scaled
about its own area centroid to the true area and moved to the true centroid.
Printed: whether the cut is a simple curve, and its own area error against
the truth (area covered by exactly one of the two, over the true area).

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/check_starts.py
"""
import numpy as np
from shapely.geometry import Polygon

from bem_inverse.continuation.geometry import FourierCurve, resize, values
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign

SCENES = ('kite', 'peanut', 'star', 'asymmetric', 'c_shape', 'hook', 'cross', 'cog', 'aphex_twin')
MM = 50.   # one package length unit in mm


def polygon(curve, count=4096):
    z = values(curve.coefficients, count)
    return Polygon(np.c_[z.real, z.imag])


def true_size_and_place(cut, truth):
    """Scale the cut about its area centroid to the true area, then move it to the true centroid."""
    p = polygon(cut)
    coefficients = cut.coefficients.copy()
    coefficients[cut.band] -= complex(p.centroid.x, p.centroid.y)
    coefficients *= np.sqrt(truth.area/p.area)
    coefficients[cut.band] += complex(truth.centroid.x, truth.centroid.y)
    return FourierCurve(coefficients)


def main():
    print('scene        truth band  disc radius | own area error of each start against the truth')
    for scene in SCENES:
        row = campaign.row(f'{scene}__c13.3')
        curve = curve_from(read(campaign.ROOT/row['truth']))
        truth = polygon(curve)
        assert truth.is_valid
        radius = np.sqrt(truth.area/np.pi)
        disc = polygon(FourierCurve.circle(radius, complex(truth.centroid.x, truth.centroid.y)))
        cells = [f'disc {disc.symmetric_difference(truth).area/truth.area:6.2%}']
        for band in (3, 4, 8):
            if band >= curve.band:
                cells.append(f'band {band}: the truth')
                continue
            cut = resize(curve, band)
            if not polygon(cut).is_valid:
                cells.append(f'band {band}: crosses itself')
                continue
            start = polygon(true_size_and_place(cut, truth))
            cells.append(f'band {band}: {start.symmetric_difference(truth).area/truth.area:6.2%}')
        print(f'{scene:12s} {curve.band:6d} {radius*MM:10.1f} mm | '+' | '.join(cells))


if __name__ == '__main__':
    main()
