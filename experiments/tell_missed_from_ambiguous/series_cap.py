"""How long the log series of a fit gets: the evidence for a bound on it (plan 02, "A bound on one fit"). Development seeds only.

The log series of one trial outline needs more terms the nearer the outline comes to touching itself, without an upper
length. This module runs development fits again from the same starts, with a hook on the series that notes, for each
fit, its longest series, the terms of all its series added up, and when each first passed certain sizes.

``line_fit.SeriesBudget`` is the budget the plan's fits use; the hook here is the reference it is tested against.

Two bounds can act on a replay, and one that a fit never meets leaves it the same fit:

- ``--cap``: the solver's own cap on one series.
- ``--budget``: a limit on the terms of all series of a fit. The hook hands the solver's series routine what is left of
  the budget as its ``max_degree``, so the fit ends by the solver's own cap error, with its last accepted state.

The hook is in place only while the solver's fit runs: the default start, the final misfit and the check at twice the
resolution neither count nor stop. The terms of a series are those of its final degree; when the solver corrects its interval
it computes the series a second time, which is not added.

- ``run`` replays every fit found in the source folders, each (seed, layout, start) once, or with ``--fits-from`` the
  list of an earlier replay: first the fits that passed, the slowest first, then those that never ended, then the others.
- ``collect`` compares each replay with its first record and counts, by layout, what each bound would touch.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.series_cap run --out <folder> --fits-from <folder> --budget 8000000 --workers 16
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.series_cap collect --out <folder>

The starts to run are listed in ``fits.json`` by the first ``run``. Seeds from 100 on are refused.
"""
import argparse
import json
import re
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
from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402
from . import many_starts as MS  # noqa: E402
from .line_data import make_case  # noqa: E402
from .pool import finish, run_part, write_json  # noqa: E402

CAPS = tuple(2**n for n in range(12, 20))             # lengths of one series
SUMS = tuple(n*10**6 for n in (1, 2, 4, 8))          # terms of all series of a fit
KEPT = ('misfit', 'misfit_fine', 'valid', 'problem', 'area', 'state', 'outcome')
log_modulus = a1_geometry.log_modulus            # the solver's own, called by the hook
solver_fit = X.fit


class Series:
    """The series of one fit: the longest, all terms together, the outlines built, and when each size was first passed.

    ``passed`` holds [seconds, outlines] by length of one series, ``sums`` by the terms of all. A series that the
    budget refuses is not added to the terms, but the sizes up to the budget count as passed at that outline.
    """

    def __init__(self, budget=None):
        self.budget, self.started = budget, perf_counter()
        self.degree, self.terms, self.outlines, self.passed, self.sums = 0, 0, 0, {}, {}

    def note(self, degree, terms):
        now = [perf_counter()-self.started, self.outlines]
        for sizes, value, seen in ((CAPS, degree, self.passed), (SUMS, terms, self.sums)):
            seen.update({size: now for size in sizes if value > size and size not in seen})

    def __call__(self, ww, band, tolerance=1e-16, max_degree=None, workers=1):
        self.outlines += 1
        left = None if self.budget is None else self.budget-self.terms
        limit = min((n for n in (left, max_degree) if n is not None), default=None)
        try:
            result = log_modulus(ww, band, tolerance, limit, workers)
        except ValueError as exc:
            if limit is not None and limit == left and 'Chebyshev terms' in str(exc):
                self.note(0, self.budget+1)
            raise
        self.degree, self.terms = max(self.degree, result[1]['degree']), self.terms+result[1]['degree']
        self.note(self.degree, self.terms)
        return result


@lru_cache(maxsize=4)
def data_of(seed, layout):
    return make_case(seed, S.LAYOUTS[layout])


