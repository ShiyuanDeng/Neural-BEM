"""Checks of the rule read again: on E2's stored development run of seed 93, and on made-up records.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_rule_again.py -q
"""
import copy
import json
import shutil

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import rule_again as RA     # first: limits the threads
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.test_pools import check, circle, line, read
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import rule as E

SEED_93 = 'results/active_sensing/2026-12-23_dry_run_seed93_throwaway'
FEW, MANY = (93, 'few'), (93, 'many')


@pytest.fixture(scope='module')
def loaded(tmp_path_factory):
    """The stored answers of seed 93 are older than E2's last fields, so E2's own code writes them again, in a copy."""
    run = tmp_path_factory.mktemp('seed93')/'run'
    shutil.copytree(SEED_93, run)
    before = json.loads((run/'answers.json').read_text())
    E.answers(run)
    labels, answers, rule = RA.load(run)
    assert len(before['cases']) == len(answers['cases'])
    for old, new in zip(before['cases'], answers['cases']):
        assert all(old['policies'][p][k] == new['policies'][p][k] for p in old['policies'] for k in old['policies'][p])
    return labels, answers, rule


# --- E2's own answers -----------------------------------------------------------------------------------

def test_e2s_answers_are_reproduced_or_refused(loaded):
    labels, answers, rule = loaded
    assert len(RA.e2_rows(labels, answers, rule)) == 6
    for change in (lambda a: a['cases'][3]['policies']['rule'].update(own=a['cases'][3]['policies']['rule']['own']+1),
                   lambda a: a['summary']['20']['costs']['equal'].update(rule=1.),
                   lambda a: a['summary']['40']['all_cases'].popitem(),
                   lambda a: a['summary']['10'].update(fits_with_unknown_work=dict(rule=-1)), lambda a: a['summary']['10'].update(failed_calls_at_one=dict(costs=1))):
        wrong = copy.deepcopy(answers)
        change(wrong)
        with pytest.raises(ValueError, match='not reproduced'):
            RA.e2_rows(labels, wrong, rule)


def test_the_pool_of_a_budget_is_e2s_and_holds_start_0(loaded):
    _, _, rule = loaded
    for case in (FEW, MANY):
        for budget in (10, 20, 40):
            records = RA.pool_records(rule, case, budget)
            starts, changed, _, _ = rule.ends(case, budget)
            assert list(records.values()) == starts+changed and list(records)[0] == 'start_0000'
            assert sum(name.startswith('rule_') for name in records) == budget-1
            assert E.rule_answer(list(records.values())) == C.right_answer(
                'ambiguous' if C.any_differ([records[n] for n in RA.passing_names(records)]) else 'other', C.passes(records['start_0000']))


# --- the new answer -------------------------------------------------------------------------------------

HEAVY = dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 21.))
LIGHT = dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 40.))
FAILED = line(circle(), outcome=R.EDGE)


@pytest.mark.parametrize('lines, default, e2, expected', [
    (HEAVY, True, C.STOP, (C.MEASURE, RA.FROM_WEIGHTS)), (HEAVY, False, C.COMPUTE, (C.MEASURE, RA.FROM_WEIGHTS)),
    (LIGHT, True, C.MEASURE, (C.STOP, RA.FROM_WEIGHTS)), (LIGHT, False, C.MEASURE, (C.COMPUTE, RA.FROM_WEIGHTS)),     # a failed start 0 still means compute
    (dict(HEAVY, c=FAILED), True, C.STOP, (C.STOP, RA.FROM_PARTIAL)),                                                 # a pair in a partial pool changes nothing
    (dict(LIGHT, c=FAILED), False, C.MEASURE, (C.MEASURE, RA.FROM_PARTIAL)), ({}, False, C.COMPUTE, (C.COMPUTE, RA.FROM_EMPTY))])
def test_the_three_actions(lines, default, e2, expected):
    assert RA.weighted_answer(e2, default, read(lines)) == expected


def test_no_supported_answer_is_no_reading():
    lobed = circle()
    lobed[5] = 0.2*0.03
    assert RA.weighted_answer(C.STOP, True, read(dict(a=line(lobed))), P.SIMULATION) == (None, RA.FROM_WEIGHTS)


def test_the_weighted_reference():
    entry = dict(right_answer=C.MEASURE, default_passes=False)
    assert RA.weighted_reference(entry, read(LIGHT)) == (C.COMPUTE, RA.FROM_WEIGHTS)
    assert RA.weighted_reference(entry, read(HEAVY)) == (C.MEASURE, RA.FROM_WEIGHTS)
    assert RA.weighted_reference(entry, read(dict(HEAVY, c=FAILED))) == (None, RA.FROM_PARTIAL)
    assert RA.weighted_reference(entry, read({})) == (C.MEASURE, RA.FROM_EMPTY)


# --- the cost -------------------------------------------------------------------------------------------

def work(factorisations, failed=0):
    return dict(dict.fromkeys(R.WORK, 0), factorisations=factorisations, failed_solves=failed)


