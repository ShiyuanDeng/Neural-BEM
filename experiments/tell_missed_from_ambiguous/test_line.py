"""Checks of the E2 scene, data, fit and many-start search.

    PYTHONPATH=solvers:. python -m pytest experiments/tell_missed_from_ambiguous -q
"""
import json

import numpy as np
import pytest

from experiments.tell_missed_from_ambiguous import many_starts as MS     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import failures as F
from experiments.tell_missed_from_ambiguous import gaps as G
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_data as D
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous import series_cap as SC


def test_antennas_are_distinct_and_layouts_are_mirror_images():
    assert np.abs(S.TRANSMITTER_X[:, None]-S.RECEIVER_X).min() > 0.01
    for traces in S.LAYOUTS.values():
        t, r = S.antennas(traces)
        pairs = {(round(a, 9)+0., round(b, 9)+0.) for a, b in zip(t[:, 0], r[:, 0])}
        assert pairs == {(-a+0., -b+0.) for a, b in pairs}
    with pytest.raises(ValueError):
        S.check_traces([(0, 20)])


def test_truths_are_repeatable_valid_and_in_range():
    for seed in range(50):
        state, _ = S.draw_truth(seed)
        assert np.array_equal(state.coefficients, S.draw_truth(seed)[0].coefficients)
        assert S.valid(state) and state.points().imag.min() >= S.MINIMUM_DEPTH
        assert S.RADIUS[0] <= abs(state.coefficients[3]) <= S.RADIUS[1]
        assert S.PERMITTIVITY[0] <= state.permittivity <= S.PERMITTIVITY[1]


def test_invalid_states_are_named():
    assert S.valid(S.State.circle(.12j, .03, 8.))
    assert S.state_problem(S.State([0, .05, .12j, .03, 0], 8.)) == 'not anticlockwise'
    assert S.state_problem(S.State([.03, 0, .12j, .03, 0], 8.)) in ('crosses itself', 'not anticlockwise')
    assert S.state_problem(S.State([0, 0, .12j, .02, .02], 8.)) == 'crosses itself'
    assert S.state_problem(S.State.circle(.04j, .03, 8.)) == 'too near the antenna line'
    assert S.state_problem(S.State.circle(.12j, .03, 4.1)) == 'permittivity out of range'


def test_area_and_record_round_trip():
    state, _ = S.draw_truth(3)
    z = state.points(4096)
    assert state.area == pytest.approx(.5*np.sum(z.real*np.roll(z.imag, -1)-z.imag*np.roll(z.real, -1)), rel=1e-5)
    again = S.State.from_record(json.loads(json.dumps(state.record())))
    assert np.array_equal(again.coefficients, state.coefficients) and again.permittivity == state.permittivity


def test_modal_prediction_matches_the_nodal_data_at_both_resolutions():
    for seed in range(3):
        state, _ = S.draw_truth(seed)
        clean, _ = D.clean_fields(state, S.LAYOUTS['many'])
        for fine in (False, True):
            assert np.linalg.norm(X.predict(state, S.LAYOUTS['many'], fine=fine)-clean) < 1e-10*np.linalg.norm(clean)


def test_noise_size_and_added_traces_keep_the_old_data():
    case = D.make_case(1, S.LAYOUTS['few'])
    assert case.eta == pytest.approx(.05*np.sqrt(np.mean(np.r_[case.clean.real.ravel(), case.clean.imag.ravel()]**2)))
    more = case.measure(case.traces+((0, 1),))
    assert more.shape == (5, 3) and np.array_equal(more[:, :2], case.data)
    many = D.unit_noise(1, [(t, r) for t in range(21) for r in range(20)])
    assert np.std(np.r_[many.real.ravel(), many.imag.ravel()]) == pytest.approx(1, abs=.03)
    # M at the truth is the squared length of the unit noise.
    assert X.misfit(case.truth, case.traces, case.data, case.eta) == pytest.approx(
        np.sum(np.abs(D.unit_noise(1, case.traces))**2), rel=1e-6)


