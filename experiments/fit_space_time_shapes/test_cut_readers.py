"""The readers of the cut runs, on hand-written rows: plan 04's rule 6 and plan 03's rules 3 and 4. No solve, no file."""
import numpy as np

from experiments.fit_space_time_shapes import compare_turns as C
from experiments.fit_space_time_shapes import cut_readings as Q
from experiments.fit_space_time_shapes import run_setting as R
from experiments.fit_space_time_shapes import scene as S


# ---------- compare_turns ----------
def case(far, faults=(), not_finite=0, draws=tuple(C.SIX_DRAWS)):
    side = dict(C.six(list(far)), frames_not_finite=[not_finite]+[0]*(len(far)-1))
    return dict(faults=list(faults), draws=list(draws), rows={'table': dict(sides={'matched': {'far': side}})})


def rule_6(still, turning, **more):
    return C.far_side(case(still, **more), case(turning), 'table')


def test_a_clear_benefit_needs_the_ratio_and_every_paired_draw():
    out = rule_6([0.06]*6, [0.03, 0.03, 0.03, 0.03, 0.03, 0.03])
    assert out['outcome'] == 'a clear benefit of turning' and out['turning_better_in'] == 6 and np.isclose(out['ratio'], 2.0)
    assert out['lowest_still_above_highest_turning']
    one_worse = rule_6([0.06, 0.06, 0.06, 0.06, 0.06, 0.02], [0.03]*6)
    assert one_worse['outcome'] == 'unclear' and one_worse['turning_better_in'] == 5
    tie = rule_6([0.09, 0.09, 0.09, 0.09, 0.09, 0.03], [0.03]*6)                 # ratio 1.5 exactly, one draw equal
    assert tie['outcome'] == 'unclear' and tie['turning_better_in'] == 5


def test_harm_small_change_and_the_gap_between_the_bands():
    assert rule_6([0.02]*6, [0.04]*6)['outcome'] == 'clear harm'
    assert rule_6([0.030]*6, [0.028]*6)['outcome'] == 'a small mean change'
    assert rule_6([0.039]*6, [0.030]*6)['outcome'] == 'unclear'                  # ratio 1.3: outside every band
    assert rule_6([0.0375]*6, [0.030]*6)['outcome'] == 'a small mean change'     # 1.25 is inside


def test_unclear_without_two_complete_cases_or_with_a_frame_that_is_not_finite():
    assert rule_6([0.06]*6, [0.03]*6, faults=['no record of draw 2 static'])['outcome'] == 'unclear'
    assert rule_6([0.06]*6, [0.03]*6, not_finite=1)['outcome'] == 'unclear'
    assert rule_6([0.06]*5+[None], [0.03]*6)['outcome'] == 'unclear'
    five = C.far_side(case([0.06]*5, draws=range(5)), case([0.03]*5, draws=range(5)), 'table')
    assert five['outcome'] == 'unclear'


def test_six_forms_no_mean_from_a_partial_row():
    partial = C.six([0.1, None, 0.3])
    assert not partial['complete'] and partial['mean'] is None and partial['usable_draws'] == 2
    assert C.six([0.1, float('nan')])['mean'] is None and np.isclose(C.six([0.1, 0.3])['mean'], 0.2)


def test_the_matched_direction_is_the_still_case_and_the_own_direction_turns_with_the_body():
    matched_still, now_still = C.directions('C_turns0')
    matched_turn, now_turn = C.directions('C_turns1')
    assert np.allclose(matched_still, now_still) and np.allclose(matched_still, matched_turn)
    frames = S.SETTINGS['C_turns1']().frames
    assert np.allclose(now_turn, [m*np.exp(-1j*fr.angle) for m, fr in zip(matched_turn, frames)])
    middle = len(frames)//2                           # near closest approach the antennas are almost straight above
    assert abs(np.angle(matched_still[middle]) - np.pi/2) < 0.15
    assert matched_still[0].real > 0 > matched_still[-1].real                    # ahead at the start, behind at the end


# ---------- cut_readings ----------
def read(scores):
    usable_scores = [s for s in scores if s is not None]
    complete = len(usable_scores) == len(scores)
    return dict(by_draw=scores, usable_draws=len(usable_scores), complete=complete,
                mean=float(np.mean(usable_scores)) if complete else None, lowest=min(usable_scores, default=None),
                highest=max(usable_scores, default=None))


def summary(table, alone, sweep, penalty, faults=(), draws=6, tried=None):
    def cell(score):
        return None if score is None else dict(mean_error_without_floor=score-0.001, seconds=10.0, solves=100)
    rows = [dict(static=cell(0.2), table_leg=dict(result=cell(table[n]), chosen=2, fallback=False, tried=tried or [],
                                                 seconds=dict(fixed_penalty_start=50.0, all_term_counts=30.0, selected_fit=10.0)),
                 alone=dict(fixed=cell(alone[n])), sweep=dict(fixed=cell(sweep[n])), penalty=dict(fixed=cell(penalty[n])))
            for n in range(draws)]
    verdict = dict(faults=list(faults), static=read([0.2]*draws), table_leg=read(table),
                   fixed=dict(alone=read(alone), sweep=read(sweep), penalty=read(penalty)), flags=[], outcome=None,
                   table_ended_worse_than_its_start=dict(draws=[], of=draws))
    return dict(verdict=verdict, draws=rows, fixed_settings={})


