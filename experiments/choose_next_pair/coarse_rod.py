"""Activity 46. Fresh six-link Fresnel fits. References are confined to score()."""
from pathlib import Path
import sys
from time import perf_counter
import traceback

import numpy as np
import shapely

from bem_inverse.io import digest, read, write
from . import rod_slider_release as R

F, W = R.F, R.W
OUT = Path('results/active_sensing/2026-12-31_recover_coarse_rod')
PLAN = Path('docs/iterations/choose_measurements_actively/46_recover_coarse_rod/plan.md')
RECORDED = R.OUT/'online/late_scheduled'
SOURCE = Path(__file__).relative_to(Path.cwd())


def disk_coordinates(order):
    """B6. Multiply a real radial Fourier series by exp(it) in the stored A1 basis."""
    modes, basis = F.L.stage_model(5).model(28).shape_basis()
    lift = np.zeros((28, 4+2*(order-1)))
    lift[:3, :3] = np.eye(3)
    lift[-1, 3] = 1
    for k in range(2, order+1):
        for side in (-1, 1):
            row = basis[modes == 1+side*k][0]
            real, = np.flatnonzero(row == 1)
            imag, = np.flatnonzero(row == 1j)
            lift[real, 2*k] = .5
            lift[imag, 2*k+1] = -.5*side
    return lift


def check_radial(x, q):
    t = 2*np.pi*np.arange(256)/256
    radius = x[2]+sum(a*np.cos(k*t)+b*np.sin(k*t)
                      for k, (a, b) in enumerate(x[4:].reshape(-1, 2), 2))
    z = x[0]+1j*x[1]+radius*np.exp(1j*t)
    np.testing.assert_allclose(z*F.SCALE, F.outline(q, len(t)), atol=1.e-14)
    assert np.min(radius) > 0


def real_blocks(a):
    """Frequency, link, column -> link, real component, column."""
    return np.concatenate((a.real, a.imag), axis=0).transpose(1, 0, 2)


def linear_check(j, r, penalty, slope):
    """Refit the local affine model leaving each whole acquired link out in turn."""
    n, m, p = j.shape
    J = j.reshape(n*m, p)
    aug = np.vstack((J, slope))
    s = np.linalg.svd(J, compute_uv=False)
    leverage = (J*np.linalg.pinv(aug)[:, :len(J)].T).sum(1).reshape(n, m).sum(1)
    errors = []
    for h in range(n):
        mask = np.arange(n) != h
        A = np.vstack((j[mask].reshape(-1, p), slope))
        b = np.r_[r[mask].ravel(), penalty]
        step = np.linalg.lstsq(A, -b, rcond=1.e-10)[0]
        errors.append(np.linalg.norm(j[h]@step+r[h]))
    return dict(singular=s, leverage_by_link=leverage, effective_parameters=leverage.sum(),
                deleted_lengths=errors, local_deleted_relative=F.WORKING_SCALE*np.linalg.norm(errors)/np.sqrt(n*m))


def diagnostics(q, keys, data, lift, penalty, slope):
    value, jac = F.fields(q, keys, fine=True, derivative=True)
    scale = F.working(data)
    j = real_blocks(jac/scale[:, None, None])@lift
    r = real_blocks(((value-data)/scale[:, None])[..., None])[..., 0]
    # How much residual lies along a common complex gain at each frequency?
    gain = np.sum(value.conj()*data, axis=1)/np.sum(abs(value)**2, axis=1)
    remaining = F.relative(gain[:, None]*value, data)
    raw = F.relative(value, data)
    return dict(**linear_check(j, r, penalty, slope), by_frequency=raw,
                rms=np.sqrt(np.mean(raw**2)), gain=F.pack(gain), after_gain=remaining,
                shared_fraction=1-remaining@remaining/(raw@raw), residual=F.pack(value-data))


