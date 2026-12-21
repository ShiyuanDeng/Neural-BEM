"""How much of the shape the data can see at the truth: the toy's linear predictions, on the project solver.

A reading, not a fit: no method runs and no noise draw enters. It is the toy's ``predicted`` and
``predicted_alone`` (``verify_settings.py``), with the forward model in the slot. At the band-8
arclength fit of every frame's truth it takes the sensitivity F of that frame's data, in units of
the noise, to the 13 normal-move amplitudes, and asks what a linear solve around the truth could
recover, with the toy's weak prior of size ``TAU`` on every unknown:

- ``alone``: each frame by itself. "Seen" counts the directions whose data beat the prior
  (eigenvalues of F'F above 1/TAU^2). A frame cannot see more directions than it has real data.
- ``table``: all frames tied to the time functions Z. The noise part is the rms normal move that
  the noise leaves undetermined; the floor is what Z cannot represent of the true motion. One
  constant time function (n_t = 1) is the window read as one shape; no table fit tries it.

What it says is limited (review of plan 02): it is the local uncertainty at the truth under a chosen
prior. A small value can go with a poor fit in time or with another shape that fits the data. It is
compared at the same time functions and term count, with the floor beside it.

With no data at all the prior alone gives ``no_data``. Plan: activity 02 of
docs/iterations/assess_space_time_fourier_shapes, "The added reading".

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.information --settings D B \
        --noise 0.05 --run-date 2026-12-21
"""
import argparse
import hashlib
import json
import time

from .parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from . import methods as M  # noqa: E402
from .toy_slider import arclength_fit  # noqa: E402

TAU = 0.3                                   # the toy's prior size on every unknown (verify_settings.py)
TIME_FUNCTIONS = dict(leg=(1, 2, 3, 4, 5), cos=(2, 3, 4, 5, 6))
MODULES = ('information', 'methods', 'toy_slider', 'project_model', 'frame_forward', 'scene')


def at_truth(P):
    """Band-8 arclength fits of the truths, and each frame's sensitivity F there (data in noise units)."""
    fits = np.array([arclength_fit(P.dense(fr), M.K) for fr in P.frames])
    lin = [M._lin_job(job) for job in P.jobs(fits, P.wts(len(M.MODEL.wavenumbers)))]
    if any(line is None for line in lin):
        raise M.Refused('a truth fit cannot be evaluated')
    return fits, [line[1] for line in lin]


def _normal_rms(covariance):
    """Mean square of the normal move over the nodes, for a covariance of the 13 amplitudes."""
    return float(np.mean(np.einsum('nl,lk,nk->n', M.PSI, covariance, M.PSI)))


def no_data(tau=TAU):
    """What the prior alone leaves: the rms normal move with no data."""
    return float(np.sqrt(_normal_rms(np.eye(M.NA)*tau**2)))


def alone(sensitivities, tau=TAU):
    """Each frame by itself: predicted rms error, and the directions seen per frame."""
    variances, seen = [], []
    for F in sensitivities:
        variances.append(_normal_rms(np.linalg.inv(F.T@F + np.eye(M.NA)/tau**2)))
        seen.append(int(np.sum(np.linalg.eigvalsh(F.T@F) > 1/tau**2)))
    return dict(predicted_error=float(np.sqrt(np.mean(variances))), seen_per_frame=seen,
                seen_mean=float(np.mean(seen)), unknowns_per_frame=M.NA, real_data_per_frame=int(sensitivities[0].shape[0]))


def table(P, fits, sensitivities, Z, tau=TAU):
    """All frames tied to the time functions Z: noise part, time-truncation floor, directions seen."""
    terms = Z.shape[1]
    data = np.zeros((terms*M.NA, terms*M.NA))
    for f, F in enumerate(sensitivities):
        data += np.kron(np.outer(Z[f], Z[f]), F.T@F)
    covariance = np.linalg.inv(data + np.eye(terms*M.NA)/tau**2)
    variances = []
    for f in range(P.W):
        to_frame = np.kron(Z[f][None, :], np.eye(M.NA))
        variances.append(_normal_rms(to_frame@covariance@to_frame.T))
    return dict(time_terms=int(terms), unknowns=int(terms*M.NA),
                noise_part=float(np.sqrt(np.mean(variances))), floor=float(P.errs(M.proj(fits, Z)).mean()),
                seen=int(np.sum(np.linalg.eigvalsh(data) > 1/tau**2)))


def reading(P, tau=TAU):
    fits, sensitivities = at_truth(P)
    out = dict(tau=tau, no_data=no_data(tau), frames=P.W, fit_error=float(P.errs(fits).mean()),
               alone=alone(sensitivities, tau), table={})
    for basis, counts in TIME_FUNCTIONS.items():
        make = M.leg_time if basis == 'leg' else M.cos_time
        out['table'][basis] = [table(P, fits, sensitivities, make(P.tt, n), tau) for n in counts]
    return out


def main():
    from . import run_setting as R
    parser = argparse.ArgumentParser()
    parser.add_argument('--settings', nargs='+', required=True)
    parser.add_argument('--noise', type=float, required=True)
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--solver', default='modal_muller')
    arguments = parser.parse_args()
    for setting in arguments.settings:
        started = time.perf_counter()
        spec = dict(setting=setting, noise=arguments.noise, draw=0, run_date=arguments.run_date, solver=arguments.solver)
        forward = R.model(arguments.solver)
        forward.clear()
        P, _, _ = R.problem(spec)             # the draw only sets the noisy data, which this reading never uses
        out = dict(setting=setting, noise=arguments.noise, solver=arguments.solver, **reading(P),
                   noise_per_wavenumber=P.sig_k.tolist(), counts=forward.counts(),
                   seconds=time.perf_counter()-started, head=R.code_state()['head'],
                   sha256={name: hashlib.sha256((R.ROOT/f'experiments/fit_space_time_shapes/{name}.py').read_bytes()).hexdigest()
                           for name in MODULES})
        target = R.folder(arguments.run_date, setting, arguments.noise)/'information_at_truth.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(out, indent=1))
        print(f"setting {setting}: each frame alone sees {out['alone']['seen_mean']:.1f} of {M.NA} directions "
              f"(predicted error {out['alone']['predicted_error']:.3f}; no data {out['no_data']:.3f}); "
              f"wrote {target.relative_to(R.ROOT)}")
        for basis, rows in out['table'].items():          # every count, as it is: no smallest value is picked
            print(f'   {basis} table, terms: noise part, floor, seen of unknowns | '
                  + ' | '.join(f"{row['time_terms']}: {row['noise_part']:.3f}, {row['floor']:.3f}, {row['seen']} of {row['unknowns']}"
                               for row in rows))

if __name__ == '__main__':
    main()
