"""The whole chain on planted records, without a solve: a small run of E2 written by E2's own functions, our records beside
it, then ``inputs.check``, the settling rounds, ``tables`` and the report. The counts that come out are checked by hand.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_chain.py -q
"""
import csv
import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import parts as Pa         # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import family_checks as FC
from experiments.quantify_shape_uncertainty import inputs as I
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty import report as Re
from experiments.quantify_shape_uncertainty import rule_again as RA
from experiments.quantify_shape_uncertainty.test_pools import H1, check, circle
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous import rule as E
from experiments.tell_missed_from_ambiguous.pool import write_json
from experiments.tell_missed_from_ambiguous.report import checksums
from experiments.tell_missed_from_ambiguous.test_label import write_run

SIZES = L.Sizes(first_seed=0, block=1, blocks=1, cases=1, round=1, starts=4, middle=13)
BUDGET = 2
SMALL, LARGE, DESCENDS = circle(0.030), circle(0.036), 'a small step descends'
LOBED, WIDE_H = circle(0.030), np.diag([1e6, 1e6, 2e-3**-2, 1e6, 1e6, 1e6, 1e6, 1e4])
LOBED[5] = 0.2*0.030                              # outside the simulation's support
BIG_LOBED = LOBED*np.r_[1, 1, np.full(5, 1.2), 1]


def end(q, S_=20., H=H1, outcome=R.CANDIDATE):
    q = np.asarray(q, float)
    return dict(q=q.tolist(), S=S_, S_fine=S_, area=F.state(q, F.A if len(q) == 8 else F.D).area, permittivity=float(np.exp(q[-1])), H=np.asarray(H).tolist(),
                outcome=outcome, check_reason=None, predicted_drop=1e-9, weakest=0.1, slowest=0.8, steps=3, stop='predicted drop below 1e-8',
                last_trials=dict(refused=0), work=work(100), work_fine=work(5), seconds=1., fine_seconds=.1)


def work(factorisations, failed=0):
    return dict(R.NO_WORK, factorisations=factorisations, failed_solves=failed)


EDGE = end(SMALL, outcome=R.EDGE)
NONE = None                                       # the stored end does not pass E2's check
# What the refits of a case's starts 0 to 3 end in, by the row of its label pool. ``rule_0001`` passes where it is given.
ENDS = {
    (0, 'few'): [end(SMALL), end(LARGE, 21.), NONE, NONE],                      # row 1
    (0, 'many'): [NONE, end(SMALL), end(SMALL), NONE],                          # start 0 fails with another area: missed; row 4
    (0, 'middle'): [end(SMALL), end(LARGE, 21.), end(SMALL), NONE],             # row 1, complete
    (1, 'middle'): [end(SMALL), end(LARGE, 21.), EDGE, NONE],                   # row 1, partial
    (2, 'middle'): [end(SMALL), end(LARGE, 40.), NONE, NONE],                   # row 2, complete
    (3, 'middle'): [end(SMALL), end(LARGE, 40.), 'no start', NONE],             # row 2, partial
    (4, 'middle'): [end(SMALL, H=WIDE_H), NONE, NONE, NONE],                    # row 3
    (5, 'middle'): [end(SMALL), NONE, NONE, NONE],                              # row 4; its rule pool is partial
    (6, 'middle'): [end(SMALL), EDGE, NONE, NONE],                              # row 5
    (7, 'middle'): [NONE]*4,                                                    # empty
    (8, 'middle'): [end(LOBED, H=4*H1), NONE, NONE, NONE],                              # row 4, without support under the simulation
    (9, 'middle'): [end(SMALL, 19.), end(SMALL, 20.), NONE, NONE],              # its first member fails: two retries, then row 1
    (10, 'middle'): [end(SMALL), end(LARGE), NONE, NONE],                       # row 1, equal weights
    (11, 'middle'): [end(SMALL), end(BIG_LOBED, 21.), NONE, NONE],              # row 1; under the simulation row 2 with infinite odds
    (12, 'middle'): [end(SMALL), end(LARGE, 27.), NONE, NONE]}                  # row 2, w2 = 0.029
RULE_ENDS = {(0, 'middle'): end(LARGE, 21.), (5, 'middle'): EDGE}
RETRIES = {((9, 'middle'), 'start_0000'): end(LARGE, 20.5), ((9, 'middle'), 'start_0001'): end(SMALL, 20.)}
AMBIGUOUS = 9                                     # few 0 and middle 0, 1, 2, 3, 9, 10, 11, 12


