"""The whole chain on planted records: a small run of E2, stand-ins for the solves, then every part, the tables and the report.
The counts that come out are checked by hand. Here are the six tests that plan 02 asks for before the freeze.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/refit_stuck_cases/test_chain.py -q
"""
import ast
import csv
import gzip
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from experiments.refit_stuck_cases import parts as Pa                  # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.inputs import folder_digest
from experiments.quantify_shape_uncertainty.test_pools import H1, check, circle
from experiments.refit_stuck_cases import cases as K
from experiments.refit_stuck_cases import inputs as I
from experiments.refit_stuck_cases import numbers as N
from experiments.refit_stuck_cases import outcomes as O
from experiments.refit_stuck_cases import readings as Rd
from experiments.refit_stuck_cases import report as Re
from experiments.refit_stuck_cases import tables as Tb
from experiments.refit_stuck_cases import tasks as T
from experiments.refit_stuck_cases import truth as Tr
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous.pool import write_json

SIZES, STARTS = dict(budgets=[1, 2, 3], after=[5]), 5
STUCK = [(0, 'many'), (0, 'middle'), (1, 'many'), (2, 'many'), (3, 'many'), (4, 'many'), (5, 'many'), (6, 'many')]
CONTROL = [(7, 'many'), (8, 'middle')]
GO_ON = [(0, 'middle'), (2, 'many'), (5, 'many'), (6, 'many')]
DESCENDS = 'a small step descends'


# --- what each refit ends in -----------------------------------------------------------------------------------

def right(seed):
    """The family outline nearest to the simulated object."""
    return F.nearest(S.draw_truth(seed)[0], F.A)[0]


def larger(seed, factor=1.3):
    """The same with every length ``factor`` times as long: another area, 1.69 times at 1.3."""
    return right(seed)*np.r_[1, 1, np.full(5, factor), 1]


def end(q, S_=20., kind=R.CANDIDATE, passes=None, family=F.A):
    q = np.asarray(q, float)
    passes = kind == R.CANDIDATE if passes is None else passes
    unchecked = kind == O.POINT_UNCHECKED
    return dict(q=q.tolist(), S=S_, S_fine=None if unchecked else S_, area=F.state(q, family).area, permittivity=float(np.exp(q[-1])), H=np.asarray(H1).tolist(),
                outcome=R.FAILS_CHECK if kind in (O.POINT_ABOVE, O.POINT_UNCHECKED) else kind, check_reason=R.FINE_MISSING if unchecked else R.ABOVE_LIMIT if kind == O.POINT_ABOVE else None,
                check=C.PASSES if passes else C.UNCHECKED if unchecked else C.FAILS, predicted_drop=1e-9, weakest=0.1, slowest=0.8, steps=3, stop='predicted drop below 1e-8',
                work=work(100), work_fine=work(5), seconds=1., fine_seconds=.5)


def work(factorisations, failed=0):
    return dict(R.NO_WORK, factorisations=factorisations, failed_solves=failed)


NONE = []                                         # no allowed start
PLAN = {                                          # {case: {start: its attempts}} of the refits from E2's ends; what is not named has no allowed start
    (0, 'many'): {0: [end(right(0))], 1: [end(right(0))]},
    (1, 'many'): {0: [end(right(1)+1e-3*np.eye(8)[0], 19.)]},                            # its local check fails, the retry gives another candidate
    (2, 'many'): {0: [end(larger(2), 90., R.NO_MINIMUM), end(larger(2, 1.1), 21., R.EDGE, passes=True)], 4: [end(right(2))]},
    (3, 'many'): {1: [end(larger(3))]},                                # a wrong return at a differing area
    (4, 'many'): {0: [end(right(4), 21.)], 2: [end(larger(4), 20.)]},  # a differing pair at 3 starts
    (5, 'many'): {0: [end(right(5), 105., O.POINT_ABOVE)], 2: [end(right(5), 104., O.POINT_ABOVE)], 4: [end(right(5), 103., O.POINT_ABOVE)]},
    (6, 'many'): {0: [end(right(6), 20., O.POINT_UNCHECKED)]},
    (7, 'many'): {1: [end(right(7))], 2: [end(larger(7), 22.)]},       # the control: one candidate at a differing area
}
RETRIES = {((1, 'many'), 0): dict(end(right(1), 20.), work=work(200, 1))}
FAILED = {(1, 'many'): 19.}                       # the check at the end with this S fails
COLD = {(0, 'many'): {1: end(right(0))}, (2, 'many'): {1: end(right(2))}}      # else an edge; start 0 of (0, many) is not allowed
NO_STATE = ((0, 'middle'), 2)                     # E2's fit raised
DEFAULT_PASSES = ((3, 'many'), 1)
TRUTH_FAILS = 3


def case_of(seed, layout='many'):
    return R.Case(seed, layout, S.LAYOUTS[layout], np.zeros((5, len(S.LAYOUTS[layout])), complex), 1.)


