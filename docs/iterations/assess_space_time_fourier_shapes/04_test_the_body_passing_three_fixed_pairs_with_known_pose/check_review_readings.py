"""Readings that Codex's results review of activity 04 names, repeated from the saved records. No solver, no fit.

1. The final records of both cases: how many, which launcher wrote them, and which ended after 13:45 UTC.
   A task's start is its end less its wall seconds.
2. The one-way error of the chosen two-cycle table on the body-fixed halves (the toy's measure, plan 04's
   question 3): the records' ``facing_one_way`` (upper half) and ``far_one_way`` (lower half).
3. The matched far and facing side of the chosen table, draw by draw, from the saved readings.
4. Task wall seconds and CPU seconds of row 1, the fixed change penalty and the chosen table.
5. The chosen term count, its misfit, and the table's projected start.

Run from the repository root:
    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/\
04_test_the_body_passing_three_fixed_pairs_with_known_pose/check_review_readings.py
"""
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from experiments.fit_space_time_shapes import compare_turns as C

RUN_DATE = '2026-12-21'
ROOT = Path('results/bem/space_time_shapes')/RUN_DATE
LIMIT = '2026-12-21T13:45:00Z'
TOY = dict(upper=(0.0169, 0.0147), lower=(0.0162, 0.0142))        # check_port_on_toy_output.txt, part 3, the two-cycle table


def started(record):
    end = datetime.strptime(record['finished'], '%Y-%m-%dT%H:%M:%SZ')
    return (end - timedelta(seconds=record['seconds'])).strftime('%H:%M:%S')


def mean(values):
    return float(np.mean(values))