class Coarse:
    def __init__(self, order):
        self.lift = disk_coordinates(order)
        widths = np.repeat(.005*(2/np.arange(2, order+1))**2, 2)
        self.slope = np.diag(np.r_[np.zeros(4), 1/widths])
        self.prior = np.r_[F.L.stage_model(5).prior(28)[[0, 1, 2, -1]], widths]
        self.name = 'radial' if order > 1 else 'circle_diagnostic'

    def initial(self, q):
        x = self.lift.T@q
        np.testing.assert_array_equal(self.lift@x, q)
        return x

    def allowed(self, x):
        q = self.lift@x
        if not np.isfinite(q).all() or x[2] <= np.linalg.norm(x[4:].reshape(-1, 2), axis=1).sum():
            return 'radial bound'
        if x[3] < F.fitter.LOW+F.fitter.INSIDE:
            return 'material floor'
        return F.L.stage_model(5).problem(q) or ('chord bound' if W.clearance(q) <= 0 else None)

    def rows(self, x, keys, data, fine=False):
        pred, jac = F.fields(self.lift@x, keys, fine=fine, derivative=True)
        scale = F.working(data)
        r = F.S.rows((pred-data)/scale[:, None])
        j = jac@self.lift/scale[:, None, None]
        J = np.concatenate((j.real, j.imag)).reshape(-1, len(x))
        return np.r_[r, self.slope@x], np.vstack((J, self.slope))

    def information(self, x, keys, data, candidates):
        combined = keys+candidates
        _, jac = F.fields(self.lift@x, combined, derivative=True)
        blocks = real_blocks(jac@self.lift/F.working(data)[:, None, None])
        n = len(keys)
        J = blocks[:n].reshape(-1, len(x))
        return J.T@J+np.diag(self.prior**-2), blocks[n:]

    def diagnostic(self, x, keys, data):
        info = diagnostics(self.lift@x, keys, data, self.lift, self.slope@x, self.slope)
        _, jac = self.rows(x, keys, data, fine=True)
        base = jac[:-len(x), :4]
        detail = jac[:-len(x), 4:]*self.prior[4:]
        remainder = detail-base@np.linalg.lstsq(base, detail, rcond=None)[0]
        info.update(projected_singular=np.linalg.svd(remainder, compute_uv=False),
                    radial_mm=400*x[4:], widths_mm=400*self.prior[4:])
        return info


def drop(rows):
    r, j = rows
    step = np.linalg.lstsq(j, -r, rcond=1.e-10)[0]
    return np.linalg.norm(j@step)**2


def fit(model, x, keys, data, record):
    """B8 to C12. Damped least squares, only valid decreasing trials can move."""
    tic = perf_counter()
    damping, accepted = .001, 0
    assert not model.allowed(x)
    rows = model.rows(x, keys, data)
    cost = np.linalg.norm(rows[0])**2
    record.update(keys=keys, start=x, start_cost=cost, trials=[])
    stop = 'trial limit'
    for trial in range(300):
        if drop(rows) < 1.e-9:
            stop = 'small predicted decrease'
            break
        r, J = rows
        scale = np.maximum(np.linalg.norm(J, axis=0), 1.e-12)
        step = np.linalg.lstsq(np.vstack((J, np.sqrt(damping)*np.diag(scale))),
                               np.r_[-r, np.zeros(len(x))], rcond=None)[0]
        y = x+step
        reason = model.allowed(y)
        row = dict(x=y, damping=damping, rejected=reason)
        if reason is None:
            proposal = model.rows(y, keys, data)
            new = np.linalg.norm(proposal[0])**2
            row['cost'] = new
            if new < cost:
                rows, cost, x = proposal, new, y
                accepted += 1
            else:
                row['rejected'] = 'no decrease'
        damping = max(1.e-12, damping*(10 if row['rejected'] else .3))
        record['trials'].append(row)
        if accepted >= 120 or damping > 1.e12:
            stop = 'step limit' if accepted >= 120 else 'stalled'
            break
    seconds = perf_counter()-tic
    q = model.lift@x
    check = R.geometry(q, keys, data)
    assert check['valid']
    drops = [drop(rows), drop(model.rows(x, keys, data, fine=True))]
    record.update(x=x, q=q, cost=cost, seconds=seconds, steps=accepted, stop=stop,
                  drops=drops, settled=bool(max(drops) < 1.e-6), **check)
    last = record['start_cost']
    for row in record['trials']:
        if row['rejected']:
            continue
        y = row['x']
        assert row['cost'] < last and not model.allowed(y)
        check_radial(y[:model.shape_size] if hasattr(model, 'shape_size') else y, model.lift@y)
        assert all(W.grids(model.lift@y))
        last = row['cost']
    assert last == cost
    return x


