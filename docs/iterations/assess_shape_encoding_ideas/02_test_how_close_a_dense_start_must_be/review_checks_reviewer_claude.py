"""Reviewer checks for plan 02. No solver, no fit.

1. Each start's own area error by the end-of-fit scorer (``area_score``), to set
   beside check_starts.py's 4096-sample polygons.
2. The same-curve pairs: the largest coefficient difference after padding both
   starts to the warm-up's storage band 4.
3. The band-3 cuts that check_starts.py calls "the disc": their mode +1 phase.
4. Cuts at bands 1, 2, 5 and 6, to look for in-between starts.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/review_checks_reviewer_claude.py
"""
import importlib.util
from pathlib import Path

import numpy as np

from bem_inverse.continuation.geometry import FourierCurve, resize
from bem_inverse.io import curve_from, curve_record, read
from experiments.benchmark import campaign
from experiments.comparison.check_stage_stops import curve_region
from experiments.comparison.compare_clean_schedules import area_score

spec = importlib.util.spec_from_file_location('check_starts', Path(__file__).with_name('check_starts.py'))
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)


def starts(curve, truth, bands):
    radius = np.sqrt(truth.area/np.pi)
    out = {'disc': FourierCurve.circle(radius, complex(truth.centroid.x, truth.centroid.y))}
    for band in bands:
        if band >= curve.band:
            out[f'band{band}'] = curve
            continue
        cut = resize(curve, band)
        out[f'band{band}'] = cs.true_size_and_place(cut, truth) if cs.polygon(cut).is_valid else None
    return out, radius


def main():
    print('1-2. start error by area_score; largest coefficient difference at storage band 4')
    for scene in cs.SCENES:
        curve = curve_from(read(campaign.ROOT/campaign.row(f'{scene}__c13.3')['truth']))
        truth = cs.polygon(curve)
        found, _ = starts(curve, truth, (3, 4, 8))
        cells = [f'{k} {"none" if s is None else format(area_score(curve_record(s), curve_region(curve)), ".4%")}'
                 for k, s in found.items()]

        def gap(a, b):
            if found[a] is None or found[b] is None:
                return 'none'
            difference = resize(found[a], 4).coefficients-resize(found[b], 4).coefficients
            return f'{np.max(np.abs(difference)):.1e}'
        cells += [f'd(disc,band3) {gap("disc", "band3")}', f'd(band3,band4) {gap("band3", "band4")}']
        print(f'{scene:11s}', ' | '.join(cells))
    print('\n3. cuts that are a disc: mode +1 coefficient against the equal-area radius')
    for scene, band in (('star', 3), ('cog', 3), ('cog', 4)):
        curve = curve_from(read(campaign.ROOT/campaign.row(f'{scene}__c13.3')['truth']))
        truth = cs.polygon(curve)
        found, radius = starts(curve, truth, (band,))
        c = found[f'band{band}'].coefficients
        rest = np.abs(np.delete(c, [band, band+1])).max()
        print(f'{scene} band {band}: |c1|/r - 1 = {abs(c[band+1])/radius-1:.1e}, '
              f'phase {np.degrees(np.angle(c[band+1])):.1f} deg, largest other mode {rest:.1e}')
    print('\n4. own area error of cuts at bands 1, 2, 5, 6')
    for scene in cs.SCENES:
        curve = curve_from(read(campaign.ROOT/campaign.row(f'{scene}__c13.3')['truth']))
        truth = cs.polygon(curve)
        found, _ = starts(curve, truth, (1, 2, 5, 6))
        cells = []
        for k, s in list(found.items())[1:]:
            cells.append(f'{k} ' + ('crosses itself' if s is None else
                                    format(cs.polygon(s).symmetric_difference(truth).area/truth.area, '.2%')))
        print(f'{scene:11s}', ' | '.join(cells))


if __name__ == '__main__':
    main()
