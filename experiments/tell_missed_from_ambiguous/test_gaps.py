"""Checks of Part C: the pair, the starts, the shared states and the gaps."""
import numpy as np
import pytest

from experiments.tell_missed_from_ambiguous import gaps as G     # first: limits the threads
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S


def end(index, misfit, area):
    return dict(index=index, misfit=misfit, misfit_fine=misfit, count=20, area=area, valid=True)


def test_the_pair_is_the_best_end_and_the_best_that_differs():
    first, rival = G.choose_pair([end(0, 20., 1.), end(1, 10., 1.1), end(2, 25., 1.5), end(3, 15., .8), end(4, 90., 3.)])
    assert (first['index'], rival['index']) == (1, 3)
    # Two ends can differ from each other while neither differs from object 1.
    assert G.choose_pair([end(0, 10., 1.2), end(1, 20., 1.), end(2, 20., 1.4)])[1] is None
    assert G.on_rivals_side(1.3, 1., 1.6) and not G.on_rivals_side(.7, 1., 1.6) and not G.on_rivals_side(1.2, 1., 1.6)
    assert G.on_rivals_side(.7, 1., .5) and not G.on_rivals_side(1.4, 1., .5)


def test_six_different_starts_with_the_reserve_in_order():
    body = S.State([.004, .006, .12j, .03, .002], 9.)
    used, left_out = G.make_starts(body)
    assert [n for n, _ in used] == ['rival', 'circle', 'circle_0.80', 'circle_1.25', 'left', 'right'] and not left_out
    assert used[5][1].coefficients[2]-used[4][1].coefficients[2] == pytest.approx(2*.0125, abs=1e-4)
    assert dict(used)['circle'].area == pytest.approx(body.area) and all(s.permittivity == 9. for _, s in used)
    # A rival that is a circle is its own circle; the reserve fills the place.
    used, left_out = G.make_starts(S.State.circle(.12j, .03, 9.))
    assert left_out == {'circle': 'same as rival'} and [n for n, _ in used][-1] == 'deeper'
    # Near the line, starts that come too near are left out; the number is not lowered silently.
    used, left_out = G.make_starts(S.State.circle(.052j, .031, 9.))
    assert left_out['circle_1.25'] == 'too near the antenna line' and left_out['nearer'] == 'too near the antenna line'
    assert [n for n, _ in used] == ['rival', 'circle_0.80', 'left', 'right', 'deeper', 'circle_0.64']


def score(old, *added):
    return {name: dict(old=old, added=list(added)) for name in G.RESOLUTIONS}


def refit(candidate, start, scores, left_out=None):
    return dict(candidate=candidate, start=start, left_out=left_out, scores=scores, state=[candidate, start])


def test_gaps_from_scores():
    refits = [refit(0, 'rival', score(12., 20., 0.)), refit(0, 'circle', score(9., 5., 9.)),
              refit(1, 'rival', score(8., 50., 1.)), refit(1, 'left', None, "not on the rival's side")]
    known = [dict(index=7, scores=score(5., 6., 50.)), dict(index=9, scores=score(10., 30., 2.))]
    g = G.candidate_gaps(score(10., 30., 2.), refits, known, 0, 'fit')
    assert (g['gap'], g['from_state'], g['single_start_gap'], g['floor'], g['raw_gap']) == (14., 'a0_circle', 32., 8., 30.)
    assert g['excess'] == 6. and g['single_start_excess'] == 24. and g['overstated'] == dict(gap=False, excess=True)
    # A label end lower than every refit: 32 against 11, and against 11 - 5 above its own floor.
    assert (g['lowest_known'], g['lowest_known_end'], g['floor_with_known']) == (11., 7, 5.)
    assert g['overstated_against_known'] == dict(gap=False, excess=True)
    # The end of another candidate can be the best here, and the unchanged rival is always feasible.
    assert G.candidate_gaps(score(10., 30., 2.), refits, known, 1, 'fit')['from_state'] == 'a1_rival'
    assert G.candidate_gaps(score(10., 1., 2.), [refit(0, 'rival', score(12., 20., 0.))], known, 0, 'fit')['single_start_gap'] == 11.
    assert G.overstated(30., 10., 9.) == dict(gap=True, excess=True)
    assert G.overstated(9.5, 9., 9.) == dict(gap=False, excess=False)      # two excesses near zero do not count


def test_shared_starts_are_the_two_best_different_ends_of_the_other_candidates():
    same = refit(1, 'rival', score(8., 1., 0.))
    refits = [refit(0, 'rival', score(1., 0., 0.)), same, dict(same, start='left'), refit(2, 'rival', score(9., 1., 0.)),
              refit(2, 'left', score(0., 0., 0.), 'crosses itself'), refit(2, 'right', score(30., 1., 0.))]
    assert [(r['candidate'], r['start']) for r in G.best_of_others(refits, 0)] == [(1, 'rival'), (2, 'rival')]


def test_a_refit_of_a_real_pair_scores_what_it_minimised(tmp_path):
    """Seed 2 on FEW with two made-up label ends: its truth as object 1 and a smaller circle as the rival."""
    case, folder = (2, 'few'), L.case_folder(tmp_path, (2, 'few'))
    kept, truth = L.prepare(folder, case), S.draw_truth(2)[0]
    rival = S.State.circle(truth.coefficients[2], np.sqrt(.7*truth.area/np.pi), 4+(truth.permittivity-4)/.7)
    for i, state in enumerate((truth, rival)):
        L.write_json(folder/f'start_{i:04d}.json', dict(end(i, 10.+i, state.area), state=state.record()))
    pair = G.prepare((str(tmp_path), case, 2))
    assert (pair['object_1'], pair['rival']) == (0, 1)
    for name in G.RESOLUTIONS:
        assert pair['rival_scores'][name]['old'] == pytest.approx(X.misfit(rival, kept['traces'], kept['data'], kept['eta']))
    known = G.score_known((str(tmp_path), case, 2))
    assert [k['index'] for k in known] == [1] and known[0]['scores'] == pair['rival_scores']
    record = G.refit((str(tmp_path), case, 8, 'rival', pair['rival_state']))      # the first FEW trace again
    assert record['state']['permittivity'] == rival.permittivity and [s['stage'] for s in record['stages']] == ['full_real']
    assert record['steps'] > 0 and record['misfit'] < G.total(pair['rival_scores'], 8)
    assert (record['scores'] is None) == (record['left_out'] is not None)
    if record['scores']:
        assert G.total(record['scores'], 8) == pytest.approx(record['misfit'], rel=1e-9)
