"""Checks of the rule's decision tables, its baselines and its cost, on made-up records."""
import pytest

from experiments.tell_missed_from_ambiguous import rule as R     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C


def end(passes=True, area=1., misfit=None, valid=True):
    misfit = misfit if misfit is not None else 70. if passes else 1e4
    return dict(misfit=misfit, misfit_fine=misfit, count=80, area=area, valid=valid, problem=None if valid else 'crosses itself')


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


def test_failed_calls_of_a_fit():
    fit = lambda **more: dict(end(), work=dict(failed_solves=2, failed_reciprocal_solves=1), **more)
    assert R.failed_calls(end() | dict(work={})) == 0 and R.failed_calls(fit()) == 3
    assert R.failed_calls(fit(final_traceback='')) == 4 and R.failed_calls(fit(fine_problem='exception')) == 4
    raised = dict(valid=False, problem='exception')
    assert R.failed_calls(raised) is None and R.add_failed([raised, fit(), fit()]) == (6, 1)


def test_failed_calls_at_one_factorisation_can_change_the_cost_test():
    def row(own_failed):
        policy = lambda answer, own=0, failed=(0, 0): dict(answer=answer, own=own, own_failed=failed)
        return dict(seed=1, layout='few', right_answer=C.MEASURE, policies={
            'rule': policy(C.MEASURE, 95, own_failed), 'always compute': policy(C.COMPUTE), 'always measure': policy(C.MEASURE)})
    search, lost = {(1, 'few'): 100, (2, 'few'): 7}, {(1, 'few'): (3, 1)}
    # The rule: 95 + 200. Always compute pays for the search and its 3 failed calls, then the right answer.
    few, many = (R.failed_at_one([row((n, 0))], search, 200, lost) for n in (4, 9))
    assert few['costs']['equal'] == {'rule': 299, 'always compute': 303, 'always measure': 200}
    assert few['failed_calls'] == {'rule': 4, 'always compute': 3, 'always measure': 0}
    assert few['fits_without_counts'] == {'rule': 0, 'always compute': 1, 'always measure': 0}
    assert not few['cost_test_changes'] and many['cost_test_changes']
    assert many['cost_test']['at_zero']['cheaper_than_always_compute'] and not many['cost_test']['at_one']['cheaper_than_always_compute']


def test_a_comparison_is_decided_when_no_mixture_of_the_failed_calls_can_turn_it():
    costs = lambda rule, compute, measure: {'rule': rule, 'always compute': compute, 'always measure': measure}
    # Both ends agree on compute (100 < 105, 110 < 115), and yet 110 > 105. Measure is dearer, then cheaper, throughout.
    assert R.decided(costs(100, 105, 111), costs(110, 115, 120)) == dict(cheaper_than_always_compute=False, cheaper_than_always_measure=True)
    assert R.decided(costs(100, 105, 90), costs(110, 115, 99)) == dict(cheaper_than_always_compute=False, cheaper_than_always_measure=True)
    # A tie is not cheaper: at 110 against 110 the rule is not, at 100 against 120 it is.
    assert not R.decided(costs(100, 200, 110), costs(110, 200, 120))['cheaper_than_always_measure']


def middle(right, given, count, layout='middle', outcome='unique'):
    """``count`` made-up cases with one right answer and one answer given by the rule."""
    answer = lambda a: dict(answer=a, correct=a == right)
    return [dict(layout=layout, outcome=outcome, right_answer=right, policies={'rule': answer(given), 'always measure': answer(C.MEASURE)})
            for _ in range(count)]


def test_needed_is_the_ceiling_of_80_percent_in_whole_numbers():
    assert [R.needed(n) for n in (0, 1, 8, 9, 10, 11, 15, 35, 40)] == [0, 1, 7, 8, 8, 9, 12, 28, 32]


def test_the_middle_group_holds_when_both_sides_do():
    measure = middle(C.MEASURE, C.MEASURE, 8, outcome='ambiguous')+middle(C.MEASURE, C.STOP, 2, outcome='ambiguous')     # 8 of 10: 8 needed
    others = middle(C.STOP, C.STOP, 9)+middle(C.COMPUTE, C.COMPUTE, 3)+middle(C.STOP, C.COMPUTE, 3)                      # 12 of 15: 12 needed
    result = R.middle_reading(measure+others+middle(C.STOP, C.MEASURE, 9, 'many'))
    assert result['cases'] == 25 and result['reading'] == {'rule': 'holds', 'always measure': 'fails'}
    assert result['sides']['all others'] == dict(cases=15, needed=12, correct={'rule': 12, 'always measure': 0})
    assert result['table']['rule'] == {C.MEASURE: {C.MEASURE: 8, C.STOP: 2, C.COMPUTE: 0}, C.STOP: {C.MEASURE: 0, C.STOP: 9, C.COMPUTE: 3},
                                       C.COMPUTE: {C.MEASURE: 0, C.STOP: 0, C.COMPUTE: 3}}
    # One more wrong answer on either side and it fails; "compute more" for "stop" is wrong although neither measures.
    assert R.middle_reading(measure+others+middle(C.STOP, C.COMPUTE, 1))['reading']['rule'] == 'fails'


