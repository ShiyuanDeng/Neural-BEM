"""Activity 01, checks 6 and 7: the toy's slider against the solver's, and the port's sensitivity path.

No fit runs here. One thread on the CPU.

Check 6 (a report, not a pass rule). The slider matrix A turns 13 normal-move amplitudes into a step
of the 17 stored coefficients. The toy's (``toy_slider.slider``, pin on and off) is compared with the
solver's (``SliderUpdate.prepare(...).derivatives``) on the start circle, on a truth in its polar
angle (uneven speed) and on the same truth refitted at even speed.

Check 7 (pass at 1e-6 relative). The port asks the project's B7 for the change of the data per unit
change of each of the 34 real coefficients. It is compared with
  (a) centred differences of the project forward model;
  (b) the toy's route on the project's nodal solver: sensitivity to a normal move at each of 96
      nodes, times the normal part of each coefficient step (``Nrm`` of the toy slider);
  (c) the reduced sensitivity that the methods use (through the toy slider), against centred
      differences of the residual along the slider's 13 coefficient steps.

    PYTHONPATH=solvers:. python docs/iterations/.../check_port_on_project.py
"""
import os
import sys
import time

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from bem_inverse import FourierCurve  # noqa: E402
from bem_inverse.continuation import forward as F  # noqa: E402

from experiments.fit_space_time_shapes import methods as M  # noqa: E402
from experiments.fit_space_time_shapes import scene as S  # noqa: E402
from experiments.fit_space_time_shapes.project_model import ProjectModel  # noqa: E402
from experiments.fit_space_time_shapes.toy_slider import arclength_fit, c2x, slider, x2c  # noqa: E402

TOLERANCE = 1e-6
TOY_ORDER = [0] + [2*l - 1 for l in range(1, M.M + 1)] + [2*l for l in range(1, M.M + 1)]   # constant, cosines, sines


def relative(a, b):
    return float(np.linalg.norm(a - b)/np.linalg.norm(b))


def padded(curve):
    """A truth (band 4) as the stored vector x of band 8."""
    c = np.zeros(2*M.K + 1, complex)
    c[M.K - curve.band:M.K + curve.band + 1] = curve.coefficients
    return c2x(c)


def curves(setting):
    truth = setting.truth(setting.frames[30])
    even = arclength_fit(truth.values(4096), M.K)
    rng = np.random.default_rng(7)
    bumpy = padded(truth) + 0.01*rng.standard_normal(M.NX)        # every coefficient switched on
    return (('start circle', M.circle_x(setting.start_radius)), ('truth of frame 30, polar angle', padded(truth)),
            ('the same truth, even speed (band 8 fit)', even), ('truth of frame 30 with all coefficients disturbed', bumpy))


def check_6(model, setting):
    print('Check 6: the toy slider matrix against the solver\'s (report)')
    print('  columns: speed spread max/min | A, toy pin on vs solver | A, toy pin off vs solver | pin on vs off'
          ' | normal moves, toy pin on vs solver | the same, pin off | pin on vs off')
    for name, x in curves(setting)[:3]:
        solver = model.physics.slider_directions(FourierCurve(x2c(x)))            # (17, 13) complex
        solver = np.vstack((solver.real, solver.imag))
        on = slider(x, M.K, M.SG, M.PSI, xi=M.XI, pin=M.PIN)
        off = slider(x, M.K, M.SG, M.PSI, xi=M.XI, pin=0.0)
        a_on, a_off, normal = on['A'][:, TOY_ORDER], off['A'][:, TOY_ORDER], on['Nrm']
        print(f"  {name}: {on['Jg'].max()/on['Jg'].min():.3f} | {relative(a_on, solver):.1e} | {relative(a_off, solver):.1e}"
              f" | {relative(a_on, a_off):.1e} | {relative(normal@a_on, normal@solver):.1e}"
              f" | {relative(normal@a_off, normal@solver):.1e} | {relative(normal@a_on, normal@a_off):.1e}")
        shift = on['d']
        print(f"      start-shift part of each matrix (norm of d.A over norm of A): toy pin on {np.linalg.norm(shift@a_on)/np.linalg.norm(a_on):.1e},"
              f" toy pin off {np.linalg.norm(shift@a_off)/np.linalg.norm(a_off):.1e}, solver {np.linalg.norm(shift@solver)/np.linalg.norm(solver):.1e};"
              f" restore step norm {np.linalg.norm(on['rest']):.1e}")
        asked = M.PSI[:, TOY_ORDER]
        print(f"      toy: normal move made against the one asked for (parameter harmonics): pin on {relative(normal@a_on, asked):.1e},"
              f" pin off {relative(normal@a_off, asked):.1e}")


