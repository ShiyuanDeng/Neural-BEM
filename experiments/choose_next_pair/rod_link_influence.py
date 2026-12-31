"""Activity 52. Aim at observed local deletion displacement on the same pools."""
from importlib.util import module_from_spec
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

from bem_inverse.io import digest, read, write
from . import matched_rod as M

P, F, G, C = M.P, M.F, M.G, M.C
OUT = Path('results/active_sensing/2026-12-31_target_observed_link_influence')
PLAN = Path('docs/iterations/choose_measurements_actively/52_target_observed_link_influence/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())
PREVIOUS = M.OUT/'closed.json'


def deletion_risk(model, x, keys, data, useful):
    """Use the actual residual on retained readings. Candidate innovation is zero."""
    n = len(keys)
    value, blocks = model.blocks(x, useful, data)
    idx = np.r_[np.arange(14), 14+P.angular_bins(keys)[0]]
    prior = model.prior[idx]
    j = blocks[..., idx]*prior
    r = C.real_blocks(((value[:, :n]-data)/F.working(data)[:, None])[..., None])[..., 0]
    slope = model.slope[np.ix_(idx, idx)]*prior
    penalty = model.slope[idx]@x
    metric = np.r_[.5, .5, 1., 0., np.full(8, .5), 0., 0., 0.]*(400*prior)**2
    w = abs(value/F.working(data)[:, None])**2
    relative = (j[:, :5]+1j*j[:, 5:]).transpose(1, 0, 2)*F.working(data)[:, None, None]/value[..., None]
    base, post, audit = [], [], []
    for h in range(n):
        keep = np.delete(np.arange(n), h)
        J = np.vstack((j[keep].reshape(-1, len(idx)), slope))
        rhs = np.r_[r[keep].ravel(), penalty]
        before, gradient = J.T@J, J.T@rhs
        delta = np.linalg.solve(before, -gradient)
        base.append(metric@(delta**2))
        weight, next_w = w[:, keep], w[:, n:]
        mass = weight.sum(1)
        mean = (relative[:, keep]*weight[..., None]).sum(1)/mass[:, None]
        added = (relative[:, n:]-mean[:, None])*np.sqrt(next_w*mass[:, None]/(next_w+mass[:, None]))[..., None]
        extra = C.real_blocks(added)
        mat = before+extra.transpose(0, 2, 1)@extra
        step = np.linalg.solve(mat, np.broadcast_to(-gradient, (len(mat), len(idx)))[..., None])[..., 0]
        post.append((step**2)@metric)
        audit.append((J, rhs, extra))
    return np.array(base), np.array(post), audit, metric


class Influence(M.Matched):
    def choose(self, x, keys, data):
        tic = perf_counter()
        candidates = tuple(k for k in F.POOL if k not in keys and
                           (self.parity is None or (k[0]-1)%2 == self.parity))
        assert len(set(P.angular_bins(keys))) == 1
        same = P.angular_bins(candidates) == P.angular_bins(keys)[0]
        useful = keys+tuple(k for k, ok in zip(candidates, same) if ok)
        before, after, check, metric = deletion_risk(self, x, keys, data, useful)
        gains = np.zeros(len(candidates))
        gains[same] = before.max()-after.max(axis=0)
        best = np.argmax(gains)
        seconds = perf_counter()-tic
        # Rectangular least squares rather than normal equations.
        independent = np.array([[metric@(np.linalg.lstsq(np.vstack((J, a)), -np.r_[r, np.zeros(len(a))],
                                      rcond=1.e-10)[0]**2) for a in added] for J, r, added in check])
        np.testing.assert_allclose(after, independent, rtol=1.e-7, atol=1.e-9)
        if gains[best] <= 0:
            fallback = super().choose(x, keys, data)
            fallback.update(fallback=True, displacement_gains=gains)
            fallback['seconds'] += seconds
            return fallback
        assert best == np.flatnonzero(same)[independent.max(axis=0).argmin()]
        assert set(candidates) == {k for k in set(F.ALL)-set(F.HELD)-set(keys)
                                   if self.parity is None or (k[0]-1)%2 == self.parity}
        return dict(reveal=[candidates[best]], gain=gains[best], seconds=seconds, x=x, keys=keys,
                    candidates=candidates, gains=gains, baseline=before, matched=int(same.sum()),
                    units='reduction of worst squared deletion displacement, mm^2', fallback=False,
                    max_check=abs(after-independent).max(), chosen=F.utc())


def reuse():
    cache = M.initial_cache()
    sealed = read(PREVIOUS)['sha256']
    for path in M.OUT.rglob('fit_*.json'):
        obs = path.with_name(path.name.replace('fit_', 'obs_'))
        for p in (path, obs):
            assert digest(p) == sealed[str(p.relative_to(M.OUT))]
        rec = read(path)
        key = tuple(map(tuple, rec['keys'])), F.unpack(read(obs)['values']).tobytes(), np.array(rec['start']).tobytes()
        cache[key] = path
    return cache


def comparison(out):
    rr = read(out/'repeatability.json')
    records = {}
    for name in read(out/'state.json')['paths']:
        ret = read(out/name/'return.json')
        d = ret['diagnostic']
        data = F.unpack(read(out/name/'obs_6.json')['values'])
        value = data+F.unpack(d['residual'])
        records[name] = dict(worst_shift_mm=np.linalg.norm(d['deletion_shifts_mm'], axis=1).max(),
                             residual_ratio=F.pack((data/value-1).mean(axis=1)))
    return dict(mean_disagreement=np.mean([p['mean_area_difference'] for p in rr]),
                max_shift_mm=max(p['worst_shift_mm'] for p in records.values()), records=records)


def freeze():
    # Private driver uses exactly 51's three masks and 50's fitted paths.
    driver = module_from_spec(M.__spec__)
    M.__spec__.loader.exec_module(driver)
    driver.Matched, driver.initial_cache = Influence, reuse
    driver.OUT, driver.SOURCE, driver.PLAN = OUT, SOURCE, PLAN
    driver.freeze()
    state = read(OUT/'state.json')
    state['inputs'].update({str(p): digest(p) for p in (M.SOURCE, PREVIOUS)})
    write(OUT/'state.json', state)
    if len(state['paths']) == 3:
        old, new = comparison(M.OUT), comparison(OUT)
        improved = (new['mean_disagreement'] <= old['mean_disagreement'] and
                    new['max_shift_mm'] < old['max_shift_mm'])
        write(OUT/'comparison.json', dict(previous=old, current=new, improvement=improved))
    files = {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*.json')) if p.name != 'closed.json'}
    write(OUT/'closed.json', dict(closed=F.utc(), sha256=files))


if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:
        freeze()
    elif sys.argv[1:] == ['score']:
        G.OUT = OUT
        G.score()
    else:
        raise SystemExit('freeze or score')