def line_of(case, record, family, ends, problems):
    ends = dict(zip(('nearest', 'cut'), ends))
    counts = next((n for n, one in ends.items() if one['outcome'] == R.CANDIDATE), next(iter(ends), None))
    return dict(seed=case.seed, layout=case.layout, index=record['index'], family=list(family), count=case.count, stored_S=record['misfit'], gap=1e-3, start_problems=problems,
                counts=counts, outcome=ends[counts]['outcome'] if ends else R.NO_START, ends=ends, work=R.add(R.NO_WORK, *(e['work'] for e in ends.values())),
                work_fine=R.add(R.NO_WORK, *(e['work_fine'] for e in ends.values())), seconds=2.*len(ends))


def refit_end(case, record, family):
    key, i = (case.seed, case.layout), record['index']
    if tuple(family) == K.SMALL:
        return line_of(case, record, family, [end([*circle()[:5], np.log(9.)], 500.+i, O.POINT_ABOVE, family=K.SMALL)], dict(nearest=None, cut='crosses itself'))
    ends = PLAN.get(key, {}).get(i, NONE)
    problem = None if ends else 'crosses itself'
    return line_of(case, record, family, ends, dict(nearest=problem, cut=None if len(ends) == 2 or (key, i) in RETRIES else 'crosses itself'))


def retry_end(case, record, family, start):
    one = RETRIES[(case.seed, case.layout), record['index']]
    return dict(seed=case.seed, layout=case.layout, index=record['index'], family=list(family), count=case.count, start=start, outcome=one['outcome'], end=one, work=work(200, 1), work_fine=work(5), seconds=3.)


def refit(q, family, case):
    if tuple(family) == F.C:
        return end(q, 60., family=F.C)
    index = int(round(1e3*q[0])) if q[2] == 0.03 else None              # the start circles carry their index in x
    if index is None:                                                   # a reference from the truth
        return end(q, 20. if tuple(family) == F.A and case.seed != 5 else 300., R.CANDIDATE if tuple(family) == F.A and case.seed != 5 else O.POINT_ABOVE, family=family)
    return COLD.get((case.seed, case.layout), {}).get(index) or end(circle(), 1e4, R.EDGE)


def local_check(q, family, case):
    one = end(q, family=family)
    S_ = next((e['S'] for plan in (PLAN.get((case.seed, case.layout), {}),) for ends in plan.values() for e in ends if e['q'] == one['q']), 20.)
    good = FAILED.get((case.seed, case.layout)) != S_
    size = len(one['q'])
    return dict(check(dict(counts='x', ends=dict(x=dict(one, S=S_)))), minimum=good, reason=None if good else DESCENDS, H=(np.eye(size)*1e6).tolist(), seed=case.seed, layout=case.layout,
                family=list(family), sd_log_area=.01, work=work(275), work_fine=work(15), seconds=4.)


def fit_start(task):
    from pathlib import Path
    record = stored((task['seed'], 'many' if len(task['traces']) == 8 else 'middle'), task['index'], again=True)
    write_json(Path(task['folder'])/f"{task['name']}.json", record)
    return record


# --- E2's run --------------------------------------------------------------------------------------------------------

def stored(case, index, again=False):
    """E2's record of a fit. ``again`` is the default method begun at the stored end."""
    start = S.State.circle(complex(index*1e-3, 0.12), 0.03, 100. if (case, index) == ((0, 'many'), 0) else 9.)
    record = dict(seed=case[0], index=index, given_start=again, count=80 if case[1] == 'many' else 40, start=start.record(), start_seconds=.25 if index == 0 and not again else 0.,
                  start_solves=int(index == 0 and not again), peak_memory_mb=500.)
    if (case, index) == NO_STATE and not again:
        return dict(record, valid=False, problem='exception', traceback='x')
    passes = (case, index) == DEFAULT_PASSES if again else case in CONTROL and not (case == (7, 'many') and index in (1, 2))
    state, misfit = S.draw_truth(case[0])[0] if again else S.State.circle(0.12j, 0.03, 9.), 30. if passes else 1e4
    return dict(record, valid=True, problem=None, misfit=misfit, misfit_fine=misfit, area=state.area, state=state.record(), outcome='x', stop='y', stages=[], seconds=2., fine_seconds=.5,
                fine_solves=5, cap_hits=0, work=dict(factorisations=300, forward_right_hand_sides=2400, reciprocal_right_hand_sides=100, failed_solves=0, failed_reciprocal_solves=0))


