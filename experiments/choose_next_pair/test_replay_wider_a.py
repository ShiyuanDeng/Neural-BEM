"""Drawing, field and replay checks only. No inverse fits."""
from types import SimpleNamespace

import numpy as np
import pytest

from . import replay_wider_a as A


def test_wider_orders_zero_start_derivative_and_penalty():
    model = A.wider_model()
    assert A.checked_fit.EXTRA == (-3, -4, -5)
    orders, columns = model.model(28).shape_basis()
    assert columns.shape == (15, 27)
    assert set(orders[np.any(columns, axis=1)]) == set(range(-7, 7))
    row = A.saved(A.verify_source(), 'kite', 2, 3)
    q, pairs = np.array(row['fit']['q']), A.S.AnglePairs(row['pairs'])
    wide = model.extend(q)
    np.testing.assert_array_equal(wide[9:-1], np.zeros(18))
    assert wide[-1] == q[-1]
    y, jac = model.fields(wide, pairs, jacobian=True)
    np.testing.assert_allclose(y, A.checked_fit.fields(q, pairs)[0], atol=1.e-12, rtol=0)
    direction = np.zeros_like(wide)
    direction[9:-1] = np.linspace(-1, 1, 18)
    h = 1.e-7
    fd = (model.fields(wide+h*direction, pairs)[0]-model.fields(wide-h*direction, pairs)[0])/(2*h)
    np.testing.assert_allclose(jac@direction, fd, rtol=2.e-5, atol=1.e-6)
    wide[9:-1] = model.SCALES
    misfit, cost, *_ = model.evaluate(wide, pairs, y, A.T.ETA)
    assert cost-misfit == pytest.approx(18.)


def test_selection_keeps_passes_and_rejects_stalls_or_one_sided_improvements():
    base = dict(passes=True, M=60., M_fine=61.)
    data = np.zeros((5, 3), complex)
    assert A.continue_failed(None, base, A.C.INITIAL, data) == (None, base)
    base['passes'] = False
    trial = dict(valid=True, stationary=True, M=33., M_fine=34., passes=True)
    model = SimpleNamespace(continue_fit=lambda *args, **kwargs: trial)
    assert A.continue_failed(model, base, A.C.INITIAL, data)[1] is trial
    for change in (dict(stationary=False), dict(valid=False), dict(M_fine=62., passes=False),
                   dict(M=60., passes=False)):
        original = trial
        trial = dict(original, **change)
        assert A.continue_failed(model, base, A.C.INITIAL, data)[1] is base
        trial = original


def test_frozen_angles_and_paired_prefixes():
    meta = A.verify_source()
    sites = A.next_sites(A.B.ROOT/meta['reference']/'rescore_nearby.json')
    assert len(sites) == 36
    for (shape, draw, n), pair in sites.items():
        before, after = [A.saved(meta, shape, draw, i) for i in (n, n+1)]
        assert pair == after['pairs'][-1]
        A.compare_next(before, after, dict(saved=np.zeros(5)))
    after['real'][0][0] += 1.
    with pytest.raises(ValueError, match='history'):
        A.compare_next(before, after, dict(saved=np.zeros(5)))
