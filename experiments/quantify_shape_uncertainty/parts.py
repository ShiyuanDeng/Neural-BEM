"""The parts of the run (plan 01, "Part A"): refits, local checks, families C and D, and the tables. No truth is read.

    PYTHONPATH=solvers:. python -m experiments.quantify_shape_uncertainty.parts <part> --out <run> --e2 <run of E2> --workers 8

Parts, in this order; each waits for the ones before it:

- ``label_refits``: every passing end of the label pools in family A. ``rule_refits``: the other passing ends of the rule's
  pools (start 0 is in both, so it is refitted once).
- ``checks``: the local check at the first member of every group of every pool, each budget's own groups included.
- ``family_c``: from the best candidate of each MIDDLE and MANY label pool, the family with c_2, and its local check.
- ``family_d`` and ``checks_d``: the listed ends of the ambiguous cases in the family with c_-3, and the local checks.
- ``tables``: refits.csv.gz, pools.json.gz, rule_again.json, spreads.json.gz, families.json, work.json, checksums.

Every fit is one local JSON file, so a relaunch goes on where it stopped (``pool.run_part`` of E2: the stop file, the
memory guard, parked tasks; there is no stop on time). Outside a throwaway folder a part refuses uncommitted code.
Seeds from 100 on are refused without ``--test-seeds``, and always in a throwaway folder.
"""
import argparse
import gzip
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from . import refit as R                          # first: limits the threads

import numpy as np

from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import rule as E
from experiments.tell_missed_from_ambiguous.pool import finish, run_part, write_json

from . import family as F
from . import family_checks as FC
from . import pools as P
from . import rule_again as RA
from .local import local_check
from .spread import spread

CODE = ('experiments/quantify_shape_uncertainty/*.py', 'experiments/quantify_shape_uncertainty/launch.sh',
        'experiments/tell_missed_from_ambiguous/*.py', 'solvers/bem_inverse')
LOCAL = ('A', 'A_checks', 'C', 'D', 'D_checks')
POOLED = ('few', 'middle', 'many')


class Run:
    """The two folders of a run, E2's (read only) and ours, and what is in them."""

    def __init__(self, out, e2, test_seeds=False):
        self.out, self.e2, self.test_seeds = Path(out), Path(e2), test_seeds
        self.labels = json.loads((self.e2/'labels.json').read_text())
        self.cases = E.searched_cases(self.labels)
        for seed, _ in self.cases:
            R.refuse_test_seed(seed, test_seeds)
        self._rule = None

    @property
    def rule(self):
        if self._rule is None:
            budgets = json.loads((self.e2/'part_b.json').read_text())['budgets']
            self._rule = E.Rule(self.e2, self.cases, budgets)
            if self._rule.react(None, None):
                raise ValueError("The fits of E2's rule are not complete.")
        return self._rule

    def entry(self, case):
        return next(c for c in self.labels['cases'] if (c['seed'], c['layout']) == tuple(case) and 'label' in c)

    def folder(self, kind, case):
        return self.out/kind/L.case_folder('', case).name

    def read(self, kind, case, name):
        return json.loads((self.folder(kind, case)/f'{name}.json').read_text())

    def record(self, case, name):
        """E2's record of an end: a label start or start 0 in ``cases``, everything else in ``rule``."""
        folder = L.case_folder(self.e2, case) if name.startswith('start_') else E.rule_folder(self.e2, case)
        return json.loads((folder/f'{name}.json').read_text())

    # Which ends each pool holds: passing ends only.
    def label_names(self, case):
        records = L.read_records(L.case_folder(self.e2, case), self.labels['sizes']['starts'])
        return [f"start_{r['index']:04d}" for r in records if C.passes(r)]

    def rule_names(self, case, budget):
        return RA.passing_names(RA.pool_records(self.rule, case, budget))

    def pool_names(self, case):
        """{pool: names} of the label pool and of the rule's pool at each budget."""
        return dict(label=self.label_names(case), **{str(b): self.rule_names(case, b) for b in self.rule.budgets})

    def d_list(self):
        """The ends of check D, from the committed list, which must be the one the rule gives."""
        path = self.out/'d_list.json'
        kept = json.loads(path.read_text())
        listed = kept['cases']
        if listed != FC.ends_of_D(self.e2, self.test_seeds, kept.get('named', ())):
            raise ValueError(f'{path} is not the list that the rule gives.')
        return {(c['seed'], c['layout']): c for c in listed}


