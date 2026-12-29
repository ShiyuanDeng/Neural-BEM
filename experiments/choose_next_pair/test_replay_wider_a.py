"""Drawing, field and replay checks only. No inverse fits."""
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


def test_two_decisions_never_adopt_controls_or_use_failed_checks_as_settled():
    base = dict(passes=False, M=60., M_fine=61.)
    wide = dict(valid=True, stationary=True, M=33., M_fine=34., penalty=3.)
    choose = lambda **changes: A.select(base, dict(wide, **changes))
    assert choose()['cost'] == choose()['settled'] == 'wider'
    for value in (None, False):
        assert choose(stationary=value)['cost'] == 'wider'
        assert choose(stationary=value)['settled'] == 'saved'
    assert choose(M_fine=59.)['cost'] == 'saved'
    assert choose(M_fine=59.)['settled'] == 'wider'
    assert choose(M=57.)['cost'] == 'saved'
    assert choose(valid=False)['cost'] == choose(valid=False)['settled'] == 'saved'
    base['passes'] = True
    assert choose()['cost'] == choose()['settled'] == 'saved'
    assert A.settled(dict(predicted_drop=np.inf, predicted_drop_fine=0.)) is None


def test_reviewed_local_step_and_unused_readings():
    meta = A.verify_source()
    row = A.saved(meta, *A.TIMING_CASE)
    path = A.B.ROOT/'results/active_sensing/2026-12-29_time_one_wider_a/fits/peanut_2_3_A.json'
    q = np.asarray(A.read(path)['fit']['q'])
    model = A.wider_model()
    for fine, expected in ((False, .001022), (True, .001025)):
        values = model.evaluate(q, A.S.AnglePairs(row['pairs']), A.readings(row), A.T.ETA, fine=fine)
        move, drop = model.step(q, values, 0.)
        assert drop == pytest.approx(expected, abs=1.e-6)
        slack, derivative = model.speed_limits(q)
        assert min(slack+derivative@move) > -1.e-10
    links, observed = A.unused(row, A.B.ROOT/A.SOURCE.parent/'fits/peanut_2_3_B.json')
    assert observed.shape == (5, 6)
    y = model.fields(q, links, fine=True)[0]
    assert np.mean((A.S.rows(y-observed)/A.T.ETA)**2) == pytest.approx(2.67, abs=.01)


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
