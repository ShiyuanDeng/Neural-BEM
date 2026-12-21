"""Timing check for activity 02's cost: what makes one solve of setting D slow?

No fit runs. One "solve" is what the run counted: one frame's forward solve and sensitivity at the three
wavenumbers. The check times it

1. at different curves, one process alone: the start circle, the truth's band-8 fit, and the curves that saved
   joint fits ended on (a draw without refusals and draws whose fits met the Graf order limit);
2. at the start circle with 1, 8, 13 and 16 processes at once, each on one thread as in the run.

Run from the repository root with the EMNerf python and PYTHONPATH=solvers:. ; the machine should be idle.
"""
import json
import multiprocessing as mp
import os
import sys
import time

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

from experiments.fit_space_time_shapes import methods as M
from experiments.fit_space_time_shapes import run_setting as R
from experiments.fit_space_time_shapes import scene as S
from experiments.fit_space_time_shapes.project_model import ProjectModel
from experiments.fit_space_time_shapes.toy_slider import arclength_fit, evalc

RUN_DATE, SETTING, NOISE = '2026-12-21', 'D', 0.05
FRAMES = (0, 8, 16, 23)                 # the frames timed for each curve
SAVED = ((0, 'table_leg_nt2'), (1, 'table_leg_nt3'), (2, 'table_leg_nt5'), (1, 'penalty_mu10000'),
         (2, 'penalty_mu100000'), (5, 'table_leg_nt2'))


def timed(model, x, frame, repeats=3):
    """Seconds of one evaluation (best of ``repeats``), or None if the solver or the curve check refuses."""
    best = None
    for _ in range(repeats):
        model.clear()
        start = time.perf_counter()
        try:
            model._evaluate(model.check(x), frame, len(S.WAVENUMBERS))
        except M.Refused:
            return None
        seconds = time.perf_counter() - start
        best = seconds if best is None else min(best, seconds)
    return best


def reach(x):
    """Largest distance of the curve from the origin."""
    z, _ = evalc(x, M.K, M.SG)
    return float(np.abs(z).max())


def circle_many(repeats):
    setting = S.SETTINGS[SETTING]()
    model = ProjectModel()
    x = M.circle_x(setting.start_radius)
    timed(model, x, setting.frames[0], 1)                       # warm up
    start = time.perf_counter()
    for n in range(repeats):
        model.clear()
        model._evaluate(model.check(x), setting.frames[n % len(setting.frames)], len(S.WAVENUMBERS))
    return (time.perf_counter() - start)/repeats


def main():
    setting = S.SETTINGS[SETTING]()
    model = ProjectModel()
    frames = [setting.frames[f] for f in FRAMES]
    antenna = float(min(np.abs(fr.acquisition().sources[:, 0] + 1j*fr.acquisition().sources[:, 1]).min() for fr in frames))
    print(f'setting {SETTING}: nearest antenna at {antenna:.3f} from the origin; frames timed {FRAMES}')
    timed(model, M.circle_x(setting.start_radius), frames[0], 1)   # warm up

    print('\n1. one process alone: seconds per solve by curve (best of 3 at each of four frames)')
    print('| Curve | Reach / antenna distance | Seconds per solve (four frames) | Mean |')
    print('|---|---|---|---|')
    rows = [('start circle', [M.circle_x(setting.start_radius)]*len(frames))]
    rows.append(('band-8 fit of the truth', [arclength_fit(setting.truth(fr).values(2048), M.K) for fr in frames]))
    for draw, name in SAVED:
        record = json.loads((R.folder(RUN_DATE, SETTING, NOISE)/f'draw_{draw}'/f'{name}.json').read_text())
        X = np.array(record['X'])
        rows.append((f"draw {draw} {name} (score {record['mean_error']:.3f}, refusals {sum(record['counts']['refused'].values())}, "
                     f"{record['seconds']/record['counts']['solves']:.3f} s per solve in the run)", [X[f] for f in FRAMES]))
    for label, curves in rows:
        times = [timed(model, x, fr) for x, fr in zip(curves, frames)]
        shown = ', '.join('refused' if t is None else f'{t:.3f}' for t in times)
        good = [t for t in times if t is not None]
        ratio = max(reach(x) for x in curves)/antenna
        print(f"| {label} | {ratio:.3f} | {shown} | {np.mean(good):.3f} |" if good else f'| {label} | {ratio:.3f} | {shown} | |')

    print('\n2. the start circle with several processes at once, one thread each (24 solves per process)')
    print('| Processes at once | Seconds per solve, mean over the processes (lowest to highest) |')
    print('|---|---|')
    for count in (1, 8, 13, 16):
        with mp.get_context('spawn').Pool(count) as pool:
            got = pool.map(circle_many, [24]*count)
        print(f'| {count} | {np.mean(got):.3f} ({min(got):.3f} to {max(got):.3f}) |')


if __name__ == '__main__':
    sys.exit(main())
