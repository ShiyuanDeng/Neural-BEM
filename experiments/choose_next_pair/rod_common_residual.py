"""Activity 55. Count a coherent residual once and check nonlinear link influence."""
from importlib.util import module_from_spec
from pathlib import Path
import shutil
import sys
import traceback

import numpy as np

from bem_inverse.io import digest, read, write
from . import matched_rod as M

G, P, F, C, R, W = M.G, M.P, M.F, M.C, M.R, M.W
OUT = Path('results/active_sensing/2026-12-31_count_shared_error_once')
PLAN = Path('docs/iterations/choose_measurements_actively/55_count_shared_error_once/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())
PREVIOUS = M.OUT/'closed.json'


def project(data, values):
    """Orthogonal projection onto one complex direction per frequency."""
    direction = data/np.linalg.norm(data, axis=1)[:, None]
    return direction[..., None]*(direction.conj()[..., None]*values).sum(axis=1, keepdims=True)


class Once(M.Matched):
    def weighted(self, x, keys, data, fine=False):
        value, jac = self.blocks(x, keys, data, fine)
        r = ((value-data)/F.working(data)[:, None])[..., None]
        j = (jac[:, :5]+1j*jac[:, 5:]).transpose(1, 0, 2)
        both = np.concatenate((r, j), axis=2)
        result = C.real_blocks(both-(1-1/np.sqrt(len(keys)))*project(data, both))
        return result[..., 0].ravel(), result[..., 1:].reshape(-1, len(x))

    def rows(self, x, keys, data, fine=False):
        r, j = self.weighted(x, keys, data, fine)
        return np.r_[r, self.slope@x], np.vstack((j, self.slope))

    def support(self, x, keys, data):
        r, j = self.weighted(x, keys, data)
        other = np.column_stack((j[:, :4], j[:, 12:]))
        shape = j[:, 4:12]*self.prior[4:12]
        projected = shape-other@np.linalg.lstsq(other, shape, rcond=1.e-10)[0]
        u, s, _ = np.linalg.svd(projected, full_matrices=False)
        keep = s > 1.e-10*s.max()
        info = P.S.width_posterior(s[keep], u[:, keep].T@(r-j[:, 4:12]@x[4:12]))
        self.set_width(info['width'])
        return info

    def diagnostic(self, x, keys, data):
        raw = super().diagnostic(x, keys, data)
        # The inherited local diagnostics use unweighted fields and fixed row scales.
        for label in ('singular', 'leverage_by_link', 'effective_parameters', 'deleted_lengths',
                      'local_deleted_relative', 'deletion_shifts_mm'):
            raw['unweighted_'+label] = raw.pop(label)
        raw['deletion_shifts_mm'] = local_shifts(self, x, keys, data)
        return raw


def load_path(root, name):
    folder = root/name
    if root == M.OUT:
        for p in (folder/'return.json', folder/'obs_6.json'):
            assert digest(p) == read(PREVIOUS)['sha256'][str(p.relative_to(root))]
    row = read(folder/'return.json')
    obs = read(folder/'obs_6.json')
    assert obs['keys'] == row['keys']
    model = M.Matched() if root == M.OUT else Once()
    model.set_width(row['stages'][-1]['width'])
    return model, np.array(row['x']), tuple(map(tuple, obs['keys'])), F.unpack(obs['values'])


def reduced(keys, data, h):
    return keys[:h]+keys[h+1:], np.delete(data, h, axis=1)


def local_shifts(model, x, keys, data):
    shifts = []
    for h in range(6):
        a, b = model.rows(x, *reduced(keys, data, h), fine=True)
        shifts.append(400*np.linalg.lstsq(b, -a, rcond=1.e-10)[0][:2])
    return np.array(shifts)


def linear(root, names):
    records = {}
    for name in names:
        model, x, keys, data = load_path(root, name)
        predicted = model.blocks(x, keys, data, True)[0]
        residual = ((predicted-data)/F.working(data)[:, None])[..., None]
        coherent = project(data, residual)
        np.testing.assert_allclose(project(data, coherent), coherent, atol=1.e-12)
        original = np.linalg.norm(residual)**2
        share = np.linalg.norm(coherent)**2/original
        r, j = model.rows(x, keys, data, True)
        if root == OUT:
            np.testing.assert_allclose(r[:-len(x)]@r[:-len(x)], original*(1-share+share/6))
        shifts = local_shifts(model, x, keys, data)
        records[name] = dict(coherent_fraction=share, shifts_mm=shifts,
                             worst_shift_mm=np.linalg.norm(shifts, axis=1).max())
    comparisons = read(root/'repeatability.json')
    return dict(records=records, max_shift_mm=max(rec['worst_shift_mm'] for rec in records.values()),
                mean_disagreement=np.mean([rec['mean_area_difference'] for rec in comparisons]))


def polygon(q):
    return F.polygon(F.outline(q, 65536))


def predict(model, q, x, keys):
    return F.fields(q, keys, fine=True)[0]*model.multiplier(x, keys)


def nonlinear(root, names):
    """Continue from each frozen state without each of its links. No scores enter."""
    results, cache = {}, {}
    for name in names:
        model, x, keys, data = load_path(root, name)
        q = model.lift@x
        shape = polygon(q)
        old = predict(model, q, x, keys)
        if keys in cache:
            np.testing.assert_array_equal(x, cache[keys][0])
            results[name] = dict(reused=cache[keys][1])
            continue
        cache[keys] = x, name
        summary = []
        for h in range(6):
            left, obs = reduced(keys, data, h)
            path = OUT/'deletions'/name/f'without_{h+1}.json'
            rec = dict(source=root/name/'return.json', removed=keys[h], retained=left)
            try:
                y = C.fit(model, x, left, obs, rec)
                curve = model.lift@y
                after = polygon(curve)
                new = predict(model, curve, y, (keys[h],))
                column = data[:, h:h+1]
                before_error = F.relative(old[:, h:h+1], column)
                after_error = F.relative(new, column)
                change = dict(removed=keys[h], step_count=rec['steps'], settled=rec['settled'],
                              centre_shift_mm=after.centroid.distance(shape.centroid),
                              area_disagreement=2*after.symmetric_difference(shape).area/(after.area+shape.area),
                              radius_change_mm=np.sqrt(after.area/np.pi)-np.sqrt(shape.area/np.pi),
                              relative_before=np.sqrt(np.mean(before_error**2)),
                              relative_after=np.sqrt(np.mean(after_error**2)), file=path)
                rec.update(comparison=change, predicted_before=F.pack(old[:, h:h+1]), predicted_after=F.pack(new))
                summary.append(change)
            finally:
                write(path, rec)
        results[name] = summary
    write(OUT/'deletions.json', dict(source=root, results=results))


def freeze():
    OUT.mkdir(parents=True, exist_ok=False)
    inputs = {str(p): digest(p) for p in (SOURCE, PLAN, PREVIOUS, M.SOURCE, P.SOURCE, P.S.SOURCE,
              G.SOURCE, C.SOURCE, R.PRIOR, Path(F.__file__), Path(R.__file__), Path(W.__file__))}
    state = dict(started=F.utc(), inputs=inputs, threads=F.torch.get_num_threads(), paths=[], failures={})
    write(OUT/'state.json', state)
    try:
        assert state['threads'] == 1
        driver = module_from_spec(P.__spec__)
        P.__spec__.loader.exec_module(driver)
        driver.Phase = Once
        cache = {}
        for mask, parity in {**M.MASKS, 'control': None}.items():
            table = F.Table()
            start = R.start_state(table)
            driver.OUT = OUT/mask
            Once.parity = parity
            design = 'fixed' if mask == 'control' else 'online'
            name = mask+'/'+design
            write(driver.OUT/'start.json', dict(start, raw_sha256=table.sha, calibration=W.OUT/'calibration.json'))
            if mask == 'full':
                model = Once()
                data = F.unpack(R.prior_read(R.START)['values'])
                state['derivative_error'] = G.check_derivative(model, model.initial(np.array(start['q'])), data)
            try:
                driver.run(design, table, start, cache)
                assert len(table.parsed) == (3 if design == 'online' else 0)
                state['paths'].append(name)
            except Exception:
                state['failures'][name] = traceback.format_exc()
                print(state['failures'][name])
            write(driver.OUT/'reveals.json', table.parsed)
            write(OUT/'state.json', state)
        state.update(returns=F.utc(), new_stages=len(cache))
        assert len(cache) <= 13
        finish(state)
    except Exception:
        state['failures']['batch'] = traceback.format_exc()
        raise
    finally:
        write(OUT/'state.json', state)
    files = {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*.json'))}
    write(OUT/'closed.json', dict(closed=F.utc(), sha256=files))


def finish(state):
    names = [n for n in state['paths'] if n.endswith('/online')]
    write(OUT/'repeatability.json', repeatability(names))
    for name in state['paths']:
        model, x, keys, data = load_path(OUT, name)
        pred = {}
        for fine, label in [(False, 'coarse'), (True, 'predicted')]:
            value = F.fields(model.lift@x, F.HELD, fine=fine)[0]
            pred[label] = F.pack(value*model.multiplier(x, F.HELD))
            pred['physical_'+label] = F.pack(value)
        write(OUT/name/'predictions.json', dict(keys=F.HELD, **pred))
    if len(names) == 3:
        old, new = linear(M.OUT, names), linear(OUT, names)
        preferred = OUT if all(new[k] < old[k] for k in ('max_shift_mm', 'mean_disagreement')) else M.OUT
        write(OUT/'decision.json', dict(original=old, once=new, preferred=preferred, at=F.utc()))
        print('Preferred', preferred, flush=True)
        nonlinear(preferred, names)


def complete():
    """Resume only a failed terminal print after all four valid returns were written."""
    failed = OUT/'failed_report'
    first = read(OUT/'closed.json')
    assert all(digest(OUT/p) == h for p, h in first['sha256'].items())
    assert not (OUT/'scoring.json').exists()
    state = read(OUT/'state.json')
    assert not state['paths'] and len(state['failures']) == 4
    assert all(msg.endswith("KeyError: 'deletion_shifts_mm'\n") for msg in state['failures'].values())
    failed.mkdir(exist_ok=False)
    for file in ('state.json', 'closed.json', 'repeatability.json'):
        shutil.copyfile(OUT/file, failed/file)
    for name in state['failures']:
        folder = OUT/name
        row = read(folder/'return.json')
        records = read(folder.parent/'reveals.json')
        assert len(records) == (3 if name.endswith('/online') else 0)
        start = read(folder.parent/'start.json')
        x = Once().initial(np.array(start['q']))
        secs = start['warmup_seconds']+start['transfer_seconds']
        moves, trials, choice = start['warmup_steps'], 0, 0.
        for n, entry in enumerate(row['stages'], 3):
            rec = read(entry['file'])
            obs = read(folder/f'obs_{n}.json')
            keys = tuple(map(tuple, obs['keys']))
            data = F.unpack(obs['values'])
            assert obs['keys'] == rec['keys'] == row['keys'][:n]
            assert set(keys) <= set(F.POOL) and len(keys) == len(set(keys)) == n
            np.testing.assert_array_equal(x, rec['start'])
            if records and n > 3:
                path = folder/f'choice_{n}.json'
                pick = read(path)
                assert records[n-4]['authorization'] == digest(path)
                assert pick['chosen'] < records[n-4]['at']
                assert pick['reveal'] == records[n-4]['keys'] == [obs['keys'][-1]]
                assert pick['candidates'][np.argmax(pick['gains'])] == obs['keys'][-1]
                np.testing.assert_array_equal(x, pick['x'])
                choice += pick['seconds']
            elif n > 3:
                assert keys == F.START+F.PRESET[:n-3]
            x = np.array(rec['x'])
            model = Once()
            model.set_width(entry['width'])
            np.testing.assert_allclose(np.linalg.norm(model.rows(x, keys, data)[0])**2, rec['cost'])
            assert rec['valid'] and rec['settled']
            moves += rec['steps']
            trials += len(rec['trials'])
            secs += rec['seconds']
            assert moves == entry['steps'] and trials == entry['trials']
            np.testing.assert_allclose([secs, choice], [entry['fit_s'], entry['choice_s']])
        assert n == 6
        np.testing.assert_array_equal(x, row['x'])
        state['paths'].append(name)
    state.update(recovered_print_errors=state.pop('failures'), failures={}, verified=F.utc())
    state['inputs'].update({str(p): digest(p) for p in (SOURCE, PLAN, failed/'closed.json')})
    try:
        finish(state)
    except Exception:
        state['failures']['completion'] = traceback.format_exc()
        raise
    finally:
        write(OUT/'state.json', state)
    files = {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*.json')) if p != OUT/'closed.json'}
    write(OUT/'closed.json', dict(closed=F.utc(), sha256=files))


def repeatability(names):
    driver = module_from_spec(M.__spec__)
    M.__spec__.loader.exec_module(driver)
    driver.OUT = OUT
    return driver.repeatability(names)


if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:
        freeze()
    elif sys.argv[1:] == ['complete']:
        complete()
    elif sys.argv[1:] == ['score']:
        G.OUT = OUT
        G.score()
    else:
        raise SystemExit('freeze or score')
