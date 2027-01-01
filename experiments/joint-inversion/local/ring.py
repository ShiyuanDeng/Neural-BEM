"""Shared TG-002 acquisition, timing and evaluation for the local run cards."""
from collections import Counter
from contextlib import ExitStack, contextmanager
import hashlib
import os
from pathlib import Path
import resource
from time import perf_counter
from unittest.mock import patch

import numpy as np
import shapely
import torch

from bem_inverse import a4_fields, b7_data_jacobian
from bem_inverse.io import curve_from, digest, read, write
from experiments.choose_next_pair import compare_nodal_reception as N, continuous_data as D
from experiments.choose_next_pair import ladder_a as L, scene as S, table as T, score
from experiments.choose_next_pair.frozen_placement import adaptive_pairs as A, mixed_circle as M

DOC = Path('docs/iterations/test_joint_inversion')
ROOT = Path('results/joint_inversion')
FIRST = [(0., 120.), (120., 240.), (240., 0.)]
FREQ = S.FREQUENCIES_HZ
NOISE = 2027010102


def setup():
    M.W.one_thread()
    assert not os.environ['CUDA_VISIBLE_DEVICES'] and os.sched_getaffinity(0) == {6}
    assert torch.get_num_threads() == torch.get_num_interop_threads() == 1
    assert digest(DOC/'smoke.json') == 'a2b0b2908dac79647630ed7bd617cf3f516192fa2b42006b607e9941cdaf13ae'
    return read(DOC/'smoke.json')


def key(link):
    return tuple(int(round(v*1e6)) % 360000000 for v in link)


def noise(case, link, freq, repeat=0):
    raw = repr((NOISE, case, key(link), int(freq), repeat)).encode()
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(raw).digest(), 'big'))
    a, b = rng.normal(size=2)
    return T.ETA*complex(a, b)


class Simulator:
    """Keep truth and generation outside the measured policy. Freeze ordered acquisitions."""
    def __init__(self, row):
        assert digest(row['truth']) == row['sha256']
        self.curve = curve_from(read(row['truth']))
        self.truth = S.State(self.curve.coefficients*S.LENGTH, row['contrast']*S.BACKGROUND_PERMITTIVITY)
        self.case = row['case_id']
        self.ring = D.Ring(self.curve, row['contrast'])
        self.cache = {}
        self.seconds = 0.

    def reveal(self, link):
        stamp = perf_counter()
        k = key(link)
        if k not in self.cache:
            pair = np.array(k)/1.e6
            clean = self.ring.signal(S.AnglePairs([pair]))[:, 0]
            perturbation = np.array([noise(self.case, pair, f) for f in FREQ])
            self.cache[k] = dict(pair=pair, clean=clean, noise=perturbation, data=clean+perturbation)
        self.seconds += perf_counter()-stamp
        return self.cache[k]['data'].copy()


class Budget:
    def __init__(self, placements, reads):
        self.placements, self.reads = placements, reads
        self.exposed = {}

    def request(self, pair, reveal):
        k = key(pair)
        if k not in self.exposed:
            if len(self.exposed) >= self.placements or (len(self.exposed)+1)*len(FREQ) > self.reads:
                raise ValueError('Exposure cap')
            self.exposed[k] = reveal(pair)
        return self.exposed[k].copy()


class Work:
    """Count actual field LU calls, including batched states, backsolves and reciprocal RHS."""
    def __init__(self):
        self.counts = Counter()
        self.phase = 'setup'

    @contextmanager
    def instrument(self):
        def watch(fn, kind):
            def call(*args, **kwargs):
                if kind.startswith('nodal'):
                    x = args[0]
                    batch, frequencies, size, _ = x.shape
                    columns = 0 if kind == 'nodal_factor' else args[2].shape[-1]
                    # model.rows uses the same LU for the material column.
                    if columns:
                        kind_used = 'nodal_rhs' if self.pending else 'material_rhs'
                        self.pending = False
                    else:
                        kind_used = kind
                        self.pending = True
                    for f in FREQ[:frequencies]:
                        self.counts[self.phase, kind_used, int(f), size] += batch*(columns or 1)
                else:
                    x = args[0] if kind == 'modal_factor' else args[0][0]
                    cols = 1 if kind == 'modal_factor' else args[1].shape[1]
                    self.counts[self.phase, kind, int(FREQ[0]), len(x)] += cols
                return fn(*args, **kwargs)
            return call

        # Each nodal solve factorizes once, then solves the forward block followed
        # by one material block if derivatives were requested. No nested solves.
        factor = watch(torch.linalg.lu_factor, 'nodal_factor')
        solve = watch(torch.linalg.lu_solve, 'nodal_rhs')
        with ExitStack() as stack:
            stack.enter_context(patch.object(torch.linalg, 'lu_factor', factor))
            stack.enter_context(patch.object(torch.linalg, 'lu_solve', solve))
            for module, name, kind in [(a4_fields, 'lu_factor', 'modal_factor'),
                                       (a4_fields, 'lu_solve', 'modal_rhs'),
                                       (b7_data_jacobian, 'lu_solve', 'reciprocal_rhs')]:
                stack.enter_context(patch.object(module, name, watch(getattr(module, name), kind)))
            yield self

    def totals(self):
        return {name: sum(v for (_, kind, _, _), v in self.counts.items() if kind.endswith(suffix))
                for name, suffix in [('factors', 'factor'), ('rhs', 'rhs')]}

    def breakdown(self):
        return [dict(phase=phase, kind=kind, hz=f, size=n, count=v)
                for (phase, kind, f, n), v in sorted(self.counts.items())]


