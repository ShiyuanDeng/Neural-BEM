"""What must hold before any task of a run starts, and again on every part and relaunch (third brief, 3). Nothing is written
but the manifest of a new run. Each check raises ``ValueError`` with what is wrong.

- E2's records are complete and unchanged: the digest of every case folder that is read, the full set of label starts,
  the fits of the rule, and the passing ends against E2's committed tables.
- Check D's list is the one the rule gives, and with test seeds the frozen one.
- The code and the list are those that the run began with: their digests are in ``run.json``.
"""
import csv
import gzip
import hashlib
import json
import subprocess

from . import refit as R                          # first: limits the threads

from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import rule as E
from experiments.tell_missed_from_ambiguous.pool import write_json

from . import family_checks as FC

CODE = ('experiments/quantify_shape_uncertainty', 'experiments/tell_missed_from_ambiguous', 'experiments/fit_space_time_shapes/parallel.py',
        'solvers/bem_inverse')
FROZEN_LIST = 'e6cb67e7032e0bfb303fed0a17feec02ba17afa87fac493195546983a905f5dd'      # results/shape_uncertainty/2026-12-25_freeze/d_list.json


# --- E2's records ---------------------------------------------------------------------------------------

def folder_digest(folder):
    """(SHA-256 of the sorted file names and contents, files), as E2's report writes them."""
    digest, files = hashlib.sha256(), sorted(folder.glob('*.json'))
    for path in files:
        digest.update(path.name.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest(), len(files)


def check_digests(run):
    """Every case folder that is read has the digest of E2's committed list. Only a development run may lack the list."""
    path = run.e2/'local_records.sha256'
    if not path.exists():
        if run.test_seeds:
            raise ValueError(f'{path} is missing: with test seeds E2\'s digests are required.')
        return
    kept = {parts[1]: (parts[0], int(parts[2])) for parts in map(str.split, path.read_text().splitlines()) if parts}
    for case in run.cases:
        for folder in (L.case_folder(run.e2, case), E.rule_folder(run.e2, case)):
            name = f'{folder.parent.name}/{folder.name}'
            if folder_digest(folder) != kept.get(name):
                raise ValueError(f'{name} is not as E2 committed it: another digest or number of files, or not in its list.')


def label_records(run, case):
    """E2's records of all label starts of a case, 0 to the count in ``labels.json``. One that is absent is refused."""
    starts = run.labels['sizes']['starts']
    records = L.read_records(L.case_folder(run.e2, case), starts)
    if [r['index'] for r in records] != list(range(starts)):
        missing = sorted(set(range(starts))-{r['index'] for r in records})
        raise ValueError(f'seed {case[0]} {case[1]}: {len(missing)} of {starts} label starts are missing, first {missing[:3]}.')
    return records


def passing_in_table(path, key):
    """{case: names of the passing ends} in one of E2's committed tables; ``key`` makes the name from a row."""
    found = {}
    with gzip.open(path, 'rt') as lines:
        for row in csv.DictReader(lines):
            if row['kind'] == C.PASSES:
                found.setdefault((int(row['seed']), row['layout']), set()).add(key(row))
    return found


def check_passing_names(run):
    """The passing ends of the records are those of ``fits.csv.gz`` (label starts) and ``rule_fits.csv.gz`` (the rule's)."""
    of_labels = passing_in_table(run.e2/'fits.csv.gz', lambda row: f"start_{int(row['index']):04d}")
    of_rule = passing_in_table(run.e2/'rule_fits.csv.gz', lambda row: row['name'])
    for case in run.cases:
        own = {name for name, record in run.rule.records[case].items() if name != 'start_0000' and C.passes(record)}
        for table, names, kept in (('fits.csv.gz', set(run.label_names(case)), of_labels), ('rule_fits.csv.gz', own, of_rule)):
            if names != kept.get(case, set()):
                raise ValueError(f'seed {case[0]} {case[1]}: the passing ends of the records are not those of {table}: {sorted(names ^ kept.get(case, set()))[:5]}.')


# --- the list and the code -------------------------------------------------------------------------------------

def list_digest(run):
    return hashlib.sha256((run.out/'d_list.json').read_bytes()).hexdigest()


def check_list(run):
    """``d_list.json`` is the list that the rule gives; with test seeds it is also the frozen file."""
    path = run.out/'d_list.json'
    if not path.exists():
        raise ValueError(f'{path} is missing.')
    if run.test_seeds and list_digest(run) != FROZEN_LIST:
        raise ValueError(f'{path} is not the frozen list {FROZEN_LIST[:8]}.')
    kept = json.loads(path.read_text())
    if kept['cases'] != FC.ends_of_D(run.e2, run.test_seeds, kept.get('named', ())):
        raise ValueError(f'{path} is not the list that the rule gives.')


def uncommitted():
    return subprocess.run(['git', 'status', '--porcelain', '--', *CODE], capture_output=True, text=True, check=True).stdout


def code_digest():
    """SHA-256 of the names and contents of the files under ``CODE``, as they are on disk; what Git ignores is left out."""
    names = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard', '--', *CODE], capture_output=True, text=True, check=True).stdout
    digest = hashlib.sha256()
    for name in sorted(set(filter(None, names.split('\0')))):
        try:
            content = open(name, 'rb').read()
        except FileNotFoundError:                                      # deleted on disk, still in the index
            continue
        digest.update(name.encode()+b'\0'+hashlib.sha256(content).digest())
    return digest.hexdigest()


def pin(run):
    """Compare this launch with ``run.json``, which a new run writes: E2's folder, seeds, cases, the code and the list."""
    manifest = run.out/'run.json'
    now = dict(e2=str(run.e2), test_seeds=run.test_seeds, cases=[list(c) for c in run.cases], code=code_digest(), d_list=list_digest(run))
    if not manifest.exists():
        write_json(manifest, now)
        return
    kept = json.loads(manifest.read_text())
    wrong = [name for name in now if kept.get(name) != now[name]]
    if wrong:
        raise ValueError(f"{run.out} holds a run that began with another {' and '.join(wrong)}. Its files are not mixed with new ones: use a new folder.")


def check(run):
    """All of it, in this order. The manifest of a new run is written only when everything holds."""
    check_list(run)
    check_digests(run)
    for case in run.cases:
        run.label_names(case)
    check_passing_names(run)
    pin(run)
