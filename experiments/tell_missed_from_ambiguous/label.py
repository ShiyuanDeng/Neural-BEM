"""Part A: the labels of the cases, from 200 starts each (plan 02).

Which cases are searched, in seed order and fixed by the records alone:

- A block is 120 seeds. Start 0 is fitted on both layouts of every seed of an open block.
- Four groups are then searched in rounds of 10 cases: ``few`` (every FEW case) until 20 are Ambiguous;
  ``missed`` (MANY cases whose start 0 ends valid, is checked and fails the check) until 20 are Missed in the
  strict meaning; ``not_valid`` (the first 20 MANY cases whose start 0 has an invalid end, no end or no check);
  and ``control`` (the first 20 MANY cases whose start 0 passes).
- A group's next round opens when its earlier rounds cannot hold enough cases any more, whatever their
  unfinished fits give. So a slow fit rarely holds a round back, and the cases searched are the same as if
  every round had waited for its last fit.
- A new block opens when a group is short and has no case left, up to 1,200 seeds.
- ``middle`` is a fifth group: the four-trace layout of the first 40 seeds, all searched, with no selection by
  start 0. Its fits fill the pool while no other fit waits. ``--middle 0`` leaves it out.

All fits share one pool. A fit of the search never sees the truth: the first fit of a case makes the data and
writes ``case.json`` (traces, data, eta, settings), and every fit reads that file.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.label run --out <run> --workers 14
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.label collect --out <run>

``run`` continues from the records kept, writes ``part_a.state.json`` and stops when ``<run>/stop`` exists (exit
3). ``collect`` writes ``labels.json`` and ``fits.csv.gz`` from the records; it can be run again. Development runs name their own
seeds and sizes; seeds from 100 on are refused without ``--test-seeds``, and always in a throwaway folder.

Work: a fit's own factorisations and right-hand sides include its final misfit. The check at twice the resolution
and the weak-scatterer solve of start 0 are kept beside them, and ``all_`` totals hold the three. Work that is
unknown, because the fit or its check raised, is counted as fits with unknown work beside every total. Start 0 is
sunk for every policy, so a case has two costs: the work done, and the continued search (starts 1 to 199).
"""
import argparse
import csv
import gzip
import io
import json
import sys
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from . import checks as C  # noqa: E402
from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402
from . import many_starts as MS  # noqa: E402
from .line_data import NODES, make_case  # noqa: E402
from .pool import run_part, write_json  # noqa: E402

SETTINGS = X.FitSettings(wall_limit=False)       # the default fit without the time limit on one fit
FIRST_TEST_SEED = 100
GROUPS = ('few', 'missed', 'not_valid', 'control')             # searched in rounds; 'middle' is searched whole
BLOCK_LAYOUTS = ('few', 'many')


@dataclass(frozen=True)
class Sizes:
    """The plan's numbers. Only development runs change them."""
    first_seed: int = FIRST_TEST_SEED
    block: int = 120
    blocks: int = 10                             # at most 1,200 seeds, for every group
    cases: int = 20                              # wanted in each group
    round: int = 10
    starts: int = C.STARTS
    middle: int = 40                             # seeds of the middle group; 0 leaves it out


# --- which cases are searched: a pure function of the tallies -----------------------------------

@dataclass
class Tally:
    """What the finished fits of one case say so far."""
    done: int = 0
    default_kind: object = None                  # None until start 0 has ended
    default_area: object = None
    best: tuple = (float('inf'), 0, None)        # misfit, start and area of the passing end with the lowest M
    passing: int = 0
    low: float = float('inf')
    high: float = 0.

    def add(self, record):
        self.done += 1
        kind = C.end_kind(record)
        if record['index'] == 0:
            self.default_kind, self.default_area = kind, record.get('area')
        if kind == C.PASSES:
            self.passing += 1
            self.best = min(self.best, (record['misfit'], record['index'], record['area']))
            self.low, self.high = min(self.low, record['area']), max(self.high, record['area'])

    @property
    def differ(self):
        return self.passing > 1 and C.differs(self.low, self.high)

    @property
    def missed(self):
        """Missed in the strict meaning, as far as the finished fits say. Only for a start 0 that fails the check."""
        return self.passing > 0 and not self.differ and C.differs(self.default_area, self.best[2])


GROUP_KINDS = dict(missed=(C.FAILS,), not_valid=(C.INVALID, C.NO_END, C.UNCHECKED), control=(C.PASSES,), few=C.KINDS)