def test_starts_are_repeatable_and_do_not_read_the_truth():
    case = D.make_case(0, S.LAYOUTS['few'])
    first, again = (MS.start(0, 7, case.traces, case.data) for _ in range(2))
    assert np.array_equal(first.coefficients, again.coefficients) and first.permittivity == again.permittivity
    default = MS.start(0, 0, case.traces, case.data)
    assert abs(default.coefficients[3]) == pytest.approx(.065) and default.coefficients[2] == .12j
    assert all(S.valid(MS.start(5, i, case.traces, case.data)) for i in range(1, 100))


def test_search_writes_records_keeps_them_and_refuses_other_settings(tmp_path, monkeypatch):
    case = D.make_case(0, S.LAYOUTS['few'])
    quick = X.FitSettings(ladder=False, final_iterations=1)
    records = MS.search(case, 2, 1, tmp_path, quick)
    assert [r['index'] for r in records] == [0, 1] and all(r['count'] == 20 for r in records)
    assert 'truth' not in (tmp_path/'search.json').read_text()
    stamp = (tmp_path/'start_0001.json').stat().st_mtime_ns
    assert MS.search(case, 2, 1, tmp_path, quick) == records
    assert (tmp_path/'start_0001.json').stat().st_mtime_ns == stamp
    with pytest.raises(ValueError):
        MS.search(case, 2, 1, tmp_path, X.FitSettings(ladder=False, final_iterations=2))
    assert MS.summary(records)['starts'] == 2


def test_held_permittivity_stays_and_misfit_is_that_of_the_returned_state():
    case = D.make_case(1, S.LAYOUTS['few'])
    result = X.fit_line(case.traces, case.data, case.eta, S.State.circle(-.02+.11j, .025, 8.), permittivity=11.,
                        settings=X.FitSettings(ladder=False, final_iterations=3))
    assert result.state.permittivity == 11.
    assert result.misfit == pytest.approx(X.misfit(result.state, case.traces, case.data, case.eta))
    # The solver's own loss of the last stage is M up to one constant.
    scale = np.sum(np.abs(case.data)**2)/case.eta**2
    assert 2*scale*result.stages[-1]['loss'] == pytest.approx(result.misfit, rel=1e-6)


def test_log_series_cap_ends_the_fit_with_a_usable_state_and_is_counted():
    case = D.make_case(1, S.LAYOUTS['few'])
    begin = MS.start(1, 11, case.traces, case.data)         # this start passes through a nearly self-touching outline
    result = X.fit_line(case.traces, case.data, case.eta, begin, settings=X.FitSettings(log_degree_cap=256))
    assert result.cap_hits == 1 and result.outcome == 'NUMERICAL_FAILURE' and result.problem is None
    assert result.misfit == pytest.approx(X.misfit(result.state, case.traces, case.data, case.eta))
    assert X.fit_line(case.traces, case.data, case.eta, begin,
                      settings=X.FitSettings(ladder=False, final_iterations=1)).cap_hits == 0


def test_later_options_are_off_by_default_and_keep_old_folders():
    assert X.policy(X.DEFAULT).fit_seconds == 1800. and X.policy(X.FitSettings(wall_limit=False)).fit_seconds == np.inf
    # The settings record of the first searches (commit 7c7ca4478), so their folders still continue.
    assert X.DEFAULT.described() == dict(update_modes=3, noise_factor=1.1, step_control='coefficient', ladder=True,
                                         final_iterations=22, trace_cutoff=24, workspace=48, log_degree_cap=None)
    changed = X.FitSettings(wall_limit=False, stages='full_only')
    assert X.FitSettings(**json.loads(json.dumps(changed.described()))) == changed
    with pytest.raises(ValueError):
        X.FitSettings(stages='ladder')


def test_no_wall_limit_gives_the_same_fit():
    case = D.make_case(1, S.LAYOUTS['few'])
    begin = MS.start(1, 2, case.traces, case.data)
    limited, free = (X.fit_line(case.traces, case.data, case.eta, begin, settings=X.FitSettings(wall_limit=w))
                     for w in (True, False))
    assert np.array_equal(limited.state.coefficients, free.state.coefficients) and limited.outcome == free.outcome
    assert limited.state.permittivity == free.state.permittivity and limited.misfit == free.misfit