def level(monkeypatch, noise=0.6, draws=6, **rows):
    monkeypatch.setattr(R, 'summarise', lambda *a, **k: summary(draws=draws, **rows))
    monkeypatch.setattr(Q.placeholders, 'refuse', lambda run_date: None)
    return Q.level('2026-12-21', noise, list(range(draws)))


def test_a_mean_below_the_best_fixed_row_is_a_gain_and_the_cut_tasks_are_not_faults(monkeypatch):
    cut = ['draw 0: no record of table_cos_nt2', 'draw 1: no record of alone_lam10_nit2', 'the draws are not 0 to 5, each once']
    got = level(monkeypatch, table=[0.05]*6, alone=[0.15]*6, sweep=[0.08]*6, penalty=[0.06]*6, faults=cut)
    assert got['withheld'] is None and got['faults'] == [] and not got['every_row_ran']
    assert got['tasks_not_run'] == ['alone_lam10_nit2', 'table_cos_nt2']
    assert got['reading']['outcome'] == 'mean gain' and got['reading']['best_row'] == 'penalty'
    assert np.isclose(got['reading']['difference'], -0.01) and got['reading']['table_lower_in'] == dict(alone=6, sweep=6, penalty=6)
    assert got['alone_fails'] is True


def test_equal_means_are_no_gain_and_a_missing_judged_task_withholds(monkeypatch):
    equal = level(monkeypatch, table=[0.06]*6, alone=[0.09]*6, sweep=[0.08]*6, penalty=[0.06]*6)
    assert equal['reading']['outcome'] == 'no mean gain' and equal['alone_fails'] is False and equal['every_row_ran']
    missing = level(monkeypatch, table=[0.05]*6, alone=[0.15]*6, sweep=[0.08]*6, penalty=[0.06]*6,
                    faults=['draw 3: no record of table_leg_nt2', 'draw 0: no record of table_cos_nt2'])
    assert missing['reading'] is None and missing['withheld'] == 'draw 3: no record of table_leg_nt2'
    error = level(monkeypatch, table=[0.05]*6, alone=[0.15]*6, sweep=[0.08]*6, penalty=[0.06]*6, faults=['draw 2: code error in static'])
    assert error['reading'] is None


def test_a_row_without_a_score_in_a_draw_makes_the_reading_unclear(monkeypatch):
    got = level(monkeypatch, table=[0.05]*6, alone=[0.15]*6, sweep=[0.08]*5+[None], penalty=[0.06]*6)
    assert got['reading']['outcome'] == 'unclear' and got['reading']['usable_draws_of_incomplete_rows'] == dict(sweep=5)
    assert got['alone_fails'] is True


def test_fewer_draws_are_read_and_labelled(monkeypatch):
    got = level(monkeypatch, noise=0.05, draws=2, table=[0.02]*2, alone=[0.03]*2, sweep=[0.025]*2, penalty=[0.015]*2,
                faults=['the draws are not 0 to 5, each once'])
    assert got['draws'] == [0, 1] and not got['six_draws'] and got['reading']['outcome'] == 'no mean gain'


def test_a_higher_count_not_run_is_no_fault_only_when_a_lower_count_reached_the_limit(monkeypatch):
    rows = dict(table=[0.05]*6, alone=[0.15]*6, sweep=[0.08]*6, penalty=[0.06]*6)
    fits = [dict(time_terms=2, status='ok', misfit=1.02, seconds=9.0), dict(time_terms=3, status='missing', misfit=None, seconds=None)]
    spared = level(monkeypatch, faults=['draw 4: no record of table_leg_nt3'], tried=fits, **rows)
    assert spared['faults'] == [] and spared['reading']['outcome'] == 'mean gain'
    assert 'draw 4 table_leg_nt3' in spared['tables_not_run_by_the_rule']
    assert spared['cost']['table_leg']['counts_run'] == [1]*6 and spared['cost']['alone']['seconds'] == 10.0
    above = [dict(time_terms=2, status='ok', misfit=1.2, seconds=9.0), dict(time_terms=3, status='missing', misfit=None, seconds=None)]
    needed = level(monkeypatch, faults=['draw 4: no record of table_leg_nt3'], tried=above, **rows)
    assert needed['reading'] is None and needed['withheld'] == 'draw 4: no record of table_leg_nt3'


def test_no_reading_while_a_placeholder_remains(tmp_path):
    import json
    import pytest
    from experiments.fit_space_time_shapes import placeholders
    from experiments.fit_space_time_shapes import run_tables_helper as H
    draw = tmp_path/'2026-12-21'/'setting_A'/'noise_0.6'/'draw_3'
    draw.mkdir(parents=True)
    (draw/'static.json').write_text(json.dumps(dict(spec={}, status='ok', reason='a claimed thing in the text')))
    placeholders.refuse('2026-12-21', tmp_path)                                  # a real record alone: nothing refused
    assert H.hold(draw/'table_leg_nt3.json')
    assert placeholders.left('2026-12-21', tmp_path) == ['setting_A/noise_0.6/draw_3/table_leg_nt3.json']
    with pytest.raises(SystemExit, match='1 placeholders'):
        placeholders.refuse('2026-12-21', tmp_path)
    H.release(draw/'table_leg_nt3.json')
    placeholders.refuse('2026-12-21', tmp_path)
