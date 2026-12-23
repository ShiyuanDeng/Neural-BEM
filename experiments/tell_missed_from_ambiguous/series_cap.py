"""How long the log series of a fit gets: the evidence for a cap on it (plan 02, "A bound on one fit"). Development seeds only.

The log series of one trial outline needs more terms the nearer the outline comes to touching itself, without an upper
length. This module runs development fits again from the same starts, with a hook on the series that notes, for each
fit, the longest series on its whole path, the terms of all its series together, and when the path first passed 4,096 to 131,072 terms. The replay itself
has a cap, ``--cap``; a fit that never meets it is the same fit as without one.

- ``run`` replays every fit found in the source folders, each (seed, layout, start) once: first the fits that never
  ended (starts missing from a search), then those that passed, then the others.
- ``collect`` compares each replay with its first record and counts, by layout, what each cap would touch.

A fit is counted as touched by a cap when its longest series is above it. Below the cap the two paths are the same.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.series_cap run --out <folder> --cap 131072 --workers 14
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.series_cap collect --out <folder>

Sources and the starts to run are listed in ``fits.json`` by the first ``run``. Seeds from 100 on are refused.
"""
import argparse
import json
import re
import sys
from dataclasses import asdict, replace
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse import a1_geometry  # noqa: E402

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from . import line_scene as S  # noqa: E402
from . import many_starts as MS  # noqa: E402
from .line_data import make_case  # noqa: E402
from .pool import run_part, write_json  # noqa: E402

CAPS = tuple(2**n for n in range(12, 18))
KEPT = ('misfit', 'misfit_fine', 'valid', 'problem', 'area', 'state', 'outcome')
log_modulus = a1_geometry.log_modulus            # the solver's own, called by the hook


class Longest:
    """The longest series so far, the terms of all series together, the outlines built, and the seconds at which each length was first passed."""

    def __init__(self):
        self.degree, self.terms, self.outlines, self.passed, self.started = 0, 0, 0, {}, perf_counter()

    def __call__(self, *arguments, **options):
        result = log_modulus(*arguments, **options)
        self.outlines, self.terms = self.outlines+1, self.terms+result[1]['degree']
        self.degree = max(self.degree, result[1]['degree'])
        for cap in CAPS:
            if self.degree > cap and cap not in self.passed:
                self.passed[cap] = perf_counter()-self.started
        return result


@lru_cache(maxsize=4)
def data_of(seed, layout):
    return make_case(seed, S.LAYOUTS[layout])


def replay(task):
    folder, seed, layout, index, cap = task
    case, hook, name = data_of(seed, layout), Longest(), f'seed{seed:04d}_{layout}_{index:04d}'
    a1_geometry.log_modulus = hook
    try:
        record = MS.fit_start(dict(folder=folder, name='full_'+name, index=index, seed=seed, traces=case.traces,
                                   data=case.data, eta=case.eta, settings=asdict(replace(L.SETTINGS, log_degree_cap=cap))))
    finally:
        a1_geometry.log_modulus = log_modulus
    line = dict({k: record.get(k) for k in KEPT}, layout=layout, seed=seed, index=index, passes=C.passes(record), kind=C.end_kind(record), degree=hook.degree, terms=hook.terms,
                outlines=hook.outlines, passed_after_seconds=hook.passed, met_the_cap=record.get('cap_hits', 0) > 0,
                seconds=record.get('seconds'), fine_seconds=record.get('fine_seconds'),
                stages=[[s['stage'], s['stop'], s['accepted']] for s in record.get('stages', [])])
    write_json(Path(folder)/f'{name}.json', line)
    (Path(folder)/f'full_{name}.json').unlink()
    return line


def find(sources):
    """{(seed, layout, start): first record, or None for a start that never ended}, from folders seed<seed>_<layout>."""
    found, seen = {}, {}
    for source in sources:
        for folder in sorted(Path(source).glob('seed*_*')):
            match = re.fullmatch(r'seed(\d+)_(few|middle|many)', folder.name)
            if not match or not folder.is_dir():
                continue
            seed, layout = int(match[1]), match[2]
            if seed >= L.FIRST_TEST_SEED:
                raise ValueError('Development seeds only.')
            for path in folder.glob('start_*.json'):
                record = json.loads(path.read_text())
                key = seed, layout, record['index']
                seen[seed, layout] = max(seen.get((seed, layout), 0), record['index'])
                found.setdefault(key, {k: record.get(k) for k in KEPT} | dict(count=record.get('count'), passes=C.passes(record), seconds=record.get('seconds')))
    for (seed, layout), last in seen.items():
        found.update({(seed, layout, i): None for i in range(last) if (seed, layout, i) not in found})
    return found


