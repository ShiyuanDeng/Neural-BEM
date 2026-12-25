"""Development seeds only: the coordinator's check D. Refit stored passing ends in the 7-number family plus c_-3.

A check made for the plan, not the experiment's code. The family 'seven' is `z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it}`;
'with_c3' adds `c_-3 e^{-3it}`, the next normal-move harmonic on a circle (9 outline numbers, p = 10 with log permittivity).
Each end starts from the family outline nearest to the stored one, or from the stored outline cut to the family's orders.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse import Observation  # noqa: E402
from bem_inverse.forward_solvers import modal_muller  # noqa: E402

from experiments.tell_missed_from_ambiguous import checks as C  # noqa: E402
from experiments.tell_missed_from_ambiguous import label as L  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_fit as X  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_scene as S  # noqa: E402

FAMILIES = {'seven': (0, 1, -1, -2), 'with_c3': (0, 1, -1, -2, -3)}
BAND = 3
ONLY = os.environ.get('ONLY_FAMILY')          # run one family only; each line then holds that family alone


def coefficients(q, orders):
    """Coefficients c_-3..c_3 in metres from the outline numbers: x0, y0, r, then real and imaginary parts in the family's order."""
    c, at = np.zeros(2*BAND+1, complex), 3
    c[BAND], c[BAND+1] = complex(q[0], q[1]), q[2]
    for order in orders[2:]:
        c[BAND+order] = complex(q[at], q[at+1])
        at += 2
    return c


def directions(orders):
    columns = []
    for order in orders:
        unit = np.zeros(2*BAND+1, complex)
        unit[BAND+order] = 1
        columns += [unit] if order == 1 else [unit, 1j*unit]
    return np.column_stack(columns)


def numbers(c, orders, permittivity):
    """q from coefficients c_-3..c_3, after turning the start point so that c_1 is real."""
    c = c*np.exp(-1j*np.arange(-BAND, BAND+1)*np.angle(c[BAND+1]))
    q = [c[BAND].real, c[BAND].imag, c[BAND+1].real]
    for order in orders[2:]:
        q += [c[BAND+order].real, c[BAND+order].imag]
    return np.array(q+[np.log(permittivity)])


def cut(state, orders):
    band = len(state.coefficients)//2
    kept = np.zeros(2*BAND+1, complex)
    for order in orders:
        kept[BAND+order] = state.coefficients[band+order]
    return numbers(kept, orders, state.permittivity)


def nearest(state, orders, rounds=40, nodes=512, fine=4096):
    """The family outline nearest to the stored one (closest points, then least squares, repeated), and the largest gap in metres."""
    c, band = state.coefficients, len(state.coefficients)//2
    stored, own = np.arange(-band, band+1), np.array(sorted(orders))
    t = 2*np.pi*np.arange(nodes)/nodes
    z = np.exp(1j*np.outer(t, stored))@c
    weight = np.sqrt(np.abs(np.exp(1j*np.outer(t, stored))@(1j*stored*c)))
    a = c[band+own].copy()
    table = np.exp(1j*np.outer(2*np.pi*np.arange(fine)/fine, own))
    for _ in range(rounds):
        at = np.abs(z[:, None]-(table@a)[None, :]).argmin(axis=1)
        a = np.linalg.lstsq(weight[:, None]*table[at], weight*z, rcond=None)[0]
    gap = np.abs(z[:, None]-(table@a)[None, :]).min(axis=1).max()
    full = np.zeros(2*BAND+1, complex)
    full[BAND+own] = a
    return numbers(full, orders, state.permittivity), float(gap)


def slowest(q, orders, nodes=4096):
    """Smallest speed of the outline's point over its mean speed: near zero at a cusp."""
    k = np.arange(-BAND, BAND+1)
    speed = np.abs(np.exp(1j*np.outer(2*np.pi*np.arange(nodes)/nodes, k))@(1j*k*coefficients(q, orders)))
    return float(speed.min()/speed.mean())


