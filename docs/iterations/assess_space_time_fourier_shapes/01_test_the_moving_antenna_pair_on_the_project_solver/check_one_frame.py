"""Activity 01 check, before the plan's budget: one frame of setting B on the project solver (CPU).

It answers four things and runs no inversion:
1. Does the scene hold up (valid truths, antennas clear of the body)?
2. Does the default physics (modal Muller) agree with the nodal Kress generator on the truth?
3. Is the reciprocal sensitivity right (against centred differences)? The directions here are the
   solver's own slider matrix, named explicitly; the ported methods use the 34 coefficient steps (check 7).
4. What does one frame cost (forward solves and sensitivity at 3 frequencies), and how much memory?

    PYTHONPATH=solvers:. python docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/check_one_frame.py
"""
import os
import resource
import sys
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from bem_inverse import FourierCurve  # noqa: E402
from bem_inverse.continuation import forward as F  # noqa: E402
from bem_inverse.continuation.geometry import resize  # noqa: E402
from experiments.fit_space_time_shapes import scene as S  # noqa: E402
from experiments.fit_space_time_shapes.frame_forward import CURVE_MODES, ProjectForward  # noqa: E402

FRAMES = (0, 11, 23, 24, 47)          # first, a pass end, the middle two, last


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def kress(curve, acquisition, nodes):
    return np.stack([F.solve(curve, k, S.CONTRAST, acquisition, nodes, execution_backend='cpu').prediction.reshape(-1)
                     for k in S.WAVENUMBERS])


