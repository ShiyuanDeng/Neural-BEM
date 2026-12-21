"""Reference scores for setting B that need no solver and no fit: the truth only.

They say what size of E1 score a simple answer would get, as guides for reading results.md:
the start circle, the best the 17 coefficients can do, one true shape for each scan pass, and
the best circle of each frame. They are not bounds: only the shapes listed are tried.

Run from the repository root:
    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/\
01_test_the_moving_antenna_pair_on_the_project_solver/reference_scores.py
"""
import numpy as np
from scipy.optimize import minimize

from experiments.fit_space_time_shapes import methods as M
from experiments.fit_space_time_shapes import scene as S
from experiments.fit_space_time_shapes.toy_slider import arclength_fit


def main():
    setting = S.SETTINGS['B']()
    dense = [setting.truth(frame).values(2048) for frame in setting.frames]
    passes = np.array([S.pass_of(frame) for frame in setting.frames])
    times = np.array([frame.time for frame in setting.frames])
    print(f'setting B: {len(dense)} frames, {passes.max()+1} passes of {int(np.sum(passes == 0))} frames')

    start = M.circle_x(setting.start_radius)
    print(f'start circle: {np.mean([M.bdry_err(start, z) for z in dense]):.4f}')
    print(f'band-8 fit of each truth (the best 17 coefficients can do): '
          f'{np.mean([M.bdry_err(arclength_fit(z, M.K), z) for z in dense]):.4f}')

    # One shape per pass, as normal processing stores: the true shape at one time of the pass,
    # the best of 21 times across the pass, and the true shape at the middle of the pass.
    best, middle = [], []
    for p in range(passes.max()+1):
        inside = [z for z, q in zip(dense, passes) if q == p]
        lo, hi = times[passes == p].min(), times[passes == p].max()
        score = lambda t: float(np.mean([M.bdry_err(arclength_fit(S.body_1(t).values(2048), M.K), z) for z in inside]))
        tried = [(score(t), t) for t in np.linspace(lo, hi, 21)]
        best.append(min(tried)); middle.append(score(0.5*(lo+hi)))
    print('one true shape for each pass, at the middle of the pass: mean '
          f'{np.mean(middle):.4f}; by pass ' + ', '.join(f'{v:.4f}' for v in middle))
    print('one true shape for each pass, the best of 21 times in the pass: mean '
          f'{np.mean([v for v, _ in best]):.4f}; by pass ' + ', '.join(f'{v:.4f} (t = {t:.3f})' for v, t in best))

    one = [(float(np.mean([M.bdry_err(arclength_fit(S.body_1(t).values(2048), M.K), z) for z in dense])), t)
           for t in np.linspace(0, 1, 41)]
    print(f'one true shape for the whole window, the best of 41 times: {min(one)[0]:.4f} (t = {min(one)[1]:.3f})')

    circles = []
    for z in dense:
        guess = [z.real.mean(), z.imag.mean(), np.abs(z-z.mean()).mean()]
        circles.append(minimize(lambda q: M.bdry_err(M.circle_x(q[2], complex(q[0], q[1])), z), guess,
                                method='Nelder-Mead', options=dict(xatol=1e-5, fatol=1e-8)).fun)
    print(f'the best circle of each frame (right size and place, no shape): mean {np.mean(circles):.4f}, '
          f'{min(circles):.4f} to {max(circles):.4f}')


if __name__ == '__main__':
    main()