# --- the tasks: one local file each --------------------------------------------------------------------

def write_task(run, kind, case, name, result):
    folder = run.folder(kind, case)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder/f'{name}.json', result)
    return dict(outcome=result.get('outcome'), minimum=result.get('minimum'))


def refit_task(task):
    out, e2, test_seeds, case, name, kind = task
    run = Run(out, e2, test_seeds)
    line = R.refit_end(R.open_case(e2, case, test_seeds), run.record(case, name), F.A if kind == 'A' else F.D)
    return write_task(run, kind, case, name, dict(line, name=name))


def check_task(task):
    out, e2, test_seeds, case, name, kind = task
    run = Run(out, e2, test_seeds)
    line = run.read(kind, case, name)
    return write_task(run, f'{kind}_checks', case, name, local_check(P.end_of(line)['q'], tuple(line['family']), R.open_case(e2, case, test_seeds)))


def family_c_task(task):
    """From A's best candidate with c_2 = 0: one refit (both starts of an end would be this one) and its local check."""
    out, e2, test_seeds, case, name = task
    run, data = Run(out, e2, test_seeds), R.open_case(e2, case, test_seeds)
    q = P.end_of(run.read('A', case, name))['q']
    end = R.refit(np.r_[q[:-1], 0., 0., q[-1]], F.C, data)
    line = dict(outcome=end['outcome'], counts='candidate of A', ends={'candidate of A': end}, work=end['work'], work_fine=end['work_fine'], seconds=end['seconds'])
    check = local_check(end['q'], F.C, data) if end['outcome'] == R.CANDIDATE else None
    return write_task(run, 'C', case, name, dict(first=name, outcome=end['outcome'], line=line, check=check))


# --- the parts -------------------------------------------------------------------------------------------

def refits_wanted(run, part):
    wanted = []
    for case in run.cases:
        label = run.label_names(case)
        names = label if part == 'label_refits' else [n for n in dict.fromkeys(
            n for b in run.rule.budgets for n in run.rule_names(case, b)) if n not in label]
        wanted += [(case, name, 'A') for name in names]
    return wanted


def first_members(run, kind):
    """The first member of every group of every pool, each once."""
    wanted = []
    for case, pools in (d_pools(run) if kind == 'D' else ((case, run.pool_names(case)) for case in run.cases)):
        lines = {name: run.read(kind, case, name) for names in pools.values() for name in names}
        firsts = [one['first'] for names in pools.values() for one in P.group({n: lines[n] for n in names})[0]]
        wanted += [(case, name, kind) for name in dict.fromkeys(firsts)]
    return wanted


def d_pools(run):
    return [(case, dict(label=[f'start_{i:04d}' for i in listed['starts']])) for case, listed in run.d_list().items()]


def readings(run, kind='A'):
    """{pool: {case: (lines, checks, reading)}} of family A: the label pools and the rule's pools."""
    found = {}
    for case in run.cases:
        for pool, names in run.pool_names(case).items():
            lines = {n: run.read(kind, case, n) for n in names}
            checks = {one['first']: run.read(f'{kind}_checks', case, one['first']) for one in P.group(lines)[0]}
            found.setdefault(pool, {})[case] = lines, checks, P.read_pool(lines, checks, F.A)
    return found


def best_of_label_pools(run):
    wanted = []
    for case in run.cases:
        if case[1] == 'few':
            continue
        lines = {n: run.read('A', case, n) for n in run.label_names(case)}
        checks = {one['first']: run.read('A_checks', case, one['first']) for one in P.group(lines)[0]}
        best = P.read_pool(lines, checks, F.A)['readings']['fit']['best']
        if best is not None:
            wanted.append((case, best))
    return wanted


