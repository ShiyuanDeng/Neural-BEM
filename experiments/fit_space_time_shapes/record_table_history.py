"""One draw's table fit again, with the curves at its start and after every accepted step. Not hashed.

For a picture of how the joint table reaches its answer. The driver's table has two parts, and both are
recorded: the fixed change-penalty solve from the start circle (the table's start; two wavenumber stages),
and the table solve from the projection of that result on the time functions (one stage, all wavenumbers).

The methods code runs unchanged (``methods.run_penalty``, ``methods.run_table``, called as the driver calls
them). Nothing is copied: at run time this file wraps ``methods.pmap`` to look at what the method does. Each
iteration of both solves linearizes at its current curves, which are the start or the result of the last
accepted step, so those calls give the history; the returned curves close each stage.

The table part projects the **saved** change-penalty record, as the driver does. The output states the
largest difference of the final curves from the saved records.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.record_table_history --setting B \
        --noise 0.05 --draw 0 --name table_leg_nt3 --run-date 2026-12-21
"""
import argparse
import hashlib
import json
import time
from pathlib import Path

from . import run_setting as R                      # sets one thread per process before NumPy is imported

import numpy as np  # noqa: E402

from . import methods as M  # noqa: E402

SCRIPT = dict(file='experiments/fit_space_time_shapes/record_table_history.py',
              sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def watched(P, run):
    """Run ``run()``; return its result and the states it linearized at, in order."""
    seen, plain = [], M.pmap

    def pmap(function, jobs):
        jobs = list(jobs)
        out = plain(function, jobs)
        if function is M._lin_job:
            data = sum(float(job[4].sum()) for job in jobs)
            seen.append(dict(X=np.array([job[0] for job in jobs]),
                             wavenumbers_on=int(M.MODEL._switched_on(jobs[0][1], jobs[0][4])),
                             misfit_on=float(sum(np.sum(item[0]**2) for item in out)/data)))
        return out

    M.pmap = pmap
    try:
        result = run()
    finally:
        M.pmap = plain
    return result, seen


def states(P, seen, final, part):
    """The start and every accepted step of each wavenumber stage, with the final curves closing the last one."""
    stages = []
    for item in seen:
        if not stages or stages[-1]['wavenumbers_on'] != item['wavenumbers_on']:
            stages.append(dict(part=part, wavenumbers_on=item['wavenumbers_on'], states=[]))
        stages[-1]['states'].append(dict(
            step=len(stages[-1]['states']), kind='start of the stage' if not stages[-1]['states'] else 'after an accepted step',
            misfit_over_noise_squared_on_these_wavenumbers=item['misfit_on'], X=item['X']))
    last = stages[-1]['states']
    if not np.array_equal(last[-1]['X'], final):         # the last accepted step is never linearized at
        last.append(dict(step=len(last), kind='after an accepted step', misfit_over_noise_squared_on_these_wavenumbers=None,
                         X=np.array(final)))
    for stage in stages:
        for state in stage['states']:
            errors = P.errs(state['X'])
            state.update(error=errors.tolist(), mean_error=float(errors.mean()), X=state['X'].tolist())
    return stages


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', required=True)
    parser.add_argument('--noise', type=float, required=True)
    parser.add_argument('--draw', type=int, required=True)
    parser.add_argument('--name', required=True, help='a table task, for example table_leg_nt3')
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--solver', default='modal_muller')
    arguments = parser.parse_args()
    spec = dict(setting=arguments.setting, noise=arguments.noise, draw=arguments.draw, name=arguments.name,
                run_date=arguments.run_date, solver=arguments.solver)
    method, options = R.parse(arguments.name)
    assert method == 'table', arguments.name
    start_spec = dict(spec, name=f'penalty_mu{M.MU_START:g}')
    saved_table = json.loads(R.record_path(spec).read_text())
    saved_start = json.loads(R.record_path(start_spec).read_text())
    forward = R.model(arguments.solver)
    forward.clear()
    P, x0, _ = R.problem(spec)
    began = time.perf_counter()

    (X1, _), seen = watched(P, lambda: M.run_penalty(P, x0, M.MU_START))             # as the driver's penalty branch
    part_1 = states(P, seen, X1, 'the fixed change-penalty solve from the start circle')
    seconds_1, counts_1 = time.perf_counter()-began, forward.counts()

    Z = R.time_functions(P, options['basis'], options['nt'])
    X0 = M.proj(np.array(saved_start['X']), Z)                                       # the saved record, as the driver
    (X2, misfit), seen = watched(P, lambda: M.run_table(P, x0, Z, nit=(40,), stages=(len(M.MODEL.wavenumbers),), X0=X0))
    part_2 = states(P, seen, X2, 'the table solve from the projected change-penalty result')
    seconds, counts = time.perf_counter()-began, forward.counts()

    out = dict(
        what='curves at the start and after every accepted step of one table fit, both of its parts',
        spec=spec, time_terms=int(Z.shape[1]), frames=P.W, frame_times=P.tt.tolist(), script=SCRIPT, code=R.code_state(),
        layout=('stages[i].states[j].X[f] is the stored curve of frame f (the 34 numbers of the records\' X); '
                'error[f] is the E1 score of that frame; misfit is the mean squared residual in noise units on the '
                'wavenumbers switched on in that stage, at that state (none for a closing state, which is not '
                'linearized at). The last accepted step of a stage can appear only as the start of the next stage'),
        stages=part_1+part_2,
        against_the_saved_records=dict(
            change_penalty=dict(largest_difference_in_the_final_curves=float(np.abs(X1-np.array(saved_start['X'])).max()),
                                saved_mean_error=saved_start['mean_error'], this_mean_error=float(P.errs(X1).mean())),
            table=dict(largest_difference_in_the_final_curves=float(np.abs(X2-np.array(saved_table['X'])).max()),
                       saved_mean_error=saved_table['mean_error'], this_mean_error=float(P.errs(X2).mean()),
                       saved_reported_misfit=saved_table['reported_misfit'], this_reported_misfit=float(misfit))),
        seconds=dict(change_penalty=seconds_1, both=seconds), counts=dict(change_penalty=counts_1, both=counts),
        finished=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    target = R.record_path(spec).with_name(f'{arguments.name}_history.json')
    target.write_text(json.dumps(out))
    print(f"wrote {target}")
    for stage in out['stages']:
        print(f"  {stage['part']}, {stage['wavenumbers_on']} wavenumbers: {len(stage['states'])} states, mean error "
              f"{stage['states'][0]['mean_error']:.4f} to {stage['states'][-1]['mean_error']:.4f}")
    print(json.dumps(out['against_the_saved_records'], indent=1))
    print(f"seconds {seconds:.0f}; solves {counts['solves']}; module hashes equal to the saved table record's: "
          f"{out['code']['sha256'] == saved_table['code']['sha256']}")


if __name__ == '__main__':
    main()
