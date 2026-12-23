"""Checks of Part C: the pair, the starts, the shared states, the permittivity gaps and the counts."""
from dataclasses import replace

import numpy as np
import pytest

from experiments.tell_missed_from_ambiguous import gaps as G     # first: limits the threads
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S


def end(index, misfit, permittivity, area=1.):
    return dict(index=index, misfit=misfit, misfit_fine=misfit, count=20, area=area, valid=True, problem=None, state=dict(permittivity=permittivity))


def test_the_pair_is_the_best_end_and_the_best_whose_contrast_differs():
    # Contrasts 6, 7, 9, 4.5 and 20: the area plays no part, and an end that fails the check is no rival.
    first, rival = G.choose_pair([end(0, 20., 10., 5.), end(1, 10., 11.), end(2, 25., 13.), end(3, 15., 8.5), end(4, 90., 24.)])
    assert (first['index'], rival['index']) == (1, 3)
    assert G.choose_pair([end(0, 10., 10.), end(1, 20., 11., 9.)])[1] is None          # 1.17 apart, whatever the area
    assert G.on_rivals_side(8., 6., 9.) and not G.on_rivals_side(4., 6., 9.) and not G.on_rivals_side(7., 6., 9.)
    assert G.on_rivals_side(4., 6., 4.5) and not G.on_rivals_side(9., 6., 4.5)


ORDER = ['rival', 'circle', 'circle_0.80', 'circle_1.25', 'left', 'right', 'deeper', 'nearer', 'circle_0.64', 'circle_1.56']


def test_every_valid_and_different_start_is_listed_in_order():
    body = S.State([.004, .006, .12j, .03, .002], 9.)
    used, left_out = G.make_starts(body)
    assert [n for n, _ in used] == ORDER and not left_out
    assert used[5][1].coefficients[2]-used[4][1].coefficients[2] == pytest.approx(2*.0125, abs=1e-4)
    assert dict(used)['circle'].area == pytest.approx(body.area) and all(s.permittivity == 9. for _, s in used)
    # A rival that is a circle is its own circle; the reserve fills the place.
    used, left_out = G.make_starts(S.State.circle(.12j, .03, 9.))
    assert left_out == {'circle': 'same as rival'} and G.own_starts([n for n, _ in used], {})[-1] == 'deeper'
    # Near the line, starts that come too near are left out.
    used, left_out = G.make_starts(S.State.circle(.052j, .031, 9.))
    assert left_out['circle_1.25'] == 'too near the antenna line' and left_out['nearer'] == 'too near the antenna line'
    assert G.own_starts([n for n, _ in used], {}) == ['rival', 'circle_0.80', 'left', 'right', 'deeper', 'circle_0.64']


def test_a_refit_that_raised_is_replaced_by_the_next_start():
    assert G.own_starts(ORDER, {}) == ORDER[:6] == G.own_starts(ORDER, {'rival': True, 'left': True})
    assert G.own_starts(ORDER, {'circle': False}) == ORDER[:7]
    assert G.own_starts(ORDER, {'circle': False, 'deeper': False}) == ORDER[:8]
    assert G.own_starts(ORDER[:6], {'circle': False}) == ORDER[:6]                     # the list has run out


def score(old, *added):
    return {name: dict(old=old, added=list(added)) for name in G.RESOLUTIONS}


def refit(candidate, start, scores, left_out=None, ended=True, area=1.):
    return dict(candidate=candidate, start=start, left_out=left_out, scores=scores, state=[candidate, start], ended=ended, area=area)


def test_a_candidate_is_complete_with_six_ended_refits_and_the_one_from_the_rival():
    six = [refit(0, name, score(1., 1.)) for name in ORDER[:6]]
    raised = lambda name: refit(0, name, None, 'raised', False)
    assert G.why_incomplete(six+[refit(1, 'rival', None, 'raised', False)], 0) is None
    assert G.why_incomplete(six[:5]+[refit(0, 'right', None, 'crosses itself')], 0) is None       # it ended, at a state that is not valid
    assert G.why_incomplete(six[:5]+[raised('right'), refit(0, 'shared_1', score(1., 1.))], 0) == 'fewer than six starts ended'
    assert G.why_incomplete([raised('rival')]+six[1:]+[refit(0, 'deeper', score(1., 1.))], 0) == 'the refit from the rival raised'
    assert G.shared_attempts([refit(0, 'shared_1', None, 'raised', False), refit(1, 'shared_2', score(1., 1.))], 0) == ['raised', 'missing']


