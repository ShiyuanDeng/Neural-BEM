"""The dry run's tables and numbers before and after the three changes of Codex's code review, leaf by leaf. No fit, no solve.

    PYTHONPATH=solvers:. python results/shape_uncertainty/2026-12-25_stuck_case_recount_comparison/compare.py

Old: the two folders ``..._throwaway`` (code d8fa98623). New: ``..._recount_throwaway``, the same local records read by the new
code. Every difference goes into ``differences.csv.gz`` with its class; ``comparison.md`` counts them and lists every one that is
no mere new key. A difference is allowed only where the class says so, and its value is checked:

- failed calls: only in work that holds fits of the default method (E2's or ours), and the amount must be that of the records on
  disk, counted here without the package: fine exceptions and final tracebacks of fits that have a state;
- lost counts: a new key whose value must be the number of records without a state in that work;
- retry rows, new columns, new keys of ``report.json``, times and provenance.

Anything else is UNEXPECTED.
"""
import csv
import gzip
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT, RUNS = HERE.parent, ('many', 'middle')
FILES = ('pools.json.gz', 'summary.json', 'work.json', 'control.json', 'wider.json', 'attempts.csv.gz', 'report.json')
SAME = ('goes_on.json', 'checks.json.gz', 'local_records.sha256', 'references.json.gz', 'beside_truth.json.gz')
NEW_KEYS = {'pinned', 'work_of_pairs', 'reach', 'verdicts', 'search_misses', 'control_differing', 'control_passing', 'truth_check_work', 'returned_errors'}
ABSENT = '(absent)'
ALLOWED = FAILED, LOST, RETRY, COLUMN, KEY, TIME, WRITTEN = ('failed calls by E2\'s rule', 'new key: fits with lost counts', 'row of a retry', 'new column of an attempt', 'new key of report.json',
                                                           'time', 'provenance')
UNEXPECTED = 'UNEXPECTED'


def read(path):
    if path.name.endswith('.csv.gz'):
        with gzip.open(path, 'rt') as lines:
            rows = list(csv.DictReader(lines))
        keyed = {' '.join(r[k] for k in ('method', 'seed', 'layout', 'name', 'attempt')): r for r in rows}
        assert len(keyed) == len(rows)
        return keyed
    return json.loads(gzip.decompress(path.read_bytes()) if path.name.endswith('.gz') else path.read_text())


def leaves(old, new, path=()):
    """(path, old, new) of every leaf or whole branch that differs."""
    if type(old) is type(new) is dict:
        for key in [*old, *(k for k in new if k not in old)]:
            yield from leaves(old.get(key, ABSENT), new.get(key, ABSENT), (*path, key))
    elif type(old) is type(new) is list and len(old) == len(new):
        for i, pair in enumerate(zip(old, new)):
            yield from leaves(*pair, (*path, i))
    elif type(old) is not type(new) or old != new:
        yield path, old, new


# --- the failed calls and the lost counts that the records themselves give -----------------------------------------------------------

def missed(record):
    """(calls that the old count left out, whether the counts are lost) of one record of a fit."""
    if record.get('no_state'):
        return 0, 0
    if 'misfit' not in record:
        return 0, 1
    return int('final_traceback' in record)+int('exception' in (record.get('fine_problem'), record.get('problem'))), 0


def add(some):
    some = list(some)
    return sum(a for a, _ in some), sum(b for _, b in some)


class Records:
    """What the change must give in each place, from the raw records."""

    def __init__(self, old):
        run = json.loads((old/'run.json').read_text())
        folder = lambda c: f'seed{c[0]:04d}_{c[1]}'
        self.first, self.starts, self.stuck = run['sizes']['budgets'][-1], run['starts'], [tuple(c) for c in run['stuck']]
        load = lambda path: missed(json.loads(path.read_text()))
        self.e2 = {c: [load(Path(run['e2'])/'cases'/folder(c)/f'start_{i:04d}.json') for i in range(self.starts)] for c in self.stuck}
        self.default = {c: [load(old/'default'/folder(c)/f'start_{i:04d}.json') for i in range(self.first)] for c in self.stuck}

    def of(self, method, cost, case, k):
        """Of one pool: ``added`` holds our fits of the default method, ``scratch`` E2's fits too, but not in the cold loop."""
        ours = self.default[case][:k] if method == 'default' else []
        return add([*ours, *(self.e2[case][:k] if cost == 'scratch' and method != 'cold' else [])])


