"""Prototype on DEVELOPMENT seeds only: refit stored passing ends inside one fixed outline family.

Family 'band2': z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it} + c_2 e^{2it}, r real (the start-point shift is fixed):
nine outline numbers, the family the simulated objects were drawn from. Family 'no_c2': the same without c_2 (seven numbers).
The last unknown is log permittivity. A plain Levenberg-Marquardt loop on S, exact derivatives from the solver.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse import FourierCurve, Observation  # noqa: E402
from bem_inverse.forward_solvers import modal_muller  # noqa: E402

from experiments.tell_missed_from_ambiguous import checks as C  # noqa: E402
from experiments.tell_missed_from_ambiguous import label as L  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_fit as X  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_scene as S  # noqa: E402

ORDERS = {'band2': (0, 1, -1, -2, 2), 'no_c2': (0, 1, -1, -2)}


def coefficients(q, family):
    """Band-2 coefficients c_-2..c_2 in metres from the outline numbers (x0, y0, r, then real and imaginary parts)."""
    c, shape, at = np.zeros(5, complex), q[:-1], 3
    c[2], c[3] = complex(shape[0], shape[1]), shape[2]
    for order in ORDERS[family][2:]:
        c[order+2] = complex(shape[at], shape[at+1])
        at += 2
    return c


def directions(family):
    """dc/dq for each outline number: (5, numbers), complex."""
    columns = []
    for order in ORDERS[family]:
        unit = np.zeros(5, complex)
        unit[order+2] = 1
        columns += [unit] if order == 1 else [unit, 1j*unit]
    return np.column_stack(columns)


def project(state, family):
    """A start inside the family from any stored outline: crop to band 2, turn the start point so that c_1 is real."""
    c, band = state.coefficients, len(state.coefficients)//2
    c = c[band-2:band+3]*np.exp(-1j*np.arange(-2, 3)*np.angle(c[band+1]))
    q = [c[2].real, c[2].imag, c[3].real]
    for order in ORDERS[family][2:]:
        q += [c[order+2].real, c[order+2].imag]
    return np.array(q+[np.log(state.permittivity)])


def evaluate(q, family, traces, data, eta, context, jacobian=True, step=1e-6):
    """(S, r, J, state) at q, or None when the outline or the permittivity is not allowed."""
    state = S.State(coefficients(q, family), float(np.exp(q[-1])))
    if S.state_problem(state) is not None:
        return None
    curve, antennas = X.package_curve(state), X.acquisition(traces)
    token = context.resolution_profile(curve.band)['production']
    contrast = state.permittivity/S.BACKGROUND_PERMITTIVITY
    space = SimpleNamespace(curve=curve, derivatives=directions(family)/X.LENGTH)
    rows, blocks = [], []
    for f, row in zip(S.FREQUENCIES_HZ, data):
        obs = Observation(X.package_wavenumber(f), antennas, row, f, sigma_real_imag=eta)
        forward = modal_muller.forward_solve(curve, obs, contrast, token, context=context)
        rows.append(forward.prediction-row)
        if jacobian:
            block = context.derivative(forward, None, space)
            block = block.reshape(-1, block.shape[-1])
            up = modal_muller.forward_solve(curve, obs, contrast*np.exp(step), token, context=context).prediction
            blocks.append(np.column_stack((block, (up-forward.prediction)/step)))
    residual = np.concatenate(rows)/eta
    r = np.concatenate((residual.real, residual.imag))
    if not jacobian:
        return float(r@r), r, None, state
    jac = np.concatenate(blocks)/eta
    return float(r@r), r, np.concatenate((jac.real, jac.imag)), state


def minimise(q, family, traces, data, eta, iterations=80):
    context, damping, solves = X.physics(X.DEFAULT), 1e-3, 0
    now = evaluate(q, family, traces, data, eta, context)
    if now is None:
        return dict(problem='start not allowed')
    solves += 10
    stop, steps = 'maximum_iterations', 0
    for _ in range(iterations):
        value, r, J, _ = now
        g, H = J.T@r, J.T@J
        decrement = float(g@np.linalg.lstsq(H, g, rcond=None)[0])
        if decrement <= 1e-8:
            stop = 'predicted drop below 1e-8'
            break
        moved = False
        while damping < 1e12:
            step = np.linalg.solve(H+damping*np.diag(np.diag(H)), -g)
            trial = evaluate(q+step, family, traces, data, eta, context, jacobian=False)
            solves += 5
            if trial is not None and trial[0] < value:
                moved = True
                break
            damping *= 10
        if not moved:
            stop = 'no decreasing step'
            break
        q, damping, steps = q+step, max(damping*0.3, 1e-12), steps+1
        now = evaluate(q, family, traces, data, eta, context)
        solves += 5
    value, r, J, state = now
    g, H = J.T@r, J.T@J
    return dict(problem=None, stop=stop, steps=steps, solves=solves, S=value, q=q.tolist(), area=state.area, permittivity=state.permittivity,
                predicted_drop=float(g@np.linalg.lstsq(H, g, rcond=None)[0]), eigenvalues=np.linalg.eigvalsh(H).tolist(),
                scaled_eigenvalues=np.linalg.eigvalsh(H/np.sqrt(np.outer(np.diag(H), np.diag(H)))).tolist(), H=H.tolist())


def one(task):
    folder, case, index = task
    kept = L.prepare(folder, case)
    record = json.loads((Path(folder)/f'start_{index:04d}.json').read_text())
    state = S.State.from_record(record['state'])
    line = dict(seed=case[0], layout=case[1], index=index, stored_misfit=record['misfit'], stored_area=record['area'],
                stored_permittivity=state.permittivity)
    for family in ORDERS:
        clock = perf_counter()
        try:
            start = project(state, family)
            first = evaluate(start, family, kept['traces'], kept['data'], kept['eta'], X.physics(X.DEFAULT), jacobian=False)
            line[family] = dict(minimise(start, family, kept['traces'], kept['data'], kept['eta']), start_S=None if first is None else first[0])
        except Exception as exc:
            line[family] = dict(problem=repr(exc)[:300])
        line[family]['seconds'] = perf_counter()-clock
    return line


def main():
    run, out, workers, limit = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    cases = [(int(a), b) for a, b in (item.split(':') for item in sys.argv[5:])]
    tasks = []
    for case in cases:
        folder = L.case_folder(run, case)
        good = [r['index'] for r in L.read_records(folder, 200) if C.passes(r)][:limit]
        tasks += [(str(folder), case, i) for i in good]
    print(len(tasks), 'states', flush=True)
    clock = perf_counter()
    with ProcessPoolExecutor(workers) as pool, out.open('w') as handle:
        for line in pool.map(one, tasks):
            handle.write(json.dumps(line)+'\n')
            handle.flush()
    print('wall seconds', perf_counter()-clock)


if __name__ == '__main__':
    main()
