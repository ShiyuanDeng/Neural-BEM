"""Checks of the lists of cases and of what must hold before a run starts; no solve. The lists are made from E2's committed
tables alone.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/refit_stuck_cases/test_inputs.py -q
"""
import csv
import gzip
import json
import shutil
from collections import Counter
from pathlib import Path

import pytest

from experiments.refit_stuck_cases import cases as K                   # first: limits the threads
from experiments.quantify_shape_uncertainty import refit as R
from experiments.refit_stuck_cases import inputs as I
from experiments.refit_stuck_cases import tasks as T
from experiments.refit_stuck_cases.test_chain import CONTROL, SIZES, STUCK, plant
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous.pool import write_json

ROOT = Path(__file__).resolve().parents[2]
E2 = ROOT/'results/active_sensing/2026-12-23_tell_missed_from_ambiguous'


# --- the lists ---------------------------------------------------------------------------------------------------

def test_the_plans_counts():
    labels = json.loads((E2/'labels.json').read_text())
    stuck, control = K.stuck_cases(labels), K.control_cases(labels)
    with gzip.open(E2/'fits.csv.gz', 'rt') as lines:
        kinds = {}
        for row in csv.DictReader(lines):
            kinds.setdefault((int(row['seed']), row['layout']), {})[int(row['index'])] = row['kind']
    assert Counter(layout for _, layout in stuck) == dict(many=87, middle=16) and Counter(layout for _, layout in control) == dict(many=20, middle=20)
    assert sum(n > 1 for n in Counter(seed for seed, _ in stuck).values()) == 12 and not set(stuck) & set(control)
    assert Counter(kind for case in stuck for kind in kinds[case].values()) == {C.FAILS: 19747, C.INVALID: 847, C.UNCHECKED: 6}
    first = Counter(kinds[case][i] for case in stuck for i in range(20))
    assert first == {C.FAILS: 1959, C.INVALID: 100, C.UNCHECKED: 1}
    apart = {layout: sum(kind != C.PASSES for case in control if case[1] == layout for kind in kinds[case].values()) for layout in ('many', 'middle')}
    assert apart == dict(many=684, middle=791) and all(kinds[case][0] == C.PASSES for case in control)
    middle = [case for case in control if case[1] == 'middle']
    assert middle == sorted(middle) and labels['sizes']['starts'] == 200


def test_the_plans_sizes():
    sizes = K.Sizes()
    assert (sizes.budgets, sizes.after, sizes.first, sizes.last, sizes.wider) == ((1, 2, 5, 10, 20), (40, 100, 200), 20, 200, (1, 20, 200))
    for wrong in (dict(budgets=(1, 1)), dict(budgets=(1, 50)), dict(budgets=(0, 1)), dict(after=())):
        with pytest.raises(ValueError, match='must rise'):
            K.Sizes(**wrong)


def test_labelled_cases_need_the_flag_and_never_go_into_a_throwaway_folder(tmp_path):
    with pytest.raises(ValueError, match='test case'):
        K.Run(tmp_path/'run', E2)
    run = K.Run(tmp_path/'run', E2, test_seeds=True)
    assert (len(run.stuck), len(run.control)) == (103, 40)
    I.check_sizes(run)
    with pytest.raises(ValueError, match='never go into a throwaway folder'):
        K.Run(tmp_path/'throwaway', E2, test_seeds=True)
    with pytest.raises(ValueError, match='test case'):
        K.Run(tmp_path/'throwaway', E2, development=dict(stuck=[[3, 'many']], control=[[107, 'many']]))
    with pytest.raises(ValueError, match='for a throwaway folder only'):
        K.Run(tmp_path/'run', E2, test_seeds=True, development=dict(starts=20))
    given = str(tmp_path), str(E2), False
    for function, rest in ((T.method_task, (K.MAIN, (107, 'many'), 'start_0000')), (T.method_task, (K.DEFAULT, (107, 'many'), 'start_0000')),
                           (T.settle_task, (K.MAIN, (107, 'many'), 'check', 'start_0000', 'cut')), (T.wider_task, ((107, 'many'), 'start_0000', 'cut'))):
        with pytest.raises(ValueError, match='test case'):
            function((given, *rest))
    assert not any(tmp_path.iterdir())


