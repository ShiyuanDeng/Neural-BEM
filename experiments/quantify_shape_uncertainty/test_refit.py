"""Checks of S, J, the loop and its outcomes, on development seeds and made-up inputs.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_refit.py -q
"""
import json

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import refit as R          # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import local as Lo
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S

RUN = 'results/active_sensing/2026-12-23_dry_run_series_budget_throwaway'
Q = np.array([0.01, 0.12, 0.028, 0.004, -0.003, 0.002, 0.001, np.log(9.)])


def start_in(family):
    return Q if family == F.A else np.r_[Q[:-1], 1e-3, -5e-4, Q[-1]]


@pytest.fixture(scope='module')
def case():
    return R.open_case(RUN, (0, 'middle'))


# --- the guard -------------------------------------------------------------------------------------

def test_a_test_seed_is_refused_before_anything_is_read(tmp_path):
    for call in (R.open_case, R.passing_ends):
        with pytest.raises(ValueError, match='test case'):
            call(tmp_path/'nothing', (100, 'few'))
    with pytest.raises(ValueError, match='test case'):
        R.Case(100, 'few', (), np.zeros((5, 2)), 1.)
    R.refuse_test_seed(99)
    with pytest.raises(FileNotFoundError):                              # and a missing case is not made
        R.open_case(tmp_path, (3, 'few'))
    assert not list(tmp_path.iterdir())


# --- S and J ---------------------------------------------------------------------------------------

@pytest.mark.parametrize('family', (F.A, F.D))
def test_S_is_the_misfit_of_E2_and_J_its_derivative(case, family):
    q = start_in(family)
    for fine in (False, True):
        point = R.evaluate(q, family, case, fine=fine, jacobian=False)
        theirs = X.misfit(F.state(q, family), case.traces, case.data, case.eta, fine=fine)
        assert abs(point.S-theirs) <= 1e-9*theirs and point.J is None
        assert point.r.shape == (case.count,) and np.isclose(point.r@point.r, point.S, rtol=1e-13)
    point, solve = R.evaluate(q, family, case), Lo._Solves(family, case)
    assert point.J.shape == (case.count, F.size(family))
    assert max(Lo.difference_errors(q, point.J, solve)) < 1e-6
    assert solve.work['factorisations'] == 2*F.size(family)*5


def test_work_is_the_solvers_count(case):
    with_J, without = R.evaluate(Q, F.A, case).work, R.evaluate(Q, F.A, case, jacobian=False).work
    assert with_J == dict(factorisations=15, forward_right_hand_sides=60, reciprocal_solves=5,
                          reciprocal_right_hand_sides=20, failed_solves=0, failed_reciprocal_solves=0)
    assert without == dict(with_J, factorisations=5, forward_right_hand_sides=20, reciprocal_solves=0,
                           reciprocal_right_hand_sides=0)
    assert R.add(with_J, without)['factorisations'] == 20


def test_a_state_that_is_not_allowed_is_not_solved(case):
    high = np.r_[Q[0], 0.03, Q[2:]]
    point = R.evaluate(high, F.A, case)
    assert (point.problem, point.S, point.work) == ('too near the antenna line', None, R.NO_WORK)
    with pytest.raises(ValueError, match='not allowed'):
        R.minimise(high, F.A, case)
    for r in (0., -Q[2]):                                               # -r is the same outline from another start point
        turned_round = np.r_[Q[:2], r, Q[3:]]
        assert R.evaluate(turned_round, F.A, case).problem == 'radius not positive'


