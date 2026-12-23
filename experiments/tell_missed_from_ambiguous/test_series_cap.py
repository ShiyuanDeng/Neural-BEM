"""Checks of the measurement of the log series, on two short development fits."""
import json

import pytest

from experiments.tell_missed_from_ambiguous import series_cap as SC     # first: limits the threads
from experiments.tell_missed_from_ambiguous import label as L


def test_the_hook_notes_every_series_and_leaves_the_solver_as_it_was(monkeypatch):
    lengths = iter((10, 5000, 300))
    monkeypatch.setattr(SC, 'log_modulus', lambda: (None, dict(degree=next(lengths))))
    hook = SC.Longest()
    for _ in range(3):
        hook()
    assert (hook.degree, hook.terms, hook.outlines, list(hook.passed)) == (5000, 5310, 3, [4096])


def test_a_replay_is_the_first_fit_again_and_a_cap_is_noticed(tmp_path, monkeypatch):
    monkeypatch.setattr(L, 'SETTINGS', L.X.FitSettings(wall_limit=False, ladder=False, final_iterations=3))
    source, case = tmp_path/'cases', (3, 'few')
    folder = L.case_folder(tmp_path, case)
    first = L.fit_task((str(folder), case, 1))
    found = SC.find([source])
    assert found[3, 'few', 0] is None and found[3, 'few', 1]['state'] == first['state']            # start 0 has no record: it never ended
    (tmp_path/'fits').mkdir()
    again = SC.replay((str(tmp_path/'fits'), 3, 'few', 1, 131072))
    assert SC.a1_geometry.log_modulus is SC.log_modulus and (again['state'], again['misfit']) == (first['state'], first['misfit'])
    assert not again['met_the_cap'] and again['terms'] >= again['degree'] > 0
    short = SC.replay((str(tmp_path/'fits'), 3, 'few', 1, again['degree']-1))
    assert short['met_the_cap'] and short['outlines'] <= again['outlines']
    L.write_json(tmp_path/'fits.json', dict(cap=again['degree']-1, fits=[[3, 'few', 1, dict(found[3, 'few', 1])]]))
    counts = SC.collect(tmp_path)['layouts']['few']
    side = counts['passing' if first['valid'] and SC.C.passes(first) else 'others']
    assert (side['fits'], side['met_the_replay_cap']) == (1, 1) and json.loads((tmp_path/'series_cap.json').read_text())


def test_test_seeds_are_refused(tmp_path):
    (tmp_path/'seed0100_few').mkdir()
    with pytest.raises(ValueError, match='Development seeds only'):
        SC.find([tmp_path])
