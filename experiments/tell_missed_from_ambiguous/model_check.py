"""DIAGNOSTIC THAT READS THE TRUTH: can the fit model reach the data? It feeds no label, rule or search.

For each seed, layout, band M (3, 4 or the project's ladder rule) and discrepancy stop (on, off), the
usual fit, warm-up and ladder included, runs from two starts that no real search could use:

- ``truth``: the truth itself. The stored curve holds a band-2 truth exactly and a stage never raises
  its own loss, so the whole-catalog stage alone would always end at or below the truth's M. A higher
  end therefore means an earlier stage walked away and the last one could not come back.
- ``circle``: the truth's centre, mean radius and permittivity as a plain circle. It asks whether the
  band can bend a well-placed circle to the data, which the truth start cannot show.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.model_check run --workers 14 --out <folder>
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.model_check table --out <folder>
"""
import argparse
import json
import os
import traceback
from itertools import product
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread, run_tasks

one_thread()

import numpy as np  # noqa: E402

from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402
from .line_data import make_case  # noqa: E402

SEEDS, LAYOUTS, BANDS, STOPS, STARTS = range(20), ('few', 'many'), (3, 4, None), ('on', 'off'), ('truth', 'circle')
LIMIT = 1.21                                             # M over N of the project's discrepancy stop


def band_name(band):
    return 'rule' if band is None else f'M{band}'


def shape_sizes(truth):
    """|c_-1|, |c_-2| and |c_2| relative to the mean radius |c_1|."""
    c = np.abs(truth.coefficients)
    return dict(ellipse=c[1]/c[3], minus_two=c[0]/c[3], plus_two=c[4]/c[3])


def fit_one(task):
    seed, layout, band, stop, kind, target = task
    record = dict(diagnostic_reads_truth=True, seed=seed, layout=layout, band=band_name(band), stop_rule=stop, start=kind)
    try:
        case = make_case(seed, S.LAYOUTS[layout])
        truth = case.truth
        start = truth if kind == 'truth' else S.State.circle(truth.coefficients[2], abs(truth.coefficients[3]),
                                                              truth.permittivity)
        settings = X.FitSettings(update_modes=band, noise_factor=1.1 if stop == 'on' else 0.)
        result = X.fit_line(case.traces, case.data, case.eta, start, settings=settings)
        record.update(result.record(), truth=truth.record(), truth_area=truth.area, shape=shape_sizes(truth),
                      truth_misfit=X.misfit(truth, case.traces, case.data, case.eta),
                      truth_misfit_fine=X.misfit(truth, case.traces, case.data, case.eta, fine=True))
    except Exception:
        record.update(problem='exception', traceback=traceback.format_exc())
    partial = Path(target).with_suffix('.partial')
    partial.write_text(json.dumps(record))
    os.replace(partial, target)


def run(folder, workers):
    folder.mkdir(parents=True, exist_ok=True)
    tasks = {}
    for seed, layout, band, stop, kind in product(SEEDS, LAYOUTS, BANDS, STOPS, STARTS):
        target = folder/f'seed{seed:02d}_{layout}_{band_name(band)}_stop_{stop}_{kind}.json'
        if not target.exists():
            tasks[target.name] = (seed, layout, band, stop, kind, str(target))
    run_tasks(fit_one, tasks, workers, log=print)


def table(folder):
    records = [json.loads(path.read_text()) for path in sorted(folder.glob('seed*.json'))]
    failed = [r for r in records if 'misfit' not in r]
    print(f'{len(records)} fits, {len(failed)} raised an exception')
    print('layout start  stop band | fits  M/N median  worst  above 1.21 | seconds median  mean  longest | outcomes')
    for layout, kind, stop, band in product(LAYOUTS, STARTS, STOPS, BANDS):
        rows = [r for r in records if 'misfit' in r and (r['layout'], r['start'], r['stop_rule'], r['band'])
                == (layout, kind, stop, band_name(band))]
        if not rows:
            continue
        ratio, seconds = np.array([r['misfit']/r['count'] for r in rows]), np.array([r['seconds'] for r in rows])
        outcomes = {o: sum(r['outcome'] == o for r in rows) for o in sorted({r['outcome'] for r in rows})}
        print(f'{layout:6} {kind:6} {stop:4} {band_name(band):4} | {len(rows):4} {np.median(ratio):11.2f} {ratio.max():6.2f} '
              f'{np.sum(~(ratio <= LIMIT)):7} | {np.median(seconds):10.1f} {seconds.mean():7.1f} {seconds.max():8.1f} | {outcomes}')
    print('\nlayout seed | truth M/N, fine | c_-1, c_-2, c_2 over radius | end M/N from the truth, then from the circle: '
          'stop on M3 M4 rule, stop off M3 M4 rule')
    cell = {(r['layout'], r['seed'], r['start'], r['stop_rule'], r['band']): r for r in records if 'misfit' in r}
    for layout, seed in product(LAYOUTS, SEEDS):
        ends = [[cell.get((layout, seed, kind, stop, band_name(band))) for stop in STOPS for band in BANDS] for kind in STARTS]
        known = next((r for row in ends for r in row if r), None)
        if known:
            text = ['  '.join('   -' if r is None else f"{r['misfit']/r['count']:4.2f}" for r in row) for row in ends]
            print(f"{layout:6} {seed:4} | {known['truth_misfit']/known['count']:.3f} {known['truth_misfit_fine']/known['count']:.3f} | "
                  + ' '.join(f'{v:.2f}' for v in known['shape'].values())+' | '+' || '.join(text))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'table'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1)
    a = parser.parse_args()
    if a.action == 'run':
        run(a.out, a.workers)
    table(a.out)


if __name__ == '__main__':
    main()
