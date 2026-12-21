"""Readings of setting D's saved records that tabulate.py does not print. No solver, no fit.

1. Cost of each batch: elapsed time in the two logs, the tasks' wall and CPU time, solves, busy cores,
   and the draw-0 projection against the measured time of draws 1 to 5.
2. Refusals by method and reason, results without a finite misfit, and fits that ended worse than
   the unchanged start circle.
3. What the fits found, as a description only: the size and the place of each fitted curve against
   the truth's, and whether the fitted size follows the body's growth. It reads the truth, so it is a
   reading for results.md and decides no rule.

Run from the repository root:
    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/\
02_test_the_single_fixed_pair_control_on_the_project_solver/read_fits_and_cost.py
"""
import json
import re
from collections import Counter

import numpy as np

from experiments.fit_space_time_shapes import methods as M
from experiments.fit_space_time_shapes import run_setting as R
from experiments.fit_space_time_shapes import scene as S
from experiments.fit_space_time_shapes.toy_slider import evalc, tnodes

RUN_DATE, SETTING, NOISE, WORKERS = '2026-12-21', 'D', 0.05, 16
BATCHES = (('draw 0', 'run_draw_0.log', [0]), ('draws 1 to 5', 'run_draws_1_to_5.log', [1, 2, 3, 4, 5]))


def size_and_place(z):
    """Radius of the circle with the polygon's area, and the polygon's centre of area."""
    x, y = z.real, z.imag
    cross = x*np.roll(y, -1) - np.roll(x, -1)*y
    area = 0.5*cross.sum()
    centre = complex(((x+np.roll(x, -1))*cross).sum(), ((y+np.roll(y, -1))*cross).sum())/(6*area)
    return np.sqrt(abs(area)/np.pi), centre


