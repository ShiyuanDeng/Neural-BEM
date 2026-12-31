"""Activity 50. Separate the phase shared by links of equal signed separation."""
from pathlib import Path
import sys
from time import perf_counter
import traceback

import numpy as np
from scipy.linalg import block_diag

from bem_inverse.io import digest, read, write
from . import stable_rod as S

G, C, R, F, W = S.G, S.C, S.R, S.F, S.W
OUT = Path('results/active_sensing/2026-12-31_check_rod_phase_and_position')
PLAN = Path('docs/iterations/choose_measurements_actively/50_check_rod_phase_and_position/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())
PREVIOUS = S.OUT/'closed.json'


def phase_position(data):
    """A far-field diagnostic for rotationally equivalent views. No fitted shape."""
    pos = F.locations(F.START)
    look = (pos/abs(pos)).sum(axis=1)
    diff = look-np.roll(look, -1)
    directions = -np.column_stack((diff.real, diff.imag))
    raw = np.angle(data*np.roll(data.conj(), -1, axis=1))
    angles = np.unwrap(raw, axis=0)
    closure = angles.sum(axis=1)
    slopes = np.angle(data[1:]*data[:-1].conj()*np.roll(data[1:].conj()*data[:-1], -1, axis=1))

    def position(k, phases):
        a = (k[:, None, None]*directions[None]).reshape(-1, 2)
        dx = np.linalg.lstsq(a, phases.ravel(), rcond=None)[0]
        return dict(mm=1000*dx, residual_rad=(a@dx-phases.ravel()).reshape(phases.shape))

    return dict(keys=F.START, ratios_rad=raw, unwrapped=angles, closure_rad=closure,
                all_frequencies=position(F.K, angles), adjacent=position(np.diff(F.K), slopes),
                by_frequency=[position(F.K[i:i+1], angles[i:i+1])['mm'] for i in range(len(F.K))],
                by_interval=[position(np.diff(F.K)[i:i+1], slopes[i:i+1])['mm'] for i in range(len(F.K)-1)])


def angular_bins(keys):
    tx, rx = np.array(keys).T-1
    bins = (rx-2*tx) % 72-12
    assert np.all((bins >= 0) & (bins < 49))
    return bins


class Phase(G.Shared):
    def __init__(self):
        super().__init__()
        self.lift = np.pad(self.lift, ((0, 0), (0, 49)))
        self.prior = np.r_[self.prior, np.full(49, F.WORKING_SCALE)]
        self.slope = block_diag(self.slope, np.eye(49)/F.WORKING_SCALE)

    def multiplier(self, x, keys):
        return 1+x[12]+1j*(x[13]+x[14+angular_bins(keys)])

    def blocks(self, x, keys, data, fine=False):
        value, jac = F.fields(self.lift@x, keys, fine=fine, derivative=True)
        gain = self.multiplier(x, keys)
        response = (jac@self.lift)*gain[None, :, None]
        response[..., 12] = value
        response[..., 13] = 1j*value
        response[:, np.arange(len(keys)), 14+angular_bins(keys)] = 1j*value
        return value*gain, C.real_blocks(response/F.working(data)[:, None, None])

    def support(self, x, keys, data):
        pred, jac = self.blocks(x, keys, data)
        j = jac.reshape(-1, len(x))
        r = C.real_blocks(((pred-data)/F.working(data)[:, None])[..., None]).ravel()
        nuisance = np.column_stack((j[:, :4], j[:, 12:]))
        shape = j[:, 4:12]*self.prior[4:12]
        projected = shape-nuisance@np.linalg.lstsq(nuisance, shape, rcond=1.e-10)[0]
        u, s, _ = np.linalg.svd(projected, full_matrices=False)
        keep = s > 1.e-10*s.max()
        info = S.width_posterior(s[keep], u[:, keep].T@(r-j[:, 4:12]@x[4:12]))
        self.set_width(info['width'])
        return info

    def set_width(self, width):
        self.prior[4:12] *= width
        self.slope[4:12, 4:12] /= width

    def diagnostic(self, x, keys, data):
        value, j = self.blocks(x, keys, data, True)
        r = C.real_blocks(((value-data)/F.working(data)[:, None])[..., None])[..., 0]
        errors = F.relative(value, data)
        raw = F.fields(self.lift@x, keys, fine=True)[0]
        unused = sorted(set(range(49))-set(angular_bins(keys)))
        assert np.max(abs(x[14:][unused])) < 1.e-10
        return dict(**C.linear_check(j, r, self.slope@x, self.slope),
                    deletion_shifts_mm=G.deletion(j, r, self.slope@x, self.slope),
                    rms=np.sqrt(np.mean(errors**2)), by_frequency=errors,
                    gain=[1+x[12], x[13]], multiplier=F.pack(self.multiplier(x, keys)),
                    separation_deg=60+5*angular_bins(keys), residual=F.pack(value-data),
                    raw_rms=np.sqrt(np.mean(F.relative(raw, data)**2)), radial_mm=x[4:12]*400)

    def choose(self, x, keys, data):
        tic = perf_counter()
        candidates = tuple(k for k in F.POOL if k not in keys)
        n = len(keys)
        _, jac = self.blocks(x, keys+candidates, data)
        # Unobserved separation coordinates have independent, identical priors.
        # For one possible purchase at a time only one such column is needed.
        used = sorted(set(angular_bins(keys)))
        cols = [*range(14), *(14+b for b in used)]
        missing = sorted(set(range(14, 63))-set(cols))
        j = jac*self.prior
        compressed = np.concatenate((j[..., cols], j[..., missing].sum(axis=2, keepdims=True)), axis=2)
        gram = compressed[:n].transpose(0, 2, 1)@compressed[:n]
        before = np.eye(len(cols)+1)+gram.sum(0)-gram
        future = compressed[n:]
        additions = future.transpose(0, 2, 1)@future
        weights = np.r_[.5, .5, 1., 0., np.full(8, .5)]*(400*self.prior[:12])**2

        def trace(matrix):
            return np.diagonal(matrix, axis1=-2, axis2=-1)[..., :12]@weights

        baseline = trace(np.linalg.inv(before))
        risks = np.stack([trace(np.linalg.inv(h+additions)) for h in before])
        gains = baseline.max()-risks.max(axis=0)
        best = gains.argmax()
        seconds = perf_counter()-tic
        # Independent uncompressed check of all choices in observation space.
        full = j[:n].transpose(0, 2, 1)@j[:n]
        checks = []
        for h in np.eye(len(x))+full.sum(0)-full:
            cov = np.linalg.inv(h)
            a = j[n:]@cov
            b = a[..., :12]
            updated = cov[:12, :12]-b.transpose(0, 2, 1)@np.linalg.solve(
                np.eye(10)+a@j[n:].transpose(0, 2, 1), b)
            checks.append(trace(updated))
        np.testing.assert_allclose(checks, risks, atol=1.e-8, rtol=1.e-8)
        assert best == np.array(checks).max(axis=0).argmin()
        assert set(candidates) == set(F.ALL)-set(F.HELD)-set(keys)
        return dict(reveal=[candidates[best]], gain=gains[best], seconds=seconds, x=x, keys=keys,
                    candidates=candidates, gains=gains, baseline=baseline, post=risks[:, best],
                    units='reduction of worst deleted radial variance, mm^2',
                    max_check=abs(risks-checks).max(), chosen=F.utc())


def run(design, table, start, cache):
    folder = OUT/design
    x = Phase().initial(np.array(start['q']))
    keys, data = F.START, F.unpack(R.prior_read(R.START)['values'])
    stages = []
    fit_time = start['warmup_seconds']+start['transfer_seconds']
    choice_time, steps, trials = 0., start['warmup_steps'], 0
    for n in range(3, 7):
        if n > 3:
            if design == 'replay49':
                path = S.OUT/f'inferred_online/obs_{n}.json'
                assert digest(path) == read(PREVIOUS)['sha256'][str(path.relative_to(S.OUT))]
                obs = read(path)
                np.testing.assert_array_equal(obs['keys'][:-1], keys)
                np.testing.assert_array_equal(F.unpack(obs['values'])[:, :-1], data)
                keys, data = tuple(map(tuple, obs['keys'])), F.unpack(obs['values'])
            else:
                keys, data, dt = G.receive(folder, model, x, design, keys, data, table)
                choice_time += dt
        assert len(set(keys)) == len(keys) == n and set(keys) <= set(F.POOL)
        write(folder/f'obs_{n}.json', dict(keys=keys, values=F.pack(data)))
        key = keys, data.tobytes(), x.tobytes()
        model = Phase()
        if key not in cache:
            tic = perf_counter()
            meta = model.support(x, keys, data)
            extra = perf_counter()-tic
            path, rec = folder/f'fit_{n}.json', {}
            try:
                end = C.fit(model, x, keys, data, rec)
                metrics = [np.sqrt(np.mean(F.relative(model.blocks(end, keys, data, fine)[0], data)**2))
                           for fine in (False, True)]
                rec.update(width=meta, width_s=extra, seconds=rec['seconds']+extra,
                           physical_relative=rec.pop('relative_errors'), relative_errors=metrics)
                np.testing.assert_allclose(np.linalg.norm(model.rows(end, keys, data)[0])**2, rec['cost'])
            finally:
                write(path, rec)
            cache[key] = path
        else:
            path = cache[key]
            rec = read(path)
            model.set_width(rec['width']['width'])
        np.testing.assert_array_equal(x, rec['start'])
        np.testing.assert_array_equal(keys, rec['keys'])
        x = np.array(rec['x'])
        fit_time += rec['seconds']
        steps += rec['steps']
        trials += len(rec['trials'])
        stages.append(dict(file=path, n=n, steps=steps, trials=trials, fit_s=fit_time, choice_s=choice_time,
                           acquired=rec['relative_errors'][1], settled=rec['settled'], width=rec['width']['width']))
    q = model.lift@x
    assert steps == 3+sum(read(s['file'])['steps'] for s in stages)
    np.testing.assert_allclose(fit_time, sum(read(s['file'])['seconds'] for s in stages)
                               +start['warmup_seconds']+start['transfer_seconds'])
    np.testing.assert_allclose(choice_time, sum(read(p)['seconds'] for p in folder.glob('choice_*.json')))
    info = model.diagnostic(x, keys, data)
    write(folder/'return.json', dict(stages=stages, keys=keys, x=x, q=q, diagnostic=info))
    print(design, stages[-1], 'eps', F.eps(q), 'shift',
          np.linalg.norm(info['deletion_shifts_mm'], axis=1).max(), flush=True)


def freeze():
    OUT.mkdir(parents=True, exist_ok=False)
    inputs = {str(p): digest(p) for p in (SOURCE, PLAN, S.SOURCE, G.SOURCE, C.SOURCE, PREVIOUS, R.PRIOR,
              Path(F.__file__), Path(R.__file__), Path(W.__file__))}
    state = dict(started=F.utc(), inputs=inputs, threads=F.torch.get_num_threads(), paths=[], failures={})
    write(OUT/'state.json', state)
    try:
        assert state['threads'] == 1
        table, model, cache = F.Table(), Phase(), {}
        start = R.start_state(table)
        write(OUT/'start.json', dict(start, raw_sha256=table.sha, calibration=W.OUT/'calibration.json'))
        data = F.unpack(R.prior_read(R.START)['values'])
        write(OUT/'phase_position.json', phase_position(data))
        state['derivative_error'] = G.check_derivative(model, model.initial(np.array(start['q'])), data)
        for design in ('online', 'fixed', 'replay49'):
            try:
                run(design, table, start, cache)
                state['paths'].append(design)
            except Exception:
                state['failures'][design] = traceback.format_exc()
                print(state['failures'][design])
            write(OUT/'reveals.json', table.parsed)
            write(OUT/'state.json', state)
        state.update(returns=F.utc(), distinct_stages=len(cache))
        assert len(cache) <= 10 and all(set(rec['keys']) <= set(F.POOL) for rec in table.parsed)
        for name in state['paths']:
            folder = OUT/name
            row = read(folder/'return.json')
            pred = {}
            for fine, label in [(False, 'coarse'), (True, 'predicted')]:
                value = F.fields(np.array(row['q']), F.HELD, fine=fine)[0]
                pred[label] = F.pack(value*model.multiplier(np.array(row['x']), F.HELD))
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
        G.OUT = OUT
        G.score()
    else:
        raise SystemExit('freeze or score')