def test_full_only_is_one_stage_at_the_band_with_its_own_cap():
    case = D.make_case(1, S.LAYOUTS['few'])
    begin = S.State.circle(-.02+.11j, .025, 8.)
    settings = X.FitSettings(noise_factor=0., stages='full_only', wall_limit=False)
    result = X.fit_line(case.traces, case.data, case.eta, begin, permittivity=11., settings=settings)
    assert [(s['stage'], s['M']) for s in result.stages] == [('full_real', 3)] and result.state.permittivity == 11.
    held = S.State(begin.coefficients, 11.)
    assert result.misfit < X.misfit(held, case.traces, case.data, case.eta)
    short = X.fit_line(case.traces, case.data, case.eta, begin, permittivity=11.,
                       settings=X.FitSettings(noise_factor=0., stages='full_only', full_only_iterations=2))
    assert short.stages[0]['stop'] == 'maximum_iterations' and short.stages[0]['accepted'] <= 2


TRACE = 'Traceback (most recent call last):\n  File "x", line 1, in y\n    z\n'
CHAIN = '\nThe above exception was the direct cause of the following exception:\n\n'


@pytest.mark.parametrize('text, kind', [
    (TRACE+'ValueError: Graf expansion needs more than 1024 orders', 'numerical'),          # the one failed check of 6,477 development fits
    (TRACE+'numpy.linalg.LinAlgError: Singular matrix', 'numerical'),
    (TRACE+'torch._C._LinAlgError: linalg.solve: singular', 'numerical'),
    (TRACE+'ValueError: a'+CHAIN+TRACE+'bem_inverse.errors.UpdateRefused: b: c', 'numerical'),
    (TRACE+"RuntimeError: DefaultCPUAllocator: can't allocate memory: you tried to allocate 8 bytes", 'resource'),
    (TRACE+'numpy.core._exceptions._ArrayMemoryError: Unable to allocate 8 GiB', 'resource'),
    (TRACE+'MemoryError: foo\ninfo', 'resource'),
    (TRACE+'MemoryError', 'resource'),
    (TRACE+'FileNotFoundError: [Errno 2] gone', 'resource'),
    (TRACE+'MemoryError'+CHAIN+TRACE+'ValueError: wrapped', 'resource'),
    (TRACE+"RuntimeError: can't start new thread", 'resource'),
    (TRACE+'KeyError: 3', 'unknown'),
    (TRACE+'KeyError: 3'+CHAIN+TRACE+'ValueError: wrapped', 'unknown'),
    (TRACE+'json.decoder.JSONDecodeError: Expecting value', 'unknown'),
    ('no traceback at all', 'unknown'),
])
def test_an_error_is_read_from_its_traceback(text, kind):
    assert F.kind_of(text) == kind


def allocator():
    raise RuntimeError("DefaultCPUAllocator: can't allocate memory: you tried to allocate 8 bytes")


def wrapped():
    try:
        raise MemoryError('made up')
    except MemoryError as exc:
        raise ValueError('wrapped') from exc


def unknown():
    raise KeyError('made up')


def numerical():
    raise ValueError('made up')


def one_fit(tmp_path, index=1):
    case = D.make_case(0, S.LAYOUTS['few'])
    return dict(folder=str(tmp_path), index=index, seed=0, traces=case.traces, data=case.data, eta=case.eta,
                settings=dict(ladder=False, final_iterations=1))


def fails_in(monkeypatch, place, fail):
    """Let one of the four places of a fit fail: its start, the fit, the final misfit or the fine check."""
    if place in ('start', 'fit'):
        monkeypatch.setattr(*((MS, 'default_start') if place == 'start' else (X, 'fit')), lambda *a, **k: fail())
        return
    real = X.modal_muller.forward_solve
    seen, misfit = [], X.misfit

    def counted_misfit(*args, fine=False, **options):
        def solve(*a, **k):                             # the third frequency fails
            seen.append(1)
            return fail() if len(seen) == 3 else real(*a, **k)
        if fine == (place == 'check'):
            monkeypatch.setattr(X.modal_muller, 'forward_solve', solve)
        try:
            return misfit(*args, fine=fine, **options)
        finally:
            monkeypatch.setattr(X.modal_muller, 'forward_solve', real)

    monkeypatch.setattr(X, 'misfit', counted_misfit)


