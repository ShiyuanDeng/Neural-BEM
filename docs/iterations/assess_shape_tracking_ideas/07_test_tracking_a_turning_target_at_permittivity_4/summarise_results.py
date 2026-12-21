"""Tables of activity 07 for results.md, from the run's records. No solver, no fit.

Run from the repository root:
    python docs/iterations/assess_shape_tracking_ideas/07_test_tracking_a_turning_target_at_permittivity_4/summarise_results.py
"""
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/'results/bem/turning_target_c4/2026-12-20'
CASES = ('asymmetric', 'hook', 'c_shape')
ANGLES = (0, 5, 10, 25, 40, 85)
SHORT = {'held': 'H', 'corrected': 'C', 'miss': 'M', 'no usable state': 'no usable state', 'unavailable': 'unavailable'}


def read(path):
    return json.loads(path.read_text())


def pct(value):
    if value is None:
        return '–'
    return '0' if round(100*value, 3) == 0 else f'{100*value:.3g}'


def record(data_set, case, frame, arm, name='record.json'):
    path = RUN/data_set/'sequence'/case/str(frame)/arm/name
    return read(path) if path.is_file() else None


def first_within(r):
    """(work units, seconds) at the first accepted step within 5%, from the trace."""
    if not r or not r.get('trace'):
        return None, None
    row = next((x for x in read(RUN/r['trace'])['rows'] if x['area_error'] <= .05), None)
    return (None, None) if row is None else (row['work_units'], row['seconds'])


def stays_within(r):
    """(work units, seconds) of the first step from which every later step stays within 5%, from the trace."""
    if not r or not r.get('trace'):
        return None, None
    settled = None
    for row in reversed(read(RUN/r['trace'])['rows']):
        if row['area_error'] > .05:
            break
        settled = row
    return (None, None) if settled is None else (settled['work_units'], settled['seconds'])


def cell(r):
    if r is None:
        return 'not run'
    if r.get('frame0') == 'given':
        return '0 → 0 given'
    if r.get('frame0') == 'fitted':
        return f"fitted (cold fit) · {pct(r['area_error'])}"
    end = r.get('area_error')
    word = SHORT.get(r['reading'], r['reading'])
    return f"{pct(r.get('start_area_error'))} → {pct(end)} {word}" if end is not None or r.get('start_area_error') \
        else word


def readings(data_set):
    lines = []
    for case in CASES:
        lines += [f'\n**{case}, {"clean" if data_set == "clean" else "1% noise"}**\n',
                  '| Frame | Pose | Step | Last answer | Cold |', '|---:|---:|---:|---|---|']
        for f, angle in enumerate(ANGLES):
            step = '—' if f == 0 else f'{angle-ANGLES[f-1]}°'
            rerun = (RUN/data_set/'sequence'/case/str(f)/'previous'/'record_first_try.json').is_file()
            lines.append(f'| {f} | {angle}° | {step} | {cell(record(data_set, case, f, "previous"))}'
                         f'{" (rerun)" if rerun else ""} | {cell(record(data_set, case, f, "cold"))} |')
    return lines


def work(data_set):
    lines = ['| Case | Frame | Arm | Stop | Work units | First within 5% (work units) | Stays within 5% (work units) | '
             'Seconds (GPU alone) | First within 5% (s, GPU alone) | Stays within 5% (s, GPU alone) | Steps | Contrast | GPU |',
             '|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|']
    for case in CASES:
        for f in range(len(ANGLES)):
            for arm in ('previous', 'cold'):
                r = record(data_set, case, f, arm)
                if not r or r.get('frame0') or r.get('work_units') is None:
                    continue
                units, seconds = first_within(r)
                stay_units, stay_seconds = stays_within(r)
                alone = r.get('gpu_alone')
                gpu = 'archived' if r.get('archive') else ('alone' if alone else 'shared')
                if r.get('archive') and r.get('trace'):
                    gpu = 'archived; trace from the base check'
                show = alone or r.get('archive')
                lines.append(f"| {case} | {f} | {'last answer' if arm == 'previous' else 'cold'} | {r['outcome']} | "
                             f"{r['work_units']} | {units if units is not None else '–'} | "
                             f"{stay_units if stay_units is not None else '–'} | "
                             f"{round(r['seconds'], 1) if show else '–'} | "
                             f"{round(seconds, 2) if show and seconds is not None else '–'} | "
                             f"{round(stay_seconds, 2) if show and stay_seconds is not None else '–'} | {r.get('accepted_steps', '–')} | "
                             f"{r['contrast']:.4f} | {gpu} |")
    return lines


def reruns():
    decisions = read(RUN/'coordinator_decisions.json')
    lines = ['| Slot | First try (GPU shared) | Rerun (GPU alone) |', '|---|---|---|']
    for slot in decisions['reruns']['slots']:
        first, again = read(RUN/slot/'record_first_try.json'), read(RUN/slot/'record.json')

        def text(r):
            if r.get('outcome') == 'missing predecessor':
                return 'unavailable (no predecessor)'
            return (f"{pct(r.get('start_area_error'))} → {pct(r.get('area_error'))} "
                    f"{SHORT.get(r['reading'], r['reading'])}, {r['outcome']}, {r['work_units']} units, "
                    f"{'alone' if r.get('gpu_alone') else 'shared'}")
        lines.append(f'| {slot} | {text(first)} | {text(again)} |')
    return lines


def rate():
    """Seconds per work unit over fits that had the GPU alone."""
    values = []
    for path in RUN.glob('*/sequence/*/*/*/record.json'):
        r = read(path)
        if r.get('gpu_alone') and r.get('work_units'):
            values.append(r['seconds']/r['work_units'])
    return len(values), median(values), min(values), max(values)


def counts():
    tickets = sorted(RUN.glob('attempts/*.json'))
    fits = [read(p) for p in RUN.glob('*/sequence/*/*/*/record.json')]
    fits = [r for r in fits if r.get('attempt')]
    alone = sum(1 for r in fits if r.get('gpu_alone'))
    return len(tickets), len(fits), alone


if __name__ == '__main__':
    for data_set in ('clean', 'd0'):
        print('\n'.join(readings(data_set)))
    for data_set in ('clean', 'd0'):
        print(f'\n### Work, {data_set}\n')
        print('\n'.join(work(data_set)))
    print('\n### Reruns\n')
    print('\n'.join(reruns()))
    n, mid, low, high = rate()
    print(f'\nSeconds per work unit, GPU alone: median {1000*mid:.2f} ms over {n} fits ({1000*low:.2f} to {1000*high:.2f})')
    print('attempts, live fit records, of them GPU alone:', counts())
