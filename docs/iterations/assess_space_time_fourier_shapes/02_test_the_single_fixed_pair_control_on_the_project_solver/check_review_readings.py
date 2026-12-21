"""Readings that Codex's results review of activity 02 names, repeated from the saved records. No solver, no fit.

1. The error by frame of the fixed rows: the first frame, the last frame, and the lowest frame with its number.
2. The size of the fitted curves: the rms error the results quote, the largest error of a single frame,
   and the size of the normal-processing fits.
3. The gap between the antennas and the curves that ``time_one_solve.py`` timed, beside the reach from the
   origin that the script printed and the ratio the solver's order rule reads (A1's bounding circle, A3's
   ``graf_order``): the sum of the non-constant coefficient sizes over the antenna's distance from the
   constant coefficient.
4. The projection for draws 1 to 5 replayed on the driver's queue: with draw 0's task times (the launch
   projection), with each task's own solve count at draw 0's seconds per solve, and with each task's own time.

Run from the repository root:
    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/\
02_test_the_single_fixed_pair_control_on_the_project_solver/check_review_readings.py
"""
import json

import numpy as np

from experiments.fit_space_time_shapes import methods as M
from experiments.fit_space_time_shapes import run_setting as R
from experiments.fit_space_time_shapes import scene as S
from experiments.fit_space_time_shapes.toy_slider import evalc, tnodes, x2c

RUN_DATE, SETTING, NOISE, WORKERS = '2026-12-21', 'D', 0.05, 16
DRAWS = (0, 1, 2, 3, 4, 5)
FIXED = (('Normal processing', 'static'), ('Each frame alone, fixed', 'alone_lam0.1_nit4'),
         ('Frame after frame, fixed', 'sweep_lam0.1_nit4'), ('Change penalty, fixed', 'penalty_mu10000'))
TIMED_FRAMES = (0, 8, 16, 23)                                    # as in time_one_solve.py
TIMED = ((0, 'table_leg_nt2'), (1, 'table_leg_nt3'), (2, 'table_leg_nt5'), (1, 'penalty_mu10000'),
         (2, 'penalty_mu100000'), (5, 'table_leg_nt2'))


def size(z):
    """Radius of the circle with the polygon's area."""
    x, y = z.real, z.imag
    return float(np.sqrt(abs(0.5*(x*np.roll(y, -1) - np.roll(x, -1)*y).sum())/np.pi))


def record(draw, name):
    return json.loads((R.folder(RUN_DATE, SETTING, NOISE)/f'draw_{draw}'/f'{name}.json').read_text())


def main():
    setting = S.SETTINGS[SETTING]()
    frames = setting.frames
    print(f'setting {SETTING}, noise {NOISE:g}, draws {list(DRAWS)}; frames count from 0')

    print('\n1. error by frame, mean over the six draws')
    print('| Row | Frame 0 | Frame 23 | Lowest frame |')
    print('|---|---|---|---|')
    for label, name in FIXED:
        by_frame = np.mean([record(n, name)['error'] for n in DRAWS], axis=0)
        low = int(np.argmin(by_frame))
        print(f'| {label} | {by_frame[0]:.3f} | {by_frame[-1]:.3f} | {by_frame[low]:.3f} at frame {low} |')

    print('\n2. size (radius of the circle of equal area), fitted against true, in body radii')
    true_size = np.array([size(setting.truth(frame).values(2048)) for frame in frames])
    print(f'   the truth: {true_size.min():.3f} to {true_size.max():.3f} over the window')
    print('| Row | Rms over frames, mean over draws | Largest error of one frame, any draw | Fitted size, lowest to highest |')
    print('|---|---|---|---|')
    for label, name in FIXED:
        fitted = np.array([[size(evalc(np.array(x), M.K, tnodes(256))[0]) for x in record(n, name)['X']] for n in DRAWS])
        rms = np.sqrt(np.mean((fitted - true_size)**2, axis=1))
        print(f'| {label} | {rms.mean():.3f} | {np.abs(fitted - true_size).max():.3f} | {fitted.min():.3f} to {fitted.max():.3f} |')

    print('\n3. the curves timed by time_one_solve.py (the gap from 4,096 points a curve)')
    print('| Saved curve | Frame | Reach from the origin / 3.2 | Gap to the nearest antenna | Ratio read by the order rule |')
    print('|---|---|---|---|---|')
    gaps, ratios = [], []
    for draw, name in TIMED:
        X = np.array(record(draw, name)['X'])
        for f in TIMED_FRAMES:
            antennas = np.concatenate([frames[f].sources, frames[f].receivers])@np.array([1, 1j])
            gap = float(np.abs(evalc(X[f], M.K, tnodes(4096))[0][:, None] - antennas).min())
            c = x2c(X[f])                                       # modes -K..K, as the solver stores them
            ratio = float(((np.abs(c).sum() - abs(c[M.K]))/np.abs(antennas - c[M.K])).max())
            gaps.append(gap); ratios.append(ratio)
            print(f'| draw {draw} {name} | {f} | {np.abs(evalc(X[f], M.K, M.SG)[0]).max()/3.2:.3f} | {gap:.3f} | {ratio:.3f} |')
    print(f'   over the {len(gaps)} timed curves: smallest gap {min(gaps):.3f} body radii; ratio {min(ratios):.3f} to {max(ratios):.3f}')

    print('\n4. the projection for draws 1 to 5, replayed on the queue of 16 workers')
    names, after = R.task_names(SETTING)
    measured = {n: {name: record(n, name) for name in names} for n in DRAWS}
    rate = {name: measured[0][name]['seconds']/measured[0][name]['counts']['solves'] for name in names}
    later = DRAWS[1:]

    def replay(seconds):
        """As run_setting.project_seconds, with the seconds of each (draw, task) given."""
        free, finish, waiting = [0.0]*WORKERS, {}, R.submission_order(SETTING, list(later))
        while waiting:
            ready = [(d, n) for d, n in waiting if n not in after or (d, after[n]) in finish]
            clock = min(free)
            begin, _, d, n = min((max(clock, finish[(d, after[n])]) if n in after else clock, i, d, n)
                                 for i, (d, n) in enumerate(ready))
            free[free.index(clock)] = finish[(d, n)] = begin + seconds(d, n)
            waiting.remove((d, n))
        return max(finish.values())

    solves_0 = sum(measured[0][name]['counts']['solves'] for name in names)
    solves_later = sum(measured[n][name]['counts']['solves'] for n in later for name in names)
    print(f'   solves: draw 0 {solves_0}; five times that {5*solves_0}; draws 1 to 5 ran {solves_later}')
    print(f"   draw 0's task times for every draw (the launch projection): {replay(lambda d, n: measured[0][n]['seconds']):.0f} s")
    print(f"   each task's own solve count at draw 0's seconds per solve: "
          f"{replay(lambda d, n: measured[d][n]['counts']['solves']*rate[n]):.0f} s")
    print(f"   each task's own time: {replay(lambda d, n: measured[d][n]['seconds']):.0f} s (the log: 11082 s)")


if __name__ == '__main__':
    main()