def test_only_a_known_numerical_failure_is_kept(case, monkeypatch):
    def failing(error):
        def forward_solve(*arguments, context):
            context.counters.record('failed_evaluations')
            raise error
        return forward_solve
    monkeypatch.setattr(R.modal_muller, 'forward_solve', failing(ValueError('too many Chebyshev terms')))
    point = R.evaluate(Q, F.A, case)
    assert point.S is None and point.problem is None and 'Chebyshev' in point.traceback
    assert (point.work['factorisations'], point.work['failed_solves']) == (0, 1)
    end = R.refit(Q, F.A, case)
    assert (end['stop'], end['outcome'], end['S'], end['check']) == (R.FAILED, R.NO_MINIMUM, None, C.UNCHECKED)
    json.dumps(end, allow_nan=False)
    monkeypatch.setattr(R.modal_muller, 'forward_solve', failing(MemoryError()))
    with pytest.raises(MemoryError):
        R.evaluate(Q, F.A, case)


# --- the loop on made-up residuals -----------------------------------------------------------------

def made_up(monkeypatch, residual, jacobian, allowed=lambda q: True):
    """``evaluate`` with a residual of our own in place of the solver."""
    def evaluate(q, family, case, fine=False, jacobian_wanted=True, context=None, **options):
        wanted = options.get('jacobian', jacobian_wanted)
        state, work = F.state(q, family), dict(R.NO_WORK, factorisations=15 if wanted else 5)
        if not allowed(q):
            return R.Point(state, 'crosses itself')
        r = residual(q)
        return R.Point(state, None, float(r@r), r, jacobian(q) if wanted else None, work)
    monkeypatch.setattr(R, 'evaluate', evaluate)


TARGET, SCALE = Q+np.array([2, -3, 1, 1, 1, -1, 1, 100])*1e-3, np.array([1e3]*7+[10.])


def linear(offset):
    return lambda q: np.r_[SCALE*(q-TARGET), offset], lambda q: np.vstack((np.diag(SCALE), np.zeros(8)))