def toy_route(x, frame):
    """Sensitivity to the 34 coefficients by the toy's route, on the project's nodal solver at the toy's 96 nodes."""
    normal = slider(x, M.K, M.SG, M.PSI, xi=M.XI, pin=M.PIN)['Nrm']               # (96, 34)
    rows = []
    for k in S.WAVENUMBERS:
        state = F.solve(FourierCurve(x2c(x)), k, S.CONTRAST, frame.acquisition(), M.N, execution_backend='cpu')
        rows.append(F.shape_jacobian(state, np.eye(M.N)).reshape(-1, M.N)@normal)
    rows = np.vstack(rows)
    return np.vstack((rows.real, rows.imag))


def check_7(model, setting):
    print(f'Check 7: the port\'s sensitivity path (pass at {TOLERANCE:.0e} relative)')
    worst, step = 0.0, 1e-5
    for name, x in curves(setting):
        for index in (5, 30):
            frame = setting.frames[index]
            on = np.ones(2*len(S.WAVENUMBERS)*frame.traces)
            _, port = model.linearize(model.check(x), frame, on)
            differences = np.stack([(model.forward(x + step*e, frame, on) - model.forward(x - step*e, frame, on))/(2*step)
                                    for e in np.eye(M.NX)], axis=1)
            route = toy_route(x, frame)
            # (c) what the methods use: residual and reduced sensitivity of _lin_job, against differences along the slider
            sigma, data = np.full(on.size, 3e-4), np.zeros(on.size)
            residual, reduced, A, _ = M._lin_job((x, frame, data, sigma, on))
            along = np.stack([(M._res_job((x + step*A[:, j], frame, data, sigma, on))
                               - M._res_job((x - step*A[:, j], frame, data, sigma, on)))/(2*step) for j in range(M.NA)], axis=1)
            values = relative(port, differences), relative(port, route), relative(reduced, along)
            worst = max(worst, *values)
            print(f'  {name}, antennas of frame {index}: vs centred differences {values[0]:.1e} | vs the toy\'s route (nodal, 96 nodes) {values[1]:.1e}'
                  f' | reduced, vs differences along the slider {values[2]:.1e}')
    # Two wavenumbers switched on: the third block of the data and of the sensitivity is zero, the rest is unchanged.
    x, frame = curves(setting)[1][1], setting.frames[5]
    on = np.ones(2*len(S.WAVENUMBERS)*frame.traces)
    two = np.tile(np.repeat([1., 1., 0.], frame.traces), 2)
    full, part = model.linearize(x, frame, on), model.linearize(x, frame, two)
    same = max(np.abs((full[0] - part[0])*two).max(), np.abs((full[1] - part[1])*two[:, None]).max())
    blank = max(np.abs(part[0]*(1 - two)).max(), np.abs(part[1]*(1 - two)[:, None]).max())
    print(f'  two wavenumbers on: switched-on part differs from the full solve by {same:.1e}; switched-off part is {blank:.1e}')
    return worst <= TOLERANCE and same <= 1e-12 and blank == 0.0, worst


def main():
    started = time.time()
    model = M.use(ProjectModel())
    setting = S.SETTINGS['B']()
    check_6(model, setting)
    passed, worst = check_7(model, setting)
    print(f"check 7: largest relative difference {worst:.1e}; {'PASSED' if passed else 'FAILED'}; {time.time()-started:.0f} s")
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
