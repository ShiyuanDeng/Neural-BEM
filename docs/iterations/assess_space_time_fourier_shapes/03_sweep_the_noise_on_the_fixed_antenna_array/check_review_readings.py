"""Readings that Codex's results review of activity 03 names, repeated from the saved records. No solver, no fit.

1. The records of each level: how many, how many are judged tasks, which launcher wrote them; and per draw
   of 30% how many candidates of "each frame alone" and of "frame after frame" have a record.
2. "Each frame alone" at 30%, four steps: the fixed damping against the lowest damping, in every draw that has both.
3. "Each frame alone" at its fixed setting, draw by draw, 30% against 100%.
4. The Legendre table at 30%: 2 against 3 time terms by the misfit, and 3 terms against the fixed change penalty.
5. The table by the rule (2 terms): against its projected start, the smallest difference to the penalty, the
   span of the 2-term misfits, and its two sides.
6. Wall and CPU seconds of the chosen table.
7. When the records ended against 13:45 UTC, and the solves of the 16-worker run of draw 0 at 30%.

Run from the repository root:
    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/\
03_sweep_the_noise_on_the_fixed_antenna_array/check_review_readings.py
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np

from experiments.fit_space_time_shapes import run_judged as J

ROOT = Path('results/bem/space_time_shapes/2026-12-21/setting_A')
LEVELS = ((0.3, 'noise_0.3'), (0.6, 'noise_0.6'), (1.0, 'noise_1'))
DRAWS = range(6)
LIMIT = '2026-12-21T13:45:00Z'
SMOKE_SECONDS = 671                                   # run_draw_0.log: the wall time of the 16-worker run of draw 0


def records(folder):
    return {(int(path.parent.name.split('_')[1]), path.stem): json.loads(path.read_text())
            for path in sorted((ROOT/folder).glob('draw_*/*.json'))}


def mean(values):
    return float(np.mean(values))


def main():
    levels = {noise: records(folder) for noise, folder in LEVELS}

    print('1. records of each level')
    print('| Noise | Records | All ok | Judged tasks | No launcher field (the driver) | run_judged.py | Also the resolver | Launcher sha256 |')
    print('|---|---|---|---|---|---|---|---|')
    judged_total = 0
    for noise, got in levels.items():
        judged = set(J.judged_names('A', noise)[0])
        count = sum(name in judged for _, name in got)
        judged_total += count
        shas = Counter(r['launcher']['sha256'][:12] for r in got.values() if 'launcher' in r)
        print(f"| {noise:.0%} | {len(got)} | {all(r['status'] == 'ok' for r in got.values())} | {count} | "
              f"{sum('launcher' not in r for r in got.values())} | {sum('launcher' in r for r in got.values())} | "
              f"{sum('resolver' in r for r in got.values())} | {dict(shas)} |")
    print(f'   judged records in all: {judged_total}; records in all: {sum(len(got) for got in levels.values())}')
    refused = {f'{noise:g} draw {draw} {name}': r['counts']['refused'] for noise, got in levels.items()
               for (draw, name), r in got.items() if r['counts']['refused']}
    print(f'   records with a refused evaluation: {refused}')
    print('\n   30%, records by draw: all, beside the judged tasks, candidates of "each frame alone", of "frame after frame"')
    judged = set(J.judged_names('A', 0.3)[0])
    for draw in DRAWS:
        names = [name for d, name in levels[0.3] if d == draw]
        print(f"   draw {draw}: {len(names)} records, {sum(n not in judged for n in names)} beside, "
              f"{sum(n.startswith('alone_') for n in names)} of 8 alone, {sum(n.startswith('sweep_') for n in names)} of 8 sweep")
    print(f"   beside the judged tasks in draws 1 to 5: {sum(name not in judged for d, name in levels[0.3] if d > 0)}")

    print('\n2. 30%, "each frame alone" with four steps: the fixed damping 1 against damping 0.01')
    for draw in DRAWS:
        fixed, low = levels[0.3].get((draw, 'alone_lam1_nit4')), levels[0.3].get((draw, 'alone_lam0.01_nit4'))
        if fixed and low:
            print(f"   draw {draw}: damping 1 {fixed['mean_error']:.4f}, damping 0.01 {low['mean_error']:.4f}")
    for draw in DRAWS:
        grid = {name: r['mean_error'] for (d, name), r in levels[0.3].items() if d == draw and name.startswith('alone_')}
        if len(grid) == 8:
            best = min(grid, key=grid.get)
            print(f'   draw {draw}, all eight candidates: lowest {grid[best]:.4f} at {best}, highest {max(grid.values()):.4f}')

    print('\n3. "each frame alone" at its fixed setting (damping 1, four steps), by draw')
    alone = {noise: [got[(draw, 'alone_lam1_nit4')]['mean_error'] for draw in DRAWS] for noise, got in levels.items()}
    for noise, values in alone.items():
        print(f"   {noise:.0%}: mean {mean(values):.5f}; by draw {', '.join(f'{v:.4f}' for v in values)}")
    rises = sum(b > a for a, b in zip(alone[0.3], alone[1.0]))
    print(f'   100% above 30% in {rises} of 6 draws; the mean rises by {mean(alone[1.0])-mean(alone[0.3]):.5f} '
          f'({mean(alone[1.0])/mean(alone[0.3]):.3f} times)')

    print('\n4. 30%, the Legendre table: 2 against 3 time terms, and 3 terms against the fixed change penalty')
    got = levels[0.3]
    print('| Draw | Misfit over noise, 2 terms | 3 terms | Error, 2 terms | 3 terms | 4 terms | 5 terms | Change penalty | Lowest count |')
    print('|---|---|---|---|---|---|---|---|---|')
    for draw in DRAWS:
        t = {n: got[(draw, f'table_leg_nt{n}')] for n in (2, 3, 4, 5)}
        lowest = min(t, key=lambda n: t[n]['mean_error'])
        print(f"| {draw} | {t[2]['misfit']:.4f} | {t[3]['misfit']:.4f} | " + ' | '.join(f"{t[n]['mean_error']:.4f}" for n in t)
              + f" | {got[(draw, 'penalty_mu10000')]['mean_error']:.4f} | {lowest} |")
    three = [got[(draw, 'table_leg_nt3')] for draw in DRAWS]
    two = [got[(draw, 'table_leg_nt2')] for draw in DRAWS]
    penalty = [got[(draw, 'penalty_mu10000')] for draw in DRAWS]
    print(f"   3 terms lowers the misfit against 2 terms in {sum(a['misfit'] < b['misfit'] for a, b in zip(three, two))} of 6 draws")
    print(f"   3 terms: mean {mean([r['mean_error'] for r in three]):.6f}; change penalty: {mean([r['mean_error'] for r in penalty]):.6f}; "
          f"3 terms lower in {sum(a['mean_error'] < b['mean_error'] for a, b in zip(three, penalty))} of 6 draws")
    print(f"   without the sampling floor: 3 terms {mean([np.mean(r['error_without_floor']) for r in three]):.6f}, "
          f"change penalty {mean([np.mean(r['error_without_floor']) for r in penalty]):.6f}")
    print('   100%, draws with 3 terms: ' + ', '.join(
        f"draw {d} 2 terms {levels[1.0][(d, 'table_leg_nt2')]['mean_error']:.4f}, 3 terms {levels[1.0][(d, 'table_leg_nt3')]['mean_error']:.4f}"
        for d in DRAWS if (d, 'table_leg_nt3') in levels[1.0]))
    print(f"   60%, records of 3 or more terms: {sum(name in ('table_leg_nt3', 'table_leg_nt4', 'table_leg_nt5') for _, name in levels[0.6])}")

    print('\n5. the table by the rule (2 terms in every draw)')
    print('| Noise | Table mean | Change penalty mean | Ratio | Table lower than the penalty in | Smallest table minus penalty | '
          'Start below the table in | 2-term misfit, lowest to highest | Facing side | Far side |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for noise, got in levels.items():
        table = [got[(draw, 'table_leg_nt2')] for draw in DRAWS]
        penalty = [got[(draw, 'penalty_mu10000')] for draw in DRAWS]
        gaps = [t['mean_error']-p['mean_error'] for t, p in zip(table, penalty)]
        closest = int(np.argmin(np.abs(gaps)))
        print(f"| {noise:.0%} | {mean([t['mean_error'] for t in table]):.6f} | {mean([p['mean_error'] for p in penalty]):.6f} | "
              f"{mean([t['mean_error'] for t in table])/mean([p['mean_error'] for p in penalty]):.3f} | "
              f"{sum(g < 0 for g in gaps)} of 6 | {gaps[closest]:+.6f} (draw {closest}) | "
              f"{sum(np.mean(t['start_error']) < t['mean_error'] for t in table)} of 6 | "
              f"{min(t['misfit'] for t in table):.5f} to {max(t['misfit'] for t in table):.5f} | "
              f"{mean([np.mean(t['facing']) for t in table]):.4f} | {mean([np.mean(t['far']) for t in table]):.4f} |")

    print('\n   facing and far side of every judged row, six-draw means (facing, far)')
    rows = (('Normal processing', 'static'), ('Each frame alone, fixed', 'alone_lam1_nit4'),
            ('Frame after frame, fixed', 'sweep_lam1_nit2'), ('Change penalty, fixed', 'penalty_mu10000'),
            ('Legendre table, 2 terms', 'table_leg_nt2'))
    print('| Noise | ' + ' | '.join(label for label, _ in rows) + ' |')
    print('|---|' + '---|'*len(rows))
    for noise, got in levels.items():
        cells = [f"{mean([np.mean(got[(d, name)]['facing']) for d in DRAWS]):.4f}, {mean([np.mean(got[(d, name)]['far']) for d in DRAWS]):.4f}"
                 for _, name in rows]
        print(f'| {noise:.0%} | ' + ' | '.join(cells) + ' |')

    print('\n   30%, the grids of draws 0 to 2: candidates with a record, the lowest and its setting')
    for draw in (0, 1, 2):
        for kind in ('alone', 'sweep'):
            grid = {name: r['mean_error'] for (d, name), r in levels[0.3].items() if d == draw and name.startswith(f'{kind}_')}
            best = min(grid, key=grid.get)
            print(f'   draw {draw} {kind}: {len(grid)} of 8; lowest {grid[best]:.4f} at {best}; highest {max(grid.values()):.4f}')

    print('\n6. the chosen table: task wall seconds and CPU seconds, means over the six draws')
    for noise, got in levels.items():
        table = [got[(draw, 'table_leg_nt2')] for draw in DRAWS]
        print(f"   {noise:.0%}: wall {mean([t['seconds'] for t in table]):.0f} s, CPU {mean([t['cpu_seconds'] for t in table]):.0f} s")

    print(f'\n7. records that ended after {LIMIT}, and the run of draw 0')
    late = sorted((r['finished'], f'{noise:g} draw {draw} {name}') for noise, got in levels.items()
                  for (draw, name), r in got.items() if r['finished'] > LIMIT)
    print(f"   {len(late)} records, by level {dict(Counter(text.split()[0] for _, text in late))}; the last: {late[-1][1]} at {late[-1][0]}")
    solves = sum(r['counts']['solves'] for (draw, _), r in levels[0.3].items() if draw == 0 and 'launcher' not in r)
    print(f"   draw 0 of 30%, the driver's 30 records: {solves} solves in {SMOKE_SECONDS} s of wall time, "
          f'{solves/SMOKE_SECONDS:.1f} solves a second with 16 workers, its tail included')


if __name__ == '__main__':
    main()