@pytest.mark.parametrize('fail', (allocator, wrapped, unknown))
@pytest.mark.parametrize('place', ('start', 'fit', 'final', 'check'))
def test_an_error_that_is_not_numerical_writes_no_record_wherever_it_happens(place, fail, tmp_path, monkeypatch):
    fails_in(monkeypatch, place, fail)
    with pytest.raises((RuntimeError, ValueError, KeyError)):
        MS.fit_start(one_fit(tmp_path, index=0))
    assert not list(tmp_path.iterdir())


def test_a_numerical_failure_is_recorded_with_the_work_that_ended(tmp_path, monkeypatch):
    places = {}
    for place in ('start', 'fit', 'final', 'check'):
        with monkeypatch.context() as patch:
            fails_in(patch, place, numerical)
            record = MS.fit_start(one_fit(tmp_path, index=0))
        places[place] = record, L.work_of(record)
    for place in ('start', 'fit'):
        record, work = places[place]
        assert record['problem'] == 'exception' and 'made up' in record['traceback'] and work['factorisations'] is None
    # The default start's own solve is kept once the start is made, with its time.
    assert [places[p][1]['start_factorisations'] for p in places] == [0, 1, 1, 1]
    assert places['fit'][1]['start_right_hand_sides'] == 2 and places['fit'][0]['start_seconds'] > 0
    record, work = places['final']
    assert record['valid'] and np.isnan(record['misfit']) and 'made up' in record['final_traceback'] and C.end_kind(record) == C.UNCHECKED
    whole = places['check'][0]
    assert whole['work']['final_misfit_solves'] == 5 and record['work']['final_misfit_solves'] == 2
    assert whole['work']['factorisations']-record['work']['factorisations'] == 3
    assert whole['work']['forward_right_hand_sides']-record['work']['forward_right_hand_sides'] == 3*2
    record, work = places['check']
    assert record['valid'] and record['fine_problem'] == 'exception' and 'made up' in record['fine_traceback'] and record['state']
    assert 'misfit_fine' not in record and (work['fine_factorisations'], work['fine_right_hand_sides']) == (2, 4)
    assert all(work['unknown_work'] == 1 for _, work in places.values())
    whole = MS.fit_start(one_fit(tmp_path, index=0))
    assert L.work_of(whole)['unknown_work'] == 0 and L.work_of(whole)['fine_factorisations'] == 5


def test_an_error_the_runner_returns_is_raised_unless_it_is_numerical(tmp_path, monkeypatch):
    real = X.fit
    for error, recorded in ((TRACE+'MemoryError: foo\ninfo', False), (TRACE+"RuntimeError: DefaultCPUAllocator: can't allocate memory", False),
                            (TRACE+'KeyError: 3', False), (TRACE+'ValueError: a number', True)):
        monkeypatch.setattr(X, 'fit', lambda *a, **k: dict(real(*a, **k), outcome='EXCEPTION', detail=error))
        if recorded:
            assert MS.fit_start(one_fit(tmp_path))['outcome'] == 'EXCEPTION'
        else:
            with pytest.raises(F.NotNumerical):
                MS.fit_start(one_fit(tmp_path))
            assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('seed, layout, index', ((0, 'few', 1), (1, 'middle', 2), (3, 'many', 0)))
