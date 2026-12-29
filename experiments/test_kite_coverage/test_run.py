"""Small synthetic checks only. No benchmark draws."""
import pytest
import shapely

from .bands import constant_band, containment, match_width
from .report import summary


def test_equal_width_and_whole_outline():
    fit = shapely.Point(0, 0).buffer(25, quad_segs=128)
    radius, width = match_width(fit, 6.)
    assert width == pytest.approx(6., abs=1.e-6)
    band = constant_band(fit, radius)
    assert containment(band, shapely.points([[25, 0], band.exterior.coords[0]]))['hit']
    result = containment(band, shapely.points([[25, 0], [29, 0], [21, 0]]))
    assert result['covered'] == 1 and not result['hit']


def test_failures_stay_in_denominator_and_timing_is_excluded():
    rows = [dict(draw=i, stable=False, truth_pass=True, status='returned' if i <= 92 else 'failed',
                 expanded=dict(hit=i <= 91, width_mm=6. if i <= 92 else None),
                 plain=dict(hit=i <= 90, width_mm=6. if i <= 92 else None)) for i in range(1, 101)]
    result = summary(rows)
    assert result['passed'] and result['paired']['expanded_only'] == 1
    overall = result['counts']['all_attempts']['expanded']
    assert overall['attempts'] == 100 and overall['width_mm']['n'] == 92
    rows[90]['expanded']['hit'] = False
    assert not summary(rows)['passed']
    rows[0]['draw'] = 0
    with pytest.raises(ValueError):
        summary(rows)
