"""Checks of the outline family; no solve.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_family.py -q
"""
from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import family as F
from experiments.tell_missed_from_ambiguous import line_scene as S

SHAPE = dict(A=[5, -3, 2, 1.5], C=[5, -3, 2, 1.5, -1, 2], D=[5, -3, 2, 1.5, 1, -0.5])       # mm


def example(name):
    return np.array([0.01, 0.12, 0.03, *(1e-3*np.array(SHAPE[name])), np.log(9.)])


def turned(state, angle):
    band = len(state.coefficients)//2
    return S.State(state.coefficients*np.exp(1j*np.arange(-band, band+1)*angle), state.permittivity)


def wider(state, band=8, extra=()):
    c = np.zeros(2*band+1, complex)
    own = len(state.coefficients)//2
    c[band-own:band+own+1] = state.coefficients
    for order, value in extra:
        c[band+order] += value
    return S.State(c, state.permittivity)


@pytest.mark.parametrize('name', F.FAMILIES)
def test_numbers_to_state_and_back(name):
    q, family = example(name), F.FAMILIES[name]
    state = F.state(q, family)
    assert len(q) == F.size(family) == dict(A=8, C=10, D=10)[name] and S.valid(state)
    np.testing.assert_allclose(F.numbers(state, family), q, rtol=0, atol=1e-15)
    np.testing.assert_allclose(F.numbers(turned(wider(state), 1.1), family), q, rtol=0, atol=1e-15)
    t = 0.7
    c = dict(zip(range(-3, 4), state.coefficients))
    assert c[1].imag == 0 and np.isclose(sum(v*np.exp(1j*k*t) for k, v in c.items()),
                                         q[0]+1j*q[1]+q[2]*np.exp(1j*t)+sum(
        complex(*q[3+2*i:5+2*i])*np.exp(1j*k*t) for i, k in enumerate(family[2:])))


def test_states_outside_the_family_are_refused_and_cut():
    q = example('D')
    state = F.state(q, F.D)
    with pytest.raises(ValueError):
        F.numbers(state, F.A)
    np.testing.assert_allclose(F.cut(state, F.A), np.r_[q[:7], q[-1]], atol=1e-15)
    for wrong in ((1, 0), (0, 1, 1), (0, 1, 5)):
        with pytest.raises(ValueError):
            F.check_family(wrong)


@pytest.mark.parametrize('name', F.FAMILIES)
def test_both_starts_have_a_real_c1_and_nearest_gives_a_family_outline_back(name):
    q, family = example(name), F.FAMILIES[name]
    stored = turned(wider(F.state(q, family)), -0.9)
    back, gap = F.nearest(stored, family)
    np.testing.assert_allclose(back, q, atol=1e-9)
    assert gap < 1e-9
    stored = turned(wider(F.state(q, family), extra=((4, 8e-4), (-5, 5e-4j))), 2.3)
    near, gap = F.nearest(stored, family)
    for start in (near, F.cut(stored, family)):
        c1 = F.state(start, family).coefficients[4]
        assert c1.imag == 0 and c1.real > 0
    assert 1e-4 < gap < 1.3e-3
    np.testing.assert_allclose(F.cut(stored, family), q, atol=1e-12)


def test_nearest_is_the_development_checks_nearest():
    from experiments.quantify_shape_uncertainty.development_checks import wider_family as W
    stored = turned(wider(F.state(example('D'), F.D), extra=((4, 1.5e-3), (2, 2e-3j))), 0.4)
    for name, orders in (('A', W.FAMILIES['seven']), ('D', W.FAMILIES['with_c3'])):
        mine, theirs = F.nearest(stored, F.FAMILIES[name]), W.nearest(stored, orders)
        np.testing.assert_allclose(mine[0], theirs[0], atol=1e-12)
        assert np.isclose(mine[1], theirs[1], rtol=1e-9)
        assert np.isclose(F.slowest(mine[0], F.FAMILIES[name]), W.slowest(theirs[0], orders))


@pytest.mark.parametrize('name', F.FAMILIES)
def test_area_gradient_against_differences(name):
    q, family = example(name), F.FAMILIES[name]
    gradient = F.log_area_gradient(q, family)
    for k in range(len(q)):
        step = 1e-6*np.eye(len(q))[k]
        difference = (np.log(F.state(q+step, family).area)-np.log(F.state(q-step, family).area))/2e-6
        assert abs(gradient[k]-difference) < 1e-6*np.abs(gradient).max()
    assert gradient[0] == gradient[1] == gradient[-1] == 0


def test_normal_moves():
    circle = np.array([0, 0.12, 0.03, 0, 0, 0, 0, np.log(9.)])
    moves, rank, ratio = F.normal_moves(circle, F.A)
    t = 2*np.pi*np.arange(512)/512
    np.testing.assert_allclose(moves[:, :5], np.column_stack((np.cos(t), np.sin(t), np.ones(512), np.cos(2*t), np.sin(2*t))), atol=1e-12)
    assert (rank, round(ratio, 3)) == (7, 0.707)
    _, rank, ratio = F.normal_moves(np.r_[circle[:-1], 0, 0, circle[-1]], F.C)       # on a circle c_2 moves it as the centre does
    assert rank == 7 and ratio < 1e-12
    q = example('D')
    moves, rank, _ = F.normal_moves(q, F.D)
    change, state = 1e-7*np.arange(1, 10), F.state(q, F.D)
    moved = F.state(q+np.r_[change, 0], F.D).points()-state.points()
    z = state.points(4096)
    tangent = (np.roll(z, -1)-np.roll(z, 1))[::8]
    normal = -1j*tangent/np.abs(tangent)
    np.testing.assert_allclose(moves@change, (np.conj(normal)*moved).real, atol=1e-10)
    assert rank == 9


def test_slowest_point():
    assert np.isclose(F.slowest(np.array([0, 0.12, 0.03, 0, 0, 0, 0, 2.]), F.A), 1)
    assert F.slowest(np.array([0, 0.12, 0.03, 0, 0, 0.015, 0, 2.]), F.A) < 1e-9          # r = 2 |c_-2|: three cusps
