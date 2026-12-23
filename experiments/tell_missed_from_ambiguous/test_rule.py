"""Checks of the rule's decision tables, its baselines and its cost, on made-up records."""
import pytest

from experiments.tell_missed_from_ambiguous import rule as R     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C


def end(passes=True, area=1., misfit=None, valid=True):
    misfit = misfit if misfit is not None else 70. if passes else 1e4
    return dict(misfit=misfit, misfit_fine=misfit, count=80, area=area, valid=valid)


FAIL = end(False)


@pytest.mark.parametrize('records, answer', [
    ([end(), end(area=1.3)], C.MEASURE), ([FAIL, end(), end(area=.5)], C.MEASURE),
    ([end(), end(area=1.2), end(False, 3.)], C.STOP), ([FAIL, end()], C.COMPUTE), ([FAIL, FAIL], C.COMPUTE),
    ([dict(valid=False, problem='exception'), end()], C.COMPUTE)])
def test_the_rule_follows_the_plan_s_table(records, answer):
    assert R.rule_answer(records) == answer


def test_area_classes_end_at_1_3_times_their_smallest():
    assert R.area_classes([]) == 0 and R.area_classes([1.25, 1.]) == 1
    assert R.area_classes([1., 1.2, 1.3, 1.6, 1.7]) == 3             # 1 to 1.2; 1.3 to 1.6; 1.7 is 1.3 times 1.3 or more


def test_unseen_minima():
    assert R.unseen_answer([end()]*3) == C.COMPUTE                   # n <= w+2
    # One class: w(n-1)/(n-3)-1 = 2/(n-3), which is 0.5 at n = 7.
    assert R.unseen_answer([end()]*7) == C.COMPUTE and R.unseen_answer([end()]*8) == C.STOP
    many = [end()]*30+[end(area=2.)]*30
    assert R.unseen_answer(many) == C.MEASURE
    assert R.unseen_answer([end()]*30+[end(False, 2.)]*30) == C.STOP  # the second class does not pass
    assert R.unseen_answer([end(valid=False)]*50) == C.COMPUTE


def test_trace_count_reads_the_layout_and_start_0_only():
    assert R.trace_count_answer('few', end()) == C.MEASURE
    assert [R.trace_count_answer(x, d) for x in ('middle', 'many') for d in (end(), FAIL)] == [C.STOP, C.COMPUTE]*2


def test_the_changed_state_is_the_best_passing_or_else_the_best_valid():
    assert R.state_to_change([FAIL, end(misfit=90.), end(misfit=60.), end(misfit=10., valid=False)]) == 2
    assert R.state_to_change([end(False, misfit=300.), end(False, misfit=200.)]) == 1
    # A state that fails the check only at twice the resolution does not pass, whatever its M.
    assert R.state_to_change([dict(end(misfit=50.), misfit_fine=200.), end(misfit=90.)]) == 1
    assert R.state_to_change([end(valid=False)]) is None


def test_prices_charge_a_wrong_answer_twice():
    assert R.price(C.COMPUTE, C.COMPUTE, 10, 200, 50) == 210 and R.price(C.STOP, C.STOP, 10, 200, 50) == 10
    assert R.price(C.STOP, C.MEASURE, 10, 200, 50) == 60 and R.price(C.MEASURE, C.COMPUTE, 0, 200, 50) == 250
    assert R.price(C.COMPUTE, C.STOP, 0, 200, 50) == 200


def test_the_verdict_needs_every_part():
    costs = {'rule': 1., 'always compute': 2., 'always measure': 2.}
    assert R.verdict(16, 16, costs, True)['passed']
    assert not R.verdict(15, 20, costs, True)['passed'] and not R.verdict(20, 15, costs, True)['passed']
    assert not R.verdict(20, 20, dict(costs, rule=2.), True)['passed'] and not R.verdict(20, 20, costs, False)['passed']


def test_totals_and_shares():
    row = lambda seed, label, answer, right: dict(seed=seed, layout='many', label=label, right_answer=right, policies={
        'rule': dict(answer=answer, own=5, correct=answer == right), 'always compute': dict(answer=C.COMPUTE, own=0, correct=right == C.COMPUTE)})
    rows = [row(1, 'missed', C.COMPUTE, C.COMPUTE), row(2, 'ambiguous', C.STOP, C.MEASURE)]
    costs = R.total_costs(rows, {(1, 'many'): 100, (2, 'many'): 300}, 200)
    assert costs['equal'] == {'rule': 5+100+5+200, 'always compute': 100+300+200}
    assert costs['cheap']['rule'] == 5+100+5+20
    assert R.shares(rows)['ambiguous'] == dict(cases=1, correct={'rule': 0, 'always compute': 0})


def middle(right, correct, count, layout='middle'):
    """``count`` made-up cases with one right answer, of which the rule names ``correct``."""
    return [dict(layout=layout, right_answer=right, policies={'rule': dict(correct=i < correct), 'always measure': dict(correct=right == C.MEASURE)})
            for i in range(count)]


def test_the_middle_group_is_read_on_two_sides():
    rows = middle(C.MEASURE, 8, 10)+middle(C.STOP, 20, 25)+middle(C.COMPUTE, 3, 5)+middle(C.STOP, 0, 9, 'many')
    result = R.middle_reading(rows)
    assert {a: (r['cases'], r['correct']['rule']) for a, r in result['by_right_answer'].items()} == {
        C.MEASURE: (10, 8), C.STOP: (25, 20), C.COMPUTE: (5, 3)}
    assert result['sides'][C.MEASURE] == dict(cases=10, reading={'rule': 'holds', 'always measure': 'holds'})       # 8 of 10 is 0.8
    assert result['sides']['all others'] == dict(cases=30, reading={'rule': 'fails', 'always measure': 'fails'})    # 23 of 30
    # Stop and compute more make one side together, at the line exactly.
    assert R.middle_reading(middle(C.STOP, 10, 10)+middle(C.COMPUTE, 2, 5))['sides']['all others']['reading']['rule'] == 'holds'


def test_a_middle_side_of_fewer_than_eight_cases_is_not_read():
    result = R.middle_reading(middle(C.MEASURE, 7, 7)+middle(C.STOP, 8, 8))
    assert result['sides'][C.MEASURE]['reading']['rule'] == 'too few to read' and result['sides']['all others']['reading']['rule'] == 'holds'
    assert result['by_right_answer'][C.COMPUTE] == dict(cases=0, correct={'rule': 0, 'always measure': 0})
    assert R.middle_reading(middle(C.STOP, 8, 8, 'many')) is None and R.middle_reading([]) is None