def stored(case, index, one, radius=None):
    """E2's record of a fit whose end passes when there is a refit of it."""
    radius = radius or (0.036 if one is NONE and case[1] == 'many' or isinstance(one, dict) and one['area'] > 3.3e-3 else 0.030)
    if case == (9, 'middle') and index == 1:
        radius = 0.036                            # E2 saw two areas
    state, misfit = S.State.circle(0.12j, radius, 9.), 25.+index if one is not NONE else 1e4
    return dict(seed=case[0], index=index, valid=True, problem=None, misfit=misfit, misfit_fine=misfit, count=40, area=state.area, state=state.record(), outcome='x', stop='y',
                stages=[], seconds=2., fine_seconds=.5, cap_hits=0, given_start=False, peak_memory_mb=500.,
                work=dict(factorisations=100, forward_right_hand_sides=400, reciprocal_right_hand_sides=100, failed_solves=int(index == 3), failed_reciprocal_solves=0))


def plant_e2(out):
    write_run(out, SIZES, lambda case, index: stored(case, index, ENDS[case][index]))
    labels = L.collect(out)
    cases = E.searched_cases(labels)
    assert set(cases) == set(ENDS)
    write_json(out/'part_b.json', dict(budgets=[BUDGET], cases=[list(c) for c in cases]))
    rule = E.Rule(out, cases, [BUDGET])
    waiting = rule.react(None, None)
    while waiting:
        (case, name), (_, _, _, given) = waiting.popitem()
        record = stored(case, given['index'], RULE_ENDS.get(case, NONE) if name == 'rule_0001' else NONE)
        E.rule_folder(out, case).mkdir(parents=True, exist_ok=True)
        write_json(E.rule_folder(out, case)/f'{name}.json', record)
        waiting.update(rule.react((case, name), record))
    E.answers(out)
    (out/'local_records.sha256').write_text(checksums(out))


def first_refit(run, case, name, one, family=F.A):
    record = run.record(case, name)
    retried = family == F.A and (case, name) in RETRIES
    ends = {} if one == 'no start' else dict(nearest=one)
    return dict(seed=case[0], layout=case[1], index=record['index'], family=list(family), count=40, stored_S=record['misfit'], stored_S_fine=record['misfit_fine'],
                stored_area=record['area'], stored_permittivity=9., gap=1e-4, counts=next(iter(ends), None), outcome=one['outcome'] if ends else R.NO_START, ends=ends,
                start_problems=dict(nearest=None if ends else 'crosses itself', cut=None if retried else 'crosses itself'),
                work=work(100), work_fine=work(5), seconds=1., name=name)


def answer(run, task):
    """What a task of a settling round would write: the check of an ideal linear model, or the planted retry."""
    _, _, _, case, what, name, start, kind = task
    if what == 'retry':
        one = RETRIES[case, name]
        return f'{kind}_retries', name, dict(seed=case[0], layout=case[1], name=name, start=start, outcome=one['outcome'], end=one, work=work(200, 1), work_fine=work(5), seconds=2.)
    one = Pa.end_from(run, kind, case, name, start)
    good = not (kind == 'A' and case == (9, 'middle') and start == 'nearest')
    made = check(dict(counts=start, ends={start: one}), minimum=good, reason=None if good else DESCENDS)
    return f'{kind}_checks', Pa.start_file(name, start), dict(
        made, name=name, start=start, small_steps=0 if case == (4, 'middle') else 16, J_errors=[1e-9]*8, H_difference=1e-10, normal_move_ratio=.3,
        normal_move_rank=len(one['q'])-1, work=work(275), work_fine=work(15), seconds=3.)


def settle_all(run, kind):
    react, count = Pa.rounds(run, kind), 0
    waiting = react(None, None)
    while waiting:
        name, task = waiting.popitem()
        folder, file, record = answer(run, task)
        waiting.update(react(name, Pa.write_task(run, folder, task[3], file, record)))
        count += 1
    return count