def test_the_new_work_is_charged_once_and_also_on_a_fallback():
    records = [dict(work=work(100), work_fine=work(5), seconds=1.), dict(work=work(200, 2), work_fine=work(10, 1), seconds=2.)]
    new = RA.new_work(records)
    assert (new['factorisations'], new['failed_solves'], new['records'], new['records_with_failed_calls'], new['seconds']) == (315, 3, 2, 1, 3.)
    row = dict(seed=1, layout='few', label='ambiguous', right_answer=C.MEASURE,
               policies=dict(rule=dict(answer=C.MEASURE, own=1000, own_unknown=1, own_failed=[4, 1], correct=True)))
    for lines, answer in ((HEAVY, C.MEASURE), (LIGHT, C.STOP), (dict(LIGHT, c=FAILED), C.MEASURE)):
        after = RA.with_weights(row, read(lines), new, True)['policies'][RA.WEIGHTED]
        assert after == dict(answer=answer, own=1315, own_unknown=2, own_failed=[7, 1], correct=answer == C.MEASURE)
    assert row['policies'].keys() == {'rule'}


# --- the whole reading, on seed 93 with made-up refits -----------------------------------------------------

@pytest.fixture(scope='module')
def whole(loaded):
    """Every passing end of FEW falls on one candidate; the MANY label pool holds two that differ, with equal weight."""
    labels, answers, rule = loaded
    lines, checks = {FEW: {}, MANY: {}}, {FEW: {}, MANY: {}}
    for case in lines:
        records = {}
        for budget in answers['budgets']:
            records.update(RA.pool_records(rule, case, budget))
        for i, name in enumerate(RA.passing_names(records)):
            lines[case][name] = dict(line(circle(0.030 if case == FEW or i % 2 else 0.036)), work=work(100), work_fine=work(5), seconds=1.)
            checks[case][name, 'nearest'] = dict(check(lines[case][name]), work=work(300), work_fine=work(15), seconds=2.)
    label_readings = {FEW: read(dict(a=line(circle()))), MANY: read(HEAVY)}
    return labels, answers, rule, lines, *RA.read_rule(labels, answers, rule, lines, checks, {FEW: {}, MANY: {}}, label_readings)


def test_the_tables_hold_both_policies(whole):
    labels, answers, rule, lines, rows, result, readings, reference = whole
    assert len(rows) == 6 and set(result) == {10, 20, 40}
    for row in rows:
        case, pool = RA.case_of(row), RA.passing_names(RA.pool_records(rule, RA.case_of(row), row['budget']))
        kept = next(r for r in answers['cases'] if (RA.case_of(r), r['budget']) == (case, row['budget']))
        assert {p: v for p, v in row['policies'].items() if p != RA.WEIGHTED} == kept['policies']
        groups = len(readings[row['budget']][case]['groups'])
        assert row['new_work']['factorisations'] == 105*len(pool)+315*groups
        assert row['policies'][RA.WEIGHTED]['own'] == kept['policies']['rule']['own']+row['new_work']['factorisations']
        if case == FEW and pool:                                        # one candidate: no pair, so start 0 decides
            assert row['policies'][RA.WEIGHTED]['answer'] == (C.STOP if labels['cases'][0]['default_passes'] else C.COMPUTE)
    for budget, part in result.items():
        table = part['scores'][RA.OF_LABELS][RA.ALL][RA.WITH]
        assert table['costs'] is None or set(table['costs']['equal']) == set(rows[0]['policies'])
        for p in ('rule', 'always compute'):                            # E2's own numbers stay
            if table['costs']:
                assert table['costs']['equal'][p] == answers['summary'][str(budget)]['costs']['equal'][p]


def test_each_budget_is_read_alone(whole):
    _, answers, rule, lines, _, _, readings, _ = whole
    for budget in answers['budgets']:
        for case in (FEW, MANY):
            members = {name for g in readings[budget][case]['groups'] for name in g['members']}
            assert members == set(RA.passing_names(RA.pool_records(rule, case, budget)))


def test_scores_against_the_weighted_reference(whole):
    *_, rows, result, _, reference = whole
    default = {RA.case_of(c): c['default_passes'] for c in whole[0]['cases'] if 'label' in c}
    assert reference[MANY][0] == C.MEASURE and reference[FEW][0] == (C.STOP if default[FEW] else C.COMPUTE)
    scored = RA.against(rows, {case: answer for case, (answer, _) in reference.items()})
    for r in scored:
        assert all(v['correct'] == (v['answer'] == reference[RA.case_of(r)][0]) for v in r['policies'].values())
    assert len(RA.against(rows, {FEW: None, MANY: C.MEASURE})) == 3


# --- E2's pricing, pools and common sets, by hand ------------------------------------------------------------

