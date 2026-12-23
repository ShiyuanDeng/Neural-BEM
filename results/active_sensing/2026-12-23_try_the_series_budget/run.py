"""Five development fits under the built budget: the three slow ones and two good ones with one very long trial outline.

    PYTHONPATH=solvers:. python results/active_sensing/2026-12-23_try_the_series_budget/run.py
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'solvers'), str(ROOT)]
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import checks as C

FITS = ((1, 'many', 1), (2, 'many', 173), (6, 'few', 0), (3, 'few', 45), (11, 'middle', 43))
HERE = Path(__file__).resolve().parent


def one(fit):
    seed, layout, index = fit
    r = L.fit_task((str(HERE/'cases'/f'seed{seed:04d}_{layout}'), (seed, layout), index))
    keys = ('seconds', 'series_terms', 'met_budget', 'valid', 'problem', 'outcome', 'stop', 'misfit', 'misfit_fine', 'area', 'count', 'state')
    return dict(seed=seed, layout=layout, index=index, kind=C.end_kind(r), passes=C.passes(r), **{k: r.get(k) for k in keys},
                stages=[[s['stage'], s['stop'], s['accepted']] for s in r.get('stages', [])])


if __name__ == '__main__':
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(one, FITS))
    (HERE/'five_fits.json').write_text(json.dumps(dict(settings=L.SETTINGS.described(), fits=rows), indent=1))
    for r in rows:
        print(r['seed'], r['layout'], r['index'], f"{r['seconds']:.0f} s", r['series_terms'], r['met_budget'], r['kind'], 'valid', r['valid'], 'M', r['misfit'])
