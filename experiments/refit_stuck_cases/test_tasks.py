"""The four methods on development ends against the committed lines of the development checks, and the wider family, by real
solves. The stored ends are local records of the rate check; without them these tests are skipped.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/refit_stuck_cases/test_tasks.py -q
"""
import gzip
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

from experiments.refit_stuck_cases import tasks as T                   # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.refit_stuck_cases import cases as K
from experiments.refit_stuck_cases import outcomes as O
from experiments.refit_stuck_cases import truth as Tr
from experiments.refit_stuck_cases.development_checks import refit_ends as D
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L

ROOT = Path(__file__).resolve().parents[2]
CHECKS = ROOT/'results/shape_uncertainty/2026-12-25_stuck_case_development_checks'
DRY = 'results/active_sensing/2026-12-23_dry_run_series_budget_throwaway'
FILES = {K.MAIN: 'end', K.COLD: 'start', K.DEFAULT: 'default', K.SMALLER: 'small', 'wider': 'wider', 'truth': 'truth'}
pytestmark = pytest.mark.skipif(not (ROOT/D.RUN/'cases').exists() or not (ROOT/DRY/'cases').exists(), reason='the local development records are not here')


@pytest.fixture(autouse=True)
def at_root(monkeypatch):
    monkeypatch.chdir(ROOT)


@lru_cache(maxsize=None)
def committed(name):
    with gzip.open(CHECKS/f'{FILES[name]}_stuck_looking.jsonl.gz', 'rt') as lines:
        return {(one['seed'], one.get('index')): one for one in map(json.loads, lines)}


def stored(seed, index):
    return D.open_case(seed), K.stored(D.RUN, (seed, 'many'), K.name_of(index))


@pytest.mark.parametrize('seed, index', [(0, 0), (43, 0), (58, 1)])
def test_main(seed, index):
    kept, line = committed(K.MAIN)[seed, index], T.from_end(*stored(seed, index), F.A)
    assert (line['outcome'], line['counts'], set(line['ends'])) == (kept['outcome'], kept['counts'], set(kept['ends']))
    for start, end in line['ends'].items():
        assert abs(end['S']-kept['ends'][start]['S']) < 1e-6
    assert line['work'] == kept['work'] and line['work_fine'] == kept['work_fine']


@pytest.mark.parametrize('seed, index', [(0, 1), (35, 0)])
def test_cold(seed, index):
    kept, line = committed(K.COLD)[seed, index], T.from_circle(*stored(seed, index))
    assert line['start_problems'] == {T.CIRCLE: kept['start_problem']} and P.untried(line) is None        # one start: no retry
    if kept['start_problem']:
        assert (line['outcome'], line['counts'], line['ends'], line['work'], line['seconds']) == (R.NO_START, None, {}, R.NO_WORK, 0.)
    else:
        assert line['outcome'] == kept['end']['outcome'] and abs(line['ends'][T.CIRCLE]['S']-kept['end']['S']) < 1e-6 and line['work'] == kept['end']['work']


def test_default_again(tmp_path):
    kept, record = committed(K.DEFAULT)[0, 0], T.default_again(*stored(0, 0), tmp_path/'default', 'start_0000')
    assert C.end_kind(record) == kept['check'] and abs(record['misfit']-kept['S']) < 1e-6 and record['given_start'] and record['index'] == 0
    assert record['work']['factorisations'] == kept['factorisations'] and O.cost_of_fit(record)['factorisations'] == kept['factorisations']+5
    assert not any((tmp_path/'default').iterdir())                     # E2's own file is gone; the task writes ours


def test_the_failed_calls_of_the_dry_run():
    """MANY seed 4 start 17 failed inside, at its final misfit and at its fine check."""
    folder = ROOT/'results/shape_uncertainty/2026-12-25_stuck_case_dry_run_many_throwaway/default'
    if not folder.exists():
        pytest.skip('the local records of the dry run are not here')
    records = [json.loads(p.read_text()) for p in sorted(folder.glob('*/*.json'))]
    assert O.failures_of_fit(json.loads((folder/'seed0004_many/start_0017.json').read_text())) == dict(inside=1, final=1, fine=1)
    total = O.total(map(O.cost_of_fit, records))
    assert (len(records), total['failed_calls'], total['fits_with_unknown_work'], total['fits_with_lost_counts'], total['factorisations']) == (100, 11, 9, 0, 17705)


