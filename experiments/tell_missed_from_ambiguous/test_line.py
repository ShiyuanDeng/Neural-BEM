"""Checks of the E2 scene, data, fit and many-start search.

    PYTHONPATH=solvers:. python -m pytest experiments/tell_missed_from_ambiguous -q
"""
import json

import numpy as np
import pytest

from experiments.tell_missed_from_ambiguous import many_starts as MS     # first: limits the threads
from experiments.tell_missed_from_ambiguous import line_data as D
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S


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


def test_a_failed_fine_check_keeps_the_end_and_an_infrastructure_error_writes_nothing(tmp_path, monkeypatch):
    case = D.make_case(0, S.LAYOUTS['few'])
    task = dict(folder=str(tmp_path), index=1, seed=0, traces=case.traces, data=case.data, eta=case.eta,
                settings=dict(ladder=False, final_iterations=1))
    real = X.misfit

    def failing(error):
        def misfit(*args, fine=False, **options):
            if fine:
                raise error
            return real(*args, **options)
        return misfit

    monkeypatch.setattr(X, 'misfit', failing(ValueError('made up')))
    record = MS.fit_start(task)
    assert record['valid'] and record['problem'] is None and record['fine_problem'] == 'exception'
    assert 'misfit_fine' not in record and 'made up' in record['fine_traceback'] and record['state']
    (tmp_path/'start_0001.json').unlink()
    monkeypatch.setattr(X, 'misfit', failing(MemoryError('made up')))
    with pytest.raises(MemoryError):
        MS.fit_start(task)
    assert not list(tmp_path.iterdir())


def test_an_infrastructure_error_inside_the_runner_is_raised_again():
    trace = 'Traceback (most recent call last):\n  File "x", line 1, in y\n    z\n'
    with pytest.raises(MemoryError):
        X.raise_infrastructure(dict(outcome='EXCEPTION', detail=trace+'numpy.core._exceptions._ArrayMemoryError: Unable to allocate 8 GiB\n'))
    with pytest.raises(OSError):
        X.raise_infrastructure(dict(outcome='EXCEPTION', detail=trace+'FileNotFoundError: [Errno 2] gone\n'))
    X.raise_infrastructure(dict(outcome='EXCEPTION', detail=trace+'ValueError: a number\n'))
    X.raise_infrastructure(dict(outcome='COMPLETED_SCHEDULE', detail=None))
