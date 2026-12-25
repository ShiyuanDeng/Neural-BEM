"""The parts of the run (plan 01, "Part A"): refits, local checks, families C and D, and the tables. No truth is read.

    PYTHONPATH=solvers:. python -m experiments.quantify_shape_uncertainty.parts <part> --out <run> --e2 <run of E2> --workers 8

Parts, in this order; each waits for the ones before it:

- ``label_refits``: every passing end of the label pools in family A. ``rule_refits``: the other passing ends of the rule's
  pools (start 0 is in both, so it is refitted once).
- ``settle``: in rounds, until no pool of family A needs anything (``pools.settle``): the local check at the first member of
  every group of every pool, each budget's own groups included, and the retries that failed checks ask for.
- ``family_c``: from the best candidate of each MIDDLE and MANY label pool, the family with c_2, and its local check.
- ``family_d`` and ``settle_d``: the listed ends of the ambiguous cases in the family with c_-3, and their pools settled.
- ``tables``: refits.csv.gz, pools.json.gz, rule_again.json, spreads.json.gz, families.json, work.json, checksums.

Before anything is scheduled every part checks its inputs, check D's list and the code (``inputs.check``).
Every fit is one local JSON file, so a relaunch goes on where it stopped (``pool.run_part`` of E2: the stop file, the
memory guard, parked tasks; there is no stop on time). Outside a throwaway folder a part refuses uncommitted code.
Seeds from 100 on are refused without ``--test-seeds``, and always in a throwaway folder.
"""
import argparse
import gzip
import json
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
from . import inputs as I
from . import pools as P
from . import rule_again as RA
from .local import local_check
from .spread import spread

LOCAL = ('A', 'A_retries', 'A_checks', 'C', 'D', 'D_retries', 'D_checks')
POOLED = ('few', 'middle', 'many')


class Run:
    """The two folders of a run, E2's (read only) and ours, and what is in them."""

    def __init__(self, out, e2, test_seeds=False):
        self.out, self.e2, self.test_seeds = Path(out), Path(e2), test_seeds
        self.labels = json.loads((self.e2/'labels.json').read_text())
        self.cases = E.searched_cases(self.labels)
        for seed, _ in self.cases:
            R.refuse_test_seed(seed, test_seeds)
        self._rule, self._label_names = None, {}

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
        if case not in self._label_names:
            self._label_names[case] = [f"start_{r['index']:04d}" for r in I.label_records(self, case) if C.passes(r)]
        return self._label_names[case]

    def rule_names(self, case, budget):
        return RA.passing_names(RA.pool_records(self.rule, case, budget))

    def pool_names(self, case):
        """{pool: names} of the label pool and of the rule's pool at each budget."""
        return dict(label=self.label_names(case), **{str(b): self.rule_names(case, b) for b in self.rule.budgets})

    def d_list(self):
        """The ends of check D, from the list in the run folder (``inputs.check_list`` has checked it)."""
        return {(c['seed'], c['layout']): c for c in json.loads((self.out/'d_list.json').read_text())['cases']}


# --- the tasks: one local file each --------------------------------------------------------------------

def write_task(run, kind, case, name, result):
    folder = run.folder(kind, case)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder/f'{name}.json', result)
    return dict(outcome=result.get('outcome'), minimum=result.get('minimum'), file=[kind, name])


def refit_task(task):
    out, e2, test_seeds, case, name, kind = task
    run = Run(out, e2, test_seeds)
    line = R.refit_end(R.open_case(e2, case, test_seeds), run.record(case, name), F.A if kind == 'A' else F.D)
    return write_task(run, kind, case, name, dict(line, name=name))


def start_file(name, start):
    return f'{name}_{start}'


def end_from(run, kind, case, name, start):
    """The end of a refit from one start: in the first refit's line, or in the retry."""
    line = run.read(kind, case, name)
    return line['ends'][start] if start in line['ends'] else run.read(f'{kind}_retries', case, name)['end']


def settle_task(task):
    """What a pool still needs: a local check of an end from one start, or its retry from the start that was left out."""
    out, e2, test_seeds, case, what, name, start, kind = task
    run, data = Run(out, e2, test_seeds), R.open_case(e2, case, test_seeds)
    family = F.A if kind == 'A' else F.D
    if what == 'retry':
        return write_task(run, f'{kind}_retries', case, name, dict(R.retry_end(data, run.record(case, name), family, start), name=name))
    check = local_check(end_from(run, kind, case, name, start)['q'], family, data)
    return write_task(run, f'{kind}_checks', case, start_file(name, start), dict(check, name=name, start=start))