def expected(records, name, path, old_tables):
    """(failed calls more than before, lost counts) that this work must have; None where no fit of the default method is in it."""
    keys, where = [str(p) for p in path], old_tables
    if name == 'report.json' and keys[0] == 'tables':
        return expected(records, 'summary.json', path[1:], old_tables['tables'])
    if name == 'report.json' and keys[0] == 'work':
        return expected(records, 'work.json', path[1:], old_tables['work'])
    if name == 'pools.json.gz':
        entry = where[path[0]][path[1]] if path[0] in ('cases', 'policy') else where['methods'][path[1]][path[2]]
        case = entry['seed'], entry['layout']
        if path[0] == 'cases':
            return add(records.e2[case])
        method = 'main' if path[0] == 'policy' else path[1]
        k = entry['starts']                                            # a stopped case carries its first step
        return records.of(method, keys[-2], case, k)
    if name == 'work.json':
        some = [c for c in records.stuck if c[1] == path[1]]
        if path[0] == 'default: fits':
            return add(x for c in some for x in records.default[c])
        up_to = re.fullmatch(r"E2's own fits of starts 0 to (\d+)", path[0])
        return add(x for c in some for x in records.e2[c][:int(up_to[1])+1]) if up_to else (0, 0)
    pair = where['pairs'][path[1]] if path[0] == 'pairs' else None
    kinds = where['pools_of_kinds'] if 'pools_of_kinds' in where else None
    if pair:
        who, cost = path[3].split(', ')
        return add(records.of('main' if who == 'main' else pair['other'], cost, c, pair['budget']) for c in kinds[pair['cases']])
    if path[0] == 'policy':
        k = int(path[1])
        return add(records.of('main', path[3], c, k if c in where['went_on_cases'] else records.first) for c in kinds[path[2]])
    return 0, 0


def kinds_of(records, old):
    """The groups of cases of the tables, from the old report's own table of cases."""
    table = {(r['seed'], r['layout']): r for r in json.loads((old/'report.json').read_text())['table']}
    seeds = Counter(c[0] for c in records.stuck)
    return {'MANY': [c for c in records.stuck if c[1] == 'many'], 'MIDDLE': [c for c in records.stuck if c[1] == 'middle'], 'all': records.stuck,
            'seeds stuck on both layouts': [c for c in records.stuck if seeds[c[0]] > 1], 'truth fails the check': [c for c in records.stuck if not table[c]['truth_passes']]}


def class_of(name, path, old, new, must):
    last = path[-1]
    if name == 'attempts.csv.gz':
        if last in ('final_failure', 'fine_failure') and old == ABSENT:
            return COLUMN
        return RETRY if path[0].endswith(' retry') and last in ('first_member', 'rejected') else UNEXPECTED
    if last == 'fits_with_lost_counts' and old == ABSENT:
        return LOST if new == must[1] else UNEXPECTED
    if last == 'failed_calls':
        return FAILED if new-old == must[0] else UNEXPECTED
    if name == 'report.json':
        if path[0] == 'written_by':
            return WRITTEN
        if path[0] == 'times':
            return TIME
        if old == ABSENT and (path[0] in NEW_KEYS or path[:2] == ('readings', '2') and last == 'count' or path[0] == 'table' and last == 'says_of_the_last_pool'):
            return KEY
    return UNEXPECTED


# --- the comparison -------------------------------------------------------------------------------------------------------------------

def unchanged_failed_calls(name, value, records, tables, path=()):
    """Every place with failed calls that did not change must be one where the records give none more."""
    if isinstance(value, dict) and 'failed_calls' in value and 'factorisations' in value and 'reciprocal_right_hand_sides' in value:
        yield (*path, 'failed_calls'), value['failed_calls'], expected(records, name, (*path, 'failed_calls'), tables)
    for key, one in value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ():
        yield from unchanged_failed_calls(name, one, records, tables, (*path, key))


