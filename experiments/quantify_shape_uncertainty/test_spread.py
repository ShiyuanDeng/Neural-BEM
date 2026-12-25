"""Checks of the spread: against Codex's numbers on the six development candidates, and by hand on a circle.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_spread.py -q
"""
import gzip
import json

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import spread as Sp        # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F

RECORDS = 'results/shape_uncertainty/2026-12-25_development_checks/wider_dev.jsonl.gz'
# From review_plan_codex.md, last table: the multiplier, and the draws inside at it and at 1.96, of 20,000.
CODEX = {(0, 'few'): (2.928, 19126, 12408), (1, 'few'): (2.957, 19301, 13662), (0, 'middle'): (2.963, 19092, 11546),
         (1, 'middle'): (3.058, 19344, 11993), (1, 'many'): (3.034, 19254, 11875), (2, 'many'): (3.022, 19238, 11446)}


@pytest.fixture(scope='module')
def best():
    found = {}
    with gzip.open(RECORDS, 'rt') as lines:
        for line in map(json.loads, lines):
            key, end = (line['seed'], line['layout']), line['seven']
            if key not in found or end['S'] < found[key]['S']:
                found[key] = end
    return found


@pytest.mark.parametrize('key', CODEX)
def test_against_codex(best, key):
    record, (b, inside, pointwise) = Sp.spread(best[key]['q'], best[key]['H']), CODEX[key]
    assert abs(record['multiplier']-b) <= 0.001
    assert abs(record['inside_at_multiplier']-inside) <= 0.01*inside and abs(record['inside_at_1_96']-pointwise) <= 0.01*pointwise
    growth = 1/np.sqrt(1-record['correlation']**2)
    assert np.isclose(record['area_growth'], growth) and np.isclose(record['permittivity_growth'], growth)
    json.dumps(record, allow_nan=False)


def test_the_plans_table(best):
    record = Sp.spread(best[0, 'few']['q'], best[0, 'few']['H'])
    assert (round(record['half_width_log_area'], 3), round(record['correlation'], 2), round(record['area_growth'], 1)) == (0.100, -0.97, 4.2)


def test_held_quantities_by_hand(best):
    q, H = np.array(best[0, 'middle']['q']), np.array(best[0, 'middle']['H'])
    record, C, g = Sp.spread(q, H), np.linalg.inv(H), F.log_area_gradient(np.array(best[0, 'middle']['q']), F.A)
    assert np.isclose(record['sd_log_area_permittivity_held'], np.sqrt(g[:-1]@np.linalg.inv(H[:-1, :-1])@g[:-1]))        # row and column deleted
    tight = np.linalg.inv(H+1e12*np.outer(g, g))                        # log area held by a very sharp extra datum
    assert np.isclose(record['sd_log_permittivity_area_held'], np.sqrt(tight[-1, -1]), rtol=1e-4)
    assert record['sd_log_permittivity_outline_held'] <= record['sd_log_permittivity_area_held'] <= np.sqrt(C[-1, -1])


def test_a_circle_whose_radius_alone_is_uncertain():
    q = np.array([0, 0.12, 0.03, 0, 0, 0, 0, np.log(9.)])
    H = np.diag([1e12, 1e12, 1e6, 1e12, 1e12, 1e12, 1e12, 1e4])
    deviation, rows = Sp.standard_rows(q, H, F.A)
    np.testing.assert_allclose(deviation, 1e-3, rtol=1e-3)
    largest = Sp.largest_moves(rows)
    assert abs(np.mean(largest <= 1.96)-0.95) < 0.01                    # one free number: the pointwise band is the whole-curve band
    record = Sp.spread(q, H)
    assert record['multiplier'] is None
    assert np.isclose(record['sd_log_area'], 2*1e-3/0.03, rtol=1e-4) and abs(record['correlation']) < 1e-12


def test_the_closed_curve_of_a_pure_harmonic():
    t = 2*np.pi*np.arange(512)/512
    rows = np.column_stack((np.cos(2*t), np.sin(2*t)))                  # goes round twice: U = 4 pi
    assert np.isclose(Sp.multiplier(rows), np.sqrt(2*np.log(4/0.05)))
    assert np.isclose(np.mean(Sp.largest_moves(rows) <= 2.), 1-np.exp(-2), atol=0.01)       # the length of two normals