def family_c_task(task):
    """From A's best candidate with c_2 = 0: one refit (both starts of an end would be this one) and its local check."""
    out, e2, test_seeds, case, name, start = task
    run, data = Run(out, e2, test_seeds), R.open_case(e2, case, test_seeds)
    q = end_from(run, 'A', case, name, start)['q']
    end = R.refit(np.r_[q[:-1], 0., 0., q[-1]], F.C, data)
    line = dict(outcome=end['outcome'], counts='candidate of A', ends={'candidate of A': end}, work=end['work'], work_fine=end['work_fine'], seconds=end['seconds'])
    check = local_check(end['q'], F.C, data) if end['outcome'] == R.CANDIDATE else None
    return write_task(run, 'C', case, start_file(name, start), dict(first=name, start=start, outcome=end['outcome'], line=line, check=check))


# --- the parts -------------------------------------------------------------------------------------------

def refits_wanted(run, part):
    wanted = []
    for case in run.cases:
        label = run.label_names(case)
        names = label if part == 'label_refits' else [n for n in dict.fromkeys(
            n for b in run.rule.budgets for n in run.rule_names(case, b)) if n not in label]
        wanted += [(case, name, 'A') for name in names]
    return wanted


class Pools:
    """The pools of one family with every record that they have so far, by case. ``needs`` is what they still lack."""

    def __init__(self, run, kind):
        self.run, self.kind, self.family = run, kind, F.A if kind == 'A' else F.D
        if kind == 'A':
            self.names, self.sampled = {case: run.pool_names(case) for case in run.cases}, {}
        else:
            listed = run.d_list()
            self.names = {case: dict(label=[f'start_{i:04d}' for i in one['starts']]) for case, one in listed.items()}
            self.sampled = {case: one['sampled'] for case, one in listed.items()}
        self.lines = {case: {name: run.read(kind, case, name) for names in pools.values() for name in names} for case, pools in self.names.items()}
        self.checks, self.retries = ({case: {} for case in self.names} for _ in range(2))
        for case in self.names:
            for part in ('checks', 'retries'):
                for path in sorted(run.folder(f'{kind}_{part}', case).glob('*.json')):
                    self._add(case, part, json.loads(path.read_text()))

    def _add(self, case, part, record):
        if part == 'checks':
            self.checks[case][record['name'], record['start']] = record
        else:
            self.retries[case][record['name']] = record

    def ended(self, case, file):
        """A task of this case has written its file."""
        kind, name = file
        self._add(case, kind.split('_')[1], self.run.read(kind, case, name))

    def own(self, case, pool):
        return {name: self.lines[case][name] for name in self.names[case][pool]}

    def needs(self, case):
        """What the pools of a case need now, each once: (what, name, start)."""
        return list(dict.fromkeys(need for pool in self.names[case] for need in P.settle(self.own(case, pool), self.checks[case], self.retries[case])['needs']))

    def read(self, case, pool='label'):
        """The reading of a settled pool."""
        own, checks, retries = self.own(case, pool), self.checks[case], self.retries[case]
        return P.read_pool(own, checks, F.A, retries=retries) if self.kind == 'A' else FC.read_D(own, checks, self.sampled[case], retries)


def best_of_label_pools(run, pools):
    """[(case, name, start)] of the best candidate of each MIDDLE and MANY label pool."""
    wanted = []
    for case in run.cases:
        reading = pools.read(case) if case[1] != 'few' else None
        if reading and reading['groups']:
            best = best_group(reading)
            wanted.append((case, best['first'], best['start']))
    return wanted


def best_group(reading):
    return next(g for g in reading['groups'] if g['first'] == reading['readings']['fit']['best'])