def compare(run):
    old, new = (ROOT/f'2026-12-25_stuck_case_dry_run_{run}{more}_throwaway' for more in ('', '_recount'))
    records, found, silent, places = Records(old), [], [], 0
    kinds = kinds_of(records, old)
    goes_on = [tuple(c) for c in json.loads((old/'goes_on.json').read_text())['cases']]
    for name in FILES:
        before, after = read(old/name), read(new/name)
        tables = dict(before, pools_of_kinds=kinds, went_on_cases=goes_on) if isinstance(before, dict) else before
        if name == 'report.json':
            tables['tables'] = dict(before['tables'], pools_of_kinds=kinds, went_on_cases=goes_on)
        changed = set()
        for path, a, b in leaves(before, after):
            must = expected(records, name, path, tables) if path[-1] in ('failed_calls', 'fits_with_lost_counts') else None
            changed.add(path)
            found.append(dict(run=run, file=name, path=' / '.join(map(str, path)), old=json.dumps(a), new=json.dumps(b), kind=class_of(name, path, a, b, must)))
        for path, value, must in unchanged_failed_calls(name, before, records, tables):
            places += 1
            if path not in changed and must[0]:
                silent.append(f'{run} {name} {" / ".join(map(str, path))}: still {value}, but the records give {must[0]} more')
    same = {name: (old/name).read_bytes() == (new/name).read_bytes() for name in SAME}
    states = {p.name[:-len('.state.json')]: json.loads(p.read_text()) for p in sorted(new.glob('*.state.json'))}
    return found, silent, places, same, states, dict(e2=add(x for c in records.stuck for x in records.e2[c]), default=add(x for c in records.stuck for x in records.default[c]))


def main():
    lines, everything, silent_all = ['# The dry run counted again by the changed code', '', 'Written by `compare.py` beside this file. Old: code `d8fa98623`. New: the same local records, no fit and no solve.', ''], [], []
    for run in RUNS:
        found, silent, places, same, states, more = compare(run)
        everything += found
        silent_all += silent
        begun = ', '.join(f"{part} {s.get('tasks', s['ended_since_launch'])}" for part, s in states.items())
        lines += [f'## {run.upper()}', '', f"Tasks begun in the parts, from the state files: {begun or 'no state file here'}.", '',
                  f"Byte for byte the same: {', '.join(n for n, yes in same.items() if yes)}. Not the same: {', '.join(n for n, yes in same.items() if not yes) or 'none'}.", '',
                  f"The records on disk give {more['default'][0]} failed calls more in default again and {more['e2'][0]} more in E2's stored fits; fits with lost counts: {more['default'][1]} and {more['e2'][1]}. "
                  f'{places} places with failed calls were compared with the records.', '',
                  '| File | '+' | '.join((*ALLOWED, UNEXPECTED))+' |', '|'+'---|'*(len(ALLOWED)+2)]
        for name in FILES:
            count = Counter(d['kind'] for d in found if d['file'] == name)
            lines.append(f'| {name} | '+' | '.join(str(count[k]) for k in (*ALLOWED, UNEXPECTED))+' |')
        lines.append('')
    unexpected = [d for d in everything if d['kind'] == UNEXPECTED]
    lines += ['## Unexpected', '', *([f"- {d['run']} {d['file']} {d['path']}: {d['old'][:200]} -> {d['new'][:200]}" for d in unexpected]+[f'- {s}' for s in silent_all] or ['None.']), '',
              '## Every other difference that is no new key or column', '', '| Run | File | Place | Old | New | Class |', '|---|---|---|---|---|---|',
              *(f"| {d['run']} | {d['file']} | {d['path']} | {d['old']} | {d['new']} | {d['kind']} |" for d in everything if d['kind'] in (FAILED, RETRY)), '',
              '## Every new key of report.json', '', *sorted({f"- {re.sub(r' / [0-9]+ / ', ' / (each) / ', d['path'])}" for d in everything if d['kind'] == KEY}), '',
              'All differences, new columns, lost counts, times and provenance included, are in `differences.csv.gz`.']
    (HERE/'comparison.md').write_text('\n'.join(lines)+'\n')
    text = '\n'.join(['run,file,class,path,old,new', *(','.join('"'+str(d[k]).replace('"', '""')+'"' for k in ('run', 'file', 'kind', 'path', 'old', 'new')) for d in everything)])+'\n'
    (HERE/'differences.csv.gz').write_bytes(gzip.compress(text.encode(), mtime=0))
    print(Counter((d['run'], d['kind']) for d in everything), 'unexpected:', len(unexpected)+len(silent_all))


if __name__ == '__main__':
    main()