def plant_ours(run):
    for case, ends in ENDS.items():
        named = {f'start_{i:04d}': one for i, one in enumerate(ends) if one is not NONE}
        for name, one in {**named, **({'rule_0001': RULE_ENDS[case]} if case in RULE_ENDS else {})}.items():
            Pa.write_task(run, 'A', case, name, first_refit(run, case, name, one))
    settle_all(run, 'A')
    wider = np.r_[SMALL[:7], 0, 0, SMALL[7]]
    ten = end(wider, 18., np.diag([1e6]*9+[1e4]))
    for case, name, start in Pa.best_of_label_pools(run, Pa.Pools(run, 'A')):
        line = dict(outcome=R.CANDIDATE, counts='candidate of A', ends={'candidate of A': ten}, work=work(300), work_fine=work(5), seconds=2.)
        Pa.write_task(run, 'C', case, Pa.start_file(name, start), dict(first=name, start=start, outcome=R.CANDIDATE, line=line, check=dict(
            check(dict(counts='c', ends=dict(c=ten))), work=work(335), work_fine=work(15), seconds=3.)))
    for case, listed in run.d_list().items():
        for i in listed['starts']:
            Pa.write_task(run, 'D', case, f'start_{i:04d}', first_refit(run, case, f'start_{i:04d}', EDGE if case[1] == 'few' else ten, F.D))
    settle_all(run, 'D')


def plant(folder):
    """(the run, planted and checked) in an empty folder."""
    e2, out = folder/'e2', folder/'run'
    plant_e2(e2)
    out.mkdir()
    write_json(out/'d_list.json', dict(run=str(e2), named=[], cases=FC.ends_of_D(e2)))
    run = Pa.Run(out, e2)
    I.check(run)
    plant_ours(run)
    return run


@pytest.fixture(scope='module')
def chain(tmp_path_factory):
    run = plant(tmp_path_factory.mktemp('chain'))
    assert Pa.tables(run)
    Re.report(run.out, run.out)
    return run, json.loads((run.out/'summary.json').read_text()), (run.out/'summary.md').read_text()


# --- what comes out --------------------------------------------------------------------------------------

def test_both_files_are_written_with_every_row(chain):
    _, summary, text = chain
    assert summary['cases'] == 15 and summary['ambiguous'] == AMBIGUOUS and len(text) > 5000
    middle = summary['rows']['all']['middle']
    assert middle['flat, fit'] == dict(counts={'1': 5, '2': 3, '3': 1, '4': 2, '5': 1, 'empty': 1, Re.NO_ROW: 0}, partial={'1': 1, '2': 1})
    assert middle['flat, fine'] == middle['flat, fit']
    assert middle['simulation, fit'] == dict(counts={'1': 4, '2': 4, '3': 1, '4': 1, '5': 1, 'empty': 1, Re.NO_ROW: 1}, partial={'1': 1, '2': 1})
    assert summary['rows']['all']['few']['flat, fit']['counts']['1'] == 1 and summary['rows']['all']['many']['flat, fit']['counts']['4'] == 1
    assert (summary['outcomes']['middle: Middle and unique']['partial'], summary['outcomes']['middle: Middle and stuck']['empty']) == (1, 1)


def test_the_classes_of_step_4(chain):
    counts = chain[1]['w2_ambiguous']['all']['middle']['flat, fit']
    assert [counts[k] for k in Re.CUMULATIVE] == [5, 6, 0, 2, 0, 0, 0, 0] and counts[Re.CONDITIONAL] == 2
    simulation = chain[1]['w2_ambiguous']['all']['middle']['simulation, fit']
    assert [simulation[k] for k in Re.CUMULATIVE] == [4, 5, 0, 3, 0, 0, 0, 0]
    every = Re.w2_counts(Re.packed(chain[0].out/'pools.json.gz')['label'])
    assert [every['flat, fit'][k] for k in Re.CUMULATIVE] == [6, 7, 0, 2, 4, 1, 0, 1]                 # row 5 is not "no pair"
    assert [every['simulation, fit'][k] for k in Re.CUMULATIVE] == [5, 6, 0, 3, 3, 1, 1, 1]


def test_infinite_odds_and_equal_weights(chain):
    run, summary, text = chain
    by = {(c['seed'], c['layout']): c for c in summary['table']}
    assert by[11, 'middle']['log_odds'][P.SIMULATION] == 'infinite' and by[11, 'middle']['w2'][P.SIMULATION] == 0. and by[5, 'middle']['log_odds'][P.SIMULATION] is None
    assert 'infinite' in text
    truth, expected = summary['truth'], []
    for case, radii in {(0, 'few'): (.030, .036), **{(i, 'middle'): (.030, .036) for i in (0, 1, 2, 3, 9, 12)}, (11, 'middle'): (.030, None)}.items():
        areas = [np.pi*r**2 if r else F.state(BIG_LOBED, F.A).area for r in radii]
        true = S.draw_truth(case[0])[0].area
        expected.append(abs(np.log(areas[0]/true)) < abs(np.log(areas[1]/true)))             # the small one is always the heavier
    assert (truth['heavier_is_nearer'], truth['pairs_with_a_heavier_side'], truth['pairs_with_equal_weights']) == (sum(expected), 8, 1)
    assert f'the heavier is nearer in {sum(expected)} of 8, 1 pairs with equal weights apart' in text


