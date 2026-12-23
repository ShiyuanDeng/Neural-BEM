"""Checks of the measurement of the log series, on two short development fits."""
import json

import pytest

from experiments.tell_missed_from_ambiguous import series_cap as SC     # first: limits the threads
from experiments.tell_missed_from_ambiguous import label as L


def series_of(monkeypatch, *lengths):
    """The solver's routine replaced by one that needs the given lengths and respects its limit."""
    left = iter(lengths)

    def log_modulus(ww, band, tolerance, max_degree, workers):
        degree = next(left)
        SC.a1_geometry.checks.require_log_degree(degree, max_degree, 1., 2.)
        return None, dict(degree=degree)
    monkeypatch.setattr(SC, 'log_modulus', log_modulus)


def test_the_hook_adds_up_the_series_and_hands_on_what_is_left(monkeypatch):
    series_of(monkeypatch, 10, 5000, 300, 900_000, 200_000, 7_000_000)
    hook = SC.Series(8_000_000)
    for _ in range(5):
        hook(None, 3)
    assert (hook.degree, hook.terms, hook.outlines) == (900_000, 1_105_310, 5)
    assert hook.passed[4096][1] == 2 and hook.passed[524288][1] == 4 and {n: seen[1] for n, seen in hook.sums.items()} == {1_000_000: 5}
    with pytest.raises(ValueError, match='more than 6894690 Chebyshev terms'):
        hook(None, 3)
    assert hook.terms == 1_105_310 and {n: seen[1] for n, seen in hook.sums.items()} == {1_000_000: 5, 2_000_000: 6, 4_000_000: 6, 8_000_000: 6}
    # The solver's own cap on one series still acts, and is not taken for the budget.
    series_of(monkeypatch, 500)
    hook = SC.Series(1000)
    with pytest.raises(ValueError, match='more than 400 '):
        hook(None, 3, max_degree=400)
    assert hook.sums == {}


def test_a_bound_changes_a_replay_only_if_it_is_met(tmp_path, monkeypatch):
    monkeypatch.setattr(L, 'SETTINGS', L.X.FitSettings(wall_limit=False, ladder=False, final_iterations=3))
    case, fits = (3, 'few'), tmp_path/'fits'
    first = L.fit_task((str(L.case_folder(tmp_path, case)), case, 1))
    found = SC.find([tmp_path/'cases'])
    assert found[3, 'few', 0] is None and found[3, 'few', 1]['state'] == first['state']            # start 0 has no record: it never ended
    fits.mkdir()
    free = SC.replay((str(fits), *case, 1, None, None))
    assert SC.a1_geometry.log_modulus is SC.log_modulus and SC.X.fit is SC.solver_fit
    assert (free['state'], free['misfit'], free['misfit_fine']) == tuple(first[k] for k in ('state', 'misfit', 'misfit_fine'))
    assert not free['met_the_bound'] and free['terms'] > free['degree'] > 0
    exact, short, capped = (SC.replay((str(fits), *case, 1, cap, budget)) for cap, budget in (
        (None, free['terms']), (None, free['terms']-1), (free['degree']-1, None)))
    assert exact['state'] == free['state'] and not exact['met_the_bound'] and exact['outlines'] == free['outlines']
    # One term less stops the last outline; the final misfit and the fine check are still computed.
    assert short['met_the_bound'] and short['outlines'] == free['outlines'] and short['misfit_fine'] is not None
    assert short['terms'] < free['terms'] and capped['met_the_bound']


def test_the_order_and_the_counts(tmp_path):
    first = lambda passes, seconds: dict(passes=passes, seconds=seconds, state='s', misfit=1., misfit_fine=1.)
    found = {(1, 'few', 0): first(False, 9.), (1, 'few', 1): dict(first(True, 2.), misfit_fine=float('nan')), (1, 'many', 2): None, (1, 'few', 3): first(True, 5.)}
    assert SC.in_order(found) == [(1, 'few', 3), (1, 'few', 1), (1, 'many', 2), (1, 'few', 0)]
    (tmp_path/'fits').mkdir()
    L.write_json(tmp_path/'fits.json', dict(cap=None, budget=8, fits=[[*k, found[k]] for k in SC.in_order(found)]))
    for (seed, layout, index), terms in zip(SC.in_order(found), (5, 3_000_000)):
        L.write_json(tmp_path/'fits'/f'seed0001_few_{index:04d}.json', dict(
            seed=1, layout=layout, index=index, kind='passes', passes=True, state='s', misfit=1., misfit_fine=float('nan') if index == 1 else 1., degree=terms, terms=terms, outlines=1,
            met_the_bound=False, terms_passed={str(n): [0., 1] for n in SC.SUMS if terms > n}, seconds=1., stages=[]))
    result = SC.collect(tmp_path)
    few = result['layouts']['few']['passing']
    assert (result['replayed'], result['passing_left'], few['fits'], few['other_end_without_meeting_it']) == (2, 0, 2, 0)
    assert few['terms_above'] == {1_000_000: 1, 2_000_000: 1, 4_000_000: 0, 8_000_000: 0} and few['series_above'][524288] == 1
    assert json.loads((tmp_path/'series_cap.json').read_text())['fits'] == 4


def test_test_seeds_are_refused(tmp_path):
    (tmp_path/'seed0100_few').mkdir()
    with pytest.raises(ValueError, match='Development seeds only'):
        SC.find([tmp_path])