def replay(task):
    folder, seed, layout, index, cap, budget = task
    case, name, hooks = data_of(seed, layout), f'seed{seed:04d}_{layout}_{index:04d}', []

    def hooked_fit(*arguments, **options):
        hooks.append(Series(budget))
        a1_geometry.log_modulus = hooks[-1]
        try:
            return solver_fit(*arguments, **options)
        finally:
            a1_geometry.log_modulus = log_modulus

    X.fit = hooked_fit
    try:
        record = MS.fit_start(dict(folder=folder, name='full_'+name, index=index, seed=seed, traces=case.traces,
                                   data=case.data, eta=case.eta, settings=asdict(replace(L.SETTINGS, log_degree_cap=cap, series_budget=None))))
    finally:
        X.fit = solver_fit
    hook = hooks[0] if hooks else Series(budget)              # no fit if the start itself raised
    line = dict({k: record.get(k) for k in KEPT}, layout=layout, seed=seed, index=index, passes=C.passes(record), kind=C.end_kind(record), degree=hook.degree,
                terms=hook.terms, outlines=hook.outlines, series_passed=hook.passed, terms_passed=hook.sums, met_the_bound=record.get('cap_hits', 0) > 0,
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


def in_order(found):
    """The fits that passed, the slowest first; then those that never ended; then the others."""
    group = lambda first: 1 if first is None else 0 if first['passes'] else 2
    return sorted(found, key=lambda k: (group(found[k]), -((found[k] or {}).get('seconds') or 0.), k))


def run(out, found, cap, budget, workers):
    """``found`` gives the starts and their first records; it is read only if the folder has no list yet."""
    out.mkdir(parents=True, exist_ok=True)
    (out/'fits').mkdir(exist_ok=True)
    listed = out/'fits.json'
    if not listed.exists():
        fits = found()
        if any(seed >= L.FIRST_TEST_SEED for seed, _, _ in fits):
            raise ValueError('Development seeds only.')
        write_json(listed, dict(cap=cap, budget=budget, fits=[[*k, fits[k]] for k in in_order(fits)]))
    kept = json.loads(listed.read_text())
    if (kept['cap'], kept['budget']) != (cap, budget):
        raise ValueError(f'{out} holds a replay with other bounds.')
    tasks = {(s, l, i): (str(out/'fits'), s, l, i, cap, budget) for s, l, i, _ in kept['fits']
             if not (out/'fits'/f'seed{s:04d}_{l}_{i:04d}.json').exists()}
    return run_part(replay, lambda name, record: tasks if name is None else {}, workers, out, 'replay', lambda n: f'seed {n[0]} {n[1]} start {n[2]}')


def side(pairs):
    """What the bounds would touch among some fits, given as (first record, replay)."""
    again = [b for _, b in pairs]
    same = lambda a, b: all(json.dumps(a[k]) == json.dumps(b[k]) for k in ('state', 'misfit', 'misfit_fine'))         # as text, so nan equals nan
    top = lambda key: [int(v) for v in np.percentile([b[key] for b in again], (50, 90, 99, 100))] if again else None
    return dict(fits=len(pairs), longest_series_50_90_99_100=top('degree'), terms_50_90_99_100=top('terms'),
                series_above={n: sum(b['degree'] > n for b in again) for n in CAPS}, terms_above={n: sum(str(n) in b['terms_passed'] for b in again) for n in SUMS},
                met_the_bound=sum(b['met_the_bound'] for b in again), pass_now=sum(b['passes'] for b in again),
                other_end_without_meeting_it=sum(not b['met_the_bound'] and not same(a, b) for a, b in pairs))


def collect(out):
    kept, pairs = json.loads((out/'fits.json').read_text()), []
    for seed, layout, index, first in kept['fits']:
        path = out/'fits'/f'seed{seed:04d}_{layout}_{index:04d}.json'
        if path.exists():
            pairs.append((first, json.loads(path.read_text())))
    passing, others = ([(a, b) for a, b in pairs if a and bool(a['passes']) == wanted] for wanted in (True, False))
    of = lambda some, layout: side([(a, b) for a, b in some if b['layout'] == layout])
    short = lambda b: {k: b[k] for k in ('seed', 'layout', 'index', 'kind', 'degree', 'terms', 'outlines', 'met_the_bound', 'terms_passed', 'seconds', 'stages')}
    longest = {key: [short(b) for _, b in sorted(passing, key=lambda p: -p[1][key])[:10]] for key in ('degree', 'terms', 'seconds')}
    result = dict(cap=kept['cap'], budget=kept['budget'], fits=len(kept['fits']), replayed=len(pairs),
                  passing_left=sum(bool(f[3] and f[3]['passes']) for f in kept['fits'])-len(passing),
                  layouts={layout: dict(passing=of(passing, layout), others=of(others, layout)) for layout in ('few', 'middle', 'many')},
                  never_ended=[short(b) for a, b in pairs if a is None], passing_fits_with_the_largest=longest,
                  longest_seconds=max((b['seconds'] or 0 for _, b in pairs), default=None))
    write_json(out/'series_cap.json', result, indent=1)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'collect'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--sources', type=Path, nargs='+', default=[])
    parser.add_argument('--also', nargs='*', default=[], help='seed:layout:start of further fits that never ended')
    parser.add_argument('--fits-from', type=Path, help='the folder of an earlier replay, in place of --sources and --also')
    parser.add_argument('--cap', type=int, help='on one series')
    parser.add_argument('--budget', type=int, help='on the terms of all series of a fit')
    parser.add_argument('--workers', type=int, default=1)
    a = parser.parse_args()

    def found():
        if a.fits_from:
            return {(s, l, i): first for s, l, i, first in json.loads((a.fits_from/'fits.json').read_text())['fits']}
        return {**find(a.sources), **{(int(seed), layout, int(index)): None for seed, layout, index in (x.split(':') for x in a.also)}}

    if a.action == 'run':
        finish(lambda: run(a.out, found, a.cap, a.budget, a.workers))
    print(json.dumps(collect(a.out), indent=1))


if __name__ == '__main__':
    main()