def plant(e2):
    """E2's folder with the committed tables, and the reference pools of the control beside it."""
    entries, digests, rows = [], [], []
    for case in sorted(STUCK+CONTROL):
        folder = L.case_folder(e2, case)
        folder.mkdir(parents=True)
        write_json(folder/'case.json', dict(seed=case[0]))
        for i in range(STARTS):
            record = stored(case, i)
            write_json(folder/f'start_{i:04d}.json', record)
            rows.append(L.row(case[1], record))
        digest, files = folder_digest(folder)
        digests.append(f'{digest}  cases/{folder.name}  {files} files')
        stuck = case in STUCK
        entries.append(dict(seed=case[0], layout=case[1], outcome='stuck' if stuck else 'unique', default_passes=not stuck,
                            label='stuck' if stuck else 'found' if case[1] == 'many' else 'middle_and_unique'))
    entries += [dict(seed=9, layout='many', default_kind='passes'), dict(seed=9, layout='middle', outcome='unique', label='middle_and_unique', default_passes=False)]      # not searched; start 0 fails
    write_json(e2/'labels.json', dict(sizes=dict(starts=STARTS), cases=entries))
    (e2/'local_records.sha256').write_text('\n'.join(digests)+'\n')
    L.write_table(e2/'fits.csv.gz', L.FIELDS, rows)
    groups = {case: dict(end(right(case[0])), first='start_0000') for case in CONTROL}
    (e2.parent/'reference.json.gz').write_bytes(gzip.compress(json.dumps(dict(label=[dict(seed=s, layout=l, reading=dict(status='complete', groups=[groups[s, l]])) for s, l in CONTROL])).encode()))
    return e2


def stand_ins(patch):
    """In place of every solve. The workers are forked, so they have them too."""
    for module, name, function in ((R, 'refit_end', refit_end), (R, 'retry_end', retry_end), (R, 'refit', refit), (T, 'local_check', local_check), (Tr, 'local_check', local_check),
                                   (T.MS, 'fit_start', fit_start), (R, 'open_case', lambda run, key, test_seeds=False: case_of(*key)), (T, 'perf_counter', lambda: 0.),
                                   (Tr, 'perf_counter', lambda: 0.), (Tr.X, 'misfit', lambda state, traces, data, eta, settings, fine=False: 1e4 if state.area == S.draw_truth(TRUTH_FAILS)[0].area else 10.)):
        patch.setattr(module, name, function)


def new_run(e2, out):
    out.mkdir(exist_ok=True)
    return K.Run(out, e2, development=dict(sizes=SIZES, reference=str(e2.parent/'reference.json.gz')))


def run_part(e2, out, part):
    """As the program does it: a new process would open the run, check it and run the part."""
    run = new_run(e2, out)
    I.check(run)
    return Pa.timed(run, part, 2, lambda: Tb.write_tables(run) if part == 'tables' else Pa.run_tasks(run, part, 2))


@pytest.fixture(scope='module')
def chain(tmp_path_factory):
    """(E2's folder, the finished run, its numbers)."""
    root = tmp_path_factory.mktemp('chain')
    e2, out = plant(root/'e2'), root/'throwaway'
    with pytest.MonkeyPatch.context() as patch:
        stand_ins(patch)
        for part in Pa.PARTS:
            assert run_part(e2, out, part)
        commit(out)
        s = N.numbers(out, 2)
        assert Re.report(out, out) == s
        yield e2, out, s


def commit(out):
    ignored = '\n'.join(f'{kind}/' for kind in (*Tb.LOCAL, 'references'))
    (out/'.gitignore').write_text(ignored+'\n*.state.json\n')
    for command in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'tables']):
        subprocess.run(['git', '-C', str(out), *command], check=True, capture_output=True)


def pools_of(out):
    return Rd.index(N.packed(out/'pools.json.gz'))


# --- the six tests before the freeze ----------------------------------------------------------------------------------------

def test_1_a_failed_local_check_its_retry_and_the_pool_settled_again(chain):
    one = pools_of(chain[1])[K.MAIN][1, 'many'][1]
    assert one['failed_checks'] == [['start_0000', 'nearest', DESCENDS]] and one['retries'] == ['start_0000']
    assert [(g['name'], g['start']) for g in one['groups']] == [('start_0000', 'cut')] and one['returned'] == 'start_0000'
    assert one['flags'] == {O.DATA_PASS: True, O.CANDIDATE: True, O.PAIR: False, O.FAILED_CHECK: True}
    assert one['checks'] == [['start_0000', 'nearest'], ['start_0000', 'cut']]
    assert [(p['start'], p['outcome']) for p in one['passing']] == [('nearest', R.CANDIDATE)]          # the rejected end passes the check still
    assert one['added'] == dict(factorisations=105+205+2*290, forward_right_hand_sides=0, reciprocal_right_hand_sides=0, failed_calls=1, fits_with_unknown_work=0, fits_with_lost_counts=0, seconds=2.+3.+2*4.)


def test_2_a_second_attempt_that_passes_at_an_edge_is_no_candidate_and_goes_on(chain):
    main = pools_of(chain[1])[K.MAIN][2, 'many']
    assert main[3]['outcome'] == O.PASSING_ONLY and main[3]['returned'] is None and main[3]['flags'][O.DATA_PASS] and not main[3]['flags'][O.CANDIDATE]
    assert [(p['name'], p['start'], p['outcome']) for p in main[3]['passing']] == [('start_0000', 'cut', R.EDGE)]
    assert main[3]['attempts'] == {R.NO_MINIMUM: 1, R.EDGE: 1}
    assert [2, 'many'] in json.loads((chain[1]/'goes_on.json').read_text())['cases']
    assert main[5]['outcome'] == O.RETURNED and main[5]['returned'] == 'start_0004' and O.first_budget(main) == 5


