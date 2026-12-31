"""Activity 54. One marginal information criterion for all three acquisitions."""
from importlib.util import module_from_spec
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

from bem_inverse.io import digest, read, write
from . import rod_two_angles as T

P, F, G, M = T.P, T.F, T.G, T.M
OUT = Path('results/active_sensing/2026-12-31_protect_position_and_size')
PLAN = Path('docs/iterations/choose_measurements_actively/54_protect_position_and_size/plan.md')
SOURCE = Path(__file__).relative_to(Path.cwd())


class Joint(M.Matched):
    def choose(self, x, keys, data):
        tic = perf_counter()
        candidates = tuple(k for k in F.POOL if k not in keys and
                           (self.parity is None or (k[0]-1)%2 == self.parity))
        n = len(keys)
        _, j = self.blocks(x, keys+candidates, data)
        j = j*self.prior
        active = [*range(14), *(14+b for b in sorted(set(P.angular_bins(keys))))]
        rest = sorted(set(range(14, 63))-set(active))
        compact = np.concatenate((j[..., active], j[..., rest].sum(axis=2, keepdims=True)), axis=2)
        gram = compact[:n].transpose(0, 2, 1)@compact[:n]
        before = np.eye(len(active)+1)+gram.sum(0)-gram
        additions = compact[n:].transpose(0, 2, 1)@compact[n:]

        def volume(h):
            cov = np.linalg.inv(h)[..., :4, :4]
            sign, logdet = np.linalg.slogdet(cov)
            assert (sign > 0).all()
            return .5*logdet

        baseline = volume(before)
        post = np.stack([volume(h+additions) for h in before])
        gains = baseline.max()-post.max(axis=0)
        best = gains.argmax()
        seconds = perf_counter()-tic
        # Independent update in observation space using every nuisance column.
        gram = j[:n].transpose(0, 2, 1)@j[:n]
        future = j[n:]
        checks = []
        for h in np.eye(len(x))+gram.sum(0)-gram:
            cov = np.linalg.inv(h)
            a = future@cov
            b = a[..., :4]
            updated = cov[:4, :4]-b.transpose(0, 2, 1)@np.linalg.solve(
                np.eye(10)+a@future.transpose(0, 2, 1), b)
            checks.append(.5*np.linalg.slogdet(updated)[1])
        np.testing.assert_allclose(post, checks, rtol=1.e-8, atol=1.e-8)
        assert best == np.max(checks, axis=0).argmin()
        assert set(candidates) == {k for k in set(F.ALL)-set(F.HELD)-set(keys)
                                   if self.parity is None or (k[0]-1)%2 == self.parity}
        return dict(reveal=[candidates[best]], gain=gains[best], seconds=seconds, x=x, keys=keys,
                    candidates=candidates, gains=gains, baseline=baseline, post=post[:, best],
                    units='worst deletion marginal log volume reduction in nats, four coarse coordinates',
                    max_check=abs(post-checks).max(), chosen=F.utc())


def prefixes():
    cache = T.I.reuse()
    for old in (T.I.OUT, T.OUT):
        hashes = read(old/'closed.json')['sha256']
        for path in old.rglob('fit_*.json'):
            obs = path.with_name(path.name.replace('fit_', 'obs_'))
            for p in path, obs:
                assert digest(p) == hashes[str(p.relative_to(old))]
            stage = read(path)
            key = tuple(map(tuple, stage['keys'])), F.unpack(read(obs)['values']).tobytes(), np.array(stage['start']).tobytes()
            cache[key] = path
    return cache


def freeze():
    driver = module_from_spec(M.__spec__)
    M.__spec__.loader.exec_module(driver)
    driver.Matched, driver.initial_cache = Joint, prefixes
    driver.OUT, driver.SOURCE, driver.PLAN = OUT, SOURCE, PLAN
    driver.freeze()
    state = read(OUT/'state.json')
    state['inputs'].update({str(p): digest(p) for p in (M.SOURCE, T.I.SOURCE, T.SOURCE, M.OUT/'closed.json',
                                                        T.I.OUT/'closed.json', T.OUT/'closed.json')})
    write(OUT/'state.json', state)
    if len(state['paths']) == 3:
        write(OUT/'comparison.json', {name: T.diagnose(out) for name, out in
              [('matched', M.OUT), ('two_separations', T.OUT), ('joint', OUT)]})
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
