"""Checks of what must hold before a run starts, on the planted run of ``test_chain``; no solve.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_inputs.py -q
"""
import gzip
import json
import shutil

import pytest

from experiments.quantify_shape_uncertainty import parts as Pa         # first: limits the threads
from experiments.quantify_shape_uncertainty import family_checks as FC
from experiments.quantify_shape_uncertainty import inputs as I
from experiments.quantify_shape_uncertainty.test_chain import plant_e2
from experiments.tell_missed_from_ambiguous.pool import write_json


@pytest.fixture(scope='module')
def planted(tmp_path_factory):
    e2 = tmp_path_factory.mktemp('inputs')/'e2'
    plant_e2(e2)
    return e2


@pytest.fixture
def fresh(planted, tmp_path):
    """open() gives a new ``Run`` on a copy of the planted E2 run, as a relaunch would."""
    e2, out = tmp_path/'e2', tmp_path/'run'
    shutil.copytree(planted, e2)
    out.mkdir()
    write_json(out/'d_list.json', dict(named=[], cases=FC.ends_of_D(e2)))
    return lambda **options: Pa.Run(out, e2, **options)


def test_intact_inputs_pass_and_are_pinned(fresh):
    I.check(fresh())
    kept = json.loads((fresh().out/'run.json').read_text())
    assert kept['code'] == I.code_digest() and kept['d_list'] == I.list_digest(fresh()) and len(kept['cases']) == 15
    I.check(fresh())                                                   # a relaunch
    assert json.loads((fresh().out/'run.json').read_text()) == kept


def test_a_missing_start_is_refused_also_without_digests(fresh):
    run = fresh()
    (run.e2/'cases'/'seed0002_middle'/'start_0003.json').unlink()
    with pytest.raises(ValueError, match='seed0002_middle is not as E2 committed it'):
        I.check(run)
    (run.e2/'local_records.sha256').unlink()
    with pytest.raises(ValueError, match=r'seed 2 middle: 1 of 4 label starts are missing, first \[3\]'):
        I.check(fresh())
    with pytest.raises(ValueError, match='label starts are missing'):
        fresh().label_names((2, 'middle'))
    assert not (run.out/'run.json').exists()


@pytest.mark.parametrize('file', ['cases/seed0000_few/start_0001.json', 'rule/seed0005_middle/rule_0001.json', 'cases/seed0004_middle/case.json'])
def test_a_changed_record_is_refused(fresh, file):
    path = fresh().e2/file
    path.write_text(path.read_text()+' ')
    with pytest.raises(ValueError, match='is not as E2 committed it'):
        I.check(fresh())


def test_test_seeds_require_the_digests_and_the_frozen_list(fresh):
    (fresh().e2/'local_records.sha256').unlink()
    I.check_digests(fresh())
    with pytest.raises(ValueError, match='digests are required'):
        I.check_digests(fresh(test_seeds=True))
    with pytest.raises(ValueError, match='not the frozen list e6cb67e7'):
        I.check_list(fresh(test_seeds=True))


@pytest.mark.parametrize('table, name', [('fits.csv.gz', 'start_0001'), ('rule_fits.csv.gz', 'rule_0001')])
def test_passing_ends_must_be_those_of_the_tables(fresh, table, name):
    path = fresh().e2/table
    text = gzip.decompress(path.read_bytes()).decode()
    at = text.index(',passes,')
    path.write_bytes(gzip.compress((text[:at]+',fails the check,'+text[at+8:]).encode()))
    with pytest.raises(ValueError, match=f'are not those of {table}'):
        I.check_passing_names(fresh())


def test_another_list_or_other_code_is_refused(fresh, monkeypatch):
    path = fresh().out/'d_list.json'
    kept = json.loads(path.read_text())
    write_json(path, dict(kept, cases=kept['cases'][:-1]))
    with pytest.raises(ValueError, match='not the list that the rule gives'):
        I.check(fresh())
    write_json(path, kept)
    I.check(fresh())
    write_json(path, kept, indent=1)                                   # the same list in another file
    with pytest.raises(ValueError, match='began with another d_list'):
        I.check(fresh())
    write_json(path, kept)
    monkeypatch.setattr(I, 'code_digest', lambda: 'other')
    with pytest.raises(ValueError, match='began with another code'):
        I.check(fresh())
    path.unlink()
    with pytest.raises(ValueError, match='d_list.json is missing'):
        I.check(fresh())


def test_the_code_digest_covers_the_named_paths(monkeypatch):
    whole = I.code_digest()
    for path in I.CODE:
        monkeypatch.setattr(I, 'CODE', tuple(p for p in I.CODE if p != path))
        assert I.code_digest() != whole
        monkeypatch.undo()