def candidates(group, tallies, seeds):
    """The group's cases among ``seeds``, up to the first seed whose start 0 is unknown, and whether that is all."""
    layout, found = 'few' if group == 'few' else 'many', []
    for seed in seeds:
        tally = tallies.get((seed, layout))
        if tally is None or tally.default_kind is None:
            return found, False
        if tally.default_kind in GROUP_KINDS[group]:
            found.append((seed, layout))
    return found, True


def counted(group, case, tallies, sizes):
    """(the case counts for its group, it still may): the first can only turn true, the second only false."""
    tally = tallies[case]
    complete = tally.done >= sizes.starts
    if group in ('control', 'not_valid'):
        return True, True
    if group == 'few':
        return tally.differ, tally.differ or not complete
    return complete and tally.missed, tally.missed if complete else not tally.differ


def schedule(tallies, sizes):
    """Open blocks, the cases to search by group and round, and where each group stands."""
    blocks, rounds = 1, {}
    while True:
        status, rounds = {}, {}
        for group in GROUPS:
            rounds[group], state = [], None
            for block in range(blocks):
                first = sizes.first_seed+block*sizes.block
                known, all_known = candidates(group, tallies, range(first, first+sizes.block))
                taken = 0
                while state is None:
                    opened = [counted(group, case, tallies, sizes) for one in rounds[group] for case in one]
                    if sum(sure for sure, _ in opened) >= sizes.cases:
                        state = 'full'
                    elif sum(may for _, may in opened) >= sizes.cases:
                        state = 'searching'
                    elif len(known)-taken >= sizes.round or (all_known and len(known) > taken):
                        rounds[group].append(known[taken:taken+sizes.round])
                        taken += sizes.round
                    elif not all_known:
                        state = 'searching'
                    else:
                        break                    # no case left in this block
                if state:
                    break
            status[group] = state or 'short'
        if 'short' not in status.values() or blocks == sizes.blocks:
            rounds['middle'] = [[(sizes.first_seed+i, 'middle') for i in range(sizes.middle)]]
            return blocks, rounds, status
        blocks += 1


# --- the fits ------------------------------------------------------------------------------------

def case_folder(out, case):
    return Path(out)/'cases'/f'seed{case[0]:04d}_{case[1]}'


@lru_cache(maxsize=8)
def load_case(path):
    """Seed, traces, data and eta of a case, from the file a search may read. No truth is in it."""
    kept = json.loads(Path(path).read_text())
    return dict(kept, traces=tuple(tuple(t) for t in kept['traces']),
                data=np.array(kept['data_real'])+1j*np.array(kept['data_imag']))


def prepare(folder, case):
    """Make the case's data once. A folder made with other settings or traces is refused."""
    path = Path(folder)/'case.json'
    if not path.exists():
        Path(folder).mkdir(parents=True, exist_ok=True)
        clock = perf_counter()
        made = make_case(case[0], S.LAYOUTS[case[1]])
        write_json(path, dict(MS.case_settings(made, SETTINGS), data_seconds=perf_counter()-clock))
    kept = load_case(str(path))
    if (kept['seed'], kept['traces'], kept['settings']) != (case[0], S.LAYOUTS[case[1]], json.loads(
            json.dumps(SETTINGS.described()))):
        raise ValueError(f'{folder} holds a case with other settings.')
    return kept


def fit_task(task):
    """One start of one case. The record of start 0 is the first file of a case, after its data."""
    folder, case, index = task
    kept = prepare(folder, case)
    return MS.fit_start(dict(folder=folder, index=index, seed=kept['seed'], traces=kept['traces'], data=kept['data'],
                             eta=kept['eta'], settings=kept['settings']))


def read_records(folder, starts):
    paths = (Path(folder)/f'start_{i:04d}.json' for i in range(starts))
    return [json.loads(p.read_text()) for p in paths if p.exists()]


class Search:
    """Turns finished fits into the next ones."""

    def __init__(self, out, sizes):
        self.out, self.sizes, self.tallies, self.issued, self.status, self.opened = Path(out), sizes, {}, set(), {}, None
        for folder in sorted((self.out/'cases').glob('seed*')):
            seed, layout = folder.name[4:].split('_')
            for record in read_records(folder, sizes.starts):
                self._add((int(seed), layout), record)

    def _add(self, case, record):
        self.issued.add((case, record['index']))
        self.tallies.setdefault(case, Tally()).add(record)

    def react(self, name, record):
        if name is not None:
            self._add(name[0], record)
        blocks, rounds, self.status = schedule(self.tallies, self.sizes)
        if self.opened == (blocks, rounds):
            return {}                            # nothing opened since the last fit
        self.opened = blocks, rounds
        wanted = [((seed, layout), 0) for seed in range(self.sizes.first_seed, self.sizes.first_seed+blocks*self.sizes.block)
                  for layout in BLOCK_LAYOUTS]
        # Starts in order within a round, so its cases advance together.
        wanted += [(case, i) for group in rounds for one in rounds[group] for i in range(self.sizes.starts) for case in one]
        new = [key for key in wanted if key not in self.issued]
        self.issued.update(new)
        return {key: (str(case_folder(self.out, key[0])), key[0], key[1]) for key in new}


