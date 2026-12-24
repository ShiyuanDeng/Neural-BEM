"""Checks of the report's read-outs on made-up tables."""
import pytest

from experiments.tell_missed_from_ambiguous import report as R     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import rule


def test_it_refuses_to_read_the_truth_before_the_results_are_written(tmp_path):
    (tmp_path/'labels.json').write_text('{}')
    with pytest.raises(ValueError, match='answers.json, gaps.json'):
        R.report(tmp_path, tmp_path)


def test_wall_time_adds_relaunches():
    log = '=== part_a ends with exit 3 after 10 s, x\n=== launch\n=== part_a ends with exit 0 after 5 s, x\n=== labels ends with exit 0 after 1 s, x\n'
    assert R.wall_seconds(log) == dict(part_a=15, labels=1)


def test_work_of_a_table_counts_fits_without_an_end(tmp_path):
    good = dict(seed=1, index=0, valid=True, problem=None, misfit=9., misfit_fine=9., fine_seconds=2., count=20, area=1e-3, outcome='x', stop='y', stages=[], peak_memory_mb=1.,
                seconds=61., cap_hits=0, state=dict(permittivity=8.), work=dict(factorisations=7, forward_right_hand_sides=14, reciprocal_right_hand_sides=4))
    L.write_table(tmp_path/'t.csv.gz', L.FIELDS, [L.row('few', good), L.row('few', dict(seed=1, index=1, valid=False, problem='exception'))])
    work = R.table_work(tmp_path/'t.csv.gz')
    # The fit, its fine check and start 0's own solve on two traces; the fit that raised has unknown work.
    assert (work['fits'], work['factorisations'], work['forward_right_hand_sides'], work['fine_check_factorisations']) == (2, 7+5+1, 14+10+2, 5)
    assert (work['unknown_work'], work['fits_over_60_s'], work['problems']) == (1, 1, {'exception': 1}) and work['hours'] == pytest.approx(63/3600)
    assert work['ends'] == {C.NO_END: 1, C.INVALID: 0, C.UNCHECKED: 0, C.FAILS: 0, C.PASSES: 1, 'numerical_stops': 0, 'runner_exceptions': 0}


def test_the_stuck_share_goes_by_how_the_cases_were_chosen():
    entry = lambda group, outcome, layout='many': dict(layout=layout, group=group, outcome=outcome, label='x')
    share = R.stuck_share(dict(cases=[entry('missed', 'stuck'), entry('missed', 'stuck'), entry('missed', 'unique'), entry('not_valid', 'unique'),
                                      entry('few', 'stuck', 'few'), entry('middle', 'stuck', 'middle'), dict(layout='many', default_kind=C.FAILS)]))
    assert share == {'start 0 fails the check': dict(cases=3, stuck=2), 'start 0 is not valid': dict(cases=1, stuck=0),
                     'start 0 passes (cannot be stuck)': dict(cases=0, stuck=0)}


def test_failures_are_counted_apart():
    ends = R.ends_apart([C.NO_END, C.INVALID, C.UNCHECKED, C.PASSES], ['', 'NUMERICAL_FAILURE', 'EXCEPTION', 'NUMERICAL_FAILURE'])
    assert ends == {C.NO_END: 1, C.INVALID: 1, C.UNCHECKED: 1, C.FAILS: 0, C.PASSES: 1, 'numerical_stops': 2, 'runner_exceptions': 1}


def test_gap_work_keeps_the_scoring_apart():
    cost = dict(factorisations=50, forward_right_hand_sides=100, reciprocal_right_hand_sides=30, fits=3, fit_seconds=36., fits_with_unknown_work=1)
    lines = [dict(ended=True, left_out=None, outcome='NUMERICAL_FAILURE'), dict(ended=False, left_out='raised', outcome=None)]
    scoring = dict(factorisations=40, forward_right_hand_sides=420, states=4, states_with_unknown_work=1)
    work = R.gap_work(dict(summary=dict(pairs_that_could_not_be_scored=1), cases=[dict(seed=1), dict(cost=cost, scoring=scoring, refits=lines)]))
    assert work['part_c']['factorisations'] == 50 and work['part_c']['raised'] == 1 and work['part_c']['numerical_stops'] == 1
    assert work['part_c']['left_out'] == {'raised': 1} and work['part_c_scoring'] == dict(factorisations=40, forward_right_hand_sides=420, states=4, unknown_work=2)


