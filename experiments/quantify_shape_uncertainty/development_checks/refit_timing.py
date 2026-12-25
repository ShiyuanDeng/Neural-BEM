"""Timing prototype on DEVELOPMENT seeds only (seeds below 100): refit stopped passing ends to a minimum, form J.

A check made for the plan, not the experiment's code. Reads a development run's case folders, writes one JSON line a state.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse import Observation  # noqa: E402
from bem_inverse.forward_solvers import modal_muller  # noqa: E402
from bem_inverse.geometry_update_methods.slider import SliderUpdate  # noqa: E402

from experiments.tell_missed_from_ambiguous import checks as C  # noqa: E402
from experiments.tell_missed_from_ambiguous import label as L  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_fit as X  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_scene as S  # noqa: E402

REFIT = X.FitSettings(noise_factor=0., stages='full_only', wall_limit=False, series_budget=X.SERIES_BUDGET)
MODES, STEP = 3, 1e-4


def linearise(state, traces, data, eta, *, fine=False, contrast_step=STEP):
    """S, r, J (N by 8, per metre and per unit log permittivity, in noise units), the slider space, and work counts."""
    context, curve, antennas = X.physics(REFIT, fine=fine), X.package_curve(state), X.acquisition(traces)
    token = context.resolution_profile(curve.band)['production']
    update = SliderUpdate(X.LENGTH, device='cpu')
    space = update.prepare(curve, MODES, curve.band)
    contrast = state.permittivity/S.BACKGROUND_PERMITTIVITY
    rows, blocks = [], []
    for f, row in zip(S.FREQUENCIES_HZ, data):
        obs = Observation(X.package_wavenumber(f), antennas, row, f, sigma_real_imag=eta)
        forward = modal_muller.forward_solve(curve, obs, contrast, token, context=context)
        block = context.derivative(forward, update, space)
        block = block.reshape(-1, block.shape[-1])
        up = modal_muller.forward_solve(curve, obs, contrast*np.exp(contrast_step), token, context=context).prediction
        down = modal_muller.forward_solve(curve, obs, contrast*np.exp(-contrast_step), token, context=context).prediction
        blocks.append(np.column_stack((block, (up-down)/(2*contrast_step))))
        rows.append(forward.prediction-row)
    residual = np.concatenate(rows)/eta
    jacobian = np.concatenate(blocks)/eta
    r = np.concatenate((residual.real, residual.imag))
    J = np.concatenate((jacobian.real, jacobian.imag))
    return float(r@r), r, J, space, update


def summary(state, traces, data, eta):
    """The numbers of one state: S, the predicted further drop D, eigenvalues of H, spreads of log area and log permittivity."""
    clock = perf_counter()
    S_, r, J, space, update = linearise(state, traces, data, eta)
    seconds = perf_counter()-clock
    g, H = J.T@r, J.T@J
    values = np.linalg.eigvalsh(H)
    out = dict(S=S_, jacobian_seconds=seconds, eigen_min=float(values[0]), eigen_max=float(values[-1]))
    try:
        Cov = np.linalg.inv(H)
        out['D'] = float(g@Cov@g)
        c = space.curve.coefficients
        modes = np.arange(-space.curve.band, space.curve.band+1)
        d_area = 2*np.pi*np.real((np.conj(c)*modes)@space.derivatives)        # package area per metre
        area = np.pi*np.sum(modes*np.abs(c)**2)
        grad = np.append(d_area/area, 0.)
        out.update(sd_log_area=float(np.sqrt(grad@Cov@grad)), sd_log_permittivity=float(np.sqrt(Cov[-1, -1])),
                   correlation=float(grad@Cov[:, -1]/np.sqrt(grad@Cov@grad*Cov[-1, -1])))
    except np.linalg.LinAlgError:
        out['D'] = None
    return out


def refit_one(task):
    folder, case, index = task
    kept = L.prepare(folder, case)
    record = json.loads((Path(folder)/f'start_{index:04d}.json').read_text())
    state = S.State.from_record(record['state'])
    traces, data, eta = kept['traces'], kept['data'], kept['eta']
    line = dict(seed=case[0], layout=case[1], index=index, stored_misfit=record['misfit'], stored_stop=record['stop'],
                stored_area=record['area'], stored_permittivity=state.permittivity, rounds=[])
    try:
        line['before'] = summary(state, traces, data, eta)
        for _ in range(4):
            result = X.fit_line(traces, data, eta, state, settings=REFIT)
            after = summary(result.state, traces, data, eta) if result.problem is None else None
            line['rounds'].append(dict(stop=result.stop, outcome=result.outcome, problem=result.problem, seconds=result.seconds,
                                       accepted=sum(s['accepted'] for s in result.stages), misfit=result.misfit,
                                       area=result.state.area, permittivity=result.state.permittivity,
                                       factorisations=result.work['factorisations'], met_budget=result.met_budget, after=after))
            state = result.state
            if after is None or after['D'] is None or after['D'] <= 0.01:
                break
        line['state'] = state.record()
    except Exception as exc:                                   # prototype only: note and go on
        line['error'] = repr(exc)
    return line


def main():
    run, out, workers, limit = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    cases = [(int(a), b) for a, b in (item.split(':') for item in sys.argv[5:])]
    tasks = []
    for case in cases:
        folder = L.case_folder(run, case)
        records = L.read_records(folder, 200)
        good = [r['index'] for r in records if C.passes(r)][:limit]
        tasks += [(str(folder), case, i) for i in good]
    print(len(tasks), 'refits', flush=True)
    clock = perf_counter()
    with ProcessPoolExecutor(workers) as pool, out.open('w') as handle:
        for line in pool.map(refit_one, tasks):
            handle.write(json.dumps(line)+'\n')
            handle.flush()
    print('wall seconds', perf_counter()-clock)


if __name__ == '__main__':
    main()
