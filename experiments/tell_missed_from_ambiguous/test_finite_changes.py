"""Checks of the finite changes on a circle, an ellipse and a dumbbell."""
import numpy as np
import pytest

from experiments.tell_missed_from_ambiguous import finite_changes as F
from experiments.tell_missed_from_ambiguous import line_scene as S


def stored(c, permittivity=10.):
    """A state at the fit's storage band 8 from {mode: coefficient}."""
    return S.State([c.get(k, 0) for k in range(-8, 9)], permittivity)


def pick(changes, kind, direction=None):
    return next(c for c in changes if (c.kind, c.direction) == (kind, direction))


CIRCLE = stored({0: .01+.12j, 1: .03})
ELLIPSE = stored({0: .12j, 1: .03, -1: .01})               # half axes 0.04 along x and 0.02 along y


def test_nine_changes_in_a_fixed_order():
    changes = F.finite_changes(CIRCLE)
    assert [(c.kind, c.direction) for c in changes] == [(k, d) for k in ('cut', 'extend') for d in F.DIRECTIONS]+[('open', None)]


@pytest.mark.parametrize('state', (CIRCLE, ELLIPSE))
def test_cut_and_extend_areas(state):
    # Cap of depth h = 0.8 a on a circle of radius a; an ellipse is an affine image, so the share is the same.
    cap = (np.arccos(.2)-.2*np.sqrt(1-.04))/np.pi
    # The push 0.8 a (1 - gap/(0.96 a)) adds the area integral of d(push)/du over the far end.
    u = np.linspace(1-.96, 1, 20001)
    added = .8/.96*np.sum((np.sqrt(1-u[1:]**2)+np.sqrt(1-u[:-1]**2))*np.diff(u))/np.pi
    for change in F.finite_changes(state):
        if change.kind != 'open':
            assert change.skipped is None and S.valid(change.state) and len(change.state.coefficients) == 17
            assert change.area_ratio == pytest.approx(1-cap if change.kind == 'cut' else 1+added, abs=.01)
            # Area times contrast is kept.
            assert change.state.area*(change.state.permittivity-4) == pytest.approx(state.area*(state.permittivity-4))


def test_changes_act_at_the_named_end():
    old, changes = ELLIPSE.points(), F.finite_changes(ELLIPSE)
    for name, (x, y) in F.DIRECTIONS.items():
        reach = lambda z: np.array([(z.real*x+z.imag*y).max(), (-z.real*x-z.imag*y).max()])
        extent = reach(old).sum()
        near = lambda kind: (reach(pick(changes, kind, name).state.points())-reach(old))/extent
        assert near('cut') == pytest.approx([-.4, 0], abs=.04) and near('extend') == pytest.approx([.4, 0], abs=.04)


def test_opening_leaves_a_circle_alone_and_cuts_a_neck():
    assert pick(F.finite_changes(CIRCLE), 'open').skipped == 'moves less than 1% of the area'
    t = 2*np.pi*np.arange(512)/512
    z = .12j+.05*(np.cos(t)+1j*np.sin(t)*(.12+.45*np.cos(t)**2)) # two lobes joined by a thin neck
    lobes = S.State(np.fft.fft(z)[np.arange(-8, 9)]/512, 10.)
    assert S.valid(lobes)
    opened = pick(F.finite_changes(lobes), 'open')
    assert opened.area_ratio < .6 and opened.state is not None


def test_skips_name_the_reason_and_the_permittivity_is_clipped():
    near = F.finite_changes(stored({0: .055j, 1: .03}))
    assert pick(near, 'extend', 'nearer').skipped == 'too near the antenna line' and pick(near, 'extend', 'deeper').skipped is None
    assert pick(F.finite_changes(stored({0: .12j, 1: .03}, 50.)), 'cut', 'left').state.permittivity == 60.
    with pytest.raises(ValueError):
        F.finite_changes(stored({0: .04j, 1: .03}))


def test_band_two_states_and_a_resampled_outline_come_back():
    again = F.to_coefficients(F.polygon(CIRCLE), 8)
    assert np.allclose(np.abs(again), np.abs(CIRCLE.coefficients), atol=1e-5)
    assert all(len(c.state.coefficients) == 5 for c in F.finite_changes(S.State([0, 0, .12j, .03, 0], 8.)))