def tasks_of(run, part):
    """{(case, name): (function, target kind, argument)} of a part, without those that have their file."""
    given = str(run.out), str(run.e2), run.test_seeds
    if part in ('label_refits', 'rule_refits'):
        found = [((case, name), 'A', (*given, case, name, kind)) for case, name, kind in refits_wanted(run, part)]
    elif part == 'family_d':
        found = [((case, name), 'D', (*given, case, name, 'D')) for case, pools in d_pools(run) for name in pools['label']]
    elif part in ('checks', 'checks_d'):
        found = [((case, name), f'{kind}_checks', (*given, case, name, kind)) for case, name, kind in first_members(run, 'D' if part == 'checks_d' else 'A')]
    else:
        found = [((case, name), 'C', (*given, case, name)) for case, name in best_of_label_pools(run)]
    return {name: task for name, kind, task in found if not (run.folder(kind, name[0])/f'{name[1]}.json').exists()}


FUNCTIONS = dict(label_refits=refit_task, rule_refits=refit_task, checks=check_task, family_c=family_c_task, family_d=refit_task, checks_d=check_task)


def run_tasks_of(run, part, workers):
    tasks, ended = tasks_of(run, part), Counter()

    def react(name, result):
        if name is None:
            return tasks
        ended[result['outcome'] or ('minimum' if result['minimum'] else 'no minimum')] += 1
        return {}
    return run_part(FUNCTIONS[part], react, workers, run.out, part, lambda name: f'seed {name[0][0]} {name[0][1]} {name[1]}',
                    status=lambda: dict(tasks=len(tasks), outcomes=dict(ended)))


# --- the tables --------------------------------------------------------------------------------------------

FIELDS = ('seed', 'layout', 'family', 'name', 'pools', 'outcome', 'final_outcome', 'reason', 'first_member', 'counts', 'starts_tried', 'gap_mm', 'stored_S', 'stored_S_fine',
          'stored_area_cm2', 'stored_permittivity', 'S', 'S_fine', 'area_cm2', 'permittivity', 'predicted_drop', 'weakest', 'slowest', 'steps', 'stop',
          'refused_in_last_step', *R.WORK, *(f'fine_{name}' for name in R.WORK), 'seconds')


def table_line(case, family, name, line, pools, reading):
    """One line of refits.csv.gz. The final outcome is that of the label pool, or of the first pool that holds the end."""
    end, number = P.end_of(line) or {}, lambda v: '' if v is None else f'{v:.8g}'
    first = next((g['first'] for g in reading['groups'] if name in g['members']), '')
    final, reason = reading['ends'][name]
    row = dict(seed=case[0], layout=case[1], family=family, name=name, pools=' '.join(pools), outcome=line['outcome'], final_outcome=final, reason=reason or '',
               first_member=first, counts=line['counts'] or '', starts_tried=len(line['ends']), gap_mm=number(1e3*line['gap']), stored_S=number(line['stored_S']),
               stored_S_fine=number(line['stored_S_fine']), stored_area_cm2=number(1e4*line['stored_area']), stored_permittivity=number(line['stored_permittivity']),
               seconds=f"{line['seconds']:.2f}", **line['work'], **{f'fine_{k}': v for k, v in line['work_fine'].items()})
    if end:
        row.update({k: number(end[k]) for k in ('S', 'S_fine', 'permittivity', 'predicted_drop', 'weakest', 'slowest')}, area_cm2=number(1e4*end['area']),
                   steps=end['steps'], stop=end['stop'], refused_in_last_step=end['last_trials']['refused'])
    return row


def work_of(records, attempts=None):
    """The work of some records: each resolution apart, failed calls apart, seconds."""
    records = list(records)
    result = dict(records=len(records), seconds=sum(r['seconds'] for r in records), slowest=max((r['seconds'] for r in records), default=0.))
    for kind, name in (('work', 'fit'), ('work_fine', 'fine')):
        result[name] = R.add(R.NO_WORK, *(r[kind] for r in records))
    if attempts:
        tried = [list(r['ends'].values()) for r in records]
        retries = [ends[1] for ends in tried if len(ends) > 1]
        result.update(attempts=sum(map(len, tried)), retries=len(retries), retry_factorisations=sum(e['work']['factorisations']+e['work_fine']['factorisations'] for e in retries),
                      retry_seconds=sum(e['seconds']+e['fine_seconds'] for e in retries))
    return result