def main():
    final = {(case, int(path.parent.name.split('_')[1]), path.stem): json.loads(path.read_text())
             for case, _ in C.CASES for path in sorted((ROOT/f'setting_{case}'/'noise_0.05').glob('draw_*/*.json'))
             if '.error_' not in path.name}
    errors = sorted(str(path.relative_to(ROOT)) for path in ROOT.glob('setting_C_turns*/noise_0.05/draw_*/*.error_*.json'))
    print('1. the final records of both cases')
    print(f"   {len(final)} records, all ok: {all(r['status'] == 'ok' for r in final.values())}; "
          f"refused evaluations in all: {sum(sum(r['counts']['refused'].values()) for r in final.values())}; "
          f'error records kept beside: {len(errors)}')
    launchers = Counter(f"{Path(r['launcher']['file']).name} {r['launcher']['sha256'][:12]}" for r in final.values())
    print(f'   launcher: {dict(launchers)}')
    for field in ('helper', 'resolver'):
        shas = Counter(r[field]['sha256'][:12] for r in final.values() if field in r)
        print(f'   also the {field}: {dict(shas)}')
    late = sorted((r['finished'], f'{case} draw {draw} {name}') for (case, draw, name), r in final.items() if r['finished'] > LIMIT)
    print(f'   ended after {LIMIT}: {len(late)} records; the last: {late[-1][1]} at {late[-1][0]}')
    begun = [(started(r), f'{case} draw {draw} {name}') for (case, draw, name), r in final.items()
             if started(r) > LIMIT[11:19]]
    print(f'   started after 13:45:00 (end less wall seconds): {sorted(begun)}')
    for key in (('C_turns0', 3, 'table_four_nt8'), ('C_turns0', 2, 'table_four_nt8'), ('C_turns0', 1, 'table_four_nt8')):
        r = final[key]
        print(f"   {key[0]} draw {key[1]} {key[2]}: started about {started(r)}, ended {r['finished'][11:19]}, "
              f"{r['seconds']:.0f} s, {r['counts']['solves']} solves")

    chosen = {case: C.read_case(RUN_DATE, case, C.SIX_DRAWS)['draws'] for case, _ in C.CASES}
    rows = {case: {key: [chosen[case][draw]['rows'][key] for draw in C.SIX_DRAWS] for key, _ in C.ROWS} for case, _ in C.CASES}

    print('\n2. one-way error from true points on the body-fixed halves, the chosen two-cycle table, six-draw means')
    print('| Half | Toy, no turn | Toy, one turn | Toy ratio | Project, no turn | Project, one turn | Project ratio | Project, turning lower in |')
    print('|---|---|---|---|---|---|---|---|')
    for half, field in (('Lower', 'far_one_way'), ('Upper', 'facing_one_way')):
        still = [float(np.mean(r[field])) for r in rows['C_turns0']['table']]
        turning = [float(np.mean(r[field])) for r in rows['C_turns1']['table']]
        toy = TOY[half.lower()]
        print(f"| {half} | {toy[0]:.4f} | {toy[1]:.4f} | {toy[0]/toy[1]:.2f} | {mean(still):.5f} | {mean(turning):.5f} | "
              f"{mean(still)/mean(turning):.2f} | {sum(t < s for s, t in zip(still, turning))} of 6 |")
    for key, label in (('static', 'rigid shape'), ('penalty', 'fixed change penalty')):
        for half, field in (('lower', 'far_one_way'), ('upper', 'facing_one_way')):
            still = mean([np.mean(r[field]) for r in rows['C_turns0'][key]])
            turning = mean([np.mean(r[field]) for r in rows['C_turns1'][key]])
            print(f'   {label}, {half} half: {still:.4f} without turning, {turning:.4f} with, ratio {still/turning:.2f}')

    print('\n3. the matched split of the chosen table, from compare_turns.json')
    saved = json.loads((ROOT/'compare_turns.json').read_text())['rule_6']['table']['matched']
    for side in ('far', 'facing'):
        got = saved[side]
        ratios = [s/t for s, t in zip(got['still'], got['turning'])]
        print(f"   {side}: means {got['still_mean']:.6f} and {got['turning_mean']:.6f}, ratio of the means {got['ratio']:.4f}, "
              f"turning lower in {got['turning_better_in']} of {got['of']}; {got['outcome']}")
        print(f"      unturned minus turned by draw: {', '.join(f'{d:+.5f}' for d in got['paired_differences'])}")
        print(f"      ratio by draw: {', '.join(f'{v:.2f}' for v in ratios)} (lowest {min(ratios):.2f}, highest {max(ratios):.2f})")

    print('\n4. task wall seconds and CPU seconds, means over the six draws')
    print('| Row | No turn, wall | No turn, CPU | One turn, wall | One turn, CPU |')
    print('|---|---|---|---|---|')
    for key, label in (('static', 'Rigid'), ('penalty', 'Fixed penalty'), ('table', 'Selected table alone')):
        cells = [f"{mean([r[field] for r in rows[case][key]]):,.0f}" for case, _ in C.CASES for field in ('seconds', 'cpu_seconds')]
        print(f'| {label} | ' + ' | '.join(cells) + ' |')
    for case, words in C.CASES:
        every = [sum(r['seconds'] for (c, d, name), r in final.items() if c == case and d == draw and name.startswith('table_'))
                 for draw in C.SIX_DRAWS]
        cpu = [sum(r['cpu_seconds'] for (c, d, name), r in final.items() if c == case and d == draw and name.startswith('table_'))
               for draw in C.SIX_DRAWS]
        print(f"   {words}: every count run, a draw: wall {min(every):,.0f} to {max(every):,.0f} s (mean {mean(every):,.0f}), "
              f"CPU {min(cpu):,.0f} to {max(cpu):,.0f} s (mean {mean(cpu):,.0f})")

    print('\n5. the chosen count, the misfit over noise at 6 terms, and the projected start')
    for case, words in C.CASES:
        counts = [chosen[case][draw]['choice']['chosen'] for draw in C.SIX_DRAWS]
        six = [final[(case, draw, 'table_four_nt6')]['misfit'] for draw in C.SIX_DRAWS]
        start = mean([np.mean(r['start_error']) for r in rows[case]['table']])
        table = mean([r['mean_error'] for r in rows[case]['table']])
        rigid = mean([r['mean_error'] for r in rows[case]['static']])
        print(f"   {words}: chosen {counts}; 6 terms {', '.join(f'{m:.5f}' for m in six)}; start {start:.6f}; "
              f'table {table:.6f}; rigid {rigid:.6f}')


if __name__ == '__main__':
    main()
