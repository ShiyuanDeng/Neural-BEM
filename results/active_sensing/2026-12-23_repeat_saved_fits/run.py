"""Repeat saved development fits on the present code: five long ones, and per layout four ordinary fits and four
that ended as a numerical failure.

The last kind matters for the check of errors kept inside a stage: their tracebacks must all read as numerical, or the
fit would be parked. Then compare bit for bit with compare.py of 2026-12-23_try_the_series_budget.

    PYTHONPATH=solvers:. python results/active_sensing/2026-12-23_repeat_saved_fits/run.py [<out folder>] [<code folder>]
"""
import json
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT, CODE = (Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE), (Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT)
sys.path[:0] = [str(CODE/'solvers'), str(CODE)]
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L


# The three slow fits and the two good ones with one very long trial outline, run before on a01453d8a.
FIVE = ((1, 'many', 1), (2, 'many', 173), (6, 'few', 0), (3, 'few', 45), (11, 'middle', 43))


def chosen():
    yield from FIVE
    listed = json.loads((ROOT/'results/active_sensing/2026-12-23_add_up_the_series_terms/fits.json').read_text())['fits']
    for layout in ('few', 'middle', 'many'):
        for failed in (False, True):
            some = sorted((s, l, i) for s, l, i, first in listed
                          if l == layout and first and 1 < (first['seconds'] or 0) < 12 and (first['outcome'] == 'NUMERICAL_FAILURE') == failed)
            yield from [some[k*len(some)//4] for k in range(4)] if len(some) >= 4 else some


def one(fit):
    seed, layout, index = fit
    try:
        r = L.fit_task((str(OUT/'cases'/f'seed{seed:04d}_{layout}'), (seed, layout), index))
    except Exception:
        return [*fit, 'raised', traceback.format_exc()[-1500:]]
    return [*fit, r['outcome'], C.end_kind(r), r['series_terms'], r['met_budget'], r['work'].get('failed_solves'), L.work_of(r)['unknown_work'], round(r['seconds'], 1)]


if __name__ == '__main__':
    with ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, chosen()))
    (OUT/'fits.json').write_text(json.dumps(dict(columns=['seed', 'layout', 'start', 'outcome', 'end', 'series terms', 'met budget', 'failed solves', 'unknown work', 'seconds'], fits=rows), indent=1))
    for row in rows:
        print(*row)