def test_3_a_cold_start_that_is_not_allowed_keeps_its_place_and_costs_nothing(chain):
    cold = pools_of(chain[1])[K.COLD][0, 'many']
    assert (cold[1]['starts'], cold[1]['no_allowed_start'], cold[1]['outcome'], cold[1]['added']) == (1, 1, O.NOTHING, O.NO_COST)
    assert cold[1]['scratch'] == dict(O.NO_COST, factorisations=1, forward_right_hand_sides=8, seconds=.25)       # start 0's one solve
    assert (cold[2]['starts'], cold[2]['no_allowed_start'], cold[2]['outcome']) == (2, 1, O.RETURNED)
    pair, = [p for p in chain[2]['pairs'] if (p['question'], p['other'], p['budget'], p['cases']) == ('a checked candidate', K.COLD, 1, 'all')]
    assert pair['of'] == len(STUCK) and sum(pair[x] for x in Rd.FOUR) == len(STUCK)


def test_4_a_wrong_return_stops_is_carried_and_is_named(chain):
    found, s = pools_of(chain[1]), chain[2]
    assert 5 not in found[K.MAIN][3, 'many']
    carried = found['policy'][3, 'many'][5]
    assert carried['stopped'] and carried['returned'] == 'start_0001' and carried['added'] == found[K.MAIN][3, 'many'][3]['added']
    for where in ('first_step', 'policy'):
        wrong, = s['readings']['2'][where]['wrong']
        assert (wrong['seed'], wrong['name'], wrong['part']) == (3, 'start_0001', Rd.AT_DIFFERING_AREA) and wrong['area_ratio'] > 1.6
    assert '3 MANY (at a differing area' in (chain[1]/'report.md').read_text()


def test_5_a_differing_pair_is_unresolved_and_stops(chain):
    found, s = pools_of(chain[1]), chain[2]
    main = found[K.MAIN][4, 'many']
    assert main[2]['outcome'] == O.RETURNED and main[3]['outcome'] == O.DIFFERING and main[3]['returned'] is None and 5 not in main
    assert main[3]['pairs'] == [['start_0002', 'start_0000']] and found['policy'][4, 'many'][5]['outcome'] == O.DIFFERING
    assert [4, 'many'] not in json.loads((chain[1]/'goes_on.json').read_text())['cases']
    assert s['main']['2']['MANY']['standings'][Rd.RECOVERED] == s['main']['3']['MANY']['standings'][Rd.RECOVERED]+1
    assert [i['seed'] for i in s['flagged'] if i['method'] == K.MAIN] == [4]                           # the side that misses the tolerances


def test_6_a_stop_and_a_relaunch_between_the_steps_change_nothing(chain, tmp_path):
    e2, whole, s = chain
    out = tmp_path/'throwaway'
    assert run_part(e2, out, 'first_refits') and run_part(e2, out, 'settle_first')
    (out/'stop').touch()
    assert run_part(e2, out, 'extension_refits') is False
    assert not any((out/K.MAIN).glob('*/start_0003.json')) and json.loads((out/'extension_refits.state.json').read_text())['ended'].startswith('stopped')
    (out/'stop').unlink()
    for part in Pa.PARTS:                                              # a relaunch goes through every part again
        assert run_part(e2, out, part)
    for name in ('goes_on.json', 'pools.json.gz', 'attempts.csv.gz', 'control.json', 'wider.json', 'work.json', 'summary.json', 'local_records.sha256'):
        assert (out/name).read_bytes() == (whole/name).read_bytes(), name
    commit(out)
    again = N.numbers(out, 2)
    assert {k: v for k, v in again.items() if k not in ('times', 'written_by')} == {k: v for k, v in s.items() if k not in ('times', 'written_by')}
    assert [p['ended'] for p in json.loads((out/'times.json').read_text()) if p['part'] == 'extension_refits'] == ['stopped', 'all ended']


# --- the list of cases that go on ---------------------------------------------------------------------------------------------

def test_the_list_is_that_of_the_settled_pools_and_no_other_is_taken(chain, tmp_path):
    e2, whole, _ = chain
    assert json.loads((whole/'goes_on.json').read_text()) == dict(first_step=3, last_start=5, cases=[list(c) for c in GO_ON])
    out = tmp_path/'throwaway'
    with pytest.raises(ValueError, match='settle_first has not ended'):
        Pa.refits_of(new_run(e2, out), 'extension_refits')
    assert run_part(e2, out, 'first_refits') and run_part(e2, out, 'settle_first')
    kept = json.loads((out/'goes_on.json').read_text())
    write_json(out/'goes_on.json', dict(kept, cases=kept['cases'][1:]))
    for part in ('settle_first', 'extension_refits'):
        with pytest.raises(ValueError, match='not the list that the settled pools give'):
            run_part(e2, out, part)
    assert not any((out/K.MAIN).glob('*/start_0003.json'))
    write_json(out/'goes_on.json', kept)
    assert {case for case, _ in Pa.refits_of(new_run(e2, out), 'extension_refits')} == set(GO_ON)


