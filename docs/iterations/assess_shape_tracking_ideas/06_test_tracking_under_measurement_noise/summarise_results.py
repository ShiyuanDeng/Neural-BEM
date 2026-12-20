"""Tables for results.md of activity 06, read from the records. No solver, no fit.

    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/06_test_tracking_under_measurement_noise/summarise_results.py 0
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/'results/bem/turning_target_noise/2026-12-20'
CLEAN = ROOT/'results/bem/turning_target/2026-12-20'
ANGLES = (0, 5, 10, 25, 40)
LETTER = {'corrected': 'C', 'held': 'H', 'miss': 'M', 'no usable state': 'gap', 'unavailable': 'gap', 'given': 'given'}


def pct(v):
    return '—' if v is None else f'{100*v:.3f}'


def cell(r):
    if r is None:
        return 'not run'
    if r['reading'] == 'given':
        return '0 → 0 given'
    return f"{pct(r['start_area_error'])} → {pct(r.get('area_error'))} {LETTER[r['reading']]}"


def main(draw):
    for case in ('asymmetric', 'hook'):
        print(f'\n### {case}\n')
        print('| Frame | Pose | Previous fit, 1% noise | Previous fit, clean (03) | Cold, 1% noise | Cold, clean (03) |')
        print('|---:|---:|---|---|---|---|')
        for f, a in enumerate(ANGLES):
            row = []
            for arm in ('previous', 'cold'):
                p = RUN/f'd{draw}'/'sequence'/case/str(f)/arm/'record.json'
                c = CLEAN/'sequence'/case/str(f)/arm/'record.json'
                row += [cell(json.loads(p.read_text()) if p.is_file() else None),
                        cell(json.loads(c.read_text()) if c.is_file() else None)]
            print(f'| {f} | {a}° | ' + ' | '.join(row) + ' |')
        print('\n| Frame | Arm | Stop | Fit s | Contrast | Final residual / realised noise (min–max over 19 frequencies) |')
        print('|---:|---|---|---:|---:|---|')
        for f in range(len(ANGLES)):
            for arm in ('previous', 'cold'):
                p = RUN/f'd{draw}'/'sequence'/case/str(f)/arm/'record.json'
                if not p.is_file():
                    continue
                r = json.loads(p.read_text())
                if r['reading'] == 'given':
                    continue
                res = r.get('final_residual')
                ratio = '—'
                if res:
                    q = [x/y for x, y in zip(res['relative'], r['realized_noise_relative'])]
                    ratio = f'{min(q):.2f}–{max(q):.2f}'
                print(f"| {f} | {arm} | {r['outcome']} | {r['seconds']:.1f} | {r['contrast']:.4f} | {ratio} |")


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