def test_the_reference_is_activity_01s_committed_file(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    run = K.Run(tmp_path/'run', E2, test_seeds=True)
    assert I.reference_digest(run) == I.REFERENCE_DIGEST
    groups = I.reference_groups(run)
    assert set(groups) == set(run.control) and all(len(g['q']) == 8 and len(g['H']) == 8 for g in groups.values())
    other = tmp_path/'pools.json.gz'
    other.write_bytes(run.reference.read_bytes()+b' ')
    run.reference = other
    with pytest.raises(ValueError, match='not the committed file 5f0f49e4'):
        I.reference_digest(run)


# --- the inputs ----------------------------------------------------------------------------------------------------

@pytest.fixture(scope='module')
def planted(tmp_path_factory):
    return plant(tmp_path_factory.mktemp('inputs')/'e2')


@pytest.fixture
def fresh(planted, tmp_path):
    """open() gives a new ``Run`` on a copy of the planted E2 run, as a relaunch would."""
    e2, out = tmp_path/'e2', tmp_path/'throwaway'
    shutil.copytree(planted, e2)
    shutil.copy(planted.parent/'reference.json.gz', tmp_path/'reference.json.gz')
    out.mkdir()
    return lambda **more: K.Run(out, e2, development=dict(dict(sizes=SIZES, reference=str(tmp_path/'reference.json.gz')), **more))


def test_intact_inputs_pass_and_are_pinned(fresh):
    run = fresh()
    assert (run.stuck, run.control, run.starts) == (STUCK, CONTROL, 5)
    I.check(run)
    kept = (run.out/'run.json').read_text()
    I.check(fresh())                                                   # a relaunch
    assert (run.out/'run.json').read_text() == kept and json.loads(kept)['code'] == I.code_digest()


def test_a_missing_or_changed_record_is_refused(fresh):
    path = fresh().e2/'cases'/'seed0002_many'/'start_0003.json'
    kept = path.read_text()
    path.write_text(kept+' ')
    with pytest.raises(ValueError, match='seed0002_many is not as E2 committed it'):
        I.check(fresh())
    path.unlink()
    with pytest.raises(ValueError, match='seed0002_many is not as E2 committed it'):
        I.check(fresh())
    (fresh().e2/'local_records.sha256').unlink()
    with pytest.raises(ValueError, match=r'seed 2 many: 1 of 5 label starts are missing, first \[3\]'):
        I.check(fresh())
    assert not (fresh().out/'run.json').exists()


def test_the_kinds_must_be_those_of_the_table(fresh):
    path = fresh().e2/'fits.csv.gz'
    text = gzip.decompress(path.read_bytes()).decode()
    path.write_bytes(gzip.compress(text.replace(C.FAILS, C.UNCHECKED, 1).encode()))
    with pytest.raises(ValueError, match='seed 0 many: the kinds of 1 ends are not those of fits.csv.gz, first start 0'):
        I.check(fresh())


def test_a_listed_stuck_case_must_have_no_pass(fresh):
    with pytest.raises(ValueError, match='seed 7 many is listed as stuck, but start 0 passes'):
        I.check(fresh(stuck=[[7, 'many']], control=[]))
    with pytest.raises(ValueError, match='listed twice'):
        fresh(stuck=[[7, 'many']])


def test_the_reference_needs_one_group_a_control_case(fresh):
    with pytest.raises(ValueError, match='seed 5 many: the reference holds no complete pool with one group'):
        I.check(fresh(stuck=[], control=[[5, 'many']]))


def test_the_committed_files_are_required_with_test_seeds(fresh):
    run = fresh()
    for name in ('local_records.sha256', 'fits.csv.gz'):
        (run.e2/name).unlink()
        assert I.optional(run, name) is None
        run.test_seeds = True
        with pytest.raises(ValueError, match='with test seeds it is required'):
            I.optional(run, name)
        run.test_seeds = False
    run.test_seeds = True
    with pytest.raises(ValueError, match='not those of the plan'):
        I.check_sizes(run)


def test_another_list_budget_reference_or_code_is_refused(fresh, monkeypatch):
    I.check(fresh())
    with pytest.raises(ValueError, match='began with another stuck and development'):
        I.check(fresh(stuck=[[0, 'many']]))
    with pytest.raises(ValueError, match='began with another sizes and development'):
        I.check(fresh(sizes=dict(budgets=[1, 2], after=[5])))
    path = fresh().reference
    kept = path.read_bytes()
    path.write_bytes(gzip.compress(gzip.decompress(kept)+b' '))
    with pytest.raises(ValueError, match='began with another reference_digest'):
        I.check(fresh())
    path.write_bytes(kept)
    monkeypatch.setattr(I, 'code_digest', lambda without=(): 'other')
    with pytest.raises(ValueError, match='began with another code'):
        I.check(fresh())


def test_the_code_digest_covers_the_named_paths_without_the_development_checks(monkeypatch):
    monkeypatch.chdir(ROOT)
    whole = I.code_digest()
    assert I.code_digest((I.REPORT,)) != whole
    for path in I.CODE:
        monkeypatch.setattr(I, 'CODE', tuple(p for p in I.CODE if p != path))
        assert I.code_digest() != whole
        monkeypatch.undo()
        monkeypatch.chdir(ROOT)


def test_a_seed_of_the_test_block_is_refused_when_a_case_is_opened():
    with pytest.raises(ValueError, match='test case'):
        R.open_case(E2, (107, 'many'))