# --- the tables ------------------------------------------------------------------------------------------------------------------

def test_the_outcomes_by_budget(chain):
    summary = json.loads((chain[1]/'summary.json').read_text())
    at = lambda table, kind='all': {k: v for k, v in table[kind]['outcomes'].items() if v}
    assert at(summary['main']['1']) == {O.RETURNED: 3, O.PASSING_ONLY: 1, O.ABOVE: 1, O.UNCHECKED: 1, O.NOTHING: 2}
    assert at(summary['main']['3']) == {O.DIFFERING: 1, O.RETURNED: 3, O.PASSING_ONLY: 1, O.ABOVE: 1, O.UNCHECKED: 1, O.NOTHING: 1}
    assert at(summary['policy']['5']) == {O.DIFFERING: 1, O.RETURNED: 4, O.ABOVE: 1, O.UNCHECKED: 1, O.NOTHING: 1}
    assert summary['went_on']['cases'] == 4 and at(summary['went_on']['5']) == {O.RETURNED: 1, O.ABOVE: 1, O.UNCHECKED: 1, O.NOTHING: 1}
    assert summary['cases'] == {'MANY': 7, 'MIDDLE': 1, 'all': 8, 'seeds stuck on both layouts': 2}
    assert summary['first_budget']['all'] == {'0': 3, '1': 3, '2': 1, '5': 1}
    assert summary['attempts'][K.MAIN][O.NO_STATE] == 1 and summary['attempts'][K.MAIN]['starts'] == 24
    assert summary['default']['3']['all'] == dict(cases=8, data_pass=1, ends={C.FAILS: 22, C.PASSES: 1, O.NO_STATE: 1})


def test_the_work_adds_up_both_ways(chain):
    e2, out, _ = chain
    found, table = pools_of(out), json.loads((out/'work.json').read_text())
    first = found[K.MAIN][2, 'many'][3]                               # two attempts, no check
    assert first['added']['factorisations'] == 210 and first['scratch']['factorisations'] == 210+3*305+1 and first['scratch']['seconds'] == first['added']['seconds']+3*2.5+.25
    default = found[K.DEFAULT][2, 'many'][3]
    assert default['added']['factorisations'] == 3*305 and default['scratch']['factorisations'] == 2*3*305+1
    middle = found[K.DEFAULT][0, 'middle'][3]                          # one stored record without a state: no fit, and E2's own work is unknown
    assert (middle['added']['factorisations'], middle['added']['fits_with_unknown_work'], middle['scratch']['fits_with_unknown_work']) == (2*305, 0, 1)
    assert (middle['added']['fits_with_lost_counts'], middle['scratch']['fits_with_lost_counts'], middle['scratch']['failed_calls']) == (0, 1, 0)
    with gzip.open(out/'attempts.csv.gz', 'rt') as lines:
        rows = list(csv.DictReader(lines))
    solves = lambda some: sum(int(r[k] or 0) for r in some for k in ('factorisations', 'fine_factorisations'))
    done = lambda *parts: sum(w['factorisations'] for part in parts for w in table[part].values())
    main = [r for r in rows if r['method'] == K.MAIN]
    assert solves(r for r in main if r['attempt'] != 'retry') == done('main, first step: lines', 'main, extension: lines')
    assert solves(r for r in main if r['attempt'] == 'retry') == done('main, first step: retries') == 205
    assert solves(r for r in rows if r['method'] == K.DEFAULT) == done('default: fits') and solves(r for r in rows if r['method'] == K.CONTROL) == done('control: lines') == 210
    # A check is counted once in the work done, and once for each pool that asks for it.
    assert table['main, first step: checks']['many']['records'] == 1+2+1+2
    asked = sum(len(r['checks']) for case in STUCK for k, r in found[K.MAIN][case].items() if k <= 3)
    assert asked == 3+2*3+2+(1+1+2)
    assert table['main, extension: checks']['many']['records'] == 1


def test_an_attempt_a_line(chain):
    with gzip.open(chain[1]/'attempts.csv.gz', 'rt') as lines:
        rows = [r for r in csv.DictReader(lines) if r['method'] == K.MAIN]
    of = lambda case, name: [r for r in rows if (int(r['seed']), r['layout'], r['name']) == (*case, name)]
    first, retry = of((1, 'many'), 'start_0000')
    assert (first['attempt'], first['start'], first['rejected'], first['first_member']) == ('first', 'nearest', DESCENDS, '')
    assert (retry['attempt'], retry['start'], retry['rejected'], retry['first_member'], retry['pools']) == ('retry', 'cut', '', 'start_0000', '1 2 3')
    assert [(r['attempt'], r['outcome'], r['check']) for r in of((2, 'many'), 'start_0000')] == [('first', R.NO_MINIMUM, C.FAILS), ('second', R.EDGE, C.PASSES)]
    lost, = of(*NO_STATE[:1], 'start_0002')
    assert (lost['attempt'], lost['outcome'], lost['stored_kind']) == ('none', O.NO_STATE, C.NO_END)
    assert of((0, 'middle'), 'start_0000')[0]['outcome'] == R.NO_START and len({(r['seed'], r['layout'], r['name']) for r in rows}) == 8*3+4*2


