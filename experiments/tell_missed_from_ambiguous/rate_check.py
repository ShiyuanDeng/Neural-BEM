"""How often the default start looks strictly missed on MANY: a check on development seeds only.

Asked by the coordinator's decision on the review of plan 02 (item 1). Start 0 is fitted on MANY for every
seed. Where it ends valid, is checked at both resolutions and fails the data check, the first 20 drawn label
starts are fitted too. From those 21 ends the case looks:

- strictly missed: a start passes, no two passing ends differ, and start 0's area differs by 1.3 or more
  from the passing end with the lowest M;
- agreeing in area: the same, but start 0's area does not differ from that end;
- stuck: no start passes;
- ambiguous: two passing ends differ.

Twenty-one starts, not 200: this counts what the cases look like, it does not label them. No truth is read.
The fits, the checks and the drawn starts are those of ``label.py``. Seeds from 100 on are refused.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.rate_check run --out <folder> --workers 12
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.rate_check collect --out <folder>

``run`` continues from the records kept and stops when ``<folder>/stop`` exists. ``collect`` writes ``rate.json``.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from .pool import run_part, write_json  # noqa: E402

LAYOUT, DRAWN = 'many', 20
FAILS = 'valid and fails'


def default_kind(record):
    """What start 0's end is: exception, fine check failed, invalid end state, passes, or valid and fails."""
    if 'state' not in record:
        return 'exception'
    if record['problem'] == 'exception':
        return 'fine check failed'               # the state came back; the misfit at twice the resolution raised
    if not record['valid']:
        return 'invalid end state'
    return 'passes' if C.passes(record) else FAILS


def looks(records):
    """What a case with a valid, failing default looks like from its first starts; ``records[0]`` is start 0."""
    good = [r for r in records if C.passes(r)]
    if not good:
        return 'stuck'
    if C.any_differ(good):
        return 'ambiguous'
    best = min(good, key=lambda r: r['misfit'])
    return 'strictly missed' if C.differs(records[0]['area'], best['area']) else 'agreeing in area'


class Check:
    """Start 0 of every seed, then the drawn starts where start 0 ends valid and fails."""

    def __init__(self, out, seeds, drawn=DRAWN):
        self.out, self.drawn, self.issued = Path(out), drawn, set()
        self.records = {seed: {r['index']: r for r in L.read_records(self.folder(seed), drawn+1)} for seed in seeds}

    def folder(self, seed):
        return L.case_folder(self.out, (seed, LAYOUT))

    def wanted(self, seed):
        have = self.records[seed]
        more = 0 in have and default_kind(have[0]) == FAILS
        return [i for i in range(self.drawn+1 if more else 1) if i not in have]

    def react(self, name, record):
        if name is not None:
            self.records[name[0]][name[1]] = record
        new = {(seed, i): (str(self.folder(seed)), (seed, LAYOUT), i) for seed in (self.records if name is None else [name[0]])
               for i in self.wanted(seed) if (seed, i) not in self.issued}
        self.issued.update(new)
        return new


def row(seed, records):
    default = records[0]
    line = dict(seed=seed, default=default_kind(default), default_problem=default['problem'])
    if 'state' in default:
        line.update(default_misfit_over_count=default['misfit']/default['count'], default_area_cm2=1e4*default['area'],
                    default_permittivity=default['state']['permittivity'], default_stop=default['stop'])
    if len(records) > 1:
        good = [r for r in records if C.passes(r)]
        line.update(looks=looks(records), starts=len(records), passing=len(good), valid=sum(bool(r['valid']) for r in records))
        if good:
            best = min(good, key=lambda r: r['misfit'])
            areas = [r['area'] for r in good]
            line.update(best_start=best['index'], best_area_cm2=1e4*best['area'], default_over_best_area=default['area']/best['area'],
                        passing_area_spread=max(areas)/min(areas))
    return line


def collect(out, seeds, drawn=DRAWN):
    check = Check(out, seeds, drawn)
    if check.react(None, None):
        raise ValueError('The fits are not complete.')
    rows = [row(seed, [check.records[seed][i] for i in sorted(check.records[seed])]) for seed in seeds]
    every = [r for seed in seeds for r in check.records[seed].values()]

    def count(part):
        return dict(seeds=len(part), default=dict(Counter(r['default'] for r in part)),
                    looks=dict(Counter(r['looks'] for r in part if 'looks' in r)))

    result = dict(layout=LAYOUT, drawn_starts=drawn, settings=L.SETTINGS.described(), all=count(rows),
                  seeds_0_to_19=count([r for r in rows if r['seed'] < 20]), seeds_20_to_99=count([r for r in rows if r['seed'] >= 20]),
                  work=L.cost(every), cases=rows)
    write_json(Path(out)/'rate.json', result, indent=1)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'collect'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--first-seed', type=int, default=0)
    parser.add_argument('--seeds', type=int, default=100)
    a = parser.parse_args()
    if a.first_seed < 0 or a.first_seed+a.seeds > L.FIRST_TEST_SEED:
        parser.error('development seeds only: 0 to 99')
    seeds = range(a.first_seed, a.first_seed+a.seeds)
    if a.action == 'run':
        a.out.mkdir(parents=True, exist_ok=True)
        check = Check(a.out, seeds)
        done = run_part(L.fit_task, check.react, a.workers, a.out, 'rate_check', lambda name: f'seed {name[0]} start {name[1]}')
        sys.exit(0 if done else 3)
    result = collect(a.out, seeds)
    print(json.dumps({k: v for k, v in result.items() if k != 'cases'}, indent=1))


if __name__ == '__main__':
    main()
