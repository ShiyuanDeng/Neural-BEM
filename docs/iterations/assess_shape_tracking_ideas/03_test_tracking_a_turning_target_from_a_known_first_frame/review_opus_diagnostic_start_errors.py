"""Review check, geometry only (no solver, no fit): area error of each planned start before fitting.

Part A: the TG-002 truth moved by +x 1, 2, 4, 8 mm or turned CCW 5, 15, 45 deg about its area centroid.
Part B: the previous-answer start if each earlier fit returned that frame's truth exactly.
Also checks the driver's ``moved`` (commit 2be362d11) against an independent rotation about the pivot.
Run from the repo root: PYTHONPATH=solvers:. python <this file>
"""
import numpy as np

from bem_inverse.continuation.geometry import FourierCurve
from bem_inverse.io import curve_record
from experiments.benchmark import scenes
from experiments.comparison import check_truth_band_starts as S
from experiments.comparison import track_turning_target as T


def rigid(curve, degrees=0., shift_mm=0.):
    """z -> p + e^{i theta}(z - p) + shift, in package units (1 unit = 50 mm), p the area centroid."""
    c, b = curve.coefficients.copy(), curve.band
    p = S.polygon(curve).centroid
    p = complex(p.x, p.y)
    r = np.exp(1j*np.radians(degrees))
    c *= r
    c[b] = p + r*(curve.coefficients[b]-p) + shift_mm/(1000*scenes.LENGTH)
    return FourierCurve(c)


def error(start, truth):
    return S.area_score(curve_record(start), S.curve_region(truth))


print('Part A start area error, % (unrounded test: <= 5 passes before any fit)')
print(f'{"case":11s} ' + ' '.join(f'{m:>7s}' for m in ('1mm', '2mm', '4mm', '8mm', '5deg', '15deg', '45deg')))
worst = 0.
for scene in S.SCENES:
    truth = S.truth_curve(scene)
    moves = [dict(shift_mm=d) for d in (1, 2, 4, 8)] + [dict(degrees=a) for a in (5, 15, 45)]
    row = []
    for m in moves:
        mine = rigid(truth, **m)
        theirs = T.moved(truth, T.pivot_of(truth), **m)
        worst = max(worst, float(np.max(abs(mine.coefficients-theirs.coefficients))))
        row.append(100*error(mine, truth))
    print(f'{scene:11s} ' + ' '.join(f'{e:7.3f}' for e in row))
print(f'largest coefficient difference, this rotation vs driver moved(): {worst:.1e}')

print('Part B previous-answer start error if the previous fit were exact, %')
for scene in T.CASES:
    truth = S.truth_curve(scene)
    frames = [rigid(truth, degrees=a) for a in T.ANGLES]
    lags = [100*error(frames[i-1], frames[i]) for i in range(1, len(frames))]
    known = [100*error(rigid(frames[i-1], degrees=T.ANGLES[i]-T.ANGLES[i-1]), frames[i]) for i in range(1, len(frames))]
    print(scene, 'previous:', ' '.join(f'{e:.2f}' for e in lags), '| known turn:', ' '.join(f'{e:.3f}' for e in known))