def test_the_control(chain):
    many, middle = json.loads((chain[1]/'control.json').read_text())
    assert (many['ends'], [g['name'] for g in many['candidates']], many['differing']) == (2, ['start_0001', 'start_0002'], ['start_0002'])
    assert many['candidates'][0]['area_ratio_to_reference'] == 1. and many['candidates'][0]['distance'] == 0.
    assert np.isclose(many['candidates'][1]['area_ratio_to_reference'], 1.69) and many['candidates'][1]['distance'] > 5
    assert (middle['ends'], middle['outcome'], middle['candidates']) == (0, O.NOTHING, [])
    counts = chain[2]['readings']['6']
    assert [counts['all'][k] for k in ('cases', 'with_an_end', 'with_a_candidate', 'with_a_differing_candidate')] == [2, 1, 1, 1] and counts['named'] == [[7, 'many', ['start_0002']]]


def test_the_wider_family_is_named_by_its_pools(chain):
    rows = json.loads((chain[1]/'wider.json').read_text())
    assert [(r['seed'], r['name'], r['named_by']) for r in rows] == [(5, 'start_0000', [1]), (5, 'start_0002', [3]), (5, 'start_0004', [5])]
    assert all(r['point']['minimum'] and r['candidate'] and len(r['end']['q']) == 10 and r['added']['factorisations'] == 290+105+290 for r in rows)
    assert json.loads((chain[1]/'summary.json').read_text())['main']['3']['all']['flags'][O.CANDIDATE] == 4        # never in A's count


# --- the report --------------------------------------------------------------------------------------------------------------------

def test_the_readings(chain):
    s = chain[2]
    r = s['readings']
    assert (r['1']['count'], r['1']['of'], r['1']['holds']) == (5, 7, False)
    assert (r['3']['count'], r['3']['of'], r['3']['says']) == (2, 8, 'low yield') and r['3b'] == dict(wrong=1, recovered=2, outnumber=False)
    assert (r['7']['count'], r['7']['of'], r['7']['cases'], r['7']['discuss']) == (3, 7, [[0, 'middle'], [5, 'many'], [6, 'many']], False)
    assert r['7']['split'] == {'no candidate through the extension': 3, 'a differing pair, stopped at 3': 1} and r['7']['not_recovered'] == 4
    assert r['7']['recovered_by_the_reference'] == [[0, 'middle'], [4, 'many'], [6, 'many']] and r['7']['recovered_by_cold'] == [] and r['7']['recovered_by_the_wider_family'] == [[5, 'many']]
    assert s['cases']['truth fails the check'] == 1 and s['main']['3']['truth fails the check']['standings'][Rd.WRONG] == 1


def test_the_references_and_the_search_misses(chain):
    says = {(r['seed'], r['layout']): r['says'] for r in chain[2]['references'] if r['family'] == K.MAIN}
    main, last, cold = "A from E2's end, 3 starts", "A from E2's end, last pool", 'A from the circle, 3 starts'
    assert says[0, 'many'] == {main: Rd.REACHED, last: Rd.REACHED, cold: Rd.REACHED}
    assert says[2, 'many'] == {main: Rd.MISSED, last: Rd.REACHED, cold: Rd.REACHED}
    assert says[3, 'many'] == {main: Rd.MISSED, last: Rd.MISSED, cold: Rd.MISSED}                       # a search miss with a wrong return
    assert set(says[5, 'many'].values()) == {Rd.OPEN}
    assert all(set(r['says'].values()) == {Rd.OPEN} for r in chain[2]['references'] if r['family'] == K.SMALLER)
    assert chain[2]['reference_work']['many']['factorisations'] == 7*2*105+6*290
    # The data checks of the simulated object stand apart: 5 frequencies at 2 resolutions, 8 or 4 traces.
    checks = chain[2]['truth_check_work']
    assert [(checks[layout]['records'], checks[layout]['factorisations'], checks[layout]['forward_right_hand_sides']) for layout in Tb.LAYOUTS] == [(7, 70, 560), (1, 10, 40)]