def choose(model, x, keys, data):
    tic = perf_counter()
    candidates = tuple(k for k in F.POOL if k not in keys)
    precision, block = model.information(x, keys, data, candidates)
    after = precision+block.transpose(0, 2, 1)@block
    gains = (np.linalg.slogdet(after)[1]-np.linalg.slogdet(precision)[1])/2
    winner = np.argmax(gains)
    seconds = perf_counter()-tic
    # The alternative form lives in observation space.
    white = block@np.linalg.inv(np.linalg.cholesky(precision).T)
    direct = np.linalg.slogdet(np.eye(block.shape[1])+white@white.transpose(0, 2, 1))[1]/2
    np.testing.assert_allclose(gains, direct, atol=1.e-9, rtol=1.e-9)
    assert set(candidates) == set(F.ALL)-set(F.HELD)-set(keys)
    return dict(reveal=[candidates[winner]], gain=gains[winner], seconds=seconds, x=x, keys=keys,
                candidates=candidates, gains=gains, max_check=abs(gains-direct).max(), chosen=F.utc())


def recorded(name):
    path = RECORDED/name
    assert read(R.OUT/'closed.json')['sha256'][str(path.relative_to(R.OUT))] == digest(path)
    return read(path)


def acquire(design, folder, model, x, keys, data, table):
    n = len(keys)+1
    if design == 'online':
        path = folder/f'choice_{n}.json'
        pick = choose(model, x, keys, data)
        pick.update(observations_sha256=digest(folder/f'obs_{n-1}.json'))
        write(path, pick)
        added = table.reveal(path)
        assert table.parsed[-1]['at'] > pick['chosen']
        return keys+tuple(pick['reveal']), np.column_stack((data, added)), pick['seconds']
    if design == 'fixed':
        obs = R.prior_read(W.OUT/f'observations/preset_{n}.json')
        assert tuple(map(tuple, obs['keys'])) == F.START+F.PRESET[:n-3]
    else:
        assert design == 'replay45'
        obs = recorded(f'observations_{n}.json')
    np.testing.assert_array_equal(obs['keys'][:-1], keys)
    np.testing.assert_array_equal(F.unpack(obs['values'])[:, :-1], data)
    return tuple(map(tuple, obs['keys'])), F.unpack(obs['values']), 0.


def run(folder, model, design, table, start, cache):
    x = model.initial(np.array(start['q']))
    keys = F.START
    data = F.unpack(R.prior_read(R.START)['values'])
    stages = []
    fit_time = start['warmup_seconds']+start['transfer_seconds']
    choice_time, steps, trials = 0., start['warmup_steps'], 0
    for n in range(3, 7):
        if n != 3:
            keys, data, dt = acquire(design, folder, model, x, keys, data, table)
            choice_time += dt
        assert len(keys) == len(set(keys)) == n and set(keys) <= set(F.POOL)
        write(folder/f'obs_{n}.json', dict(keys=keys, values=F.pack(data)))
        key = model.name, x.tobytes(), keys, data.tobytes()
        path = folder/f'fit_{n}.json'
        if key not in cache:
            stage = {}
            try:
                fit(model, x, keys, data, stage)
            finally:
                write(path, stage)
            cache[key] = path
        stage = read(cache[key])
        np.testing.assert_array_equal(stage['start'], x)
        np.testing.assert_array_equal(stage['keys'], keys)
        x = np.array(stage['x'])
        fit_time += stage['seconds']
        steps += stage['steps']
        trials += len(stage['trials'])
        stages.append(dict(file=cache[key], n=n, steps=steps, trials=trials, fit_s=fit_time,
                           choice_s=choice_time, acquired=stage['relative_errors'][1], settled=stage['settled']))
    q = model.lift@x
    assert steps == 3+sum(read(s['file'])['steps'] for s in stages)
    np.testing.assert_allclose(fit_time, sum(read(s['file'])['seconds'] for s in stages)
                               +start['warmup_seconds']+start['transfer_seconds'])
    np.testing.assert_allclose(choice_time, sum(read(p)['seconds'] for p in folder.glob('choice_*.json')))
    info = model.diagnostic(x, keys, data)
    write(folder/'return.json', dict(stages=stages, keys=keys, x=x, q=q, diagnostic=info))
    print(folder.name, stages[-1], 'radius', stage['radius_mm'], 'eps', stage['permittivity'],
          'shared', info.get('shared_fraction'), flush=True)


