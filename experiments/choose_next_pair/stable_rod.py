"""Activity 49. Acquired-only roughness inference and deletion-robust design."""
from pathlib import Path
import sys
from time import perf_counter
import traceback

import numpy as np
from scipy.integrate import quad_vec, quad

from bem_inverse.io import digest, read, write
from . import shared_rod_error as G

C, F, R, W = G.C, G.F, G.R, G.W
OUT = Path('results/active_sensing/2026-12-31_stabilize_rod_outline')
PLAN = Path('docs/iterations/choose_measurements_actively/49_stabilize_rod_outline/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())
PREVIOUS = G.OUT/'closed.json'


def previous(path):
    assert digest(path) == read(PREVIOUS)['sha256'][str(path.relative_to(G.OUT))]
    return read(path)


def width_posterior(s, z):
    """Integrate out normalized Gaussian detail, then integrate its common scale."""
    def likelihood(t):
        variance = 1+(t*s)**2
        return np.exp(-.5*(t*t+np.sum(np.log(variance)+z*z/variance)))

    moments, error = quad_vec(lambda t: likelihood(t)*np.array([1., t*t]), 0., np.inf,
                              epsabs=1.e-20, epsrel=1.e-10)
    tau = np.sqrt(moments[1]/moments[0])
    # Different variable, independent quadrature and finite tail bound from the prior.
    alt = [quad(lambda u: likelihood(np.exp(u))*np.exp(k*u), -40., 3.,
                epsabs=1.e-20, epsrel=1.e-10)[0] for k in (1, 3)]
    check = np.sqrt(alt[1]/alt[0])
    np.testing.assert_allclose(tau, check, rtol=1.e-7)
    return dict(width=tau, log_coordinate_check=check, quadrature_error=error, singular=s, residual=z)


def width(model, x, keys, data):
    pred, jac = model.blocks(x, keys, data)
    j = jac.reshape(-1, len(x))
    r = C.real_blocks(((pred-data)/F.working(data)[:, None])[..., None]).ravel()
    offset = r-j[:, 4:-2]@x[4:-2]
    nuisance = j[:, [0, 1, 2, 3, -2, -1]]
    shape = j[:, 4:-2]*model.prior[4:-2]
    projected = shape-nuisance@np.linalg.lstsq(nuisance, shape, rcond=None)[0]
    u, s, _ = np.linalg.svd(projected, full_matrices=False)
    keep = s > 1.e-10*s.max()
    return width_posterior(s[keep], u[:, keep].T@offset)


def risk(model, x, keys, data):
    """Trace in mm² of radial boundary displacement, worst current-link deletion."""
    tic = perf_counter()
    candidates = tuple(k for k in F.POOL if k not in keys)
    _, jac = model.blocks(x, keys+candidates, data)
    n, p = len(keys), len(x)
    J = jac*model.prior
    past, future = J[:n], J[n:]
    gram = past.transpose(0, 2, 1)@past
    before = np.eye(p)+gram.sum(axis=0)-gram
    updates = future.transpose(0, 2, 1)@future
    weights = np.r_[.5, .5, 1., 0., np.full(p-6, .5), 0., 0.]*(400*model.prior)**2

    def trace(matrix):
        return np.diagonal(matrix, axis1=-2, axis2=-1)@weights

    baseline = trace(np.linalg.inv(before))
    risks = np.stack([trace(np.linalg.inv(h+updates)) for h in before])
    reductions = baseline.max()-risks.max(axis=0)
    best = reductions.argmax()
    seconds = perf_counter()-tic
    # Woodbury update in the 10-dimensional observation space.
    checks = []
    for h in before:
        cov = np.linalg.inv(h)
        b = future@cov
        bt = b.transpose(0, 2, 1)
        updated = cov-bt@np.linalg.solve(np.eye(10)+future@bt, b)
        checks.append(trace(updated))
    np.testing.assert_allclose(risks, checks, rtol=1.e-8, atol=1.e-8)
    assert best == np.array(checks).max(axis=0).argmin()
    assert set(candidates) == set(F.ALL)-set(F.HELD)-set(keys)
    return dict(reveal=[candidates[best]], gain=reductions[best], seconds=seconds, x=x, keys=keys,
                candidates=candidates, gains=reductions, baseline=baseline, post=risks[:, best],
                units='reduction of worst deleted radial variance, mm^2',
                max_check=abs(risks-checks).max(), chosen=F.utc())


class Stable(G.Shared):
    choose = risk

    def __init__(self, inferred):
        super().__init__()
        self.inferred = inferred

    def prepare(self, x, keys, data):
        info = width(self, x, keys, data) if self.inferred else dict(width=1.)
        self.prior[4:-2] *= info['width']
        self.slope[4:-2, 4:-2] /= info['width']
        return info


def run(name, inferred, design, table, start, cache):
    folder = OUT/name
    x = G.Shared().initial(np.array(start['q']))
    keys, data = F.START, F.unpack(R.prior_read(R.START)['values'])
    stages = []
    fit_time = start['warmup_seconds']+start['transfer_seconds']
    choice_time, steps, trials = 0., start['warmup_steps'], 0
    for n in range(3, 7):
        if n > 3:
            if design == 'replay48':
                obs = previous(G.OUT/f'online/obs_{n}.json')
                np.testing.assert_array_equal(obs['keys'][:-1], keys)
                np.testing.assert_array_equal(F.unpack(obs['values'])[:, :-1], data)
                keys, data = tuple(map(tuple, obs['keys'])), F.unpack(obs['values'])
            else:
                keys, data, dt = G.receive(folder, model, x, design, keys, data, table)
                choice_time += dt
        assert len(set(keys)) == len(keys) == n and set(keys) <= set(F.POOL)
        write(folder/f'obs_{n}.json', dict(keys=keys, values=F.pack(data)))
        key = inferred, keys, data.tobytes(), x.tobytes()
        model = Stable(inferred)
        if key not in cache:
            tic = perf_counter()
            meta = model.prepare(x, keys, data)
            extra = perf_counter()-tic
            rec, path = G.stage(folder, model, x, keys, data, {})
            rec.update(width=meta, width_s=extra, seconds=rec['seconds']+extra)
            write(path, rec)
            cache[key] = path
        else:
            path = cache[key]
            rec = read(path)
            if inferred:
                np.testing.assert_allclose(model.prepare(x, keys, data)['width'], rec['width']['width'])
        np.testing.assert_array_equal(x, rec['start'])
        np.testing.assert_array_equal(keys, rec['keys'])
        x = np.array(rec['x'])
        fit_time += rec['seconds']
        steps += rec['steps']
        trials += len(rec['trials'])
        stages.append(dict(file=path, n=n, steps=steps, trials=trials, fit_s=fit_time, choice_s=choice_time,
                           acquired=rec['relative_errors'][1], settled=rec['settled'],
                           width=rec.get('width', {}).get('width', 1.)))
    q = model.lift@x
    assert steps == 3+sum(read(s['file'])['steps'] for s in stages)
    np.testing.assert_allclose(fit_time, sum(read(s['file'])['seconds'] for s in stages)
                               +start['warmup_seconds']+start['transfer_seconds'])
    np.testing.assert_allclose(choice_time, sum(read(p)['seconds'] for p in folder.glob('choice_*.json')))
    info = model.diagnostic(x, keys, data)
    write(folder/'return.json', dict(stages=stages, keys=keys, x=x, q=q, diagnostic=info))
    print(name, stages[-1], 'eps', F.eps(q), 'shift',
          np.linalg.norm(info['deletion_shifts_mm'], axis=1).max(), flush=True)


def freeze():
    OUT.mkdir(parents=True, exist_ok=False)
    inputs = {str(p): digest(p) for p in (SOURCE, PLAN, G.SOURCE, C.SOURCE, PREVIOUS, R.PRIOR,
              Path(F.__file__), Path(R.__file__), Path(W.__file__))}
    state = dict(started=F.utc(), inputs=inputs, threads=F.torch.get_num_threads(), paths=[], failures={})
    write(OUT/'state.json', state)
    try:
        assert state['threads'] == 1
        table, model, cache = F.Table(), G.Shared(), {}
        start = R.start_state(table)
        write(OUT/'start.json', dict(start, raw_sha256=table.sha, calibration=W.OUT/'calibration.json'))
        # Reuse identical 48 prefixes when the original width is retained.
        known = previous(G.OUT/'online/fit_3.json')
        data = F.unpack(R.prior_read(R.START)['values'])
        cache[False, F.START, data.tobytes(), np.array(known['start']).tobytes()] = G.OUT/'online/fit_3.json'
        for inferred, design in [(False, 'online'), (True, 'online'), (True, 'fixed'), (True, 'replay48')]:
            name = ('inferred_' if inferred else 'original_')+design
            try:
                run(name, inferred, design, table, start, cache)
                state['paths'].append(name)
            except Exception:
                state['failures'][name] = traceback.format_exc()
                print(state['failures'][name])
            write(OUT/'reveals.json', table.parsed)
            write(OUT/'state.json', state)
        state.update(returns=F.utc(), distinct_stages=len(cache), reused_from_48=1)
        assert len(cache) <= 14 and all(set(rec['keys']) <= set(F.POOL) for rec in table.parsed)
        for name in state['paths']:
            folder = OUT/name
            row = read(folder/'return.json')
            pred = {}
            for fine, label in [(False, 'coarse'), (True, 'predicted')]:
                value = F.fields(np.array(row['q']), F.HELD, fine=fine)[0]
                pred[label] = F.pack(model.predict(value, np.array(row['x'])))
                pred['physical_'+label] = F.pack(value)
            write(folder/'predictions.json', dict(keys=F.HELD, **pred))
    except Exception:
        state['failures']['batch'] = traceback.format_exc()
        raise
    finally:
        write(OUT/'state.json', state)
    files = {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*.json'))}
    write(OUT/'closed.json', dict(closed=F.utc(), sha256=files))


if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:
        freeze()
    elif sys.argv[1:] == ['score']:
        G.OUT = OUT  # Process-local use of the identical score and unscaled report.
        G.score()
    else:
        raise SystemExit('freeze or score')