def test_what_the_report_shows_is_counted_in_the_numbers(chain):
    s = chain[2]
    main, last, cold = "A from E2's end, 3 starts", "A from E2's end, last pool", 'A from the circle, 3 starts'
    verdicts = {v['tested']: [v[x] for x in Rd.VERDICTS] for v in s['verdicts'] if v['family'] == K.MAIN}
    assert verdicts == {who: [sum(r['says'][who] == x for r in s['references'] if r['family'] == K.MAIN) for x in Rd.VERDICTS] for who in (main, last, cold)}
    missed = {(m['seed'], m['layout']): m['missed_by'] for m in s['search_misses']}
    assert missed[2, 'many'] == [main] and missed[3, 'many'] == [main, last, cold] and (0, 'many') not in missed and (5, 'many') not in missed
    assert s['readings']['2']['policy']['count'] == dict(wrong=1, differing=1)
    assert [(c['seed'], c['state'], c['distance'] > 0) for c in s['control_differing']] == [(7, 'reference', False), (7, 'start_0002', True)] and s['control_passing'] == []
    assert [c['seed'] for c in s['returned_errors']] == [c['seed'] for c in s['table'] if c['errors']] and len(s['returned_errors']) == s['policy']['5']['all']['returned']
    found = pools_of(chain[1])
    for method, points in s['reach']['added'].items():
        assert [(k, n) for k, _, n in points] == [(k, sum(found[method][c][k]['flags'][O.DATA_PASS] for c in STUCK)) for k in (1, 2, 3)]
        assert np.allclose([work for _, work, _ in points], [np.mean([found[method][c][k]['added']['factorisations'] for c in STUCK]) for k in (1, 2, 3)])


def test_the_default_methods_passing_ends_are_listed_without_a_count(chain):
    one, = chain[2]['default']
    assert (one['seed'], one['name'], one['lowest'], one['clears']) == (3, 'start_0001', True, [True, True]) and one['area_error'] < 1e-9
    assert not any(p['question'] == 'recovered' and p['other'] == K.DEFAULT for p in chain[2]['pairs'])


def test_points_above_the_limit_are_shown_with_their_standing(chain):
    shown = [(i['method'], i['seed'], i['budget']) for i in chain[2]['shown'] if i['role'] == 'lowest point above the limit']
    assert [x for x in shown if x[0] == K.MAIN] == [(K.MAIN, 5, 1), (K.MAIN, 5, 3), (K.MAIN, 5, 5)]
    assert {budget for method, _, budget in shown if method == K.SMALLER} == {3}
    text = (chain[1]/'report.md').read_text()
    assert 'provisional' in text and 'nan' not in text.lower().split()


def no_truth(monkeypatch):
    monkeypatch.setattr(Tr, 'truth_of', lambda seed: pytest.fail('the truth was read'))


def test_the_numbers_refuse_uncommitted_tables(chain, tmp_path, monkeypatch):
    e2, whole, _ = chain
    no_truth(monkeypatch)
    path = whole/'control.json'
    kept = path.read_bytes()
    try:
        path.write_bytes(kept+b' ')
        with pytest.raises(ValueError, match='not committed: control.json'):
            N.numbers(whole)
        path.unlink()
        with pytest.raises(ValueError, match='not committed: control.json'):
            N.numbers(whole)
    finally:
        path.write_bytes(kept)
    out = tmp_path/'throwaway'
    out.mkdir()
    for name in Tb.TABLES:
        (out/name).write_bytes((whole/name).read_bytes())
    with pytest.raises(ValueError, match='after the tables are committed'):        # no repository at all
        N.numbers(out)


def test_the_numbers_refuse_labelled_seeds_in_a_throwaway_folder_and_changed_code(chain, tmp_path, monkeypatch):
    whole = chain[1]
    manifest = json.loads((whole/'run.json').read_text())
    out = tmp_path/'throwaway'
    out.mkdir()
    write_json(out/'run.json', dict(manifest, test_seeds=True))
    with pytest.raises(ValueError, match='never go into a throwaway folder'):
        N.numbers(out)
    write_json(out/'run.json', dict(manifest, development=dict(manifest['development'], stuck=[[107, 'many']])))
    with pytest.raises(ValueError, match='test case'):
        N.numbers(out)
    monkeypatch.setattr(I, 'code_digest', lambda without=(): 'other')
    with pytest.raises(ValueError, match='began with another code_but_the_report'):
        N.numbers(whole)


def test_only_the_report_may_change_after_the_launch(chain):
    run = new_run(*chain[:2])
    kept = json.loads((run.out/'run.json').read_text())
    write_json(run.out/'run.json', dict(kept, code='another report.py'))
    try:
        I.pin(run, report=True)
        with pytest.raises(ValueError, match='began with another code'):
            I.pin(run)
    finally:
        write_json(run.out/'run.json', kept, indent=1)