def evaluate(q, orders, traces, data, eta, context, jacobian=True, step=1e-6):
    """(S, r, J, state) at q, or None when the outline or the permittivity is not allowed."""
    state = S.State(coefficients(q, orders), float(np.exp(q[-1])))
    if S.state_problem(state) is not None:
        return None
    curve, antennas = X.package_curve(state), X.acquisition(traces)
    token = context.resolution_profile(curve.band)['production']
    contrast = state.permittivity/S.BACKGROUND_PERMITTIVITY
    space = SimpleNamespace(curve=curve, derivatives=directions(orders)/X.LENGTH)
    rows, blocks = [], []
    for f, row in zip(S.FREQUENCIES_HZ, data):
        obs = Observation(X.package_wavenumber(f), antennas, row, f, sigma_real_imag=eta)
        forward = modal_muller.forward_solve(curve, obs, contrast, token, context=context)
        rows.append(forward.prediction-row)
        if jacobian:
            block = context.derivative(forward, None, space)
            block = block.reshape(-1, block.shape[-1])
            up = modal_muller.forward_solve(curve, obs, contrast*np.exp(step), token, context=context).prediction
            down = modal_muller.forward_solve(curve, obs, contrast*np.exp(-step), token, context=context).prediction
            blocks.append(np.column_stack((block, (up-down)/(2*step))))
    residual = np.concatenate(rows)/eta
    r = np.concatenate((residual.real, residual.imag))
    if not jacobian:
        return float(r@r), r, None, state
    jac = np.concatenate(blocks)/eta
    return float(r@r), r, np.concatenate((jac.real, jac.imag)), state


def drop(J, r):
    """Predicted further drop of S in the linear model, g^T H^-1 g, by least squares on J itself."""
    fitted = J@np.linalg.lstsq(J, r, rcond=None)[0]
    return float(fitted@fitted)


def minimise(q, orders, traces, data, eta, iterations=200):
    context, damping, solves = X.physics(X.DEFAULT), 1e-3, 15
    now = evaluate(q, orders, traces, data, eta, context)
    if now is None:
        return dict(problem='start not allowed')
    start_S, stop, steps, refused = now[0], 'maximum_iterations', 0, 0
    path = [(now[0], slowest(q, orders), solves)]
    for _ in range(iterations):
        value, r, J, _ = now
        g, H = J.T@r, J.T@J
        if drop(J, r) <= 1e-8:
            stop = 'predicted drop below 1e-8'
            break
        moved, refused = False, 0
        while damping < 1e12:
            step = np.linalg.solve(H+damping*np.diag(np.diag(H)), -g)
            trial = evaluate(q+step, orders, traces, data, eta, context, jacobian=False)
            if trial is None:
                refused += 1
            else:
                solves += 5
                if trial[0] < value:
                    moved = True
                    break
            damping *= 10
        if not moved:
            stop = 'no decreasing step'
            break
        q, damping, steps = q+step, max(damping*0.3, 1e-12), steps+1
        now = evaluate(q, orders, traces, data, eta, context)
        solves += 15
        path.append((now[0], slowest(q, orders), solves))
    value, r, J, state = now
    H = J.T@J
    scale = np.sqrt(np.diag(H))
    return dict(problem=None, stop=stop, steps=steps, solves=solves, start_S=start_S, S=value, q=q.tolist(), area=state.area,
                permittivity=state.permittivity, predicted_drop=drop(J, r), refused_in_last_step=refused, slowest=slowest(q, orders),
                scaled_singular_values=np.linalg.svd(J/scale, compute_uv=False).tolist(), H=H.tolist(), path=path)


def one(task):
    folder, case, index = task
    kept = L.prepare(folder, case)
    record = json.loads((Path(folder)/f'start_{index:04d}.json').read_text())
    state = S.State.from_record(record['state'])
    line = dict(seed=case[0], layout=case[1], index=index, stored_misfit=record['misfit'], stored_area=record['area'],
                stored_permittivity=state.permittivity)
    for family, orders in FAMILIES.items():
        if ONLY and family != ONLY:
            continue
        clock = perf_counter()
        try:
            near, gap = nearest(state, orders)
            fit = minimise(near, orders, kept['traces'], kept['data'], kept['eta'])
            used = 'nearest'
            if fit['problem'] is not None:
                fit, used = minimise(cut(state, orders), orders, kept['traces'], kept['data'], kept['eta']), 'cut'
            line[family] = dict(fit, start=used, gap=gap)
        except Exception as exc:
            line[family] = dict(problem=repr(exc)[:300])
        line[family]['seconds'] = perf_counter()-clock
    return line


def main():
    run, out, workers = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    cases = [(int(a), b) for a, b in (item.split(':') for item in sys.argv[4:])]
    tasks = []
    for case in cases:
        folder = L.case_folder(run, case)
        tasks += [(str(folder), case, r['index']) for r in L.read_records(folder, 200) if C.passes(r)]
    print(len(tasks), 'states', flush=True)
    clock = perf_counter()
    with ProcessPoolExecutor(workers) as pool, out.open('w') as handle:
        for line in pool.map(one, tasks):
            handle.write(json.dumps(line)+'\n')
            handle.flush()
    print('wall seconds', perf_counter()-clock)


if __name__ == '__main__':
    main()