def small_case(count=40):
    return R.Case(0, 'middle', S.LAYOUTS['middle'], np.zeros((5, count//10), complex), 1.)


def test_answer_and_failed_check_on_a_linear_problem(monkeypatch):
    limit = C.LIMITS['p95'](40)
    for S_min, expected in ((limit-1, R.CANDIDATE), (limit+1, R.FAILS_CHECK)):
        made_up(monkeypatch, *linear(np.sqrt(S_min)))
        end = R.refit(Q, F.A, small_case())
        assert end['outcome'] == expected and end['stop'] == R.CONVERGED and np.isclose(end['S'], S_min)
        np.testing.assert_allclose(end['q'], TARGET, atol=1e-6)
        assert end['work']['factorisations'] == 15*(end['steps']+1)+5*end['steps']         # no refused trial here
        assert np.isclose(end['path']['length'][0], np.linalg.norm(SCALE*(TARGET-Q)), rtol=2e-3)
        assert len(end['path']['S']) == end['steps'] and end['path']['S'] == sorted(end['path']['S'], reverse=True)


def test_an_end_against_the_edge(monkeypatch):
    made_up(monkeypatch, *linear(1.), allowed=lambda q: q[0] < Q[0]+1e-3)
    end = R.refit(Q, F.A, small_case())
    assert end['outcome'] == R.EDGE and end['last_trials']['refused'] > 0 and end['predicted_drop'] > R.MINIMUM_DROP
    assert end['q'][0] < Q[0]+1e-3


def test_a_trial_with_a_radius_that_is_not_positive_is_refused(monkeypatch, case):
    q, tried = np.r_[Q[:2], 0.02, np.zeros(4), Q[-1]], []
    real = R.evaluate

    def pulled(q, family, case, jacobian=True, context=None, **options):
        '''The real test of a state, and a residual whose minimum lies at r = -0.02.'''
        problem = F.problem(q, family)
        tried.append((q[2], problem))
        if problem:
            return R.Point(F.state(q, family), problem)
        r = np.r_[1e3*(q[2]+0.02), 1e3*(q-Q)[[0, 1, 3, 4, 5, 6, 7]]]
        J = 1e3*np.eye(8)[[2, 0, 1, 3, 4, 5, 6, 7]]
        return R.Point(F.state(q, family), None, float(r@r), r, J if jacobian else None, dict(R.NO_WORK))
    monkeypatch.setattr(R, 'evaluate', pulled)
    end = R.minimise(q, F.A, case)
    assert end['q'][2] > 0 and any(problem == 'radius not positive' for _, problem in tried)
    assert all((problem == 'radius not positive') == (r <= 0) for r, problem in tried) and R.evaluate is not real


def test_no_minimum_when_S_never_falls_or_the_steps_run_out(monkeypatch):
    residual, jacobian = linear(1.)
    made_up(monkeypatch, residual, lambda q: -jacobian(q))              # J of the wrong sign: every step goes up
    end = R.refit(Q, F.A, small_case())
    assert (end['stop'], end['steps'], end['outcome']) == (R.STALLED, 0, R.NO_MINIMUM)
    assert end['last_trials']['not_lower'] == 15 and end['work']['factorisations'] == 15+15*5
    made_up(monkeypatch, residual, lambda q: 1e2*jacobian(q))           # J too large: steps far too short
    end = R.minimise(Q, F.A, small_case(), most_steps=3)
    assert (end['stop'], end['steps']) == (R.LONG, 3)


def test_the_five_outcomes_of_made_up_ends():
    end = dict(predicted_drop=1e-9, weakest=0.1, check=C.PASSES, slowest=0.5, last_trials=dict(refused=0, not_lower=0, failed=0))
    refused = dict(refused=2, not_lower=1, failed=0)
    assert R.outcome(end) == R.outcome(dict(end, last_trials=refused)) == R.CANDIDATE
    reasons = {kind: R.failed_check_reason(dict(end, check=kind)) for kind in (C.PASSES, C.FAILS, C.UNCHECKED)}
    assert reasons == {C.PASSES: None, C.FAILS: R.ABOVE_LIMIT, C.UNCHECKED: R.FINE_MISSING}
    assert R.failed_check_reason(dict(end, check=C.FAILS, predicted_drop=1.)) is None
    assert R.outcome(dict(end, check=C.FAILS)) == R.outcome(dict(end, check=C.UNCHECKED)) == R.FAILS_CHECK
    for change in (dict(predicted_drop=1e-5), dict(predicted_drop=None, weakest=None), dict(weakest=1e-5)):
        assert R.outcome(dict(end, **change)) == R.NO_MINIMUM
        assert R.outcome(dict(end, last_trials=refused, **change)) == R.outcome(dict(end, slowest=0.01, **change)) == R.EDGE
    assert R.outcome(None) == R.NO_START
    assert len(set(R.OUTCOMES)) == 5


# --- one stored end --------------------------------------------------------------------------------

def stored(q=Q):
    return dict(index=7, state=F.state(q, F.A).record(), misfit=20., area=F.state(q, F.A).area)


def test_the_second_start_is_tried_only_without_an_answer(monkeypatch):
    done = []

    def refit(outcomes):
        def run(q, family, case):
            done.append(outcomes[len(done)])
            return dict(outcome=done[-1], predicted_drop=1., weakest=1., check=C.FAILS, slowest=1.,
                        last_trials=dict(refused=int(done[-1] == R.EDGE)), work=dict(R.NO_WORK, factorisations=7),
                        work_fine=dict(R.NO_WORK, factorisations=5)) | (
                dict(predicted_drop=0., check=C.PASSES) if done[-1] == R.CANDIDATE else {})
        return run
    for outcomes, counts, tried in (((R.CANDIDATE,), 'nearest', 1), ((R.EDGE, R.CANDIDATE), 'cut', 2),
                                    ((R.EDGE, R.NO_MINIMUM), 'nearest', 2)):
        done.clear()
        monkeypatch.setattr(R, 'refit', refit(outcomes))
        line = R.refit_end(small_case(), stored(), F.A)
        assert (line['counts'], line['outcome'], len(line['ends'])) == (counts, outcomes[0 if counts == 'nearest' else 1], tried)
        assert (line['work']['factorisations'], line['work_fine']['factorisations']) == (7*tried, 5*tried)
    monkeypatch.setattr(R.S, 'state_problem', lambda state: 'crosses itself')
    line = R.refit_end(small_case(), stored(), F.A)
    assert (line['outcome'], line['counts'], line['ends'], line['work']) == (R.NO_START, None, {}, R.NO_WORK)


# The minima that investigator-fable found on development seeds (plan 01), each from three stored ends.
MINIMA = (((0, 'middle'), F.A, 30.4295), ((0, 'few'), F.A, 11.5621), ((1, 'few'), F.A, 10.0693),
          ((1, 'many'), F.A, 84.6704), ((0, 'middle'), F.D, 28.0972))


@pytest.mark.parametrize('key, family, S_min', MINIMA)
def test_the_known_minima_from_three_ends(key, family, S_min):
    case, ends = R.open_case(RUN, key), R.passing_ends(RUN, key)
    lines = [R.refit_end(case, ends[i], family) for i in (0, len(ends)//2, len(ends)-1)]
    assert len({line['index'] for line in lines}) == 3
    for line in lines:
        end = line['ends'][line['counts']]
        assert line['outcome'] == R.CANDIDATE and abs(end['S']-S_min) < 1e-4 and abs(end['S_fine']-end['S']) < 1e-6
        for kind in ('work', 'work_fine'):
            assert line[kind] == R.add(*(e[kind] for e in line['ends'].values()))
        J = R.evaluate(end['q'], family, case).J
        np.testing.assert_allclose(end['H'], J.T@J, rtol=1e-9)
        json.dumps(line, allow_nan=False)


def test_family_D_runs_to_an_edge_on_FEW_seed_0():
    case, ends = R.open_case(RUN, (0, 'few')), R.passing_ends(RUN, (0, 'few'))
    line = R.refit_end(case, ends[0], F.D)
    assert 'H' not in line['ends'][line['counts']]
    assert line['outcome'] == R.EDGE and line['ends'][line['counts']]['slowest'] < R.CUSP


# --- the retry and the read-only loader ----------------------------------------------------------------------

def test_the_retry_is_the_refit_from_the_start_left_out(monkeypatch):
    seen = []
    monkeypatch.setattr(R, 'refit', lambda q, family, case: seen.append(np.array(q)) or dict(outcome=R.CANDIDATE, work=dict(R.NO_WORK, factorisations=7), work_fine=dict(R.NO_WORK)))
    record = stored()
    for start in ('nearest', 'cut'):
        line = R.retry_end(small_case(), record, F.A, start)
        assert (line['start'], line['outcome'], line['work']['factorisations'], line['index']) == (start, R.CANDIDATE, 7, record['index'])
    state = R.S.State.from_record(record['state'])
    np.testing.assert_array_equal(seen[0], F.nearest(state, F.A)[0])
    np.testing.assert_array_equal(seen[1], F.cut(state, F.A))


def test_a_case_is_loaded_without_writing(tmp_path, monkeypatch):
    monkeypatch.setattr(R.L, 'prepare', lambda *a: pytest.fail('prepare can make a case'))
    kept = R.L.case_folder(RUN, (0, 'middle'))/'case.json'
    folder = R.L.case_folder(tmp_path, (0, 'middle'))
    folder.mkdir(parents=True)
    (folder/'case.json').write_text(kept.read_text())
    assert R.open_case(tmp_path, (0, 'middle')).seed == 0
    for change in (dict(seed=1), dict(settings={}), dict(traces=[[0, 0]])):
        (tmp_path/str(change)[:12]).mkdir()
        other = R.L.case_folder(tmp_path/str(change)[:12], (0, 'middle'))
        other.mkdir(parents=True)
        (other/'case.json').write_text(json.dumps(dict(json.loads(kept.read_text()), **change)))
        with pytest.raises(ValueError, match='other settings'):
            R.open_case(tmp_path/str(change)[:12], (0, 'middle'))