def one_line(value):
    """Pools and spreads are written compactly: the numbers of H to 10 digits."""
    if isinstance(value, float):
        return float(f'{value:.10g}')
    if isinstance(value, dict):
        return {str(k): one_line(v) for k, v in value.items()}
    return [one_line(v) for v in value] if isinstance(value, (list, tuple)) else value


def write_packed(path, value):
    path.write_bytes(gzip.compress(json.dumps(one_line(value), allow_nan=False).encode(), mtime=0))


def label_of(case):
    return f'{case[0]} {case[1]}'


def tables(run):
    labels, answers, rule = RA.load(run.e2)
    read, lines_out = readings(run), []
    lines = {case: {n: line for pool in read for n, line in read[pool][case][0].items()} for case in run.cases}
    checks = {case: {n: check for pool in read for n, check in read[pool][case][1].items()} for case in run.cases}
    label_readings = {case: reading for case, (_, _, reading) in read['label'].items()}
    for case in run.cases:
        for name, line in lines[case].items():
            pools = [pool for pool in read if name in read[pool][case][0]]
            lines_out.append(table_line(case, 'A', name, line, pools, read[pools[0]][case][2]))
    rows, budgets, _, reference = RA.read_rule(labels, answers, rule, lines, checks, label_readings)

    listed, d_read = run.d_list(), {}
    for case, pools in d_pools(run):
        own = {n: run.read('D', case, n) for n in pools['label']}
        d_checks = {one['first']: run.read('D_checks', case, one['first']) for one in P.group(own)[0]}
        d_read[case] = own, d_checks, FC.read_D(own, d_checks, listed[case]['sampled'])
        lines_out += [table_line(case, 'D', n, line, ['label'], d_read[case][2]) for n, line in own.items()]
    c_read = {case: run.read('C', case, name) for case, name in best_of_label_pools(run)}

    describe = lambda case, reading, own: dict(
        seed=case[0], layout=case[1], **{k: run.entry(case)[k] for k in ('label', 'outcome', 'right_answer', 'default_passes')},
        reading={k: v for k, v in reading.items() if k != 'ends'}, gaps=P.gaps(own, reading))
    write_packed(run.out/'pools.json.gz', {pool: [describe(case, reading, own) for case, (own, _, reading) in cases.items()] for pool, cases in read.items()})
    write_packed(run.out/'checks.json.gz', [dict({k: v for k, v in check.items() if k not in ('H', 'H_fine', 'sd_normal_move')}, name=name)
                                            for case in run.cases for name, check in checks[case].items()])
    best = lambda case: next(g for g in label_readings[case]['groups'] if g['first'] == label_readings[case]['readings']['fit']['best'])
    write_packed(run.out/'spreads.json.gz', [dict(seed=case[0], layout=case[1], label=run.entry(case)['label'], status=label_readings[case]['status'], first=best(case)['first'],
                                                  distrust=best(case)['distrust'], **spread(best(case)['q'], best(case)['H']))
                                             for case in run.cases if label_readings[case]['groups']])
    write_json(run.out/'rule_again.json', dict(budgets=budgets, cases=rows, reference={label_of(c): v for c, v in reference.items()}), indent=1)
    write_json(run.out/'families.json', dict(
        C=[dict(seed=case[0], layout=case[1], **FC.beside_C(label_readings[case], one['line'], one['check'],
                P.full_width(one['check'], F.C) if one['check'] and one['check']['minimum'] else None)) for case, one in c_read.items()],
        D=[dict(seed=case[0], layout=case[1], **FC.beside(label_readings[case], reading)) for case, (_, _, reading) in d_read.items()],
        D_groups={label_of(case): reading['groups'] for case, (_, _, reading) in d_read.items()}, D_list=list(listed.values()),
        rare_ends=[one for case in run.cases for one in rare(case, *read['label'][case])]), indent=1)
    in_label = {case: set(read['label'][case][0]) for case in run.cases}
    by_layout = lambda pick, attempts=None: {layout: work_of((r for case in run.cases if case[1] == layout for r in pick(case)), attempts) for layout in POOLED}
    write_json(run.out/'work.json', dict(
        cases_with_ends=sum(bool(lines[c]) for c in run.cases), cases_in_d=len(d_read),
        label_refits=by_layout(lambda c: [l for n, l in lines[c].items() if n in in_label[c]], True),
        rule_refits=by_layout(lambda c: [l for n, l in lines[c].items() if n not in in_label[c]], True),
        checks=by_layout(lambda c: checks[c].values()),
        family_c=by_layout(lambda c: [r for one in [c_read.get(c)] if one for r in (one['line'], one['check']) if r]),
        family_d=by_layout(lambda c: d_read[c][0].values() if c in d_read else [], True),
        checks_d=by_layout(lambda c: d_read[c][1].values() if c in d_read else [])), indent=1)
    L.write_table(run.out/'refits.csv.gz', FIELDS, lines_out)
    (run.out/'local_records.sha256').write_text(checksums(run.out))
    return True