def test_the_middle_group_with_a_short_side_has_counts_only_and_is_read_without_stuck_cases():
    measure, unique = middle(C.MEASURE, C.MEASURE, 8, outcome='ambiguous'), middle(C.STOP, C.STOP, 7)
    result = R.middle_reading(measure+unique+middle(C.COMPUTE, C.COMPUTE, 1, outcome='stuck'))
    assert result['stuck'] == 1 and result['reading']['rule'] == 'holds'
    assert result['without_stuck']['reading']['rule'] == 'too few to read' and result['without_stuck']['sides']['all others']['cases'] == 7
    assert R.middle_reading(middle(C.STOP, C.STOP, 8, 'many')) is None and R.middle_reading([]) is None
    assert R.middle_reading(middle(C.COMPUTE, C.COMPUTE, 2, outcome='stuck'))['without_stuck']['reading'] == {}


def test_the_first_40_seeds_of_the_middle_group_are_read_beside_the_whole():
    # Seeds 100 to 179. The first 40 have 6 to measure, all answered right; the added 40 have 9, all answered wrong.
    first = middle(C.MEASURE, C.MEASURE, 6, outcome='ambiguous')+middle(C.STOP, C.STOP, 34)
    added = middle(C.MEASURE, C.STOP, 9, outcome='ambiguous')+middle(C.STOP, C.STOP, 31)
    rows, sizes = [dict(r, seed=100+i) for i, r in enumerate(first+added)], dict(first_seed=100, middle=80)
    other = [dict(r, seed=100) for r in middle(C.STOP, C.STOP, 1, 'many')]
    result, whole = R.middle_first_reading(rows+other, sizes), R.middle_reading(rows+other)
    assert result == R.middle_reading(rows[:40]) and result['cases'] == 40 and result['reading']['rule'] == 'too few to read'
    assert result['sides'][C.MEASURE]['correct']['rule'] == 6 and result['sides'][C.MEASURE]['cases'] == 6
    assert whole['cases'] == 80 and whole['reading']['rule'] == 'fails'
    # As first planned, or smaller, there is nothing to show beside it.
    assert R.middle_first_reading(rows[:40], dict(sizes, middle=40)) is None and R.middle_first_reading([], dict(sizes, middle=0)) is None


def test_a_passing_state_that_differs_from_start_0():
    assert R.differs_from_start_0([FAIL, end(area=1.3)]) is True and R.differs_from_start_0([FAIL, end(area=1.2), end(False, 3.)]) is False
    assert R.differs_from_start_0([end(valid=False), end(area=1.3)]) is None


def test_readings_and_unknown_work():
    def row(seed, differs, altered, passing, answer):
        policies = {'rule': dict(answer=answer, own_unknown=1), 'always compute': dict(answer=C.COMPUTE, own_unknown=0)}
        return dict(seed=seed, layout='many', label='missed', right_answer=C.MEASURE, differs_from_start_0=differs, changes_alter_the_answer=altered,
                    passing_starts=passing, passing_changes=0, policies=policies)
    rows = [row(1, True, True, 1, C.MEASURE), row(2, None, False, 0, C.COMPUTE)]
    assert R.readings(rows) == {'missed': dict(cases=2, holds_a_passing_state=1, a_passing_state_differs_from_start_0=1,
                                               start_0_has_a_valid_end=1, finite_changes_alter_the_answer=1)}
    assert R.unknown_work(rows, {(1, 'many'): 4, (2, 'many'): 5}) == {'rule': 1+1+5, 'always compute': 9}
    # The pass line counts by its own groups, whatever the labels in them are called.
    for r in rows:
        r['policies']['rule']['correct'] = r['policies']['always compute']['correct'] = r['seed'] == 1
    assert R.shares(rows, lambda r: 'first' if r['seed'] == 1 else 'second')['second'] == dict(cases=1, correct={'rule': 0, 'always compute': 0})