def tasks_of(run, part):
    """{(case, name): argument} of a part whose tasks are known at once, without those that have their file."""
    given = str(run.out), str(run.e2), run.test_seeds
    if part in ('label_refits', 'rule_refits'):
        found = [((case, name), 'A', (*given, case, name, kind)) for case, name, kind in refits_wanted(run, part)]
    elif part == 'family_d':
        found = [((case, f'start_{i:04d}'), 'D', (*given, case, f'start_{i:04d}', 'D')) for case, one in run.d_list().items() for i in one['starts']]
    else:
        found = [((case, start_file(name, start)), 'C', (*given, case, name, start)) for case, name, start in best_of_label_pools(run, Pools(run, 'A'))]
    return {name: task for name, kind, task in found if not (run.folder(kind, name[0])/f'{name[1]}.json').exists()}


FUNCTIONS = dict(label_refits=refit_task, rule_refits=refit_task, settle=settle_task, family_c=family_c_task, family_d=refit_task, settle_d=settle_task)


def rounds(run, kind):
    """``react`` of the pool runner: the needs of all pools, then those that each result opens in its case."""
    pools, issued = Pools(run, kind), set()

    def react(name, result):
        if name is not None:
            pools.ended(name[0], result['file'])
        new = {}
        for case in pools.names if name is None else [name[0]]:
            for what, end, start in pools.needs(case):
                task = case, f'{what} {end} {start}'
                if task not in issued:
                    issued.add(task)
                    new[task] = (str(run.out), str(run.e2), run.test_seeds, case, what, end, start, kind)
        return new
    return react


def run_tasks_of(run, part, workers):
    ended, begun = Counter(), [0]
    react = rounds(run, 'D' if part == 'settle_d' else 'A') if part.startswith('settle') else lambda name, result: tasks_of(run, part) if name is None else {}

    def counted(name, result):
        if name is not None:
            ended[result['outcome'] or ('minimum' if result['minimum'] else 'no minimum')] += 1
        new = react(name, result)
        begun[0] += len(new)
        return new
    return run_part(FUNCTIONS[part], counted, workers, run.out, part, lambda name: f'seed {name[0][0]} {name[0][1]} {name[1]}',
                    status=lambda: dict(tasks=begun[0], outcomes=dict(ended)))


# --- the tables --------------------------------------------------------------------------------------------

GAPS = [f'gap_{kind}{end}' for end in ('', '_fine') for kind in ('stored', 'candidates', 'across')]
FIELDS = ('seed', 'layout', 'family', 'name', 'attempt', 'start', 'pools', 'counts_in', 'rejected', 'outcome', 'final_outcome', 'reason', 'first_member', 'other_start',
          'gap_mm', 'stored_S', 'stored_S_fine', 'stored_area_cm2', 'stored_permittivity', 'S', 'S_fine', 'area_cm2', 'permittivity', 'predicted_drop', 'weakest', 'slowest',
          'steps', 'stop', 'refused_in_last_step', *GAPS, *R.WORK, *(f'fine_{name}' for name in R.WORK), 'seconds')


def number(value):
    return '' if value is None else f'{value:.8g}'


def table_line(case, family, name, line, readings, gaps):
    """One line of refits.csv.gz: an end's first refit, or its retry after a failed local check, apart.

    ``readings`` are the pools that hold the end, or that asked for the retry; ``counts_in`` those where this attempt counts,
    and ``rejected`` why it does not in the others. ``other_start`` is the first refit's other start with its outcome. The
    final outcome, the reason and the gaps are those of the label pool or else of the first pool that holds the end.
    """
    retry = 'end' in line
    end, start = (line['end'], line['start']) if retry else (P.end_of(line) or {}, line['counts'])
    of = {pool: reading['ends'][name] for pool, reading in readings.items()}
    first, final = next(iter(readings.values())), next(iter(of.values()))
    row = dict(seed=case[0], layout=case[1], family=family, name=name, attempt='retry' if retry else 'first', start=start or '', pools=' '.join(of),
               counts_in=' '.join(pool for pool, one in of.items() if one['counts'] == start and one['outcome'] == R.CANDIDATE),
               rejected='; '.join(f'{pool}: {why}' for pool, one in of.items() for at, why in one['rejected'] if at == start),
               outcome=line['outcome'], final_outcome=final['outcome'], reason=final['reason'] or '',
               first_member=next((g['first'] for g in first['groups'] if name in g['members']), ''),
               seconds=f"{line['seconds']:.2f}", **line['work'], **{f'fine_{k}': v for k, v in line['work_fine'].items()})
    counted = final['counts'] == start
    row.update({f"gap_{kind}{'_fine' if resolution == 'fine' else ''}": number(kinds[kind].get(name)) for resolution, kinds in gaps.items()
                for kind in kinds if (counted if kind == 'candidates' else not retry)})
    if not retry:
        row.update(other_start=' '.join(f'{at}: {why}' for at, why in ((at, one['outcome']) for at, one in line['ends'].items() if at != start)),
                   gap_mm=number(1e3*line['gap']), stored_S=number(line['stored_S']), stored_S_fine=number(line['stored_S_fine']),
                   stored_area_cm2=number(1e4*line['stored_area']), stored_permittivity=number(line['stored_permittivity']))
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
        second = [ends[1] for ends in tried if len(ends) > 1]           # within the first refit: the first start gave no candidate
        result.update(attempts=sum(map(len, tried)), second_starts=len(second), second_start_factorisations=sum(e['work']['factorisations']+e['work_fine']['factorisations'] for e in second),
                      second_start_seconds=sum(e['seconds']+e['fine_seconds'] for e in second))
    return result


