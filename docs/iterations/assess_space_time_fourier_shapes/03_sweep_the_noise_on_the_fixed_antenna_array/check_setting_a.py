"""Activity 03 check, before the go: setting A's scene, its truth data and one frame on the project solver (CPU).

It runs no inversion and no noise draw decides anything. It answers:
1. Is the scene what the plan says (8 fixed antennas, every transmitter with every receiver, valid truths)?
2. Does the fits' model (modal Muller) give the saved truth data (nodal Kress N1024) at this array?
3. Are the noise levels of the ported ``Problem`` the stated fraction of the rms of the real and imaginary
   parts, at each of the five levels of the sweep? How large is the signal beside them?
4. Is the port's sensitivity to the 34 coefficients right at this array (against centred differences)?
5. What does one evaluation of a frame cost here (64 traces, 3 wavenumbers, one thread)?

The truths are those of setting D (body 1 at the same 24 times), so the reference scores of activity 02's
check hold here unchanged and are not computed again.

    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/03_sweep_the_noise_on_the_fixed_antenna_array/check_setting_a.py
"""
import os
import sys
import time

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.fit_space_time_shapes import methods as M  # noqa: E402
from experiments.fit_space_time_shapes import scene as S  # noqa: E402
from experiments.fit_space_time_shapes import truth_data as T  # noqa: E402
from experiments.fit_space_time_shapes.project_model import ProjectModel  # noqa: E402
from experiments.fit_space_time_shapes.toy_slider import arclength_fit  # noqa: E402

RUN_DATE, NOISES, STEP = '2026-12-21', (0.05, 0.1, 0.3, 0.6, 1.0), 1e-5


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def main():
    setting = S.SETTINGS['A']()
    model = M.use(ProjectModel('modal_muller', 'cpu'))
    clean, record = T.load('A', RUN_DATE)
    dense = [setting.truth(frame).values(2048) for frame in setting.frames]

    print('1. scene')
    first = setting.frames[0]
    same = all(frame.signature == first.signature for frame in setting.frames)
    for frame in setting.frames:
        setting.truth(frame).validate()
    print(f'   {len(setting.frames)} frames at t = (f + 0.5)/24; the same antennas in every frame: {same}; '
          f'every transmitter with every receiver: {not first.paired}')
    print('   transmitters x:', ' '.join(f'{x:+.3f}' for x in first.sources[:, 0]), f'at y = {first.sources[0, 1]}')
    print('   receivers x:   ', ' '.join(f'{x:+.3f}' for x in first.receivers[:, 0]), f'at y = {first.receivers[0, 1]}')
    print(f'   every truth is a valid simple curve; highest point y = {min(z.imag.max() for z in dense):.3f} '
          f'to {max(z.imag.max() for z in dense):.3f}')
    print(f'   data: {first.traces} traces x {len(S.WAVENUMBERS)} wavenumbers = {first.traces*len(S.WAVENUMBERS)} complex '
          f'numbers per frame ({2*first.traces*len(S.WAVENUMBERS)} real), against {M.NA} normal-move amplitudes')

    print('\n2. modal Muller on each truth against the saved truth data (nodal Kress N1024)')
    worst = max(relative(model.physics.predict(setting.truth(frame), frame.acquisition()), clean[frame.index])
                for frame in setting.frames)
    print(f"   doubling check of the saved data: {record['doubling']['largest_by_frame_and_frequency']:.2e}; "
          f'modal against saved, largest over the 24 frames: {worst:.2e}')

    print('\n3. noise levels (per real component, at each wavenumber) and the signal beside them')
    stacked = [np.concatenate((c.reshape(-1).real, c.reshape(-1).imag)) for c in clean]
    rms = np.array(record['rms_field'])
    for noise in NOISES:
        P = M.Problem(setting.frames, stacked, noise, 0, lambda frame: dense[frame.index])
        expected = noise*rms/np.sqrt(2)
        print(f'   {noise:4.0%}: ported Problem', ' '.join(f'{v:.4e}' for v in P.sig_k),
              f'| largest relative difference from {noise:g} x rms_field/sqrt(2): {np.max(np.abs(P.sig_k/expected-1)):.1e}')
    flat = clean.reshape(len(setting.frames), len(S.WAVENUMBERS), -1)
    change = [np.sqrt(np.mean(np.abs(np.diff(flat[:, i], axis=0))**2))/rms[i] for i in range(len(S.WAVENUMBERS))]
    whole = [np.sqrt(np.mean(np.abs(flat[-1, i]-flat[0, i])**2))/rms[i] for i in range(len(S.WAVENUMBERS))]
    print('   rms change of the clean data from one frame to the next, as a fraction of the rms field:',
          ' '.join(f'{v:.3f}' for v in change))
    print('   rms change from the first frame to the last, as a fraction of the rms field:',
          ' '.join(f'{v:.3f}' for v in whole))

    print('\n4. the port\'s sensitivity to the 34 real coefficients at this array, against centred differences')
    P = M.Problem(setting.frames, stacked, 0.3, 0, lambda frame: dense[frame.index])
    weights = P.wts(len(S.WAVENUMBERS))[0]
    for label, x in (('band-8 fit of the truth, frame 12', arclength_fit(dense[12], M.K)), ('start circle', M.circle_x(0.9))):
        _, jacobian = model.linearize(model.check(x), first, weights)
        difference = np.empty_like(jacobian)
        for i in range(M.NX):
            step = np.zeros(M.NX); step[i] = STEP
            difference[:, i] = (model.forward(x+step, first, weights)-model.forward(x-step, first, weights))/(2*STEP)
        print(f'   {label}: {relative(jacobian, difference):.2e}')

    print('\n5. cost of one frame, one thread, all 3 wavenumbers (other jobs were running on the machine)')
    rng = np.random.default_rng(0)
    for label, call in (('linearize (data and sensitivity)', lambda x: M._lin_job((x, first, P.ys[0], P.sigs[0], weights))),
                        ('trial evaluation (data only)', lambda x: M._res_job((x, first, P.ys[0], P.sigs[0], weights)))):
        # new curves for each timing: the model keeps the last curves it solved
        curves = [arclength_fit(dense[f], M.K)+1e-3*rng.standard_normal(M.NX) for f in (2, 7, 12, 17, 22)]
        seconds = []
        for x in curves:
            started = time.perf_counter(); call(x); seconds.append(time.perf_counter()-started)
        print(f'   {label}: {np.mean(seconds):.3f} s (lowest {min(seconds):.3f}, highest {max(seconds):.3f}) over {len(curves)} new curves')
    print(f"\nsolves: {model.counts()['solves']}")


if __name__ == '__main__':
    sys.exit(main())