PAIR = dict(rival_scores=score(10., 30., 2.), area_rival=2., area_1=4.)


def test_gaps_from_scores():
    refits = [refit(0, 'rival', score(12., 20., 0.)), refit(0, 'circle', score(9., 5., 9.), area=3.),
              refit(1, 'rival', score(8., 50., 1.)), refit(1, 'left', None, 'crosses itself')]
    g = G.candidate_gaps(PAIR, refits, 0, 'fit')
    assert (g['gap'], g['from_state'], g['single_start_gap'], g['single_from_state'], g['floor'], g['raw_gap']) == (14., 'a0_circle', 32., 'a0_rival', 8., 30.)
    assert g['excess'] == 6. and g['single_start_excess'] == 24. and g['overstated'] == dict(gap=False, excess=True)
    assert (g['area_over_rival'], g['area_over_object_1']) == (1.5, .75)
    # The end of another candidate can be the best here, and the unchanged rival is always feasible.
    assert G.candidate_gaps(PAIR, refits, 1, 'fit')['from_state'] == 'a1_rival'
    alone = G.candidate_gaps(dict(PAIR, rival_scores=score(10., 1., 2.)), [refit(0, 'rival', score(12., 20., 0.))], 0, 'fit')
    assert (alone['single_start_gap'], alone['single_from_state'], alone['area_over_rival']) == (11., 'unchanged rival', 1.)
    assert G.overstated(30., 10., 9.) == dict(gap=True, excess=True)
    assert G.overstated(9.5, 9., 9.) == dict(gap=False, excess=False)      # two excesses near zero do not count


def test_the_lowest_known_end_is_descriptive():
    known = [dict(index=7, permittivity=6., area=2., scores=score(5., 6., 50.)), dict(index=9, permittivity=7., area=3., scores=score(10., 30., 2.)),
             dict(index=11, permittivity=7., area=3., scores=None)]
    assert G.lowest_known(known, 0, 'fit') == dict(misfit=11., end=7, permittivity=6., area=2.) and G.lowest_known(known, 1, 'fine')['end'] == 9
    assert G.lowest_known(known[2:], 0, 'fit') is None
    assert not any('known' in key for key in G.candidate_gaps(PAIR, [], 0, 'fit'))     # no count and no floor with it


def test_scoring_solves_are_counted_apart():
    refits = [refit(0, 'rival', score(1., 1.)), refit(0, 'left', None, 'crosses itself'), refit(0, 'right', None, 'scoring raised'), refit(0, 'circle', None, 'raised', False)]
    # Object 1 on the 9 candidates; the rival, one retained end and one known end on the 2 old traces and the 9.
    assert G.scoring_cost(PAIR, refits, [dict(scores=score(1., 1.))], 2) == dict(
        states=4, factorisations=40, forward_right_hand_sides=10*(9+3*11), states_with_unknown_work=1)


def test_the_count_reads_complete_candidates_only():
    line = lambda ended, steps, left_out=None: dict(ended=ended, steps=steps, left_out=left_out, outcome='x' if ended else None, stop='y', ended_at_cap=False)
    gap = lambda single, many: dict(gap=many, single_start_gap=single, area_over_rival=single/10, area_over_object_1=1., overstated=G.overstated(single, many, 0.))
    candidate = lambda incomplete, single: dict(incomplete=incomplete, shared=['ended', 'missing'], fit=gap(single, 10.), fine=gap(single, 11.))
    rows = [dict(rival=None, problem=None), dict(rival=3, problem='object 1 or the rival could not be scored'),
            dict(rival=3, problem=None, refits=[line(True, 0), line(False, None, 'raised'), line(True, 2)],
                 candidates=[candidate(None, 30.), candidate(None, 10.), candidate('the refit from the rival raised', 90.)])]
    c = G.count_all(rows)
    assert (c['cases'], c['eligible_cases'], c['without_rival'], c['pairs_that_could_not_be_scored']) == (3, 1, 1, 1)
    assert (c['candidates'], c['complete_candidates'], c['incomplete']) == (3, 2, {'the refit from the rival raised': 1})
    assert c['overstated'] == dict(fit=dict(gap=1, excess=1), fine=dict(gap=0, excess=0))
    assert c['area_behind_the_gap'] == dict(over_rival=[1., 2., 3.], over_object_1=[1., 1., 1.]) and G.spread([]) is None
    assert (c['refits'], c['refits_raised'], c['without_a_step'], c['shared']) == (3, 1, 1, {'ended': 3, 'missing': 3})