def one_line(value, short=False):
    """Pools and spreads are written compactly: the numbers of H to 10 digits, all others in full."""
    if isinstance(value, float):
        return float(f'{value:.10g}') if short else value
    if isinstance(value, dict):
        return {str(k): one_line(v, short or k in ('H', 'H_fine')) for k, v in value.items()}
    return [one_line(v, short) for v in value] if isinstance(value, (list, tuple)) else value


def write_packed(path, value):
    path.write_bytes(gzip.compress(json.dumps(one_line(value), allow_nan=False).encode(), mtime=0))


def label_of(case):
    return f'{case[0]} {case[1]}'


def tables(run):
    labels, answers, rule = RA.load(run.e2)
    a, d = Pools(run, 'A'), Pools(run, 'D')
    read = {case: {pool: a.read(case, pool) for pool in a.names[case]} for case in run.cases}
    label_readings, lines_out = {case: pools['label'] for case, pools in read.items()}, []
    d_read = {case: d.read(case) for case in d.names}
    for family, pools, readings in (('A', a, read), ('D', d, {case: dict(label=reading) for case, reading in d_read.items()})):
        for case, of_pools in readings.items():
            gaps = {pool: P.gaps_of_ends(pools.own(case, pool), reading, pools.retries[case]) for pool, reading in of_pools.items()}
            for name, line in pools.lines[case].items():
                holding = {pool: reading for pool, reading in of_pools.items() if name in reading['ends']}
                lines_out.append(table_line(case, family, name, line, holding, gaps[next(iter(holding))]))
                asked = {pool: reading for pool, reading in holding.items() if name in reading['retries']}
                if asked:
                    lines_out.append(table_line(case, family, name, pools.retries[case][name], asked, gaps[next(iter(asked))]))
    rows, budgets, _, reference = RA.read_rule(labels, answers, rule, a.lines, a.checks, a.retries, label_readings)
    c_read = {case: run.read('C', case, start_file(name, start)) for case, name, start in best_of_label_pools(run, a)}

    def describe(case, pool):
        reading = read[case][pool]
        return dict(seed=case[0], layout=case[1], **{k: run.entry(case)[k] for k in ('label', 'outcome', 'right_answer', 'default_passes')},
                    reading={k: v for k, v in reading.items() if k != 'ends'}, rejected={name: end['rejected'] for name, end in reading['ends'].items() if end['rejected']},
                    gaps=P.gaps(a.own(case, pool), reading, a.retries[case]))
    write_packed(run.out/'pools.json.gz', {pool: [describe(case, pool) for case in run.cases] for pool in ('label', *map(str, rule.budgets))})
    used = {case: list(dict.fromkeys(key for reading in read[case].values() for key in reading['checks'])) for case in run.cases}
    write_packed(run.out/'checks.json.gz', [describe_check(a.checks[case][key]) for case in run.cases for key in used[case]])
    write_packed(run.out/'spreads.json.gz', [dict(seed=case[0], layout=case[1], label=run.entry(case)['label'], status=reading['status'], trusted=reading['trusted'],
                                                  first=best_group(reading)['first'], distrust=best_group(reading)['distrust'], wide=reading['readings']['fit']['wide'],
                                                  **spread(best_group(reading)['q'], best_group(reading)['H']))
                                             for case, reading in label_readings.items() if reading['groups']])
    write_json(run.out/'rule_again.json', dict(budgets=budgets, cases=rows, reference={label_of(c): v for c, v in reference.items()}), indent=1)
    write_json(run.out/'families.json', dict(
        C=[dict(seed=case[0], layout=case[1], **FC.beside_C(label_readings[case], one['line'], one['check'],
                P.full_width(one['check'], F.C) if one['check'] and one['check']['minimum'] else None)) for case, one in c_read.items()],
        D=[dict(seed=case[0], layout=case[1], **FC.beside(label_readings[case], reading)) for case, reading in d_read.items()],
        D_groups={label_of(case): reading['groups'] for case, reading in d_read.items()}, D_list=list(run.d_list().values()),
        rare_ends=[one for case in run.cases for one in rare(case, a.own(case, 'label'), label_readings[case])]), indent=1)
    by_layout = lambda pick, attempts=None: {layout: work_of((r for case in run.cases if case[1] == layout for r in pick(case)), attempts) for layout in POOLED}
    asked = {case: {name for reading in read[case].values() for name in reading['retries']} for case in run.cases}
    write_json(run.out/'work.json', dict(
        cases_with_ends=sum(bool(a.lines[c]) for c in run.cases), cases_in_d=len(d_read),
        label_refits=by_layout(lambda c: a.own(c, 'label').values(), True),
        rule_refits=by_layout(lambda c: [l for n, l in a.lines[c].items() if n not in a.own(c, 'label')], True),
        retries=by_layout(lambda c: [a.retries[c][name] for name in asked[c]]),
        checks=by_layout(lambda c: [a.checks[c][key] for key in used[c]]),
        family_c=by_layout(lambda c: [r for one in [c_read.get(c)] if one for r in (one['line'], one['check']) if r]),
        family_d=by_layout(lambda c: d.lines[c].values() if c in d_read else [], True),
        retries_d=by_layout(lambda c: [d.retries[c][name] for name in d_read[c]['retries']] if c in d_read else []),
        checks_d=by_layout(lambda c: [d.checks[c][key] for key in d_read[c]['checks']] if c in d_read else [])), indent=1)
    L.write_table(run.out/'refits.csv.gz', FIELDS, lines_out)
    (run.out/'local_records.sha256').write_text(checksums(run.out))
    return True