def run(out, sources, also, cap, workers):
    out.mkdir(parents=True, exist_ok=True)
    (out/'fits').mkdir(exist_ok=True)
    listed = out/'fits.json'
    if not listed.exists():
        found = {**find(sources), **{(int(seed), layout, int(index)): None for seed, layout, index in (a.split(':') for a in also)}}
        order = sorted(found, key=lambda k: (found[k] is not None, not (found[k] or {}).get('passes'), k[2], k[0], k[1]))
        write_json(listed, dict(sources=[str(s) for s in sources], cap=cap, fits=[[*k, found[k]] for k in order]))
    kept = json.loads(listed.read_text())
    tasks = {(s, l, i): (str(out/'fits'), s, l, i, kept['cap']) for s, l, i, _ in kept['fits']
             if not (out/'fits'/f'seed{s:04d}_{l}_{i:04d}.json').exists()}
    return run_part(replay, lambda name, record: tasks if name is None else {}, workers, out, 'replay', lambda n: f'seed {n[0]} {n[1]} start {n[2]}')


def collect(out):
    kept = json.loads((out/'fits.json').read_text())
    pairs = []
    for seed, layout, index, first in kept['fits']:
        path = out/'fits'/f'seed{seed:04d}_{layout}_{index:04d}.json'
        if path.exists():
            pairs.append((first, json.loads(path.read_text())))
    same = lambda a, b: a['state'] == b['state'] and a['misfit'] == b['misfit'] and a['misfit_fine'] == b['misfit_fine']
    longest = lambda some: [int(v) for v in np.percentile([r['degree'] for r in some], (50, 90, 99, 100))] if some else None
    layouts = {}
    for layout in ('few', 'middle', 'many'):
        rows = [(a, b) for a, b in pairs if b['layout'] == layout]
        good = [(a, b) for a, b in rows if a and a['passes']]
        rest = [(a, b) for a, b in rows if a and not a['passes']]
        layouts[layout] = dict(
            passing=dict(fits=len(good), series_percentiles_50_90_99_100=longest([b for _, b in good]), above={cap: sum(b['degree'] > cap for _, b in good) for cap in CAPS},
                         met_the_replay_cap=sum(b['met_the_cap'] for _, b in good), other_end_state=sum(not same(a, b) for a, b in good), no_longer_passing=sum(not b['passes'] for _, b in good)),
            others=dict(fits=len(rest), above={cap: sum(b['degree'] > cap for _, b in rest) for cap in CAPS}, met_the_replay_cap=sum(b['met_the_cap'] for _, b in rest),
                        now_passing=sum(b['passes'] for _, b in rest)))
    endless = [{k: v for k, v in b.items() if k != 'state'} for a, b in pairs if a is None]
    ten = sorted((b for a, b in pairs if a and a['passes']), key=lambda b: -b['degree'])[:10]
    result = dict(replay_cap=kept['cap'], fits=len(kept['fits']), replayed=len(pairs), layouts=layouts, never_ended=endless,
                  longest_series_of_passing_fits=[{k: b[k] for k in ('seed', 'layout', 'index', 'degree', 'outlines', 'seconds')} for b in ten],
                  longest_seconds=max((b['seconds'] or 0 for _, b in pairs), default=None))
    write_json(out/'series_cap.json', result, indent=1)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'collect'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--sources', type=Path, nargs='+', default=[])
    parser.add_argument('--also', nargs='*', default=[], help='seed:layout:start of further fits that never ended')
    parser.add_argument('--cap', type=int, default=CAPS[-1])
    parser.add_argument('--workers', type=int, default=1)
    a = parser.parse_args()
    if a.action == 'run':
        sys.exit(0 if run(a.out, a.sources, a.also, a.cap, a.workers) else 3)
    print(json.dumps(collect(a.out), indent=1))


if __name__ == '__main__':
    main()
