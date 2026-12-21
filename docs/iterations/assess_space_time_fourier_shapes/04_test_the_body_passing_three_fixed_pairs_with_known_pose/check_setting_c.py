"""Activity 04 check, before the go: setting C's scene, pose, truth data and one frame on the project solver (CPU).

Body 2 passes three fixed antenna pairs and (in one case) turns once; its pose is given. It runs no
inversion and no noise draw decides anything. It answers, for turns = 0 and turns = 1:
1. Is the scene what the plan says (three fixed pairs, the body's path and turn, valid truths)?
2. Is the given pose used rightly? The solver works in the body's own frame with the antennas moved
   there. The same field must come from the body moved in the lab with the antennas left in place.
3. Does the fits' model (modal Muller) give the saved truth data (nodal Kress N1024)?
4. Are the noise levels of the ported ``Problem`` 5% of the rms of the real and imaginary parts?
5. Is the port's sensitivity to the 34 coefficients right at a posed frame (against centred differences)?
6. From where do the antennas see the body, in its own frame? How much of the boundary faces them at some time?
7. Reference scores that need no solver, and the cost of one evaluation.

    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/04_test_the_body_passing_three_fixed_pairs_with_known_pose/check_setting_c.py
"""
import os
import sys
import time

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from bem_inverse import FourierCurve, PointSourceAcquisition  # noqa: E402
from bem_inverse.continuation import forward as F  # noqa: E402

from experiments.fit_space_time_shapes import methods as M  # noqa: E402
from experiments.fit_space_time_shapes import scene as S  # noqa: E402
from experiments.fit_space_time_shapes import truth_data as T  # noqa: E402
from experiments.fit_space_time_shapes.project_model import ProjectModel  # noqa: E402
from experiments.fit_space_time_shapes.toy_slider import arclength_fit  # noqa: E402