def main():
    base = R.folder(RUN_DATE, SETTING, NOISE)
    summary = json.loads((base/'summary.json').read_text())
    draws = [d['draw'] for d in summary['draws']]
    names, _ = R.task_names(SETTING)
    records = {n: R.read_draw(RUN_DATE, SETTING, NOISE, n) for n in draws}
    print(f'setting {SETTING}, noise {NOISE:g}, draws {draws}')

    print('\n1. cost of each batch')
    totals = []
    for label, log, batch in BATCHES:
        batch = [n for n in batch if n in draws]
        found = re.findall(r'(\d+) tasks in (\d+) s on (\d+) workers', (base/log).read_text()) if (base/log).exists() else []
        got = [records[n][name] for n in batch for name in names if records[n][name] is not None]
        if not found or not got:
            print(f'   {label}: not finished'); continue
        elapsed = float(found[-1][1])
        wall, cpu = sum(g['seconds'] for g in got), sum(g['cpu_seconds'] for g in got)
        solves = sum(g['counts']['solves'] for g in got)
        totals.append((elapsed, wall, cpu, solves))
        ends = sorted(g['finished'] for g in got)
        print(f'   {label}: {len(got)} records, elapsed {elapsed:.0f} s ({elapsed/3600:.2f} h), last record at {ends[-1]}; '
              f'task wall {wall/3600:.4f} h, CPU {cpu/3600:.4f} h; {solves} solves; per solve {wall/solves:.4f} s wall, '
              f'{cpu/solves:.4f} s CPU; busy cores (CPU time over elapsed time) {cpu/elapsed:.2f}')
        per_draw = [sum(records[n][name]['counts']['solves'] for name in names if records[n][name] is not None) for n in batch]
        rate = [sum(records[n][name]['seconds'] for name in names if records[n][name] is not None)/s for n, s in zip(batch, per_draw)]
        print(f'      solves by draw: {per_draw}; task wall seconds per solve by draw: ' + ', '.join(f'{r:.3f}' for r in rate))
    if len(totals) == 2:
        elapsed, wall, cpu, solves = map(sum, zip(*totals))
        print(f'   all: elapsed {elapsed:.0f} s ({elapsed/3600:.2f} h); task wall {wall/3600:.4f} h, CPU {cpu/3600:.4f} h; '
              f'{solves} solves; per solve {wall/solves:.4f} s wall, {cpu/solves:.4f} s CPU')
        print('   task wall seconds per solve by kind of task, draw 0 against draws 1 to 5 (same 16 workers):')
        for kind in ('static', 'alone', 'sweep', 'penalty', 'table'):
            cells = []
            for batch in ([0], [n for n in draws if n != 0]):
                got = [records[n][name] for n in batch for name in names
                       if name.split('_')[0] == kind and records[n][name] is not None]
                sec, sol = sum(g['seconds'] for g in got), sum(g['counts']['solves'] for g in got)
                cells.append((sec/sol, sol))
            print(f'      {kind}: {cells[0][0]:.3f} s ({cells[0][1]} solves) against {cells[1][0]:.3f} s ({cells[1][1]} solves): '
                  f'{cells[1][0]/cells[0][0]:.2f} times')
        projected = R.project_seconds(RUN_DATE, SETTING, NOISE, 0, 5, WORKERS)['elapsed_seconds']
        actual = totals[1][0]
        print(f'   projection for draws 1 to 5 from draw 0: {projected:.0f} s; measured {actual:.0f} s: {100*(actual/projected-1):+.2f}% '
              f'against the projection; against the measured time the projection was {100*(1-projected/actual):+.2f}% low')

    print('\n2. refusals, unusable results, fits that ended worse than the start circle')
    statuses = Counter('missing' if records[n][name] is None else records[n][name]['status'] for n in draws for name in names)
    print(f'   records by status: {dict(statuses)}')
    by_method, by_reason, by_task, by_record = Counter(), Counter(), Counter(), {}
    for n in draws:
        for name in names:
            record = records[n][name]
            if record is None:
                continue
            for reason, count in record['counts']['refused'].items():
                reason = re.sub(r' \(rho/d=[0-9.]+\)', '', reason)      # one reason, whatever the ratio it names
                reason = reason.replace(' Reverse the continuous parameterization before discretizing.', '')
                by_method[name.split('_')[0]] += count; by_reason[reason] += count; by_task[name] += count
                by_record.setdefault((n, name), Counter())[reason] += count
    print(f'   refused evaluations: {sum(by_reason.values())}; by method: {dict(by_method)}')
    print('   by reason (the Graf reasons name a ratio rho/d from 0.967 to 1, dropped here):')
    for reason, count in by_reason.most_common():
        print(f'      {count}: {reason}')
    print(f'   by task (all draws): {dict(sorted(by_task.items()))}')
    print(f'   records with a refusal: {len(by_record)} of {sum(statuses.values())}; by draw: '
          + ', '.join(f"draw {n}: {sum(1 for key in by_record if key[0] == n)}" for n in draws))
    most = {name: max(records[n][name]['counts']['solves'] for n in draws if records[n][name] is not None) for name in names}
    short = [f"draw {n} {name}: {records[n][name]['counts']['solves']} solves of {most[name]}, score {records[n][name]['mean_error']:.4f}, "
             f"misfit/noise {records[n][name]['misfit']:.0f}, refusals {dict(by_record.get((n, name), {}))}"
             for n in draws for name in names
             if records[n][name] is not None and name.split('_')[0] in ('alone', 'sweep')
             and records[n][name]['counts']['solves'] < 0.5*most[name]]
    print('   frame-wise fits that ran fewer than half the solves of the same task in another draw:')
    for line in short or ['none']:
        print(f'      {line}')
    unfit = [f"draw {n} {name}: misfit {records[n][name]['misfit']}, error {records[n][name]['mean_error']:.4f}"
             for n in draws for name in names
             if records[n][name] is not None and records[n][name]['status'] == 'ok' and not np.isfinite(records[n][name]['misfit'])]
    print(f"   results that ran without a finite misfit: {unfit or 'none'}")

    setting = S.SETTINGS[SETTING]()
    dense = [setting.truth(frame).values(2048) for frame in setting.frames]
    truth = [size_and_place(z) for z in dense]
    true_size = np.array([t[0] for t in truth])
    start = M.circle_x(setting.start_radius)
    start_score = float(np.mean([M.bdry_err(start, z) for z in dense]))
    fixed = summary['fixed_settings']
    by_draw = {d['draw']: d for d in summary['draws']}

    def chosen(n):
        d = by_draw[n]
        def table(key, basis):
            return None if d[key]['chosen'] is None else f"table_{basis}_nt{d[key]['chosen']}"
        def tuned(method, keys):
            got = d[method]['tuned']
            return None if got is None else method + ''.join(f'_{k}{got[k]:g}' for k in keys)
        return {'Normal processing': 'static',
                'Each frame alone, fixed': 'alone_lam{:g}_nit{:g}'.format(*fixed['alone']),
                'Frame after frame, fixed': 'sweep_lam{:g}_nit{:g}'.format(*fixed['sweep']),
                'Change penalty, fixed': 'penalty_mu{:g}'.format(*fixed['penalty']),
                'Joint table, Legendre': table('table_leg', 'leg'),
                'Each frame alone, best against the truth': tuned('alone', ('lam', 'nit')),
                'Frame after frame, best against the truth': tuned('sweep', ('lam', 'nit')),
                'Change penalty, best against the truth': tuned('penalty', ('mu',)),
                'Joint table, cosines': table('table_cos', 'cos')}

    rows = list(chosen(draws[0]))
    print(f'   the unchanged start circle scores {start_score:.4f}. Draws in which a row ended above it:')
    for label in rows:
        above = [n for n in draws if chosen(n)[label] is not None and R.usable(records[n][chosen(n)[label]])
                 and records[n][chosen(n)[label]]['mean_error'] > start_score]
        print(f'      {label}: {len(above)} of {len(draws)} {above if above else ""}')

    print('\n3. what the fits found (a description; every length in units of the body radius a)')
    print(f'   the truth: size (radius of the circle of equal area) {true_size.min():.3f} to {true_size.max():.3f} over the window; '
          f'its centre of area moves by {abs(truth[-1][1]-truth[0][1]):.3f}')
    start_size, start_centre = size_and_place(evalc(start, M.K, tnodes(256))[0])
    print(f'   the start circle, unchanged: size error (rms over frames) {np.sqrt(np.mean((start_size-true_size)**2)):.3f}; '
          f'centre distance (mean over frames) {np.mean([abs(start_centre-t[1]) for t in truth]):.3f}; growth followed 0.00')
    print('   size error: rms over the frames of fitted size minus true size. Centre distance: mean over the frames.')
    print('   growth followed: slope of the fitted size against the true size over the 24 frames (1 = follows, 0 = no change).')
    print('   Each value: mean over the draws (lowest to highest draw).\n')
    print('| Row | Size error | Centre distance | Growth followed | E1 score | Draws |')
    print('|---|---|---|---|---|---|')

    def spread(values, digits=3):
        return f'{np.mean(values):.{digits}f} ({min(values):.{digits}f} to {max(values):.{digits}f})'

    for label in rows:
        sizes, centres, slopes, scores = [], [], [], []
        for n in draws:
            name = chosen(n)[label]
            record = None if name is None else records[n][name]
            if not R.usable(record):
                continue
            found = [size_and_place(evalc(np.array(x), M.K, tnodes(256))[0]) for x in record['X']]
            size = np.array([f[0] for f in found])
            sizes.append(np.sqrt(np.mean((size-true_size)**2)))
            centres.append(np.mean([abs(f[1]-t[1]) for f, t in zip(found, truth)]))
            slopes.append(np.polyfit(true_size, size, 1)[0])
            scores.append(record['mean_error'])
        if scores:
            print(f'| {label} | {spread(sizes)} | {spread(centres)} | {spread(slopes, 2)} | {spread(scores)} | {len(scores)} of {len(draws)} |')
        else:
            print(f'| {label} | none | none | none | none | 0 of {len(draws)} |')


if __name__ == '__main__':
    main()