def describe_check(check):
    """A local check without its matrices, with the flags that the report counts."""
    kept = {k: v for k, v in check.items() if k not in ('H', 'H_fine', 'sd_normal_move')}
    if 'J_errors' in check:
        errors = [e for e in check['J_errors'] if e is not None]
        kept.update(J_error_above_1e_6=any(e > 1e-6 for e in errors), near_a_slide=check['normal_move_ratio'] < 0.05 or check['normal_move_rank'] < len(check['q'])-1)
    return kept


def rare(case, lines, reading):
    """Read-out 7: each end on which E2's label rests alone, with its own refit, its group and that group's weights."""
    found = []
    for name in P.rare_ends(lines):
        at = next((i for i, g in enumerate(reading['groups']) if name in g['members']), None)
        end = reading['ends'][name]
        found.append(dict(seed=case[0], layout=case[1], name=name, stored_area=lines[name]['stored_area'], stored_S=lines[name]['stored_S'],
                          outcome=[end['outcome'], end['reason']], group=None if at is None else reading['groups'][at]['first'],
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
            digest, files = I.folder_digest(folder)
            lines.append(f'{digest}  {kind}/{folder.name}  {files} files')
    return '\n'.join(lines)+'\n'


# --- the program ---------------------------------------------------------------------------------------------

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
    if not throwaway and I.uncommitted():
        parser.error(f'uncommitted code: commit it first\n{I.uncommitted()}')
    a.out.mkdir(parents=True, exist_ok=True)
    run = Run(a.out, a.e2, a.test_seeds)
    try:
        I.check(run)
    except ValueError as wrong:
        parser.error(f'nothing is started: {wrong}')
    finish(lambda: tables(run) if a.part == 'tables' else run_tasks_of(run, a.part, a.workers))


if __name__ == '__main__':
    main()