def run(out, sizes, workers, log=print):
    out.mkdir(parents=True, exist_ok=True)
    manifest, described = out/'part_a.json', dict(sizes=asdict(sizes), settings=SETTINGS.described())
    if not manifest.exists():
        write_json(manifest, described)
    elif json.loads(manifest.read_text()) != json.loads(json.dumps(described)):
        raise ValueError(f'{out} holds a run with other sizes or settings.')
    search = Search(out, sizes)
    finished = run_part(fit_task, search.react, workers, out, 'part_a',
                        lambda name: f'seed {name[0][0]} {name[0][1]} start {name[1]}',
                        status=lambda: dict(groups=search.status, fits_done=sum(t.done for t in search.tallies.values())),
                        filler=lambda name: name[0][1] == 'middle')
    log(f"{'all fits ended' if finished else 'stopped by the stop file'}: {search.status}")
    return finished


# --- the labels ----------------------------------------------------------------------------------

WORK = ('factorisations', 'forward_right_hand_sides', 'reciprocal_right_hand_sides')
FIELDS = ('seed', 'layout', 'index', 'kind', 'problem', 'misfit', 'misfit_fine', 'area_cm2', 'permittivity', 'outcome', 'stop',
          'accepted', *WORK, 'fine_factorisations', 'fine_right_hand_sides', 'start_factorisations', 'start_right_hand_sides',
          'cap_hits', 'seconds', 'fine_seconds', 'peak_memory_mb')
FREQUENCIES = len(S.FREQUENCIES_HZ)
DATA_SOLVES = FREQUENCIES*len(NODES)             # nodal factorisations behind the data of one case


def work_of(record):
    """The work of one fit, its fine check and start 0's own solve. None where it is unknown because it raised."""
    kind, traces = C.end_kind(record), record.get('count', 0)//(2*FREQUENCIES)
    line = dict.fromkeys(WORK) if kind == C.NO_END else {k: record['work'][k] for k in WORK}
    raised = kind == C.UNCHECKED and 'exception' in (record.get('fine_problem'), record['problem'])
    checks = None if raised else FREQUENCIES if 'misfit_fine' in record else 0
    first = int(kind != C.NO_END and record.get('index') == 0 and not record.get('given_start'))
    return dict(line, fine_factorisations=checks, fine_right_hand_sides=None if raised else checks*traces,
                start_factorisations=first, start_right_hand_sides=first*traces)


def row(layout, r):
    """One compact line of a fit; a start that raised has only its kind and problem."""
    line = dict(seed=r['seed'], layout=layout, index=r['index'], kind=C.end_kind(r), problem=r.get('fine_problem') or r['problem'], **work_of(r))
    if 'state' in r:
        number = lambda v: '' if v is None else f'{v:.7g}'
        line.update(misfit=number(r['misfit']), misfit_fine=number(r.get('misfit_fine')), area_cm2=number(1e4*r['area']),
                    permittivity=number(r['state']['permittivity']), outcome=r['outcome'], stop=r['stop'],
                    accepted=sum(s['accepted'] for s in r['stages']), cap_hits=r['cap_hits'], seconds=f"{r['seconds']:.2f}",
                    fine_seconds=f"{r['fine_seconds']:.2f}" if 'fine_seconds' in r else '')
    if 'peak_memory_mb' in r:
        line.update(peak_memory_mb=f"{r['peak_memory_mb']:.0f}")
    return line


