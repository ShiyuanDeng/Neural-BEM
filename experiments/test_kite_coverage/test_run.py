"""Small synthetic checks only. No benchmark draws."""
import pytest
import shapely

from .bands import FIXED_WIDTH_MM, constant_band, containment, match_width, required_half_width
from .report import interpretation, summary, write_table


def test_equal_width_and_whole_outline():
    fit = shapely.Point(0, 0).buffer(25, quad_segs=128)
    radius, width = match_width(fit, FIXED_WIDTH_MM)
    assert width == pytest.approx(5.660, abs=1.e-6)
    band = constant_band(fit, radius)
    assert containment(band, shapely.points([[25, 0], band.exterior.coords[0]]))['hit']
    points = shapely.points([[25, 0], [29, 0], [21, 0]])
    result = containment(band, points)
    assert result['covered'] == 1 and not result['hit']
    assert required_half_width(fit, points) == pytest.approx(4.)


def test_failures_stay_in_denominator_and_timing_is_excluded(tmp_path):
    rows = [dict(draw=i, stable=False, truth_pass=i <= 95, status='returned' if i <= 93 else 'failed',
                 fit_pass=True, stationary=True, forecast=.75 if i <= 93 else 0.,
                 expanded=dict(hit=i <= 91, width_mm=6. if i <= 93 else None),
                 plain=dict(hit=i <= 90, width_mm=6. if i <= 93 else None),
                 fixed=dict(hit=True, width_mm=5.66)) for i in range(1, 101)]
    for row in rows[:93]:
        row['expanded']['worst_mm'] = 0. if row['expanded']['hit'] else .25
        row['standins'] = dict(scatter=dict(passing=4, held=3, beyond=1, width_mm=6., worst_mm=.5))
    rows[92]['expanded']['worst_mm'] = .251
    result = summary(rows)
    assert result['passed'] and result['paired']['expanded_only'] == 1
    overall = result['counts']['all_attempts']['expanded']
    assert overall['attempts'] == 100 and overall['width_mm']['n'] == 93
    assert overall['beyond'] == 1 and overall['missing_distance'] == 7
    assert result['standins']['scatter']['beyond'] == 93
    assert result['forecast']['expected'] == 93*.75
    assert result['forecast']['actual']['misses'] == 4
    assert interpretation(91) == interpretation(95) != interpretation(96)
    write_table(tmp_path/'draws.csv', rows)
    assert len((tmp_path/'draws.csv').read_text().splitlines()) == 101
    rows[90]['expanded']['hit'] = False
    assert not summary(rows)['passed']
    rows[0]['draw'] = 0
    with pytest.raises(ValueError):
        summary(rows)