def test_shared_starts_are_the_two_best_different_ends_of_the_other_candidates():
    same = refit(1, 'rival', score(8., 1., 0.))
    refits = [refit(0, 'rival', score(1., 0., 0.)), same, dict(same, start='left'), refit(2, 'rival', score(9., 1., 0.)),
              refit(2, 'left', score(0., 0., 0.), 'crosses itself'), refit(2, 'right', score(30., 1., 0.))]
    assert [(r['candidate'], r['start']) for r in G.best_of_others(refits, 0)] == [(1, 'rival'), (2, 'rival')]


def real_pair(tmp_path):
    """Seed 2 on FEW with two made-up label ends: its truth as object 1 and a smaller circle of higher permittivity."""
    case, folder = (2, 'few'), L.case_folder(tmp_path, (2, 'few'))
    kept, truth = L.prepare(folder, case), S.draw_truth(2)[0]
    rival = S.State.circle(truth.coefficients[2], np.sqrt(.7*truth.area/np.pi), 4+(truth.permittivity-4)/.7)
    for i, state in enumerate((truth, rival)):
        L.write_json(folder/f'start_{i:04d}.json', dict(end(i, 10.+i, state.permittivity, state.area), state=state.record()))
    return case, kept, rival, G.prepare((str(tmp_path), case, 2))


def test_a_refit_of_a_real_pair_scores_what_it_minimised(tmp_path):
    case, kept, rival, pair = real_pair(tmp_path)
    assert (pair['object_1'], pair['rival'], pair['problem']) == (0, 1, None)
    for name in G.RESOLUTIONS:
        assert pair['rival_scores'][name]['old'] == pytest.approx(X.misfit(rival, kept['traces'], kept['data'], kept['eta']))
    known = G.score_known((str(tmp_path), case, 2))
    assert [k['index'] for k in known] == [1] and known[0]['scores'] == pair['rival_scores']
    record = G.refit((str(tmp_path), case, 8, 'rival', pair['rival_state']))      # the first FEW trace again
    assert record['state']['permittivity'] == rival.permittivity and [s['stage'] for s in record['stages']] == ['full_real']
    assert record['ended'] and record['steps'] > 0 and record['misfit'] < G.total(pair['rival_scores'], 8)
    assert record['left_out'] is None and G.total(record['scores'], 8) == pytest.approx(record['misfit'], rel=1e-9)
    assert record['area_over_rival']*pair['area_rival'] == pytest.approx(record['area'])


def test_a_raised_refit_has_not_ended_and_its_valid_state_is_kept(tmp_path, monkeypatch):
    case, _, _, pair = real_pair(tmp_path)
    task, fit = (str(tmp_path), case, 8, 'rival', pair['rival_state']), X.fit_line
    monkeypatch.setattr(X, 'fit_line', lambda *a, **k: replace(fit(*a, **k), outcome='EXCEPTION'))
    record = G.refit(task)                                  # the runner caught an exception and returned its last state
    assert not record['ended'] and record['left_out'] is None and record['scores']

    def broken(*a, **k):
        raise ValueError('broken')
    monkeypatch.setattr(X, 'fit_line', broken)
    record = G.refit(task)
    assert not record['ended'] and record['left_out'] == 'raised' and 'broken' in record['traceback']
    wanted, seventh = G.Gaps(tmp_path, [case], 2).wanted(case), pair['starts'][6][0]
    assert f'a8_{seventh}' in wanted and f'a7_{seventh}' not in wanted                 # only candidate 8 needs a seventh start

    def no_memory(*a, **k):
        raise MemoryError
    monkeypatch.setattr(X, 'fit_line', no_memory)
    with pytest.raises(MemoryError):
        G.refit(task)