def choose(links, end):
    """Historical X gain. One free-angle search, starting at a public nonzero gap."""
    score_model = A.Gain(A.layout(links, 'A'), 'A', end)
    a = 60.+120.*(len(links)-3)
    start = [a, a+25.]
    pair, gain, opt = A.C._refine(score_model, start)
    if not np.isfinite(gain) or key(pair) in set(map(key, links)):
        raise ValueError('Invalid choice or repeated station')
    return dict(pair=pair.tolist(), gain=gain, seed=start, status=int(opt.status), iterations=int(opt.nit),
                evaluations=int(opt.nfev), gap_deg=A.C.gap(pair), neighbours=score_model.end_problems)


def timely(checkpoints, seconds):
    return next((p for p in reversed(checkpoints) if p['returned'] <= seconds and p['valid']), None)


def polygon(state):
    z = state.points(4096)
    return shapely.Polygon(np.c_[z.real, z.imag])


def metrics(q, truth):
    state = L.stage_model(5).state(np.asarray(q))
    a, b = polygon(state), polygon(truth)
    if not a.is_valid or a.area <= 0 or not b.is_valid:
        return dict(status='invalid', E=1., failure=1)
    def distance(x, y):
        pts = shapely.line_interpolate_point(x.exterior, np.arange(1024)/1024, normalized=True)
        return np.percentile(shapely.distance(pts, y.exterior), 95)
    p95 = max(distance(a, b), distance(b, a))
    iou = a.intersection(b).area/a.union(b).area
    rel = abs(state.permittivity/truth.permittivity-1.)
    return dict(status='ok', iou=iou, E=1-iou, rel_q=rel, failure=int(1-iou >= .25 or rel > .2),
                boundary95=p95/np.sqrt(b.area/np.pi), boundary95_mm=p95*1000,
                historical_area=score.errors(state, truth)['area_error'])


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def run_path(reveal, initial, cap, decision, seconds, record):
    """The harness alone calls reveal. The selector receives only public links and the fitted state."""
    start = perf_counter()
    work = Work()
    budget = Budget(cap, cap*5)
    links, values, checkpoints, actions = [], [], [], []
    record.update(checkpoints=checkpoints, actions=actions)
    acquisition = fit = selection = 0.

    def elapsed():
        return perf_counter()-start-acquisition

    def acquire(pair):
        nonlocal acquisition
        def outside(p):
            nonlocal acquisition
            t = perf_counter()
            value = reveal(p)
            acquisition += perf_counter()-t
            return value
        stamp = elapsed()
        values.append(budget.request(pair, outside))
        links.append(tuple(np.array(key(pair))/1e6))
        assert len(budget.exposed) == len(links)
        actions.append(dict(action='reveal', at=stamp, pair=links[-1], gap_deg=A.C.gap(pair),
                            tuple_ids=[[int(k) for k in key(pair)]+[int(f)] for f in FREQ],
                            placements=len(links), reads=5*len(links), remaining=cap-len(links),
                            remaining_seconds=seconds-elapsed()))

    for pair in initial:
        acquire(pair)
    try:
        while True:
            pairs = S.AnglePairs(links, repeated=True)
            data = np.column_stack(values)
            t = perf_counter()
            with work.instrument():
                if not checkpoints:
                    work.phase = 'warmup'
                    warm = M.warmup(M.initial(), pairs, data)
                    record.update(warmup=warm, warmup_seconds=perf_counter()-t)
                    q = warm['q']
                for j in (range(1, 6) if not checkpoints else (5,)):
                    work.phase = f'fit_{len(links)}_{j}'
                    end = N.stage(M, q, pairs, data[:j])
                    q = np.asarray(end['q'])
                    valid = end['valid'] and polygon(L.stage_model(5).state(q)).is_valid
                    checkpoints.append(dict(q=q, valid=valid, links=len(links), count=j, free=end['free'],
                                            loss=end['M'], fine=end['M_fine'], passes=end['passes'],
                                            steps=end['steps'], trials=end['trials'], stop=end['stop'],
                                            seconds=end['seconds'], work=work.totals(), returned=elapsed()))
                    if elapsed() >= seconds:
                        break
            fit += perf_counter()-t
            if len(links) == cap or elapsed() >= seconds:
                break
            work.phase = f'choice_{len(links)+1}'
            t = perf_counter()
            with work.instrument():
                pick = decision(list(links), end)
            duration = perf_counter()-t
            selection += duration
            actions.append(dict(action='choose', at=elapsed(), seconds=duration, checkpoint=len(checkpoints)-1,
                                remaining_seconds=seconds-elapsed(), work=work.totals(), **pick))
            if elapsed() >= seconds:
                break
            acquire(pick['pair'])
        answer = timely(checkpoints, seconds)
        record['answer'] = answer
    finally:
        elapsed_s = elapsed()
        record.update(seconds=elapsed_s, fit_seconds=fit, selection_seconds=selection,
                      acquisition_seconds=acquisition, pairs=len(links), reads=len(links)*5,
                      frequencies=FREQ, links=links, peak_rss_kib=rss(), work=work.breakdown(),
                      **work.totals())
