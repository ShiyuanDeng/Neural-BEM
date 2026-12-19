"""List the starts of activity 02 from the truth curves alone. No solver, no fit.

For each of the nine contrast-13.3 misses: the truth's Fourier band, the
equal-area disc, and the truth cut to bands 3, 4 and 8. Each cut is scaled
about its own area centroid to the true area and moved to the true centroid.
Printed: whether the cut is a simple curve, and its own area error against
the truth (area covered by exactly one of the two, over the true area).

Added after the review of 19 December 2026: the band-1 cuts, the same-start
rule of the plan with its tolerance, and the list of fits that rule leaves.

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
    same_starts()


# The plan's arms, in run order, and the stored band of each arm's entry stage.
ARMS = (('disc', 4), ('band1', 4), ('band3', 4), ('band4', 4), ('band8', 8), ('truth', 192))
TOLERANCE = 1e-6   # largest coefficient difference, over the equal-area radius


def starts(scene):
    """Every start of one case: arm -> curve, or None where the cut crosses itself."""
    curve = curve_from(read(campaign.ROOT/campaign.row(f'{scene}__c13.3')['truth']))
    truth = polygon(curve)
    radius = np.sqrt(truth.area/np.pi)
    out = {'disc': FourierCurve.circle(radius, complex(truth.centroid.x, truth.centroid.y)), 'truth': curve}
    for band in (1, 3, 4, 8):
        if band == 1 and scene != 'peanut':     # band 1 is an arm for peanut only
            continue
        if band >= curve.band:
            out[f'band{band}'] = curve
        else:
            cut = resize(curve, band)
            out[f'band{band}'] = true_size_and_place(cut, truth) if polygon(cut).is_valid else None
    return out, truth, radius


def same_starts():
    """Apply the plan's same-start rule and count the fits it leaves."""
    print()
    print('band-1 cuts (an arm for peanut only): own area error against the truth')
    for scene in ('kite', 'peanut'):
        curve = curve_from(read(campaign.ROOT/campaign.row(f'{scene}__c13.3')['truth']))
        truth = polygon(curve)
        cut = polygon(true_size_and_place(resize(curve, 1), truth))
        print(f'  {scene:12s} band 1: {cut.symmetric_difference(truth).area/truth.area:6.2%}')
    print()
    print(f'same-start rule: same entry stage, coefficients padded to its stored band, largest difference <= {TOLERANCE:g} of the radius')
    fits = pointers = invalid = 0
    for scene in SCENES:
        found, truth, radius = starts(scene)
        kept, notes = [], []
        for arm, stored in ARMS:
            if arm not in found:
                continue
            start = found[arm]
            if start is None:
                invalid += 1
                notes.append(f'{arm}: no valid start')
                continue
            padded = resize(start, stored).coefficients
            twin = next((name for name, band, other in kept
                         if band == stored and np.max(abs(other-padded)) <= TOLERANCE*radius), None)
            if twin is not None:
                pointers += 1
                notes.append(f'{arm} -> {twin}')
                continue
            kept.append((arm, stored, padded))
            if arm in ('band3', 'band4'):
                # A cut that is a disc as a region but not in its coefficients: say so.
                region = polygon(start).symmetric_difference(polygon(found['disc'])).area/truth.area
                if region < 1e-6:
                    c1 = start.coefficients[start.band+1]
                    notes.append(f'{arm} is a disc turned by {np.degrees(np.angle(c1)) % 360:.1f} deg')
        fits += len(kept)
        print(f'  {scene:12s} {len(kept)} fits: '+', '.join(name for name, _, _ in kept)+('   ['+'; '.join(notes)+']' if notes else ''))
    print(f'  total: {fits} fits, {pointers} pointers, {invalid} with no valid start')


if __name__ == '__main__':
    main()
