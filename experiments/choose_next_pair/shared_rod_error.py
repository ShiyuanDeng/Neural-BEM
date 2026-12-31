"""Activity 48. A shared field term estimated on acquired links only."""
from pathlib import Path
import sys
from time import perf_counter
import traceback

import numpy as np
from scipy.linalg import block_diag

from bem_inverse.io import digest, read, write
from . import coarse_rod as C

R, F, W = C.R, C.F, C.W
OUT = Path('results/active_sensing/2026-12-31_separate_shared_field_error')
PLAN = Path('docs/iterations/choose_measurements_actively/48_separate_shared_field_error/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())
PREVIOUS = C.OUT/'circle_completion/closed.json'


def archived(n):
    path = C.OUT/f'radial_online/obs_{n}.json'
    assert digest(path) == read(PREVIOUS)['sha256'][str(path.relative_to(C.OUT))]
    return read(path)


def log_gains(precision, blocks):
    """Full Gaussian gain, checked by whitening and taking a data-space determinant."""
    before = np.linalg.slogdet(precision)[1]
    post = precision+blocks.transpose(0, 2, 1)@blocks
    gains = (np.linalg.slogdet(post)[1]-before)/2
    white = blocks@np.linalg.inv(np.linalg.cholesky(precision).T)
    check = np.linalg.slogdet(np.eye(white.shape[1])+white@white.transpose(0, 2, 1))[1]/2
    return gains, check


def deletion(j, residual, penalty, slope):
    shifts = []
    for h in range(len(j)):
        keep = np.arange(len(j)) != h
        a = np.vstack((j[keep].reshape(-1, j.shape[-1]), slope))
        b = np.r_[residual[keep].ravel(), penalty]
        shifts.append(np.linalg.lstsq(a, -b, rcond=1.e-10)[0][:2]*400)
    return np.array(shifts)


class Shared(C.Coarse):
    """One additional complex scalar centred at unity, independent of frequency."""
    def __init__(self):
        super().__init__(5)
        self.name = 'shared'
        self.shape_size = len(self.prior)
        self.prior = np.r_[self.prior, F.WORKING_SCALE, F.WORKING_SCALE]
        self.lift = np.pad(self.lift, ((0, 0), (0, 2)))
        self.slope = block_diag(self.slope, np.eye(2)/F.WORKING_SCALE)

    def allowed(self, x):
        return C.Coarse(5).allowed(x[:self.shape_size])

    def predict(self, value, x):
        return value*(1+x[-2]+1j*x[-1])

    def blocks(self, x, keys, data, fine=False):
        value, jac = F.fields(self.lift@x, keys, fine=fine, derivative=True)
        response = self.predict(jac@self.lift, x)
        response[..., -2] = value
        response[..., -1] = 1j*value
        scale = F.working(data)
        return self.predict(value, x), C.real_blocks(response/scale[:, None, None])

    def rows(self, x, keys, data, fine=False):
        pred, blocks = self.blocks(x, keys, data, fine)
        r = C.real_blocks(((pred-data)/F.working(data)[:, None])[..., None])[..., 0]
        return np.r_[r.ravel(), self.slope@x], np.vstack((blocks.reshape(-1, len(x)), self.slope))

    def diagnostic(self, x, keys, data):
        value, j = self.blocks(x, keys, data, True)
        r = C.real_blocks(((value-data)/F.working(data)[:, None])[..., None])[..., 0]
        raw = F.fields(self.lift@x, keys, fine=True)[0]
        gain = (np.sum(value.conj()*data, axis=1)/np.sum(abs(value)**2, axis=1))
        unexplained = F.relative(gain[:, None]*value, data)
        errors = F.relative(value, data)
        J = j.reshape(-1, len(x))
        base = J[:, [0, 1, 2, 3, -2, -1]]
        detail = J[:, 4:-2]*self.prior[4:-2]
        projected = detail-base@np.linalg.lstsq(base, detail, rcond=None)[0]
        return dict(**C.linear_check(j, r, self.slope@x, self.slope),
                    deletion_shifts_mm=deletion(j, r, self.slope@x, self.slope),
                    rms=np.sqrt(np.mean(errors**2)), by_frequency=errors, gain=[1+x[-2], x[-1]],
                    raw_rms=np.sqrt(np.mean(F.relative(raw, data)**2)),
                    shared_fraction=1-(unexplained@unexplained)/(errors@errors),
                    post_gain_per_frequency=F.pack(gain), residual=F.pack(value-data),
                    projected_singular=np.linalg.svd(projected, compute_uv=False),
                    radial_mm=x[4:-2]*400)

    def choose(self, x, keys, data):
        """Subtract information about the gain conditional on geometry and material."""
        tic = perf_counter()
        candidates = tuple(k for k in F.POOL if k not in keys)
        _, j = self.blocks(x, keys+candidates, data)
        previous = j[:len(keys)].reshape(-1, len(x))
        precision = previous.T@previous+np.diag(self.prior**-2)
        block = j[len(keys):]
        scores = []
        for start in (0, self.shape_size):
            h = precision[start:, start:]
            new = block[:, :, start:]
            scores.append((np.linalg.slogdet(h+new.transpose(0, 2, 1)@new)[1]-np.linalg.slogdet(h)[1])/2)
        gains = scores[0]-scores[1]
        winner = np.argmax(gains)
        seconds = perf_counter()-tic
        check = log_gains(precision, block)[1]-log_gains(precision[-2:, -2:], block[:, :, -2:])[1]
        np.testing.assert_allclose(check, gains, atol=1.e-9, rtol=1.e-9)
        assert set(candidates) == set(F.ALL)-set(F.HELD)-set(keys)
        return dict(reveal=[candidates[winner]], gain=gains[winner], seconds=seconds, x=x, keys=keys,
                    candidates=candidates, gains=gains, max_check=abs(gains-check).max(), chosen=F.utc())


def check_derivative(model, x, data):
    _, j = model.rows(x, F.START, data)
    numeric = []
    for delta in np.eye(len(x))*1.e-7:
        a = model.rows(x+delta, F.START, data)[0]
        b = model.rows(x-delta, F.START, data)[0]
        numeric.append((a-b)/2.e-7)
    errors = np.linalg.norm(np.array(numeric).T-j, axis=0)/np.linalg.norm(j, axis=0)
    assert errors.max() < 1.e-5, errors
    return errors


def receive(folder, model, x, design, keys, data, table):
    n = len(keys)+1
    if design == 'online':
        path = folder/f'choice_{n}.json'
        pick = model.choose(x, keys, data)
        pick.update(observations_sha256=digest(folder/f'obs_{n-1}.json'))
        write(path, pick)
        added = table.reveal(path)
        assert table.parsed[-1]['at'] > pick['chosen']
        assert pick['reveal'][0] not in keys
        return keys+tuple(pick['reveal']), np.column_stack((data, added)), pick['seconds']
    if design == 'fixed':
        return C.acquire(design, folder, model, x, keys, data, table)
    assert design == 'replay46'
    obs = archived(n)
    np.testing.assert_array_equal(obs['keys'][:-1], keys)
    np.testing.assert_array_equal(F.unpack(obs['values'])[:, :-1], data)
    return tuple(map(tuple, obs['keys'])), F.unpack(obs['values']), 0.


def stage(folder, model, x, keys, data, cache):
    k = keys, data.tobytes(), x.tobytes()
    if k not in cache:
        path = folder/f'fit_{len(keys)}.json'
        record = {}
        try:
            end = C.fit(model, x, keys, data, record)
            metrics = []
            for fine in (False, True):
                value = F.fields(model.lift@end, keys, fine=fine)[0]
                metrics.append(np.sqrt(np.mean(F.relative(model.predict(value, end), data)**2)))
            record.update(physical_relative=record.pop('relative_errors'), relative_errors=metrics)
            cost = np.linalg.norm(model.rows(end, keys, data)[0])**2
            np.testing.assert_allclose(cost, record['cost'])
        finally:
            write(path, record)
        cache[k] = path
    rec = read(cache[k])
    np.testing.assert_array_equal(rec['start'], x)
    np.testing.assert_array_equal(rec['keys'], keys)
    return rec, cache[k]


def run(out, model, design, table, start, cache):
    folder = out/design
    x = model.initial(np.array(start['q']))
    keys, data = F.START, F.unpack(R.prior_read(R.START)['values'])
    stages = []
    fit_time = start['warmup_seconds']+start['transfer_seconds']
    choice_time, steps, trials = 0., start['warmup_steps'], 0
    for n in range(3, 7):
        if n > 3:
            keys, data, dt = receive(folder, model, x, design, keys, data, table)
            choice_time += dt
        assert len(set(keys)) == len(keys) == n and set(keys) <= set(F.POOL)
        write(folder/f'obs_{n}.json', dict(keys=keys, values=F.pack(data)))
        rec, path = stage(folder, model, x, keys, data, cache)
        x = np.array(rec['x'])
        fit_time += rec['seconds']
        steps += rec['steps']
        trials += len(rec['trials'])
        stages.append(dict(file=path, n=n, steps=steps, trials=trials, fit_s=fit_time, choice_s=choice_time,
                           acquired=rec['relative_errors'][1], settled=rec['settled']))
    q = model.lift@x
    assert steps == 3+sum(read(s['file'])['steps'] for s in stages)
    np.testing.assert_allclose(fit_time, sum(read(s['file'])['seconds'] for s in stages)
                               +start['warmup_seconds']+start['transfer_seconds'])
    np.testing.assert_allclose(choice_time, sum(read(p)['seconds'] for p in folder.glob('choice_*.json')))
    info = model.diagnostic(x, keys, data)
    write(folder/'return.json', dict(stages=stages, keys=keys, x=x, q=q, diagnostic=info))
    print(design, stages[-1], 'eps', F.eps(q), 'gain', info['gain'], flush=True)


def freeze():
    OUT.mkdir(parents=True, exist_ok=False)
    inputs = {str(p): digest(p) for p in (SOURCE, PLAN, C.SOURCE, PREVIOUS, R.PRIOR,
              Path(F.__file__), Path(R.__file__), Path(W.__file__))}
    state = dict(started=F.utc(), inputs=inputs, threads=F.torch.get_num_threads(), paths=[], failures={})
    write(OUT/'state.json', state)
    try:
        assert state['threads'] == 1
        table, model, cache = F.Table(), Shared(), {}
        start = R.start_state(table)
        write(OUT/'start.json', dict(start, raw_sha256=table.sha, calibration=W.OUT/'calibration.json'))
        data = F.unpack(R.prior_read(R.START)['values'])
        state['derivative_error'] = check_derivative(model, model.initial(np.array(start['q'])), data)
        for design in ('online', 'fixed', 'replay46'):
            try:
                run(OUT, model, design, table, start, cache)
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


def score():
    C.score(OUT)
    # Reuse the verified saved fields, never estimate a new factor from them.
    measured = F.unpack(read(W.OUT/'heldout.json')['values'])
    results = read(OUT/'results.json')
    for design, result in results.items():
        forecast = read(OUT/design/'predictions.json')
        for label in ('physical_predicted', 'physical_coarse'):
            errors = F.relative(F.unpack(forecast[label]), measured)
            result[label] = np.sqrt(np.mean(errors**2))
    write(OUT/'results.json', results)


if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:
        freeze()
    elif sys.argv[1:] == ['score']:
        score()
    else:
        raise SystemExit('freeze or score')