def old_detail(out):
    old, obs = recorded('return.json'), recorded('observations_6.json')
    q, keys, data = np.array(old['q']), tuple(map(tuple, obs['keys'])), F.unpack(obs['values'])
    np.testing.assert_array_equal(old['keys'], keys)
    info = diagnostics(q, keys, data, np.eye(28), R.weights()*(q-F.M.circle()), np.diag(R.weights()))
    write(out/'return.json', dict(q=q, keys=keys, diagnostic=info, source=RECORDED,
                                  settled=old['settled'], fit_s=old['fit_seconds'], steps=old['iterations'],
                                  choice_s=old['choice_seconds']))
    write(out/'predictions.json', recorded('predictions.json'))


def batch(out, plan, models, drivers=(), designs=('online', 'fixed', 'replay45'), old=False):
    out.mkdir(parents=True, exist_ok=False)
    inputs = {str(path): digest(path) for path in (SOURCE, plan, R.PRIOR, R.OUT/'closed.json',
              Path(R.__file__), Path(F.__file__), Path(W.__file__), *drivers)}
    state = dict(started=F.utc(), inputs=inputs, threads=F.torch.get_num_threads(), paths=[], failures={})
    assert state['threads'] == 1
    write(out/'state.json', state)
    table = F.Table()
    start = R.start_state(table)
    write(out/'start.json', dict(start, raw_sha256=table.sha, calibration=W.OUT/'calibration.json'))
    cache = {}
    for design in designs:
        for model in models:
            name = model.name+'_'+design
            try:
                run(out/name, model, design, table, start, cache)
                state['paths'].append(name)
            except Exception:
                state['failures'][name] = traceback.format_exc()
                print(state['failures'][name], flush=True)
            write(out/'reveals.json', table.parsed)
            write(out/'state.json', state)
    state.update(returns=F.utc(), distinct_stages=len(cache))
    assert all(set(rec['keys']) <= set(F.POOL) for rec in table.parsed)
    for name in state['paths']:
        row = read(out/name/'return.json')
        q = np.array(row['q'])
        model, = [m for m in models if name.startswith(m.name+'_') and name[len(m.name)+1:] in designs]
        pred = {}
        for fine, label in [(False, 'coarse'), (True, 'predicted')]:
            value = F.fields(q, F.HELD, fine=fine)[0]
            if hasattr(model, 'predict'):
                value = model.predict(value, np.array(row['x']))
            pred[label] = F.pack(value)
        write(out/name/'predictions.json', dict(keys=F.HELD, **pred))
    if old:
        old_detail(out/'archive45')
        state['paths'].append('archive45')
    write(out/'state.json', state)
    files = {str(path.relative_to(out)): digest(path) for path in sorted(out.rglob('*.json'))}
    write(out/'closed.json', dict(closed=F.utc(), sha256=files))
    print('Frozen', len(cache), 'stages, failures', list(state['failures']))


def measure(q, estimate, n):
    """Reference disks only. The fitted polygon never moves."""
    z = F.outline(q, n)
    poly = F.polygon(z)
    assert poly.is_valid and poly.exterior.is_ccw
    centre = np.array(poly.centroid.coords[0])
    radius = np.sqrt(poly.area/np.pi)
    measures = dict(centroid_mm=centre, radius_mm=radius, permittivity=F.eps(q), area_mm2=poly.area)
    unit = np.exp(2j*np.pi*np.arange(n)/n)
    for label, location in [('published', [0., 30.]), ('estimated', estimate), ('shape', centre)]:
        disk = F.polygon(.015*unit+np.dot(location, [1., 1j])/1000)
        missing = disk.difference(poly).area/disk.area
        excess = poly.difference(disk).area/disk.area
        error = poly.symmetric_difference(disk).area/disk.area
        np.testing.assert_allclose(error, missing+excess, atol=1.e-11)
        measures[label] = dict(missing=missing, excess=excess, error=error, centre_mm=location,
                               offset_mm=np.linalg.norm(centre-location))
    return measures


