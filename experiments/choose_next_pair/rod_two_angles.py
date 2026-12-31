"""Activity 53. Break the single-angle ambiguity, then add redundant bearings."""
from importlib.util import module_from_spec
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

from bem_inverse.io import digest, read, write
from . import rod_link_influence as I

P, F, G, C, M = I.P, I.F, I.G, I.C, I.M
OUT = Path('results/active_sensing/2026-12-31_separate_rod_size_and_material')
PLAN = Path('docs/iterations/choose_measurements_actively/53_separate_rod_size_and_material/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())


def covariance(model, x, keys, data):
    _, j = model.blocks(x, keys, data)
    rows = (j*model.prior).reshape(-1, len(x))
    full = np.linalg.inv(np.eye(len(x))+rows.T@rows)
    scales = model.prior[2:4]/np.array([x[2], 1.])
    cov = full[2:4, 2:4]*np.outer(scales, scales)
    return dict(log_covariance=cov, determinant=np.linalg.det(cov),
                correlation=cov[0, 1]/np.sqrt(cov[0, 0]*cov[1, 1]),
                relative_radius_sd=np.sqrt(cov[0, 0]), log_material_sd=np.sqrt(cov[1, 1]))


def fourth(past, new):
    before = np.eye(past.shape[-1])+past.T@past
    after = before+new.transpose(0, 2, 1)@new
    prior = np.linalg.inv(before)[2:4, 2:4]
    post = np.linalg.inv(after)[:, 2:4, 2:4]
    gains = .5*(np.linalg.slogdet(prior)[1]-np.linalg.slogdet(post)[1])
    return gains, prior, post


def checked_fourth(past, new):
    # All 63 columns. Subtract the conditional gain on all but radius and material.
    keep = np.delete(np.arange(past.shape[1]), [2, 3])
    base = np.eye(past.shape[1])+past.T@past
    joint = G.log_gains(base, new)[1]
    nuisance = G.log_gains(base[np.ix_(keep, keep)], new[..., keep])[1]
    return joint-nuisance


def other_links(past, new, weights):
    gram = past.transpose(0, 2, 1)@past
    base = np.eye(past.shape[-1])+gram.sum(0)-gram
    additions = new.transpose(0, 2, 1)@new
    def risk(h):
        return np.diagonal(np.linalg.inv(h), axis1=-2, axis2=-1)[..., :12]@weights
    initial = risk(base)
    post = np.stack([risk(h+additions) for h in base])
    return initial.max()-post.max(axis=0), initial, post.T


def checked_others(past, new, weights):
    # Direct uncompressed observation-space updates.
    gram = past.transpose(0, 2, 1)@past
    baseline, risks = [], []
    for h in np.eye(past.shape[-1])+gram.sum(0)-gram:
        cov = np.linalg.inv(h)
        a = new@cov
        b = a[..., :12]
        updated = cov[:12, :12]-b.transpose(0, 2, 1)@np.linalg.solve(
            np.eye(10)+a@new.transpose(0, 2, 1), b)
        baseline.append(np.diag(cov)[:12]@weights)
        risks.append(np.diagonal(updated, axis1=-2, axis2=-1)@weights)
    return max(baseline)-np.max(risks, axis=0)


class TwoAngles(M.Matched):
    def choose(self, x, keys, data):
        tic = perf_counter()
        available = tuple(k for k in F.POOL if k not in keys and
                          (self.parity is None or (k[0]-1)%2 == self.parity))
        n, current = len(keys), P.angular_bins(keys)
        bins = P.angular_bins(available)
        mask = (bins != current[0]) if n == 3 else (bins == current[3])
        candidates = tuple(k for k, ok in zip(available, mask) if ok)
        excluded = tuple(k for k, ok in zip(available, mask) if not ok)
        _, j = self.blocks(x, keys+candidates, data)
        j = j*self.prior
        active = [*range(14), *(14+b for b in sorted(set(current)))]
        missing = sorted(set(range(14, 63))-set(active))
        compact = np.concatenate((j[..., active], j[..., missing].sum(axis=2, keepdims=True)), axis=2)
        if n == 3:
            gains, base, post = fourth(compact[:n].reshape(-1, compact.shape[2]), compact[n:])
            units = 'nats on radius and material, covariance in prior units'
        else:
            weights = np.r_[.5, .5, 1., 0., np.full(8, .5)]*(400*self.prior[:12])**2
            gains, base, post = other_links(compact[:n], compact[n:], weights)
            units = 'reduction of worst deleted radial variance, mm^2'
        winner = np.argmax(gains)
        seconds = perf_counter()-tic
        check = (checked_fourth(j[:n].reshape(-1, len(x)), j[n:]) if n == 3
                 else checked_others(j[:n], j[n:], weights))
        np.testing.assert_allclose(check, gains, atol=1.e-8, rtol=1.e-8)
        assert winner == np.argmax(check)
        assert set(candidates)|set(excluded) == {k for k in set(F.ALL)-set(F.HELD)-set(keys)
                                               if self.parity is None or (k[0]-1)%2 == self.parity}
        assert len(set(current)) == (1 if n == 3 else 2)
        return dict(reveal=[candidates[winner]], gain=gains[winner], seconds=seconds, x=x, keys=keys,
                    candidates=candidates, excluded=excluded, gains=gains, baseline=base, post=post[winner],
                    units=units, max_check=abs(check-gains).max(), chosen=F.utc())


def diagnose(out):
    records = {}
    for name in read(out/'state.json')['paths']:
        row = read(out/name/'return.json')
        model = TwoAngles()
        model.set_width(row['stages'][-1]['width'])
        data = F.unpack(read(out/name/'obs_6.json')['values'])
        diag = row['diagnostic']
        keys = tuple(map(tuple, row['keys']))
        info = covariance(model, np.array(row['x']), keys, data)
        info.update(deletion_mm=np.linalg.norm(diag['deletion_shifts_mm'], axis=1).max(),
                    local_error=diag['local_deleted_relative'], separations=diag['separation_deg'])
        records[name] = info
    return dict(records=records, mean_determinant=np.mean([d['determinant'] for d in records.values()]),
                mean_disagreement=np.mean([p['mean_area_difference'] for p in read(out/'repeatability.json')]))


def freeze():
    driver = module_from_spec(M.__spec__)
    M.__spec__.loader.exec_module(driver)
    driver.Matched = TwoAngles
    driver.OUT, driver.SOURCE, driver.PLAN = OUT, SOURCE, PLAN
    driver.freeze()
    state = read(OUT/'state.json')
    state['inputs'].update({str(p): digest(p) for p in (M.SOURCE, I.SOURCE, M.OUT/'closed.json')})
    write(OUT/'state.json', state)
    if len(state['paths']) == 3:
        old, new = diagnose(M.OUT), diagnose(OUT)
        write(OUT/'comparison.json', dict(previous=old, current=new,
              improved_separation=new['mean_determinant'] < old['mean_determinant']))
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
