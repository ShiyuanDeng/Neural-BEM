"""Checks of the measured-state rule, fallback and shared-history comparison on CPU."""
import numpy as np
import pytest

from experiments.benchmark import scenes as benchmark

from . import checked_fit as K
from . import checked_rule as G
from . import compare_checked as comparison
from . import continuous as C
from . import fitter as X
from . import rules as R
from . import scene as S
from . import table as T


def fixture(contrast=4.):
    q = S.numbers(S.State(benchmark.truth_fixture('kite').coefficients*S.LENGTH,
                          contrast*S.BACKGROUND_PERMITTIVITY))
    y = K.fields(q, S.AnglePairs(C.INITIAL))[0]
    return dict(valid=True, passes=True, stationary=True, N=2*y.size, q=q), y


def test_first_unused_fixed_pair_and_reciprocal_order():
    np.testing.assert_array_equal(G.FIXED[:3], C.INITIAL)
    assert G.fixed_pair(C.INITIAL) == [80., 90.]
    assert G.fixed_pair(C.INITIAL+((450., 80.),)) == [150., 160.]
    assert G.fixed_pair(C.INITIAL+((160., 150.), (90., 80.))) == [40., 50.]
    with pytest.raises(ValueError, match='exhausted'):
        G.fixed_pair(G.FIXED)


@pytest.mark.parametrize('failed', ['valid', 'stationary', 'passes'])
def test_failed_fit_never_scores_candidates(monkeypatch, failed):
    fit, y = fixture()
    fit[failed] = False
    monkeypatch.setattr(C, 'search', lambda *args: pytest.fail('should use the fixed pair'))
    pick = G.choose(fit, C.INITIAL, y, T.ETA, 'free')
    assert pick['pair'] == [80., 90.] and not pick['states'] and pick['evaluations'] == 0


def test_gain_includes_both_sides_across_contrast_four():
    fit, y = fixture()
    pick = G.choose(fit, C.INITIAL, y, T.ETA)
    assert [s['side'] for s in pick['states']] == [0, -1, 1]
    trials = [s['q'] for s in pick['states'][1:]]
    contrasts = [np.exp(q[-1])/S.BACKGROUND_PERMITTIVITY for q in trials]
    assert min(contrasts) < 4. < max(contrasts)
    assert all(not np.array_equal(q[:-1], fit['q'][:-1]) for q in trials)
    values = []
    for state in pick['states']:
        q = np.array(state['q'])
        assert not K.problem(q)
        for fine in (False, True):
            val, _ = K.fields(q, S.AnglePairs(C.INITIAL), fine=fine)
            assert np.sum(abs((val-y)/T.ETA)**2) <= pick['line']
        m = K.model(len(q))
        past = C.jacobian_rows(m, q, C.INITIAL, T.ETA).reshape(-1, len(q))
        block = C.jacobian_rows(m, q, [pick['pair']], T.ETA)[0]
        values.append(R.information(past, block)[0])
    assert pick['gain'] == pytest.approx(np.mean(values), abs=1.e-8)


def test_lower_limit_still_excludes_only_the_outward_trial(monkeypatch):
    fit, y = fixture(np.exp(X.LOW+X.INSIDE)/S.BACKGROUND_PERMITTIVITY)
    direction = np.zeros_like(fit['q'])
    direction[-1] = 1.e-4
    monkeypatch.setattr(R, 'valley_direction', lambda q, A: direction)
    pick = G.choose(fit, C.INITIAL, y, T.ETA)
    assert [s['side'] for s in pick['states']] == [0, 1]
    assert pick['attempts'][0]['rejected'][0] == 'permittivity out of range'


def test_nonlinear_rejection_on_both_sides_leaves_only_the_centre(monkeypatch):
    fit, y = fixture()
    original = G._check

    def reject_end(q, *args):
        return original(q, *args) if np.array_equal(q, fit['q']) else ('misfit', None, None)

    monkeypatch.setattr(G, '_check', reject_end)
    pick = G.choose(fit, C.INITIAL, y, T.ETA)
    assert len(pick['states']) == 1 and pick['reason'] == 'checked'
    assert all(not side['kept'] and len(side['rejected']) <= 13 for side in pick['attempts'])
    assert G.choose(fit, C.INITIAL, y+.01, T.ETA)['reason'] == 'centre: misfit'
    with pytest.raises(ValueError, match='measured frequencies'):
        G.choose(fit, C.INITIAL, y[:, :-1], T.ETA)


def test_fine_check_and_coincident_states_are_enforced(monkeypatch):
    fit, y = fixture()
    q = fit['q']
    original = K.fields
    monkeypatch.setattr(K, 'fields', lambda *args, **kw:
                        (y+.01, None) if kw.get('fine') else original(*args, **kw))
    assert G.choose(fit, C.INITIAL, y, T.ETA)['reason'] == 'centre: fine misfit'
    for delta in (0., G.DUPLICATE*.1):
        rejected, candidate, A = G._side(q, delta*R.PRIOR, [q], lambda _: pytest.fail('duplicate'))
        assert rejected == ['duplicate'] and candidate is None and A is None


def test_same_history_is_fitted_once_and_failed_outcomes_remain_in_summary(monkeypatch):
    def unavailable(initial, pairs, data):
        return dict(fit=dict(valid=False), valid=False, pairs=pairs.degrees.tolist(),
                    real=data.real, imag=data.imag, seconds=0.)

    monkeypatch.setattr(comparison.original, 'fit_row', unavailable)
    rows = list(comparison.histories(None, lambda p: np.zeros((5, len(p.degrees)), complex), np.inf))
    assert sum(not x['reused'] for x in rows) == 4
    assert all(x['fit_id'] == x['n']-3 for x in rows)
    all_rows = [dict(x, shape=s, repeat=i, errors=None, capped_area=2.)
                for s in comparison.SHAPES for i in comparison.REPEATS for x in rows]
    result = comparison.summary(all_rows)
    assert not result['promote_free'] and not result['fourth']['usable']['count']
    assert all(p['mean'] == 2. and p['valid'] == 0 for p in result['policies'].values())
    with pytest.raises(ValueError, match='Missing or duplicate'):
        comparison.summary(all_rows[:-1])
