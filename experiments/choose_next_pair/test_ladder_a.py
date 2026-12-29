"""Local checks using stored states only."""
import numpy as np
import pytest
from scipy.stats import chi2

from . import ladder_a as L


def test_circle_and_frequency_prefixes_use_only_the_requested_rows():
    row = L.W.saved(L.W.verify_source(), 'star', 2, 6)
    q = np.asarray(row['fit']['q'])
    start = L.circle(q)
    np.testing.assert_array_equal(start[[0, 1, 2, -1]], q[[0, 1, 2, -1]])
    assert len(start) == 28 and not start[3:-1].any()
    pairs = L.S.AnglePairs(row['pairs'])
    full, jac = L.stage_model(5).fields(start, pairs, jacobian=True)
    for count in range(1, 5):
        y, j = L.stage_model(count).fields(start, pairs, jacobian=True)
        np.testing.assert_allclose(y, full[:count], atol=1.e-12)
        np.testing.assert_allclose(j, jac[:count], atol=1.e-10)


def test_unused_line_at_zero_and_nonzero_propagation():
    assert L.weighted_line(np.ones(300)) == pytest.approx(chi2.ppf(.95, 300)/300, abs=1.e-9)
    row = L.W.saved(L.W.verify_source(), 'peanut', 2, 6)
    path = 'peanut_2_6_A.json'
    state = L.read(L.B.ROOT/L.PREVIOUS/'fits'/path)['fit']
    links, _ = L.W.unused(row, L.B.ROOT/L.W.SOURCE.parent/'fits/peanut_2_6_B.json')
    line = L.noise_line(L.stage_model(5), np.asarray(state['q']), L.S.AnglePairs(row['pairs']), links)
    assert line['expected'] == pytest.approx(1.25, abs=.01)
    assert line['adjusted_line'] == pytest.approx(1.51, abs=.02)


def test_probed_rows_do_not_enter_primary_group():
    from collections import Counter
    labels = Counter(L.cohort((s, r, n)) for s in L.W.SHAPES for r in L.W.DRAWS for n in L.W.COUNTS)
    assert labels == dict(control=16, new=30, probed=2)