RUN_DATE, NOISE, STEP = '2026-12-21', 0.05, 1e-5


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def in_the_lab(curve, frame):
    """The body's curve moved to its place in the lab: offset + exp(i angle) z."""
    c = np.array(curve.coefficients)*np.exp(1j*frame.angle)
    c[len(c)//2] += frame.offset
    return FourierCurve(c)


def facing(frame):
    """Unit direction from the body's reference point to the middle of the antennas, in the body's own frame."""
    acquisition = frame.acquisition()
    points = np.vstack((acquisition.sources, acquisition.receivers))
    middle = complex(points[:, 0].mean(), points[:, 1].mean())
    return middle/abs(middle)


def main():
    model = M.use(ProjectModel('modal_muller', 'cpu'))
    for name in ('C_turns0', 'C_turns1'):
        setting = S.SETTINGS[name]()
        clean, record = T.load(name, RUN_DATE)
        dense = [setting.truth(frame).values(2048) for frame in setting.frames]
        first, last = setting.frames[0], setting.frames[-1]
        print(f'===== setting {name} =====')
        print('1. scene')
        for frame in setting.frames:
            setting.truth(frame).validate()
        print(f'   {len(setting.frames)} frames at t = (f + 0.5)/40; transmitters at x = {first.sources[:, 0].tolist()}, receivers at '
              f'x = {first.receivers[:, 0].tolist()}, y = {first.sources[0, 1]}; the same in every frame: '
              f'{all(np.array_equal(frame.sources, first.sources) and np.array_equal(frame.receivers, first.receivers) for frame in setting.frames)}')
        print(f'   the body goes from x = {first.offset.real:+.2f} to {last.offset.real:+.2f} at y = {first.offset.imag:g}; its angle goes '
              f'from {np.degrees(first.angle):.1f} to {np.degrees(last.angle):.1f} degrees; every truth is a valid simple curve')
        print(f'   data: {first.traces} traces x {len(S.WAVENUMBERS)} wavenumbers = {first.traces*len(S.WAVENUMBERS)} complex numbers per frame '
              f'({2*first.traces*len(S.WAVENUMBERS)} real), against {M.NA} normal-move amplitudes; start circle of radius {setting.start_radius}')

        print('2. the pose: body frame with moved antennas against the lab with the moved body (nodal Kress N256, all 3 wavenumbers)')
        worst = 0.0
        for frame in (setting.frames[3], setting.frames[19], setting.frames[36]):
            lab = PointSourceAcquisition(frame.sources, frame.receivers, paired=True)
            for k in S.WAVENUMBERS:
                own = F.solve(setting.truth(frame), k, S.CONTRAST, frame.acquisition(), 256, execution_backend='cpu').prediction
                moved = F.solve(in_the_lab(setting.truth(frame), frame), k, S.CONTRAST, lab, 256, execution_backend='cpu').prediction
                worst = max(worst, relative(own, moved))
        print(f'   largest relative difference over frames 3, 19 and 36: {worst:.2e}')

        print('3. modal Muller on each truth against the saved truth data (nodal Kress N1024)')
        worst = max(relative(model.physics.predict(setting.truth(frame), frame.acquisition()), clean[frame.index])
                    for frame in setting.frames)
        print(f"   doubling check of the saved data: {record['doubling']['largest_by_frame_and_frequency']:.2e}; "
              f'modal against saved, largest over the 40 frames: {worst:.2e}')

        print('4. noise levels (per real component, at each wavenumber)')
        stacked = [np.concatenate((c.reshape(-1).real, c.reshape(-1).imag)) for c in clean]
        P = M.Problem(setting.frames, stacked, NOISE, 0, lambda frame: dense[frame.index])
        expected = NOISE*np.array(record['rms_field'])/np.sqrt(2)
        print('   ported Problem:', ' '.join(f'{v:.4e}' for v in P.sig_k),
              f'| largest relative difference from 5% of rms_field/sqrt(2): {np.max(np.abs(P.sig_k/expected-1)):.1e}')
        size = np.sqrt(np.mean(np.abs(clean)**2, axis=(1, 2)))/np.sqrt(np.mean(np.abs(clean)**2))
        print(f'   size of a frame\'s data over the rms of the window: {size.min():.2f} (frame {int(size.argmin())}) to '
              f'{size.max():.2f} (frame {int(size.argmax())}); the noise is the same in every frame')

        print('5. the port\'s sensitivity to the 34 real coefficients at a posed frame, against centred differences')
        frame = setting.frames[30]
        weights = P.wts(len(S.WAVENUMBERS))[30]
        for label, x in (('band-8 fit of the truth, frame 30', arclength_fit(dense[30], M.K)), ('start circle', M.circle_x(setting.start_radius))):
            _, jacobian = model.linearize(model.check(x), frame, weights)
            difference = np.empty_like(jacobian)
            for i in range(M.NX):
                step = np.zeros(M.NX); step[i] = STEP
                difference[:, i] = (model.forward(x+step, frame, weights)-model.forward(x-step, frame, weights))/(2*STEP)
            print(f'   {label}: {relative(jacobian, difference):.2e}')

        print('6. where the antennas are, seen from the body (direction to the middle of the antennas, in the body\'s own frame)')
        directions = np.array([facing(frame) for frame in setting.frames])
        angles = np.degrees(np.unwrap(np.angle(directions)))
        print(f'   direction angle: {angles[0]:.0f} degrees in the first frame, {angles[len(angles)//2]:.0f} mid-window, {angles[-1]:.0f} in the last; '
              f'it sweeps {abs(angles[-1]-angles[0]):.0f} degrees')
        lit_ever, lit_share = [], []
        for f, z in enumerate(dense):
            zs = z[::4]; tangent = np.roll(zs, -1)-np.roll(zs, 1); normal = -1j*tangent/np.abs(tangent)
            lit = np.array([np.real(np.conj(d)*normal) > 0 for d in directions])        # (frame of view, boundary point)
            lit_ever.append(lit.any(axis=0).mean()); lit_share.append(lit[f].mean())
        print(f'   share of a frame\'s boundary that faces the antennas in that frame: {np.mean(lit_share):.2f}; that would face them in '
              f'at least one frame of the window: {np.mean(lit_ever):.2f} (the body changes, so this is a guide to coverage)')

        print('7. reference scores for the E1 score (no solver, no fit; the truth only), and the cost of one evaluation')
        start = M.circle_x(setting.start_radius)
        fits = [arclength_fit(z, M.K) for z in dense]
        print(f'   start circle: {np.mean([M.bdry_err(start, z) for z in dense]):.4f}; band-8 arclength fit of each truth: '
              f'{np.mean([M.bdry_err(x, z) for x, z in zip(fits, dense)]):.4f}')
        one_shape = [(np.mean([M.bdry_err(arclength_fit(S.body_2(t).values(2048), M.K), z) for z in dense]), t) for t in np.linspace(0, 1, 41)]
        print(f'   one true shape for the whole window, the best of 41 times: {min(one_shape)[0]:.4f} (the truth at t = {min(one_shape)[1]:.3f}); '
              'a guide to what one rigid shape can score, not a bound')
        rng, seconds = np.random.default_rng(0), []
        for f in (5, 15, 25, 35):
            x = fits[f]+1e-3*rng.standard_normal(M.NX)
            started = time.perf_counter(); M._lin_job((x, setting.frames[f], P.ys[f], P.sigs[f], P.wts(len(S.WAVENUMBERS))[f]))
            seconds.append(time.perf_counter()-started)
        print(f'   one linearization of a frame, one thread (16 other workers were busy): {np.mean(seconds):.3f} s '
              f'(lowest {min(seconds):.3f}, highest {max(seconds):.3f})\n')
    print(f"solves: {model.counts()['solves']}")


if __name__ == '__main__':
    sys.exit(main())