@pytest.mark.parametrize('seed', [35, 55])
def test_the_smaller_family_with_its_local_check_and_its_pool(seed):
    case, record = stored(seed, 0)
    kept, line = committed(K.SMALLER)[seed, 0], T.from_end(case, record, K.SMALL)
    end = P.end_of(line)
    assert line['outcome'] == R.CANDIDATE and abs(end['S']-kept['ends'][kept['counts']]['S']) < 1e-6 and len(end['q']) == 6
    check = T.local_check(end['q'], K.SMALL, case)
    assert check['minimum'] and len(check['H']) == 6 and max(check['J_errors']) < 1e-6
    reading = O.read_pool(dict(start_0000=line), {('start_0000', line['counts']): check}, {}, K.SMALL)
    assert reading['outcome'] == O.RETURNED and reading['groups'][0]['distrust'] is None


def test_a_record_without_a_state_has_no_fit(tmp_path):
    case, record = stored(0, 0)
    record = {k: v for k, v in record.items() if k in ('seed', 'index', 'start', 'count')}
    line = T.from_end(case, record, F.A)
    assert line['no_state'] and (line['outcome'], line['ends'], line['work']) == (R.NO_START, {}, R.NO_WORK)
    again = T.default_again(case, record, tmp_path, 'start_0000')
    assert again['no_state'] and O.cost_of_fit(again) == O.NO_COST and C.end_kind(again) == C.NO_END and not any(tmp_path.iterdir())


def test_the_wider_family_from_a_point_above_the_limit(monkeypatch, tmp_path):
    kept = committed('wider')[78, 18]
    line = committed(K.MAIN)[78, 18]
    monkeypatch.setattr(R, 'open_case', lambda e2, key, test_seeds: D.open_case(key[0]))
    T.write(tmp_path, K.MAIN, (78, 'many'), 'start_0018', line, None)
    assert T.wider_task(((str(tmp_path), D.RUN, False), (78, 'many'), 'start_0018', line['counts']))['outcome'] == R.CANDIDATE
    one = K.Files(tmp_path).read(K.WIDER, (78, 'many'), T.start_file('start_0018', line['counts']))
    assert one['point']['minimum'] and one['check']['minimum'] and abs(one['end']['S']-kept['end']['S']) < 1e-6
    assert abs(one['point']['S']-kept['S_in_A']) < 1e-6


def test_the_reference_and_the_facts():
    case, kept = D.open_case(0), committed('truth')[0, None]
    line, facts = Tr.reference(case, F.A), Tr.facts(case)
    assert abs(line['end']['S']-kept['end']['S']) < 1e-6 and line['check']['minimum']
    assert np.isclose(facts['gaps'][K.MAIN]*facts['radius'], kept['gap']) and np.isclose(facts['S'], kept['true_S']) and facts['passes']
    assert Tr.reached([dict(q=line['end']['q'])], line) and not Tr.reached([], line)
    errors = Tr.errors_of(0, line['end']['q'])
    assert np.isclose(errors['area_ratio'], kept['end']['area']/kept['true_area']) and errors['area_error'] < 0.1


def test_the_tasks_write_and_settle_on_a_case_of_e2s_settings(tmp_path):
    given, case, name = (str(tmp_path), DRY, False), (0, 'many'), 'start_0000'
    assert T.method_task((given, K.MAIN, case, name)) == dict(outcome=R.CANDIDATE, file=[K.MAIN, name])
    line = K.Files(tmp_path).read(K.MAIN, case, name)
    (what, end, start), = P.settle({name: line}, {}, {})['needs']
    assert T.settle_task((given, K.MAIN, case, what, end, start))['outcome'] == 'minimum'
    check = K.Files(tmp_path).read('main_checks', case, T.start_file(end, start))
    reading = O.read_pool({name: line}, {(end, start): check}, {}, F.A)
    assert reading['returned'] == name and reading['added']['factorisations'] == O.cost(line)['factorisations']+O.cost(check)['factorisations']
    assert L.case_folder('', case).name in {p.name for p in (tmp_path/K.MAIN).iterdir()}