def write_table(path, fields, lines):
    text = io.StringIO()
    writer = csv.DictWriter(text, fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(lines)
    path.write_bytes(gzip.compress(text.getvalue().encode(), mtime=0))


def cost(records):
    """Work of these fits: a solve is one factorisation. The ``all_`` totals add the fine checks and start 0's own solve."""
    lines = [work_of(r) for r in records]
    total = {k: sum(line[k] or 0 for line in lines) for k in (*WORK, 'fine_factorisations', 'fine_right_hand_sides',
                                                               'start_factorisations', 'start_right_hand_sides')}
    return dict(total, all_factorisations=sum(total[k] for k in ('factorisations', 'fine_factorisations', 'start_factorisations')),
                all_forward_right_hand_sides=sum(total[k] for k in ('forward_right_hand_sides', 'fine_right_hand_sides', 'start_right_hand_sides')),
                fits=len(records), fits_with_unknown_work=sum(None in line.values() for line in lines),
                fit_seconds=sum(r.get('seconds', 0.) for r in records), fine_seconds=sum(r.get('fine_seconds', 0.) for r in records))


def data_cost(out, cases):
    """Generation of the data: nodal factorisations, right-hand sides and seconds, where the seconds were kept."""
    seconds = [json.loads((case_folder(out, case)/'case.json').read_text()).get('data_seconds') for case in cases]
    return dict(cases=len(cases), factorisations=DATA_SOLVES*len(cases),
                forward_right_hand_sides=DATA_SOLVES*sum(len(S.LAYOUTS[layout]) for _, layout in cases),
                seconds=sum(s for s in seconds if s is not None), cases_without_seconds=seconds.count(None))


def collect(out):
    """labels.json and fits.csv.gz, from the records of a finished run."""
    sizes = Sizes(**json.loads((out/'part_a.json').read_text())['sizes'])
    search = Search(out, sizes)
    if search.react(None, None):
        raise ValueError('The searches are not complete.')
    blocks, rounds, status = schedule(search.tallies, sizes)
    searched, cases, lines = {case: (group, number) for group in rounds for number, one in enumerate(rounds[group], 1)
                              for case in one}, [], []
    for case in sorted(search.tallies):
        records = read_records(case_folder(out, case), sizes.starts)
        lines += [row(case[1], r) for r in records]
        entry = dict(seed=case[0], layout=case[1], default_kind=C.end_kind(records[0]), default_problem=records[0]['problem'])
        if case in searched:
            other = {k: C.label(case[1], records, k, sizes.starts) for k in ('discrepancy', 'p99')}
            entry.update(group=searched[case][0], round=searched[case][1], work_done=cost(records), continued_search=cost(records[1:]),
                         **C.label(case[1], records, starts=sizes.starts),
                         without_verdict={k: {key: v[key] for key in ('label', 'default_passes', 'right_answer')} for k, v in other.items()})
        cases.append(entry)
    pick = lambda name, group: [[c['seed'], c['layout']] for c in cases if c.get('group') == group and c['label'] == name][:sizes.cases]
    line = dict(missed=pick('missed', 'missed'), ambiguous=pick('ambiguous', 'few'))
    on_line = [c['continued_search'] for c in cases for group in line.values() if [c['seed'], c['layout']] in group]
    result = dict(sizes=asdict(sizes), settings=SETTINGS.described(), blocks=blocks, groups=status, pass_line=line,
                  complete=all(len(group) == sizes.cases for group in line.values()),
                  mean_continued_search_factorisations=float(np.mean([w['all_factorisations'] for w in on_line])) if on_line else None,
                  pass_line_fits_with_unknown_work=sum(w['fits_with_unknown_work'] for w in on_line),
                  data_generation=data_cost(out, sorted(search.tallies)), cases=cases,
                  counts={name: sum(c.get('label') == name for c in cases) for name in sorted({c['label'] for c in cases if 'label' in c})})
    write_json(out/'labels.json', result, indent=1)
    write_table(out/'fits.csv.gz', FIELDS, lines)
    return result


def add_sizes(parser):
    for name, value in asdict(Sizes()).items():
        parser.add_argument('--'+name.replace('_', '-'), type=int, default=value)
    parser.add_argument('--test-seeds', action='store_true', help='allow seeds from 100 on: only after the go')


def read_sizes(parser, a):
    sizes = Sizes(**{name: getattr(a, name) for name in asdict(Sizes())})
    if sizes.first_seed+max(sizes.block*sizes.blocks, sizes.middle) > FIRST_TEST_SEED:
        if not a.test_seeds:
            parser.error('these sizes reach test seeds (100 and up); add --test-seeds only after the go')
        if 'throwaway' in str(a.out.resolve()):
            parser.error('test seeds never go into a throwaway folder')
    return sizes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'collect'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1)
    add_sizes(parser)
    a = parser.parse_args()
    if a.action == 'run':
        sys.exit(0 if run(a.out, read_sizes(parser, a), a.workers) else 3)
    result = collect(a.out)
    print(json.dumps({k: v for k, v in result.items() if k != 'cases'}, indent=1))


if __name__ == '__main__':
    main()