def main():
    setting = S.setting_b()
    print(f'setting B: {len(setting.frames)} frames, {setting.frames[0].traces} trace per frame, '
          f'wavenumbers k_e a = {S.WAVENUMBERS}, contrast {S.CONTRAST:.4f}')
    print('frequencies (MHz):', ', '.join(f'{S.frequency_hz(k)/1e6:.1f}' for k in S.WAVENUMBERS))

    print('\n1. scene')
    reach, speed = [], []
    for frame in setting.frames:
        truth = setting.truth(frame)
        nodes = truth.validate()
        z = truth.values(2048)
        reach.append((np.abs(z).max(), z.imag.max(), np.abs(z-truth.coefficients[truth.band]).min()))
        speed.append(nodes.speeds.max()/nodes.speeds.min())
    reach = np.array(reach)
    print(f'   truth band {setting.truth(setting.frames[0]).band}; every frame is a valid simple curve')
    print(f'   farthest point from the origin {reach[:, 0].max():.3f} a; highest point y = {reach[:, 1].max():.3f} a '
          f'(antennas at y = {S.LINE_HEIGHT} a); smallest radius about the centre {reach[:, 2].min():.3f} a')
    print(f'   speed spread of the truth in polar angle (max/min): {min(speed):.2f} to {max(speed):.2f}')
    x = np.array([frame.sources[0, 0] for frame in setting.frames])
    print('   transmitter x by frame, pass 1:', np.round(x[:12], 2).tolist())
    print('   transmitter x by frame, pass 2:', np.round(x[12:24], 2).tolist())

    modal, nodal = ProjectForward('modal_muller', 'cpu'), ProjectForward('nodal_kress', 'cpu')
    print(f'\n2. truth fields: modal Muller (token {modal.resolution}, K_trace {modal.resolution//8}) against nodal Kress')
    print('   frame | |u| at the 3 frequencies | Kress N256 vs N512 | N512 vs N1024 | modal vs N1024 | nodal N128 vs N1024')
    for index in FRAMES:
        frame = setting.frames[index]
        truth, acquisition = setting.truth(frame), frame.acquisition()
        fine = kress(truth, acquisition, 1024)
        row = [relative(kress(truth, acquisition, 256), kress(truth, acquisition, 512)),
               relative(kress(truth, acquisition, 512), fine),
               relative(modal.predict(truth, acquisition), fine),
               relative(nodal.predict(truth, acquisition), fine)]
        print(f'   {index:5d} | ' + ' '.join(f'{abs(v):.3e}' for v in fine[:, 0]) + ' | '
              + ' | '.join(f'{v:.2e}' for v in row))

    print('\n3. sensitivity to the 13 normal-move amplitudes (band-8 curves, frame 24)')
    frame = setting.frames[24]
    acquisition = frame.acquisition()
    step = 1e-5
    for label, curve in (('truth, padded to band 8', resize(setting.truth(frame), CURVE_MODES)),
                         ('start circle, radius 0.9', resize(setting.start(), CURVE_MODES))):
        line = modal.linearize(curve, acquisition, modal.slider_directions(curve))
        other = nodal.linearize(curve, acquisition, nodal.slider_directions(curve))
        difference = np.empty_like(line.jacobian)
        for i in range(line.jacobian.shape[-1]):
            plus = FourierCurve(curve.coefficients+step*line.directions[:, i])
            minus = FourierCurve(curve.coefficients-step*line.directions[:, i])
            difference[:, :, i] = (modal.predict(plus, acquisition)-modal.predict(minus, acquisition))/(2*step)
        print(f'   {label}: modal reciprocal vs modal centred difference {relative(line.jacobian, difference):.2e}; '
              f'modal vs nodal N128 reciprocal {relative(line.jacobian, other.jacobian):.2e}; '
              f'slider matrix modal-prep vs nodal-prep {relative(line.directions, other.directions):.1e}')
        size = np.linalg.norm(line.jacobian, axis=(0, 1))
        print('      column sizes |dF/da| (a0, cos 1..6, sin 1..6):', ' '.join(f'{v:.2e}' for v in size))

    print('\n4. cost of one frame on the CPU, one thread (3 frequencies: forward, reciprocal sensitivity, slider)')
    rng = np.random.default_rng(0)
    base = resize(setting.truth(setting.frames[24]), CURVE_MODES)
    for label, forward in (('modal Muller', modal), ('nodal Kress N128', nodal),
                           ('nodal Kress N64', ProjectForward('nodal_kress', 'cpu', nodes=64))):
        totals, parts = [], []
        for _ in range(6):            # a new curve each time, so nothing is served from a geometry cache
            curve = FourierCurve(base.coefficients+1e-3*(rng.standard_normal(17)+1j*rng.standard_normal(17)))
            clock = perf_counter()
            directions = forward.slider_directions(curve)
            slider_seconds = perf_counter()-clock
            line = forward.linearize(curve, acquisition, directions)
            totals.append(perf_counter()-clock)
            parts.append(dict(line.seconds, slider=slider_seconds))
        clock = perf_counter()
        for _ in range(3):
            curve = FourierCurve(base.coefficients+1e-3*(rng.standard_normal(17)+1j*rng.standard_normal(17)))
            forward.predict(curve, acquisition)
        trial = (perf_counter()-clock)/3
        mean = {k: np.mean([p[k] for p in parts[1:]]) for k in parts[0]}
        print(f'   {label}: linearize first {totals[0]:.3f} s, then {np.mean(totals[1:]):.3f} s '
              f'(slider {mean["slider"]:.3f}, forward {mean["forward"]:.3f}, derivative {mean["derivative"]:.3f}); '
              f'trial evaluation {trial:.3f} s')
        if forward.solver == 'modal_muller':
            seconds = forward.physics.receipt()['stage_seconds']
            print('      modal stage seconds over all calls:', {k: round(v, 3) for k, v in seconds.items()})
    truth = setting.truth(setting.frames[24])
    for nodes in (256, 512, 1024):
        clock = perf_counter()
        kress(truth, acquisition, nodes)
        print(f'   truth data, nodal Kress N{nodes}: {perf_counter()-clock:.2f} s for the 3 frequencies of one frame')
    print(f'\npeak memory of this process: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024**2:.2f} GB')


if __name__ == '__main__':
    sys.exit(main())