# --- what is pinned, and what may change --------------------------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def copies(chain, tmp_path, monkeypatch):
    """(a copy of the finished run, a copy of the pinned code in a repository of its own, the current folder)."""
    out, tree = tmp_path/'throwaway', tmp_path/'tree'
    shutil.copytree(chain[1], out)
    for name in filter(None, subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-z', '-co', '--exclude-standard', '--', *I.CODE], capture_output=True, text=True, check=True).stdout.split('\0')):
        if (ROOT/name).exists():
            (tree/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT/name, tree/name)
    monkeypatch.chdir(tree)
    save_all(['init', '-q'], ['add', '-A'])
    return out, tree


def save_all(*first):
    for command in (*first, ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qam', 'code']):
        subprocess.run(['git', *command], check=True, capture_output=True)


def test_a_change_in_any_pinned_file_is_refused_before_the_truth_is_read(copies, monkeypatch):
    out, tree = copies
    no_truth(monkeypatch)
    package = sorted(str(p.relative_to(tree)) for p in (tree/I.REPORT).parent.iterdir() if p.is_file() and str(p.relative_to(tree)) != I.REPORT)
    assert {Path(p).name for p in package} >= {'numbers.py', 'readings.py', 'truth.py', 'outcomes.py', 'tables.py', 'test_chain.py', 'launch.sh'}
    for name in (*package, 'experiments/quantify_shape_uncertainty/pools.py', 'experiments/tell_missed_from_ambiguous/rule.py', 'experiments/fit_space_time_shapes/parallel.py'):
        kept = (tree/name).read_bytes()
        (tree/name).write_bytes(kept+b'\n# changed\n')
        with pytest.raises(ValueError, match='began with another code_but_the_report'):
            N.numbers(out)
        (tree/name).write_bytes(kept)
    monkeypatch.undo()


def test_a_change_of_wording_leaves_the_numbers_byte_for_byte(copies):
    out, tree = copies
    N.numbers(out)
    kept, page = {name: (out/name).read_bytes() for name in ('report.json', 'references.json.gz', 'beside_truth.json.gz')}, tree/I.REPORT
    page.write_text(page.read_text().replace('## The readings', '## What it says'))
    for commit_it in (False, True):
        if commit_it:
            save_all()
        N.numbers(out)
        assert {name: (out/name).read_bytes() for name in kept} == kept
    s = json.loads(kept['report.json'])
    assert set(s['written_by']) == {'code_but_the_report', 'commit'} and s['written_by']['commit'] != I.last_commit(I.REPORT) and len(s['written_by']['commit']) == 40


def test_the_report_reads_the_numbers_alone(copies, monkeypatch):
    out, _ = copies
    no_truth(monkeypatch)
    before = (out/'report.json').read_bytes()
    for path in out.iterdir():
        if path.name not in ('run.json', 'report.json'):
            shutil.rmtree(path) if path.is_dir() else path.unlink()
    Re.report(out, out)
    assert (out/'report.json').read_bytes() == before and '3 MANY (at a differing area' in (out/'report.md').read_text()
    s = json.loads(before)
    write_json(out/'report.json', dict(s, written_by=dict(s['written_by'], code_but_the_report='other')))
    with pytest.raises(ValueError, match='not written by the pinned code'):
        Re.report(out, out)
    (out/'report.json').unlink()
    with pytest.raises(ValueError, match='report.json is missing: numbers.py writes it'):
        Re.report(out, out)


def test_numbers_alone_imports_the_truth():
    of = lambda path: {alias.name for node in ast.walk(ast.parse(path.read_text())) if isinstance(node, (ast.Import, ast.ImportFrom)) for alias in node.names}
    assert [p.name for p in sorted((ROOT/I.REPORT).parent.glob('*.py')) if 'truth' in of(p) and not p.name.startswith('test_')] == ['numbers.py']
    loads = "import sys; from experiments.refit_stuck_cases import report; sys.exit(any(n.endswith(('refit_stuck_cases.truth', 'refit_stuck_cases.numbers')) for n in sys.modules))"
    assert subprocess.run([sys.executable, '-c', loads], cwd=ROOT).returncode == 0


# --- the row of a retry ----------------------------------------------------------------------------------------------------------------

def test_the_row_of_a_retry_is_that_of_the_last_pool_that_asked(tmp_path, monkeypatch):
    """Codex's case: the first member fails its check at budget 1 and is retried; at 2 a lower neighbour leads, and no retry is asked."""
    e2, out, case = plant(tmp_path/'e2'), tmp_path/'throwaway', (1, 'many')
    stand_ins(monkeypatch)
    first = PLAN[case][0][0]
    monkeypatch.setitem(PLAN, case, {0: [first], 1: [dict(end(np.array(first['q'])+1e-6*np.eye(8)[0]), S=18.5, S_fine=18.5)]})
    out.mkdir()
    run = K.Run(out, e2, development=dict(sizes=SIZES, reference=str(tmp_path/'reference.json.gz'), stuck=[list(case)], control=[]))
    for part in Pa.PARTS[:-1]:
        assert Pa.run_tasks(run, part, 1)
    every = Tb.Everything(run)
    pools = every.read[K.MAIN][case]
    assert pools[1]['retries'] == ['start_0000'] and pools[2]['retries'] == [] and pools[2]['groups'][0]['members'] == ['start_0001', 'start_0000']
    rows = {r['attempt']: r for r in Tb.attempt_rows(every) if (r['method'], r['name']) == (K.MAIN, 'start_0000')}
    assert (rows['retry']['pools'], rows['retry']['first_member'], rows['retry']['rejected']) == ('1', 'start_0000', '')
    assert (rows['first']['pools'], rows['first']['first_member'], rows['first']['rejected']) == ('1 2 3', 'start_0001', '')