def rare(case, lines, checks, reading):
    """Read-out 7: each end on which E2's label rests alone, with its own refit, its group and that group's weights."""
    found = []
    for name in P.rare_ends(lines):
        at = next((i for i, g in enumerate(reading['groups']) if name in g['members']), None)
        found.append(dict(seed=case[0], layout=case[1], name=name, stored_area=lines[name]['stored_area'], stored_S=lines[name]['stored_S'],
                          outcome=reading['ends'][name], group=None if at is None else reading['groups'][at]['first'],
                          group_area=None if at is None else reading['groups'][at]['area'],
                          weights=None if at is None else {resolution: {density: one['weights'] and one['weights'][at] for density, one in part['densities'].items()}
                                                           for resolution, part in reading['readings'].items()},
                          pool=reading['status'], trusted=reading['trusted']))
    return found


def checksums(out):
    """One line a local folder: the SHA-256 of its sorted file names and contents."""
    lines = []
    for kind in LOCAL:
        for folder in sorted(p for p in (out/kind).glob('seed*') if p.is_dir()):
            digest, files = hashlib.sha256(), sorted(folder.glob('*.json'))
            for path in files:
                digest.update(path.name.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
            lines.append(f'{digest.hexdigest()}  {kind}/{folder.name}  {len(files)} files')
    return '\n'.join(lines)+'\n'


# --- the program ---------------------------------------------------------------------------------------------

def uncommitted():
    return subprocess.run(['git', 'status', '--porcelain', '--', *CODE], capture_output=True, text=True, check=True).stdout


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part', choices=(*FUNCTIONS, 'tables'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--e2', type=Path, required=True, help='the run of E2 whose stored ends are read')
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--test-seeds', action='store_true', help='allow seeds from 100 on: only after the go')
    a = parser.parse_args()
    throwaway = 'throwaway' in str(a.out.resolve())
    if throwaway and a.test_seeds:
        parser.error('test seeds never go into a throwaway folder')
    if not throwaway and uncommitted():
        parser.error(f'uncommitted code: commit it first\n{uncommitted()}')
    a.out.mkdir(parents=True, exist_ok=True)
    run, manifest = Run(a.out, a.e2, a.test_seeds), a.out/'run.json'
    described = dict(e2=str(a.e2), test_seeds=a.test_seeds, cases=[list(c) for c in run.cases])
    if not manifest.exists():
        write_json(manifest, described)
    elif json.loads(manifest.read_text()) != described:
        parser.error(f'{a.out} holds a run on other cases.')
    finish(lambda: tables(run) if a.part == 'tables' else run_tasks_of(run, a.part, a.workers))


if __name__ == '__main__':
    main()