def complete():
    """Finish only the missing circle suffixes without reopening the first freeze."""
    folder = OUT/'circle_completion'
    folder.mkdir(exist_ok=False)
    original = read(OUT/'closed.json')
    assert all(digest(OUT/k) == h for k, h in original['sha256'].items())
    state = read(OUT/'state.json')
    assert not (OUT/'scoring.json').exists()
    model, table, start = Coarse(1), F.Table(), read(OUT/'start.json')
    path = OUT/'circle_diagnostic_online/fit_3.json'
    prefix = read(path)
    data = F.unpack(R.prior_read(R.START)['values'])
    x0 = model.initial(np.array(start['q']))
    np.testing.assert_array_equal(x0, prefix['start'])
    last = prefix['start_cost']
    for row in prefix['trials']:
        if row['rejected']:
            continue
        x = np.array(row['x'])
        q = model.lift@x
        check_radial(x, q)
        assert not model.allowed(x) and all(W.grids(q))
        np.testing.assert_allclose(np.linalg.norm(model.rows(x, F.START, data)[0])**2, row['cost'])
        assert row['cost'] < last
        last = row['cost']
    assert last == prefix['cost'] and prefix['x'] == x.tolist()
    for failed in state['failures']:
        assert read(OUT/failed/'fit_3.json')['trials'] == prefix['trials']
    cache = {(model.name, x0.tobytes(), F.START, data.tobytes()): path}
    inputs = state['inputs']
    inputs.update({str(k): digest(k) for k in (SOURCE, PLAN, OUT/'closed.json')})
    for design in ('online', 'fixed', 'replay45'):
        dest = folder/(model.name+'_'+design)
        run(dest, model, design, table, start, cache)
        write(folder/'reveals.json', table.parsed)
        q = np.array(read(dest/'return.json')['q'])
        write(dest/'predictions.json', dict(keys=F.HELD, predicted=F.pack(F.fields(q, F.HELD, fine=True)[0]),
                                            coarse=F.pack(F.fields(q, F.HELD)[0])))
        state['paths'].append(str(dest.relative_to(OUT)))
    assert len(cache) == 10 and len(table.parsed) == 3
    state.update(distinct_stages=20, duplicate_stages=2, resumed=path, completed=F.utc())
    write(folder/'state.json', state)
    files = {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*.json'))}
    write(folder/'closed.json', dict(closed=F.utc(), sha256=files))


def score(out):
    sealed = out/'circle_completion' if (out/'circle_completion').is_dir() else out
    seal = sealed/'closed.json'
    frozen = read(seal)
    assert not (out/'scoring.json').exists()
    assert all(digest(out/key) == h for key, h in frozen['sha256'].items())
    state = read(sealed/'state.json')
    assert all(digest(p) == h for p, h in state['inputs'].items())
    ref = Path('results/bem/baseline_data/csi_adapter/2026-11-18/cylinder_info/cylinder_info.json')
    end = read(ref)['least_squares']['from_nominal']['end']
    estimate = [end['x_mm'], end['y_mm']]
    table = F.Table()
    hidden = table.holdout(seal)
    assert len(table.parsed) == 1 and table.parsed[0]['at'] > frozen['closed']
    write(out/'scoring.json', dict(access=table.parsed, closed_sha256=digest(seal), reference=ref,
                                  reference_sha256=digest(ref), estimated_mm=estimate))
    np.testing.assert_array_equal(hidden, F.unpack(read(W.OUT/'heldout.json')['values']))
    summary = {}
    for name in state['paths']:
        folder = out/name
        row, predictions = read(folder/'return.json'), read(folder/'predictions.json')
        np.testing.assert_array_equal(predictions['keys'], F.HELD)
        q = np.array(row['q'])
        result = measure(q, estimate, 65536)
        check = measure(q, estimate, 16384)
        for key in ('published', 'estimated', 'shape'):
            assert abs(result[key]['error']-check[key]['error']) < 1.e-5
        fine, coarse = (F.unpack(predictions[k]) for k in ('predicted', 'coarse'))
        by_f = F.relative(fine, hidden)
        result.update(withheld=np.sqrt(np.mean(by_f**2)), by_frequency=by_f,
                      coarse=np.sqrt(np.mean(F.relative(coarse, hidden)**2)),
                      resolution_gap=np.linalg.norm(fine-coarse)/np.linalg.norm(fine))
        assert result['resolution_gap'] < .01
        summary[name] = result
        print(name, *(round(100*a, 3) for a in [*(result[k]['error'] for k in ('published', 'estimated', 'shape')),
                                                result['withheld']]), result['centroid_mm'])
    write(out/'results.json', summary)


if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:
        batch(OUT, PLAN, [Coarse(5), Coarse(1)], old=True)
    elif sys.argv[1:] == ['complete']:
        complete()
    elif sys.argv[1:] == ['score']:
        score(OUT)
    else:
        raise SystemExit('freeze, complete or score')