def test_the_retry_settles_the_pool_and_is_paid_once(chain):
    run, summary, _ = chain
    row = next(c for c in summary['table'] if (c['seed'], c['layout']) == (9, 'middle'))
    assert (row['status'], row['groups'], row['rows'][P.FLAT]) == (P.COMPLETE, 2, 1) and np.isclose(row['w2'][P.FLAT], 1/(1+np.exp(.25)))
    work_ = summary['work']
    assert (work_['retries']['middle']['records'], work_['retries']['few']['records'], work_['retries']['middle']['fit']['factorisations']) == (2, 0, 400)
    with gzip.open(run.out/'refits.csv.gz', 'rt') as lines:
        lines = [r for r in csv.DictReader(lines) if (r['seed'], r['layout'], r['family']) == ('9', 'middle', 'A')]
    first, retry = (next(r for r in lines if (r['name'], r['attempt']) == ('start_0000', a)) for a in ('first', 'retry'))
    assert (first['pools'], first['counts_in'], first['rejected']) == ('label 2', '', f'label: {DESCENDS}; 2: {DESCENDS}')
    assert (retry['pools'], retry['counts_in'], retry['start'], retry['final_outcome']) == ('label 2', 'label 2', 'cut', R.CANDIDATE)
    assert (float(retry['gap_candidates']), retry['gap_stored'], first['gap_candidates'], first['gap_stored'], float(first['gap_across'])) == (.5, '', '', '0', 5.)
    other = next(r for r in lines if (r['name'], r['attempt']) == ('start_0001', 'retry'))
    assert other['pools'] == 'label'                                    # the rule's pool holds start 0 alone
    # The rule's pool of this case: one refit, one retry, the failed check and the one after it.
    rows = json.loads((run.out/'rule_again.json').read_text())['cases']
    new = next(r for r in rows if (r['seed'], r['layout']) == (9, 'middle'))['new_work']
    assert (new['records'], new['factorisations'], new['failed_solves'], new['records_with_failed_calls']) == (4, 105+205+2*290, 1, 1)


def test_the_rules_answers(chain):
    part = chain[1]['rule'][str(BUDGET)]
    assert part['bases'] == {RA.FROM_WEIGHTS: 12, RA.FROM_EMPTY: 2, RA.FROM_PARTIAL: 1}
    assert part['pools'] == dict(trusted=13, not_trusted=0, without_candidate=0, empty=2)
    assert part['reference']['left_out_partial'] == 3 and part['reference']['empty_keep_e2s'] == 1
    assert part['changed']['common'] == 11 and part['changed']['left_out'] == dict(fallback=1, empty=2, unsupported=1)
    of = part['scores']
    cases = {(name, pools, kind): t['cases'] for name in RA.REFERENCES for pools, some in of[name].items() for kind, t in some.items()}
    assert [cases[(RA.OF_LABELS, *k)] for k in ((RA.ALL, RA.WITH), (RA.ALL, RA.WITHOUT), (RA.TRUSTED, RA.WITH), (RA.TRUSTED, RA.WITHOUT))] == [15, 14, 13, 12]
    assert [cases[(RA.OF_WEIGHTS, *k)] for k in ((RA.ALL, RA.WITH), (RA.ALL, RA.WITHOUT), (RA.TRUSTED, RA.WITH), (RA.TRUSTED, RA.WITHOUT))] == [12, 11, 10, 9]
    assert part['changed']['against_E2']['cases'] == 0                  # the one pair of the rule's pools is E2's too


def test_D_and_the_other_parts(chain):
    summary = chain[1]
    assert summary['families']['cases_without_a_candidate_in_D'] == [[0, 'few']] and summary['families']['pairs']['middle'] == {'in A only': 8}
    assert summary['checks']['no_small_step_available'] == 1 and summary['checks']['centre_failed'] == 0 and summary['checks']['reasons'] == {DESCENDS: 1}
    assert summary['families']['C']['cases'] == 13 and Path(chain[0].out/'rows_by_label.png').exists()
    assert summary['spreads']['complete, trusted']['by_layout']['middle']['at_least_log_1_3'] == 1
