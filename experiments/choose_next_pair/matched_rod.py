"""Activity 51. Angular response cancellation for choice only."""
from importlib.util import module_from_spec
from itertools import combinations
from pathlib import Path
import sys
from time import perf_counter
import traceback

import numpy as np

from bem_inverse.io import digest, read, write
from . import rod_phase_position as P

G, C, F, R, W = P.G, P.C, P.F, P.R, P.W
OUT = Path('results/active_sensing/2026-12-31_test_matched_phase_choices')
PLAN = Path('docs/iterations/choose_measurements_actively/51_test_matched_phase_choices/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())
PREVIOUS = P.OUT/'closed.json'
MASKS = dict(full=None, even_tx=0, odd_tx=1)


def projected_risk(relative, weights, n):
    """Update the weighted mean separately at each frequency after each deletion."""
    before, after = [], []
    for h in range(n):
        keep = np.arange(n) != h
        w = weights[:, :n][:, keep]
        J = relative[:, :n][:, keep]
        mass = w.sum(1)
        mean = (w[..., None]*J).sum(1)/mass[:, None]
        centered = (J-mean[:, None])*np.sqrt(w)[..., None]
        a = centered.reshape(-1, J.shape[-1])
        precision = np.eye(J.shape[-1])+(a.conj().T@a).real
        future = weights[:, n:]
        change = (relative[:, n:]-mean[:, None])*np.sqrt(future*mass[:, None]/(future+mass[:, None]))[..., None]
        changes = change.transpose(1, 0, 2)
        before.append(np.linalg.inv(precision))
        after.append(np.linalg.inv(precision+(changes.conj().transpose(0, 2, 1)@changes).real))
    return np.array(before), np.array(after)


def verify(value, jac, scale, n, metric):
    """Direct projection in physical fields without relative derivatives."""
    risks = []
    for h in range(n):
        old = np.delete(np.arange(n), h)
        indices = np.column_stack((np.tile(old, (value.shape[1]-n, 1)), np.arange(n, value.shape[1])))
        f = value[:, indices].transpose(1, 0, 2)
        A = jac[:, indices, :].transpose(1, 0, 2, 3)
        projection = np.eye(n)-f[..., :, None]*f.conj()[..., None, :]/(abs(f)**2).sum(2)[..., None, None]
        J = (projection@A/scale[None, :, None, None]).reshape(len(indices), -1, len(metric))
        cov = np.linalg.inv(np.eye(len(metric))+(J.conj().transpose(0, 2, 1)@J).real)
        risks.append(np.diagonal(cov, axis1=-2, axis2=-1)@metric)
    return np.array(risks)


class Matched(P.Phase):
    parity = None

    def choose(self, x, keys, data):
        tic = perf_counter()
        candidates = tuple(k for k in F.POOL if k not in keys and
                           (self.parity is None or (k[0]-1) % 2 == self.parity))
        n = len(keys)
        assert len(set(P.angular_bins(keys))) == 1
        same = P.angular_bins(candidates) == P.angular_bins(keys)[0]
        useful = keys+tuple(k for k, ok in zip(candidates, same) if ok)
        value, jac = F.fields(self.lift@x, useful, derivative=True)
        gain = self.multiplier(x, useful)
        value *= gain
        jac = (jac@self.lift[:, :12])*gain[None, :, None]*self.prior[:12]
        scale = F.working(data)
        metric = np.r_[.5, .5, 1., 0., np.full(8, .5)]*(400*self.prior[:12])**2
        before, after = projected_risk(jac/value[..., None], abs(value/scale[:, None])**2, n)
        baseline = np.diagonal(before, axis1=-2, axis2=-1)@metric
        risks = np.diagonal(after, axis1=-2, axis2=-1)@metric
        gains = np.zeros(len(candidates))
        gains[same] = baseline.max()-risks.max(axis=0)
        best = gains.argmax()
        seconds = perf_counter()-tic
        check = verify(value, jac, scale, n, metric)
        np.testing.assert_allclose(risks, check, rtol=1.e-8, atol=1.e-8)
        assert gains[best] > 0 and np.flatnonzero(same)[check.max(axis=0).argmin()] == best
        assert set(candidates) == {k for k in set(F.ALL)-set(F.HELD)-set(keys)
                                   if self.parity is None or (k[0]-1)%2 == self.parity}
        return dict(reveal=[candidates[best]], gain=gains[best], seconds=seconds, x=x, keys=keys,
                    candidates=candidates, gains=gains, baseline=baseline, matched=int(same.sum()),
                    units='reduction of worst deleted radial variance, mm^2',
                    max_check=abs(risks-check).max(), chosen=F.utc())


def initial_cache():
    old = read(PREVIOUS)['sha256']
    cache = {}
    for design in ('online', 'fixed', 'replay49'):
        for n in range(3, 7):
            path = P.OUT/design/f'fit_{n}.json'
            if not path.exists():
                continue
            obs = P.OUT/design/f'obs_{n}.json'
            for f in (path, obs):
                assert digest(f) == old[str(f.relative_to(P.OUT))]
            rec = read(path)
            key = tuple(map(tuple, rec['keys'])), F.unpack(read(obs)['values']).tobytes(), np.array(rec['start']).tobytes()
            cache[key] = path
    return cache


def repeatability(paths):
    rows = {name: read(OUT/name/'return.json') for name in paths}
    polys = {name: F.polygon(F.outline(np.array(row['q']), 65536)) for name, row in rows.items()}
    comparisons = []
    for a, b in combinations(rows, 2):
        left, right = polys[a], polys[b]
        overlap = set(map(tuple, rows[a]['keys'][3:])) & set(map(tuple, rows[b]['keys'][3:]))
        if 'full' not in (a+b):
            assert not overlap
        comparisons.append(dict(a=a, b=b, shared_additions=sorted(overlap),
                                mean_area_difference=2*left.symmetric_difference(right).area/(left.area+right.area),
                                centroid_distance_mm=left.centroid.distance(right.centroid)))
    return comparisons


def freeze():
    OUT.mkdir(parents=True, exist_ok=False)
    inputs = {str(p): digest(p) for p in (SOURCE, PLAN, P.SOURCE, P.S.SOURCE, G.SOURCE, C.SOURCE,
              PREVIOUS, R.PRIOR, Path(F.__file__), Path(R.__file__), Path(W.__file__))}
    state = dict(started=F.utc(), inputs=inputs, threads=F.torch.get_num_threads(), paths=[], failures={})
    write(OUT/'state.json', state)
    try:
        assert state['threads'] == 1
        cache = initial_cache()
        initial = len(cache)
        # A private copy retains the 50 fit and clocks without changing its files.
        driver = module_from_spec(P.__spec__)
        P.__spec__.loader.exec_module(driver)
        driver.Phase = Matched
        for mask, parity in MASKS.items():
            table = F.Table()
            start = R.start_state(table)
            driver.OUT = OUT/mask
            Matched.parity = parity
            write(driver.OUT/'start.json', dict(start, raw_sha256=table.sha, calibration=W.OUT/'calibration.json'))
            try:
                driver.run('online', table, start, cache)
                assert len(table.parsed) == 3
                state['paths'].append(mask+'/online')
            except Exception:
                state['failures'][mask] = traceback.format_exc()
                print(state['failures'][mask])
            write(driver.OUT/'reveals.json', table.parsed)
            write(OUT/'state.json', state)
        state.update(returns=F.utc(), new_stages=len(cache)-initial)
        assert len(cache)-initial <= 9
        write(OUT/'repeatability.json', repeatability(state['paths']))
        for name in state['paths']:
            folder = OUT/name
            row = read(folder/'return.json')
            pred = {}
            for fine, label in [(False, 'coarse'), (True, 'predicted')]:
                value = F.fields(np.array(row['q']), F.HELD, fine=fine)[0]
                pred[label] = F.pack(value*P.Phase().multiplier(np.array(row['x']), F.HELD))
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
