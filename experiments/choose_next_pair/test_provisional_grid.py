"""The provisional grid may use a failed centre, never a rejected alternative or an unseen reading."""
import numpy as np
import pytest

from . import checked_fit as K
from . import continuous as C
from . import provisional_grid as P
from . import rules as R
from . import scene as S
from . import table as T
from .test_checked_rule import fixture


def test_provisional_uses_a_single_physical_centre_and_keeps_the_warning():
    fit, y = fixture(contrast=5.)
    data = y+.01
    fit.update(passes=False, M=np.sum(abs((data-y)/T.ETA)**2))
    pick = P.choose(fit, C.INITIAL, data, T.ETA)
    m = K.model(S.NUMBERS)
    A = C.jacobian_rows(m, fit['q'], C.INITIAL, T.ETA).reshape(-1, S.NUMBERS)
    J = C.jacobian_rows(m, fit['q'], C.GRID, T.ETA)[0]
    scores = R.information(A, J)
    assert pick['pair'] == C.GRID[R.pick(scores, C.GRID, C.INITIAL)].tolist()
    assert pick['warning']=='data check failed' and not pick['passes'] and pick['alternatives']==0
    with pytest.raises(ValueError, match='Stale'):
        P.choose(fit, C.INITIAL, y, T.ETA)
    fit['q'][-1] = np.log(S.BACKGROUND_PERMITTIVITY)
    assert P.choose(fit, C.INITIAL, data, T.ETA)['winner']=='fixed'


def test_missing_exact_pair_ends_a_replay(monkeypatch):
    row = dict(pairs=list(C.INITIAL), fit={}, real=[[1]], imag=[[0]], fit_id=0)
    almost = P.path_key(row['pairs']+[[0., 30.00001]])
    monkeypatch.setattr(P, 'choose', lambda *args: dict(pair=[30., 0.]))
    events = list(P.replay(row, {almost: dict(previous_id=0)}, T.ETA))
    assert len(events)==1 and events[0][-1] is None


def test_reporting_check_requires_clear_improvement_at_both_resolutions():
    assert P.report_previous(dict(reversal=True, previous=[3., 3.], current=[5., 5.]))
    assert not P.report_previous(dict(reversal=False, previous=[3., 4.], current=[5., 5.]))
    assert not P.report_previous(dict(reversal=None))
