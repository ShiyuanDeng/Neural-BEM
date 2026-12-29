"""Local checks on the TG-002 ring fit and on separating observed and pending data."""
import numpy as np
import pytest

from experiments.benchmark import scenes as benchmark

from . import checked_fit as K
from . import continuous as C
from . import fitter as X
from . import replay_fits as replay
from . import scene as S
from . import table as T


def kite():
    return S.numbers(S.State(benchmark.truth_fixture('kite').coefficients*S.LENGTH, 12.))


def test_extra_modes_start_at_zero_and_predict_the_actual_derivative():
    pairs = S.AnglePairs(C.INITIAL+((25.1, 25.1),))
    q = kite()
    y, jac = K.fields(q, pairs, jacobian=True)
    wide = K.extend(q)
    extra, J = K.fields(wide, pairs, jacobian=True)
    np.testing.assert_allclose(extra, y, atol=1.e-12)
    np.testing.assert_allclose(np.delete(J, np.s_[9:-1], axis=2), jac, atol=1.e-10)
    direction = np.zeros_like(wide)
    direction[9:-1] = np.arange(1., 7.)/6
    h = 1.e-7
    fd = (K.fields(wide+h*direction, pairs)[0]-K.fields(wide-h*direction, pairs)[0])/(2*h)
    np.testing.assert_allclose(J@direction, fd, rtol=2.e-5, atol=1.e-6)
    wide[9:-1] = K.SCALES
    m, cost, *_ = K.evaluate(wide, pairs, y, T.ETA)
    assert cost-m == pytest.approx(6.)
    np.testing.assert_allclose(K.state(wide).points(48), K.model(len(wide)).points.numpy()@wide[:-1])


def test_step_can_increase_contrast_past_four():
    q = kite()
    q[-1] = np.log(4*S.BACKGROUND_PERMITTIVITY)
    g = np.zeros_like(q)
    g[-1] = -.05
    move, drop = K.step(q, (0., 0., g, np.eye(len(q))), 0.)
    assert move[-1] == pytest.approx(.05)
    assert drop == pytest.approx(.05**2)
    assert K.problem(q+move) is None


def test_step_honours_speed_and_lower_permittivity_limit():
    q = kite()
    q[-1] = X.LOW+X.INSIDE
    clear, slopes = K.speed_limits(q)
    direction = np.linspace(-.1, .1, len(q))
    h = 1.e-8
    np.testing.assert_allclose((K.speed_limits(q+h*direction)[0]-clear)/h, slopes@direction, atol=2.e-7)
    g = np.zeros_like(q)
    g[-1] = 5.
    move, drop = K.step(q, (0., 0., g, np.eye(len(q))), 0.)
    assert drop < 1.e-7
    assert abs(move[-1]) < 1.e-8
    g[0] = .003
    move, drop = K.step(q, (0., 0., g, np.eye(len(q))), 0.)
    assert move[0] == pytest.approx(-.003)
    assert drop == pytest.approx(.003**2, rel=1.e-4)
    assert (clear+slopes@move >= -1.e-9).all()


def test_unchanged_stationary_fit_and_same_start_continuation():
    q = kite()
    pairs = S.AnglePairs(C.INITIAL)
    y = K.fields(q, pairs)[0]
    record = dict(q=q, M=0., valid=True, stationary=True)
    assert K.continue_fit(record, pairs, y, T.ETA) is record
    result = K.continue_fit(record, pairs, y, T.ETA, detail=True)
    assert result['passes'] and result['stationary'] and result['steps'] == 0
    with pytest.raises(ValueError, match='prefix'):
        K.continue_fit(record, pairs, y+.01, T.ETA, detail=True)


def test_continue_rechecks_stationarity_at_the_former_ceiling():
    pairs = S.AnglePairs(C.INITIAL)
    q = kite()
    q[-1] = np.log(4*S.BACKGROUND_PERMITTIVITY)-X.INSIDE
    target = q.copy()
    target[-1] += .01
    y = K.fields(target, pairs)[0]
    saved = dict(q=q, M=K.evaluate(q, pairs, y, T.ETA)[0], valid=True, stationary=True, at_limit=True)
    result = K.continue_fit(saved, pairs, y, T.ETA)
    assert result['M'] < saved['M']
    assert np.exp(result['q'][-1]) > 4*S.BACKGROUND_PERMITTIVITY


def test_detail_only_after_failed_fit_and_both_resolutions_must_improve():
    base = dict(valid=True, stationary=True, passes=False, M=70., M_fine=71.)
    extra = dict(base, M=40., M_fine=45.)
    assert K.adopt(base, extra) is extra
    assert K.adopt(dict(base, passes=True), extra) is not extra
    for change in (dict(stationary=False), dict(valid=False), dict(M_fine=72.), dict(M=74.)):
        assert K.adopt(base, dict(extra, **change)) is base


def test_forecast_cannot_use_next_reading_and_requires_same_prefix():
    first = dict(shape='kite', repeat=0, pairs=[[0., 10.]], real=np.zeros((5, 1)), imag=np.zeros((5, 1)))
    after = dict(first, pairs=first['pairs']+[[21., 32.]], n=2, arm='grid',
                 real=np.zeros((5, 2)), imag=np.zeros((5, 2)))
    fits = dict(saved=dict(q=kite(), stationary=True))
    reference = replay.compare_next(first, after, fits)
    after['real'][:, -1] += 1.
    changed = replay.compare_next(first, after, fits)
    np.testing.assert_array_equal(reference['predictions']['saved'], changed['predictions']['saved'])
    assert reference['squared'] != changed['squared']
    after['real'][:, 0] += .1
    with pytest.raises(ValueError, match='history'):
        replay.compare_next(first, after, fits)