def test_generation_and_truth_scoring_are_counted_by_layout():
    made = dict(cases=2, factorisations=20, forward_right_hand_sides=100, seconds=36., cases_without_seconds=0)
    work = R.other_work(dict(data_generation=made), [dict(layout='few'), dict(layout='many')])
    assert work['data_generation']['hours'] == .01 and work['truth_scoring'] == dict(factorisations=20, cases=2, unknown_work=0, forward_right_hand_sides=10*(2+8))


def test_other_limits_compare_the_same_cases():
    entry = lambda name, passed, right, **other: dict(label=name, default_passes=passed, right_answer=right, without_verdict=dict(
        discrepancy=other, p99=dict(label=name, default_passes=passed, right_answer=right)))
    labels = dict(cases=[entry('found', True, C.STOP, label='failed_with_agreeing_area', default_passes=False, right_answer=C.COMPUTE), dict(seed=9),
                         entry('ambiguous', True, C.MEASURE, label='few_and_unique', default_passes=True, right_answer=C.STOP)])
    r = R.other_limits(labels)
    assert r['p99'] == dict(counts={'found': 1, 'ambiguous': 1}, default_passes=2, moved={}, default_pass_changes={}, right_answer_changes={})
    assert r['discrepancy']['moved'] == {'found -> failed_with_agreeing_area': 1, 'ambiguous -> few_and_unique': 1}
    assert r['discrepancy']['default_passes'] == 1 and r['discrepancy']['default_pass_changes'] == {'True -> False': 1}
    assert r['discrepancy']['right_answer_changes'] == {'stop -> compute more': 1, 'measure more -> stop': 1}


def answer(seed, label, starts, changes, source=None, layout='many', doubt=False):
    return dict(seed=seed, layout=layout, label=label, budget=20, passing_starts=starts, passing_changes=changes, differing_states_from=source,
                label_doubt=doubt, changed_state=0, ends=dict.fromkeys(C.KINDS, 1), changes=[dict(skipped=None), dict(skipped='crosses itself')])


def test_readouts():
    labels = dict(cases=[dict(seed=1, layout='few', label='ambiguous', outcome='ambiguous'), dict(seed=2, layout='few', label='ambiguous', outcome='ambiguous'),
                         dict(seed=1, layout='many', label='missed', outcome='unique'), dict(seed=5, layout='many', default_passes=True)])
    cases = [answer(1, 'ambiguous', 3, 1, 'starts', 'few'), answer(2, 'ambiguous', 3, 1, 'finite change', 'few'),
             answer(1, 'missed', 0, 2, doubt=True), answer(3, 'stuck_everywhere', 0, 1), answer(4, 'stuck_everywhere', 0, 0)]
    r = R.readouts(labels, dict(budgets=[20], cases=cases))[20]
    assert r['ambiguous'] == dict(cases=2, differing_states_from={'starts': 1, 'finite change': 1}, same_seed_on_many={'unique': 1, 'not searched': 1})
    assert r['missed'] == dict(cases=1, budget_holds_a_passing_state=1, from_its_starts=0)
    assert r['stuck_everywhere']['a_finite_change_passes'] == 1 and r['label_doubts'] == [[1, 'many', 'missed']]
    assert r['finite_changes'] == dict(cases_without_a_valid_state=0, refitted=5, skipped={'crosses itself': 5}) and r['ends'] == dict.fromkeys(C.KINDS, 5)


def test_the_tables_of_the_first_40_seeds_say_so():
    row = lambda right, given, outcome: dict(layout='middle', outcome=outcome, right_answer=right, policies={'rule': dict(answer=given, correct=given == right)})
    middle = rule.middle_reading(8*[row(C.MEASURE, C.MEASURE, 'ambiguous')]+7*[row(C.STOP, C.STOP, 'unique')]+[row(C.COMPUTE, C.STOP, 'stuck')])
    whole, first = R.middle_tables(middle, 20, ['rule']), R.middle_tables(middle, 20, ['rule'], ', the first 40 seeds, as first planned')
    assert [t[0] for t in whole] == ['The middle group at 20 starts, 16 cases, 1 stuck', 'The middle group at 20 starts, without the stuck cases',
                                     'The middle group at 20 starts: the right answer against the answer given']
    assert all('the first 40 seeds, as first planned' in t[0] for t in first) and [t[1:] for t in first] == [t[1:] for t in whole]
    assert whole[0][2] == [(C.MEASURE, 8, 7, 8), ('all others', 8, 7, 7), ('reading', '', '', 'holds')]
    assert R.middle_tables(None, 20, ['rule']) == []