def test_the_series_budget_counts_what_a_hook_on_the_routine_counts(seed, layout, index, monkeypatch):
    case = D.make_case(seed, S.LAYOUTS[layout])
    begin, real, degrees, contexts = MS.start(seed, index, case.traces, case.data), SC.a1_geometry.log_modulus, [], []
    make = X.physics
    monkeypatch.setattr(X, 'physics', lambda *a, **k: contexts.append(make(*a, **k)) or contexts[-1])

    def hook(*arguments):
        result = real(*arguments)
        degrees.append(result[1]['degree'])
        return result

    def fit(budget):
        contexts.clear()
        degrees.clear()
        return X.fit_line(case.traces, case.data, case.eta, begin, settings=X.FitSettings(series_budget=budget))

    monkeypatch.setattr(SC.a1_geometry, 'log_modulus', hook)
    free = fit(None)
    terms, last = sum(degrees[:-1]), degrees[-1]                          # the last series is that of the final misfit
    assert free.series_terms == terms > last and not free.met_budget and len(contexts) == 2
    exact = fit(terms)                                                    # a budget that is just enough changes nothing
    assert np.array_equal(exact.state.coefficients, free.state.coefficients) and (exact.misfit, exact.met_budget) == (free.misfit, False)
    short = fit(terms//2)
    assert short.met_budget and short.outcome == 'NUMERICAL_FAILURE' and short.cap_hits == 1 and short.series_terms <= terms//2
    assert contexts[0].settings == make(X.FitSettings(), capped=True).settings and contexts[0].settings.max_log_degree is None      # put back after the error
    # The last accepted state, with its misfit at both resolutions: checks do not count.
    assert short.misfit == X.misfit(short.state, case.traces, case.data, case.eta)
    record = json.loads(json.dumps(short.record()))
    assert record['met_budget'] and record['series_terms'] == short.series_terms


def test_a_fit_at_the_budget_is_recorded_and_checked_like_any_other(tmp_path):
    task = one_fit(tmp_path, index=1)
    task['settings'] = dict(ladder=False, final_iterations=3, series_budget=200)
    record = MS.fit_start(task)
    assert record['met_budget'] and record['problem'] is None and np.isfinite(record['misfit_fine']) and 'traceback' not in record
    assert F.kind_of(TRACE+'ValueError: log|W|^2 needs more than 200 Chebyshev terms (beta/Lambda=0.1); curve is nearly self-touching.') == 'numerical'
    line = L.row('few', record)
    assert line['met_budget'] == 1 and line['series_terms'] == record['series_terms'] and set(line) <= set(L.FIELDS)
    assert L.SETTINGS.series_budget == G.SETTINGS.series_budget == X.SERIES_BUDGET
    assert X.FitSettings(**json.loads(json.dumps(L.SETTINGS.described()))) == L.SETTINGS


def solves_fail(monkeypatch, fail, at):
    """Let the solver's own factorisation fail at one call, so that the stage catches a ValueError as it does in a real fit."""
    real, seen = X.modal_muller.a4_fields.factorize, []

    def factorize(*arguments):
        seen.append(1)
        return fail() if len(seen) == at else real(*arguments)
    monkeypatch.setattr(X.modal_muller.a4_fields, 'factorize', factorize)


def wrapped_key_error():
    try:
        raise KeyError('made up')
    except KeyError as exc:
        raise ValueError('wrapped') from exc


@pytest.mark.parametrize('fail, inner', ((wrapped, 'MemoryError'), (wrapped_key_error, 'KeyError')))
def test_an_error_kept_inside_a_stage_is_raised_unless_it_is_numerical(fail, inner, tmp_path, monkeypatch):
    returned, real = [], X.fit
    monkeypatch.setattr(X, 'fit', lambda *a, **k: returned.append(real(*a, **k)) or returned[-1])
    solves_fail(monkeypatch, fail, at=7)
    with pytest.raises(F.NotNumerical, match=inner):
        MS.fit_start(one_fit(tmp_path))
    assert returned[0]['outcome'] == 'NUMERICAL_FAILURE' and returned[0]['stages'][-1]['physics_failures']       # not an EXCEPTION
    assert not list(tmp_path.iterdir())


def test_a_failed_solve_inside_a_fit_is_unknown_work_and_a_refusal_by_the_budget_is_not(tmp_path, monkeypatch):
    with monkeypatch.context() as patch:
        solves_fail(patch, numerical, at=7)
        failed = MS.fit_start(one_fit(tmp_path))
    assert failed['outcome'] == 'NUMERICAL_FAILURE' and failed['valid'] and np.isfinite(failed['misfit_fine'])
    assert failed['work']['failed_solves'] == 1 and L.work_of(failed)['unknown_work'] == 1
    assert sum(s['charged_attempts'] for s in failed['stages']) == failed['work']['factorisations']-5+1
    task = one_fit(tmp_path)
    task['settings'] = dict(ladder=False, final_iterations=3, series_budget=200)
    refused = MS.fit_start(task)
    assert refused['met_budget'] and refused['outcome'] == 'NUMERICAL_FAILURE'
    assert refused['work']['failed_solves'] == 0 and L.work_of(refused)['unknown_work'] == 0
    assert L.work_of(dict(refused, work=dict(refused['work'], failed_reciprocal_solves=1)))['unknown_work'] == 1
