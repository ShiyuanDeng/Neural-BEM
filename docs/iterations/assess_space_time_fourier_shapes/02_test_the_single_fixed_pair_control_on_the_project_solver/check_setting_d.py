"""Activity 02 check, before the go: setting D's scene, its truth data and one frame on the project solver (CPU).

It runs no inversion and no noise draw decides anything. It answers:
1. Is the scene what the plan says (one fixed pair above the body, valid truths)?
2. Does the fits' model (modal Muller) give the saved truth data (nodal Kress N1024) at this pair?
3. Are the noise levels of the ported ``Problem`` 5% of the rms of the real and imaginary parts?
4. Is the port's sensitivity to the 34 coefficients right at this pair (against centred differences)?
5. Reference lines that need no solver: what the start circle, one true shape for the whole window,
   and the best circle of each frame would score.

    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/02_test_the_single_fixed_pair_control_on_the_project_solver/check_setting_d.py
"""
import os
import sys

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

from experiments.fit_space_time_shapes import methods as M  # noqa: E402
from experiments.fit_space_time_shapes import scene as S  # noqa: E402
from experiments.fit_space_time_shapes import truth_data as T  # noqa: E402
from experiments.fit_space_time_shapes.project_model import ProjectModel  # noqa: E402
from experiments.fit_space_time_shapes.toy_slider import arclength_fit  # noqa: E402

RUN_DATE, NOISE, STEP = '2026-12-21', 0.05, 1e-5


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def main():
    setting = S.SETTINGS['D']()
    model = M.use(ProjectModel('modal_muller', 'cpu'))
    clean, record = T.load('D', RUN_DATE)
    dense = [setting.truth(frame).values(2048) for frame in setting.frames]

    print('1. scene')
    first = setting.frames[0]
    same = all(frame.signature == first.signature for frame in setting.frames)
    for frame in setting.frames:
        setting.truth(frame).validate()
    print(f'   {len(setting.frames)} frames at t = (f + 0.5)/24; transmitter {first.sources[0].tolist()}, '
          f'receiver {first.receivers[0].tolist()}; the same pair in every frame: {same}')
    print(f'   every truth is a valid simple curve; highest point y = {min(z.imag.max() for z in dense):.3f} '
          f'to {max(z.imag.max() for z in dense):.3f} (antennas at y = {S.LINE_HEIGHT})')
    print(f'   data: {first.traces} trace x {len(S.WAVENUMBERS)} wavenumbers = {first.traces*len(S.WAVENUMBERS)} complex '
          f'numbers per frame, against {M.NA} normal-move amplitudes')

    print('\n2. modal Muller on each truth against the saved truth data (nodal Kress N1024)')
    worst = max(relative(model.physics.predict(setting.truth(frame), frame.acquisition()), clean[frame.index])
                for frame in setting.frames)
    print(f"   doubling check of the saved data: {record['doubling']['largest_by_frame_and_frequency']:.2e}; "
          f'modal against saved, largest over the 24 frames: {worst:.2e}')

    print('\n3. noise levels (per real component, at each wavenumber)')
    stacked = [np.concatenate((c.reshape(-1).real, c.reshape(-1).imag)) for c in clean]
    P = M.Problem(setting.frames, stacked, NOISE, 0, lambda frame: dense[frame.index])
    expected = NOISE*np.array(record['rms_field'])/np.sqrt(2)
    print('   ported Problem:', ' '.join(f'{v:.4e}' for v in P.sig_k), '| 5% of rms_field/sqrt(2):',
          ' '.join(f'{v:.4e}' for v in expected), f'| largest relative difference {np.max(np.abs(P.sig_k/expected-1)):.1e}')
    change = [np.abs(np.diff(clean[:, i, 0])).mean()/(np.sqrt(2)*P.sig_k[i]) for i in range(len(S.WAVENUMBERS))]
    print('   mean change of the clean trace from one frame to the next, in units of the complex noise:',
          ' '.join(f'{v:.1f}' for v in change))

    print('\n4. the port\'s sensitivity to the 34 real coefficients at this pair, against centred differences')
    weights = P.wts(len(S.WAVENUMBERS))[0]
    for label, x in (('band-8 fit of the truth, frame 12', arclength_fit(dense[12], M.K)), ('start circle', M.circle_x(0.9))):
        _, jacobian = model.linearize(model.check(x), first, weights)
        difference = np.empty_like(jacobian)
        for i in range(M.NX):
            step = np.zeros(M.NX); step[i] = STEP
            difference[:, i] = (model.forward(x+step, first, weights)-model.forward(x-step, first, weights))/(2*STEP)
        print(f'   {label}: {relative(jacobian, difference):.2e}')

    print('\n5. reference lines for the E1 score (no solver, no fit; the truth only)')
    start = M.circle_x(setting.start_radius)
    print(f'   start circle: {np.mean([M.bdry_err(start, z) for z in dense]):.4f}')
    print(f'   band-8 fit of each truth (the best 17 coefficients can do): '
          f'{np.mean([M.bdry_err(arclength_fit(z, M.K), z) for z in dense]):.4f}')
    one_shape = [(np.mean([M.bdry_err(arclength_fit(S.body_1(t).values(2048), M.K), z) for z in dense]), t)
                 for t in np.linspace(0, 1, 41)]
    print(f'   one true shape for the whole window, the best of 41 times: {min(one_shape)[0]:.4f} (the truth at '
          f't = {min(one_shape)[1]:.3f}); a guide to the least that one shape for the window can score')
    circles = []
    for z in dense:
        guess = [z.real.mean(), z.imag.mean(), np.abs(z-z.mean()).mean()]
        circles.append(minimize(lambda p: M.bdry_err(M.circle_x(p[2], complex(p[0], p[1])), z), guess,
                                method='Nelder-Mead', options=dict(xatol=1e-5, fatol=1e-8)).fun)
    print(f'   the best circle of each frame (right size and place, no shape): mean {np.mean(circles):.4f}, '
          f'{min(circles):.4f} to {max(circles):.4f}')
    print(f"\nsolves: {model.counts()['solves']}")


if __name__ == '__main__':
    sys.exit(main())