LABELS = dict(pass_line=dict(missed=[[1, 'many']], ambiguous=[[2, 'few']]), sizes=dict(middle=0, first_seed=0), mean_continued_search_factorisations=1000., cases=[
    dict(seed=1, layout='many', label='missed', default_passes=False, continued_search=dict(all_factorisations=1000, fits_with_unknown_work=3)),
    dict(seed=2, layout='few', label='ambiguous', default_passes=True, continued_search=dict(all_factorisations=1000, fits_with_unknown_work=5))])
SEARCH_FAILED = {(1, 'many'): (7, 1), (2, 'few'): (11, 0)}
BASE = dict(passing_starts=1, passing_changes=0, differs_from_start_0=False, changes_alter_the_answer=False, outcome='x', budget=10)


def made_row(seed, layout, right, e2, lines, new, default=True):
    kept = lambda answer: dict(answer=answer, own=0, own_unknown=0, own_failed=[0, 0], correct=answer == right)
    row = dict(BASE, seed=seed, layout=layout, label='missed' if layout == 'many' else 'ambiguous', right_answer=right,
               policies={'rule': dict(kept(e2), own=100, own_unknown=1, own_failed=[2, 0]), 'always compute': kept(C.COMPUTE), 'always measure': kept(C.MEASURE)})
    return RA.with_weights(row, read(lines), new, default)


def test_failed_calls_are_priced_as_e2_does_and_added_once():
    new = RA.new_work([dict(work=work(50, 4), work_fine=work(5), seconds=1.), dict(work=work(10), work_fine=work(0), seconds=1.)])
    rows = [made_row(1, 'many', C.COMPUTE, C.COMPUTE, LIGHT, new, False),                     # weights: compute, so the search is paid
            made_row(2, 'few', C.MEASURE, C.MEASURE, dict(LIGHT, c=FAILED), new)]             # a fallback: E2's answer, our new work
    table = RA.tables(rows, LABELS, SEARCH_FAILED)
    assert table['costs']['equal'] == {'rule': 200+1000+1000, 'always compute': 1000+1000+1000, 'always measure': 1000+1000+1000, RA.WEIGHTED: 330+1000+1000}
    at_one = table['failed_calls_at_one']
    assert at_one['failed_calls'] == {'rule': 4+7, 'always compute': 7+11, 'always measure': 7, RA.WEIGHTED: 4+2*4+7}
    assert at_one['costs']['equal'][RA.WEIGHTED] == 330+(4+2*4)+(1000+7)+1000                 # each failed call once
    assert at_one['fits_without_counts'][RA.WEIGHTED] == 1 and table['fits_with_unknown_work'] == {
        'rule': 2+3, 'always compute': 3+5, 'always measure': 3, RA.WEIGHTED: 2+2+3}
    assert at_one[RA.WEIGHTED]['cost_test'] == dict(at_zero=dict(cheaper_than_always_compute=True, cheaper_than_always_measure=True),
                                                    at_one=dict(cheaper_than_always_compute=True, cheaper_than_always_measure=True))


def test_changes_are_counted_on_one_common_set():
    lobed = circle(0.030)
    lobed[5] = 0.2*0.03
    big = lobed*np.r_[1, 1, np.full(5, 1.2), 1]
    new = RA.new_work([])
    rows = [made_row(1, 'few', C.MEASURE, C.MEASURE, HEAVY, new), made_row(2, 'few', C.MEASURE, C.MEASURE, dict(a=line(circle(0.03), 20.), b=line(big, 21.)), new),
            made_row(3, 'few', C.STOP, C.STOP, dict(a=line(lobed)), new), made_row(4, 'few', C.STOP, C.STOP, dict(HEAVY, c=FAILED), new), made_row(5, 'few', C.COMPUTE, C.COMPUTE, {}, new)]
    changed = RA.changed_answers(rows)
    assert changed['common'] == 2 and changed['left_out'] == dict(fallback=1, empty=1, unsupported=1)
    assert [changed[name]['cases'] for name in RA.OTHERS] == [0, 1, 0] and changed['simulation density']['listed'] == [[2, 'few', 'ambiguous']]


def test_trusted_tables_leave_out_empty_pools():
    new = RA.new_work([])
    rows = [made_row(1, 'many', C.COMPUTE, C.COMPUTE, LIGHT, new, False), made_row(2, 'few', C.MEASURE, C.MEASURE, {}, new)]
    rows.append(dict(made_row(3, 'few', C.MEASURE, C.MEASURE, HEAVY, new), trusted=False))
    of = RA.scores(rows, LABELS, SEARCH_FAILED, {(1, 'many'): (C.COMPUTE, ''), (2, 'few'): (C.MEASURE, ''), (3, 'few'): (None, '')})
    assert [of[RA.OF_LABELS][pools][RA.WITH]['cases'] for pools in (RA.ALL, RA.TRUSTED)] == [3, 1]
    assert [of[RA.OF_WEIGHTS][pools][RA.WITH]['cases'] for pools in (RA.ALL, RA.TRUSTED)] == [2, 1]
