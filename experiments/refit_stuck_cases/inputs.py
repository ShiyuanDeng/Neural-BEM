"""What must hold before any task starts, on every part and relaunch (plan 02, "Code, commands and outputs"). Each check
raises ``ValueError`` with what is wrong. Nothing is written but the manifest of a new run.

- E2's case folders have the digests of its committed list, every case has all its label starts, and the kinds of their
  ends are those of ``fits.csv.gz``. The lists of cases come from ``labels.json`` (``cases.py``) and have the plan's sizes.
- The reference pools of the control are activity 01's committed file, with one complete pool and one group a case.
- The code, the lists, the budgets and the reference are those that the run began with: they stand in ``run.json``.

A development run may lack E2's digests and table; with test seeds both are required.
"""
import csv
import gzip
import hashlib
import json
import subprocess

from experiments.quantify_shape_uncertainty import pools as P          # first: limits the threads

from experiments.quantify_shape_uncertainty.inputs import folder_digest
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous.pool import write_json

from . import cases as K

REPORT = 'experiments/refit_stuck_cases/report.py'
# The development checks are no part of the run, so they are not pinned.
CODE = ('experiments/refit_stuck_cases', 'experiments/quantify_shape_uncertainty', 'experiments/tell_missed_from_ambiguous', 'experiments/fit_space_time_shapes/parallel.py',
        'solvers/bem_inverse', ':(exclude)experiments/refit_stuck_cases/development_checks')
REFERENCE_DIGEST = '5f0f49e49afd910c23b21cab06cfff52c13d207173a757274c1f02a1e8a6a818'      # activity 01's pools.json.gz
EXPECTED = dict(stuck=103, control=40, starts=200)


# --- E2's records --------------------------------------------------------------------------------------------

def optional(run, name):
    """A committed file of E2's run, or None where a development run has none."""
    path = run.e2/name
    if path.exists():
        return path
    if run.test_seeds:
        raise ValueError(f'{path} is missing: with test seeds it is required.')
    return None


def check_digests(run):
    path = optional(run, 'local_records.sha256')
    if path is None:
        return
    kept = {parts[1]: (parts[0], int(parts[2])) for parts in map(str.split, path.read_text().splitlines()) if parts}
    for case in run.cases:
        folder = L.case_folder(run.e2, case)
        name = f'{folder.parent.name}/{folder.name}'
        if folder_digest(folder) != kept.get(name):
            raise ValueError(f'{name} is not as E2 committed it: another digest or number of files, or not in its list.')


def check_kinds(run):
    """Every label start is there, and its end is of the kind that E2's table says."""
    path, table = optional(run, 'fits.csv.gz'), {}
    if path is not None:
        with gzip.open(path, 'rt') as lines:
            for row in csv.DictReader(lines):
                table[int(row['seed']), row['layout'], int(row['index'])] = row['kind']
    for case in run.cases:
        kinds = [C.end_kind(r) for r in run.records(case)]
        wrong = [i for i, kind in enumerate(kinds) if path is not None and table.get((*case, i)) != kind]
        if wrong:
            raise ValueError(f'seed {case[0]} {case[1]}: the kinds of {len(wrong)} ends are not those of fits.csv.gz, first start {wrong[0]}.')
        if case in run.stuck and C.PASSES in kinds:
            raise ValueError(f'seed {case[0]} {case[1]} is listed as stuck, but start {kinds.index(C.PASSES)} passes.')


# --- the lists and the reference ---------------------------------------------------------------------------------

def check_sizes(run):
    found = dict(stuck=len(run.stuck), control=len(run.control), starts=run.starts)
    if run.test_seeds and found != EXPECTED:
        raise ValueError(f'The lists of labels.json are not those of the plan: {found}, not {EXPECTED}.')


def reference_groups(run):
    """{case: the one group of activity 01's label pool} of the control cases."""
    if not run.control:
        return {}
    with gzip.open(run.reference, 'rt') as handle:
        pools = {(p['seed'], p['layout']): p['reading'] for p in json.load(handle)['label']}
    for case in run.control:
        reading = pools.get(case)
        if reading is None or reading['status'] != P.COMPLETE or len(reading['groups']) != 1:
            raise ValueError(f'seed {case[0]} {case[1]}: the reference holds no complete pool with one group.')
    return {case: pools[case]['groups'][0] for case in run.control}


def reference_digest(run):
    if not run.reference.exists():
        raise ValueError(f'{run.reference} is missing.')
    digest = hashlib.sha256(run.reference.read_bytes()).hexdigest()
    if not run.development.get('reference') and digest != REFERENCE_DIGEST:
        raise ValueError(f'{run.reference} is not the committed file {REFERENCE_DIGEST[:8]}.')
    return digest


# --- the code ---------------------------------------------------------------------------------------------------

def changed_in_git(*paths):
    return subprocess.run(['git', 'status', '--porcelain', '--', *paths], capture_output=True, text=True, check=True).stdout


def uncommitted():
    return changed_in_git(*CODE)


def code_digest(without=()):
    """SHA-256 of the names and contents of the files under ``CODE``, as they are on disk; what Git ignores is left out."""
    names = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard', '--', *CODE], capture_output=True, text=True, check=True).stdout
    digest = hashlib.sha256()
    for name in sorted(set(filter(None, names.split('\0')))-set(without)):
        try:
            content = open(name, 'rb').read()
        except FileNotFoundError:                                      # deleted on disk, still in the index
            continue
        digest.update(name.encode()+b'\0'+hashlib.sha256(content).digest())
    return digest.hexdigest()


def last_commit(*paths):
    """The last commit that changed these paths; empty where there is none."""
    return subprocess.run(['git', 'log', '-1', '--format=%H', '--', *paths], capture_output=True, text=True).stdout.strip()


def pinned_commit():
    """The last commit that changed the pinned code. A commit of ``report.py`` alone leaves it."""
    return last_commit(*CODE, f':(exclude){REPORT}')


def pin(run, report=False):
    """Compare this launch with ``run.json``, which a new run writes. With ``report`` (``numbers.py``, after the tables)
    ``report.py`` may differ from the run, and nothing else."""
    manifest = run.out/'run.json'
    now = dict(run.described(), reference_digest=reference_digest(run) if run.control else None, code_but_the_report=code_digest((REPORT,)), code=code_digest())
    if report:
        now.pop('code')
    elif not manifest.exists():
        write_json(manifest, now, indent=1)
        return
    kept = json.loads(manifest.read_text())
    wrong = [name for name in now if kept.get(name) != now[name]]
    if wrong:
        raise ValueError(f"{run.out} holds a run that began with another {' and '.join(wrong)}. Its files are not mixed with new ones: use a new folder.")


def check(run, report=False):
    """All of it. The manifest of a new run is written only when everything holds."""
    check_sizes(run)
    check_digests(run)
    check_kinds(run)
    reference_groups(run)
    pin(run, report)
