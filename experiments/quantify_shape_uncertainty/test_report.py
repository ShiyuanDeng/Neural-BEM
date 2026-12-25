"""Checks of the report's counts, on made-up pools; the truth of development seeds only.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_report.py -q
"""
import json

import numpy as np

from experiments.quantify_shape_uncertainty import report as Re        # first: limits the threads
from experiments.quantify_shape_uncertainty import parts as Pa
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.spread import spread
from experiments.quantify_shape_uncertainty.test_pools import circle, line, read
from experiments.tell_missed_from_ambiguous import line_scene as S


def case(seed, layout, label, outcome, lines):
    reading = read(lines)
    kept = dict(seed=seed, layout=layout, label=label, outcome=outcome, right_answer='stop', default_passes=True,
                reading={k: v for k, v in reading.items() if k != 'ends'}, gaps=P.gaps(lines, reading))
    return json.loads(json.dumps(Pa.one_line(kept)))                    # as the tables hold it


LOBED = circle()
LOBED[5] = 0.2*0.03
CASES = [case(1, 'few', 'ambiguous', 'ambiguous', dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 21.))),
         case(2, 'few', 'ambiguous', 'ambiguous', dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 40.), c=line(circle(), outcome=R.EDGE))),
         case(3, 'few', 'ambiguous', 'ambiguous', dict(a=line(LOBED, H=4*np.diag([1e6]*7+[1e4])))),
         case(4, 'few', 'few_and_stuck', 'stuck', {}), case(5, 'middle', 'middle_and_unique', 'unique', dict(a=line(circle()), c=line(circle(), outcome=R.EDGE)))]


def test_rows_and_classes():
    few = [c for c in CASES if c['layout'] == 'few']
    rows = Re.rows_of(few)
    assert rows['flat, fit'] == dict(counts={'1': 1, '2': 1, '3': 0, '4': 1, '5': 0, 'empty': 1, Re.NO_ROW: 0}, partial={'1': 0, '2': 1})
    assert rows['simulation, fit']['counts'][Re.NO_ROW] == 1 and rows['simulation, fit']['counts']['4'] == 0
    assert Re.rows_of(CASES[4:])['flat, fine']['counts']['5'] == 1
    classes = Re.w2_counts(few[:3])
    assert (classes['flat, fit']['above 0.05'], classes['flat, fit']['below 0.01'], classes['flat, fit'][P.NO_PAIR], classes['flat, fit'][Re.CONDITIONAL]) == (1, 1, 1, 1)
    close = Re.w2_counts([case(6, 'few', 'ambiguous', 'ambiguous', dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 27.)))]+few[:1])['flat, fit']
    assert [close[k] for k in list(Re.CUMULATIVE)[:4]] == [1, 2, 0, 0]              # cumulative: 0.38 and 0.03
    assert classes['simulation, fit'][Re.NO_ROW] == 1 and list(classes['simulation, fit'].values()) == [1, 1, 0, 1, 0, 0, 1, 0, 1]


def test_outcomes_and_changes():
    found = Re.outcomes(CASES)['few: Ambiguous']
    assert (found['pools'], found['ends'], found[P.COMPLETE], found[P.PARTIAL], found['pairs']) == (3, 6, 2, 1, 2)
    assert found['outcomes'][R.CANDIDATE] == 5 and found['outcomes'][R.EDGE] == 1 and found['groups'] == {1: 1, 2: 2}
    changes = Re.row_changes(CASES)
    assert changes['common'] == 3 and changes['left_out'] == dict(unsupported=1, empty=1, partial_without_a_candidate=0) and changes['twice_the_resolution'] == []
    lines = {c['seed']: c for c in map(Re.case_line, CASES)}
    assert lines[3]['one_answer'] and not lines[5]['one_answer'] and not lines[1]['one_answer'] and lines[4]['trusted'] is None


def test_gaps_add_up_over_pools():
    counts = Re.gap_counts([c for c in CASES if c['layout'] == 'few'])
    assert counts['stored, fit']['pools'] == 3 and counts['stored, fit']['ends'] == 6 and counts['candidates, fit']['above_c95_p'] == 1


def test_a_case_without_a_candidate_in_D_is_named():
    D = dict(status='sampled', groups=0)
    row = dict(seed=1, layout='few', pair='in neither', D=D, row_agrees=None, sampled=True)
    found = Re.family_counts(dict(D=[row, dict(row, seed=2, D=dict(D, groups=1))], C=[]))
    assert found['cases_without_a_candidate_in_D'] == [[1, 'few']] and found['cases_that_differ'] == []


def test_equal_weights_are_counted_apart_and_the_result_is_json():
    equal = case(1, 'few', 'ambiguous', 'ambiguous', dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 20.)))
    found = Re.beside_truth([equal, CASES[0]])
    assert (found['pairs_with_a_heavier_side'], found['pairs_with_equal_weights'], found['pairs'][0]['heavier_is_nearer']) == (1, 1, None)
    json.dumps(found, allow_nan=False)


def test_beside_the_truth():
    true = np.sqrt(S.draw_truth(1)[0].area/np.pi)
    near_is_heavy = case(1, 'few', 'ambiguous', 'ambiguous', dict(a=line(circle(true), 20.), b=line(circle(1.3*true), 21.)))
    far_is_heavy = case(1, 'few', 'ambiguous', 'ambiguous', dict(a=line(circle(true), 21.), b=line(circle(1.3*true), 20.)))
    found = Re.beside_truth([near_is_heavy, far_is_heavy, CASES[3]])
    assert [p['heavier_is_nearer'] for p in found['pairs']] == [True, False] and (found['heavier_is_nearer'], found['pairs_with_a_heavier_side'], found['pairs_with_equal_weights']) == (1, 2, 0)
    assert found['area_over_true']['few']['count'] == 4 and np.isclose(found['area_over_true']['few']['values'][-1], 1.69)


def test_spreads_are_counted_apart():
    one = spread(circle(), np.diag([1e6]*7+[1e4]))
    spreads = [dict(seed=1, layout='few', label='ambiguous', status=status, trusted=not distrust, distrust=[], wide=False, **one) for status, distrust in (
        (P.COMPLETE, []), (P.COMPLETE, ['probe not allowed']), (P.PARTIAL, []))]
    tables = Re.spread_tables(spreads)
    assert [tables[k]['by_layout']['few']['pools'] for k in ('complete, all', 'complete, trusted', 'partial, all', 'partial, trusted')] == [2, 1, 1, 1]
    assert tables['complete, all']['by_layout']['many']['full_width_log_area'] is None and tables['complete, all']['by_layout']['few']['at_least_log_1_3'] == 0
