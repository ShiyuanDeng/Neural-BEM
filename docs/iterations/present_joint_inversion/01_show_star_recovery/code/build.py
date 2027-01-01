"""Collect the saved runs of activity 08 for the page, check them, and work out the score maps. No fits."""
import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

sys.path.insert(0, 'experiments/joint-inversion/local')
from paired import collect
from ring import A, DOC, L, M, S, curve_from, digest, metrics, polygon, read

RUN = Path('results/joint_inversion/2027-01-01_check_late_on_fresh_noise')
DRAWS = (2, 3, 4, 5)
SHAPES = ('star', 'hook', 'cross', 'c_shape')
METHODS = ('fixed', 'fixed_hold', 'adaptive', 'late_hold', 'late')
CELL = 5                                                  # degrees between two places on the score map
GHZ = [f/1e9 for f in S.FREQUENCIES_HZ]


def same(a, b, what, rtol=1e-9):
    np.testing.assert_allclose(a, b, rtol=rtol, atol=1e-12, err_msg=str(what))


def outline(state):
    """Fourier coefficients in mm. The page draws the outline from them."""
    c = 1000*np.asarray(state.coefficients)
    assert len(c) % 2
    return [[round(float(z.real), 5), round(float(z.imag), 5)] for z in c]


def look(q, truth):
    """What one saved state looks like, and its shape loss by the same function as the saved scores."""
    state = L.stage_model(5).state(np.asarray(q))
    shape = polygon(state)
    row = dict(c=outline(state), contrast=round(float(state.permittivity/S.BACKGROUND_PERMITTIVITY), 4))
    if not shape.is_valid:
        return dict(row, crossed=True)
    return dict(row, E=round(metrics(q, truth)['E'], 6))


def score_map(r, action):
    """The run's own score at every pair of places, from the saved fit it chose from. Made afterwards for the page."""
    cp = r['checkpoints'][action['checkpoint']]
    links = [tuple(p) for p in r['links'][:cp['links']]]
    end = dict(q=cp['q'], valid=cp['valid'], N=10*len(links), M=cp['loss'])
    gain = A.Gain(A.layout(links, 'A'), 'A', end)
    sites = np.arange(0., 360., CELL)
    grid = np.array([(t, x) for t in sites for x in sites])
    values = np.concatenate([gain(part) for part in np.array_split(grid, 8)])
    assert np.isfinite(values).all()
    out = dict(after=cp['links'])
    again = gain(np.array([action['pair']]))[0]
    same(again, action['gain'], 'saved score', 1e-7)
    start = gain(np.array([action['seed']], float))[0]
    out.update(pair=[round(v, 3) % 360 for v in action['pair']], score=round(action['gain'], 4), seed=action['seed'],
               seed_score=round(float(start), 4), tried=action['evaluations'], again=float(abs(again-action['gain'])))
    low, high = values.min(), values.max()
    best = grid[values.argmax()]
    out.update(low=round(float(low), 4), high=round(float(high), 4), best=best.tolist(),
               cells=base64.b64encode(np.round(255*(values-low)/(high-low)).astype(np.uint8).tobytes()).decode())
    return out


def side(r, truth, full, where):
    """Every recorded moment of one run, in the order of its clock."""
    v = r['scores']
    last = r['answer']
    assert v['status'] == 'ok' and 'error' not in r
    got = metrics(last['q'], truth)
    for k in ('E', 'iou', 'rel_q', 'boundary95_mm', 'historical_area'):
        same(got[k], v[k], (where, k), 1e-7)
    out = dict(E=round(v['E'], 6), area=round(v['historical_area'], 6), material=round(v['rel_q'], 6),
               p95=round(v['boundary95_mm'], 4), failed=v['failure'], seconds=r['seconds'], links=r['links'],
               reads=r['reads'], choosing=r['selection_seconds'], final=look(last['q'], truth))
    assert abs(out['final']['E']-v['E']) < 1e-6, where
    if not full:
        return out
    reveals = [a for a in r['actions'] if a['action'] == 'reveal']
    chosen = [a for a in r['actions'] if a['action'] == 'choose']
    first = sum(a['at'] < .01 for a in reveals)
    fit = choosing = 0.
    its, known = 0, True
    steps = [dict(what='start', t=0., links=first, its=0, **look(M.circle(), truth))]

    def add(what, t, choose=0., **extra):
        nonlocal choosing
        choosing += choose
        assert t >= steps[-1]['t'], where
        steps.append(dict(what=what, t=round(t, 5), choosing=round(choosing, 5), its=its, all=known, **extra))

    its += r['warmup']['iterations']
    add('warm', r['warmup_seconds'], links=first, more=r['warmup']['iterations'], **look(r['warmup']['q'], truth))
    cut = r.get('interrupted_phase')
    assert bool(cut) == r['deadline_stop']
    picks = iter(chosen)
    used = first
    for n, cp in enumerate(r['checkpoints']):
        if cp['links'] > used:
            assert cp['links'] == used+1 and cp['count'] == 5
            reveal = reveals[used]
            if r['selection_seconds']:
                a = next(picks)
                assert a['checkpoint'] == n-1 and np.allclose(a['pair'], reveal['pair'], atol=1e-5)
                add('choose', reveal['at'], a['seconds'], links=used+1, map=score_map(r, a), n=used+1)
            used += 1
        what = 'pair' if cp['links'] > first else 'stage'
        if cp['partial']:
            assert n == len(r['checkpoints'])-1 and cut == f"fit_{cp['links']}_{cp['count']}"
            known = False
        else:
            its += cp['steps']
        assert cp['valid'] == ('crossed' not in look(cp['q'], truth))
        add(what, cp['returned'], links=cp['links'], j=cp['count'], n=cp['links'], more=cp.get('steps'),
            loss=round(cp['loss']/(2*cp['count']*cp['links']), 5), values=2*cp['count']*cp['links'],
            cut=cp['partial'], **look(cp['q'], truth))
    if cut and not r['checkpoints'][-1]['partial']:       # the limit came where no newer outline had been kept
        kind, n, *j = cut.split('_')
        if kind == 'choose':
            a = next(picks)                               # with a pair: chosen, but the time was up before it was read
            extra = dict(what='unread', map=score_map(r, a)) if 'pair' in a else dict(what='nochoice')
            add(t=r['seconds'], choose=a['seconds'], links=used, n=int(n), cut=True, **extra)
        else:
            if int(n) > used:                             # link read, fit cut off before its first better outline
                a = next(picks)
                add('choose', reveals[used]['at'], a['seconds'], links=used+1, map=score_map(r, a), n=used+1)
                used += 1
            known = False
            add('nofit', r['seconds'], links=used, n=int(n), j=int(j[0]), more=None, cut=True)
    assert next(picks, None) is None
    same(choosing, r['selection_seconds'], (where, 'choosing'), 1e-3)
    assert used == r['pairs'] == len(r['links']) and abs(steps[-1]['t']-r['seconds']) < 2e-3, (where, steps[-1]['t'], r['seconds'])
    index = r['checkpoints'].index(last)
    back = index != len(r['checkpoints'])-1
    if back:
        assert not any(c['valid'] for c in r['checkpoints'][index+1:])
    source = [s for s in steps if s['what'] in ('stage', 'pair')][index]
    out.update(steps=steps, first=first, stopped=r['deadline_stop'], back=source['j'] if back else None, its=its, all=known)
    return out


def load(shape):
    case = next(o for o in read(DOC/'smoke.json') if o['shape'] == shape)
    assert digest(case['truth']) == case['sha256'] and case['contrast'] == 4
    curve = curve_from(read(case['truth']))
    return case['case_id'], S.State(curve.coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)


def one(job):
    """One shape and one draw, on its own. Jobs share nothing."""
    shape, d = job
    ident, truth = load(shape)
    file = RUN/f'draw_{d}'/ident/'block.json'
    paths = read(file)['paths']
    run, table, worst = dict(sha256=digest(file)), {}, 0.
    for m in METHODS:
        r = paths[m]
        row = side(r, truth, m in ('fixed', 'adaptive'), (shape, d, m))
        table[m] = [row['E'], row['area'], row['material'], row['p95'], row['failed'], r['seconds'], r['pairs'], r['reads']]
        if m in ('fixed', 'adaptive', 'late'):
            run[m] = row
        for s in row.get('steps', ()):
            worst = max(worst, s.get('map', {}).pop('again', 0.))
    return run, table, worst


def main(out, workers):
    state = read(RUN/'state.json')
    assert state['status'] == 'complete' and not state['failures'] and len(state['completed']) == 16
    for name, want in state['sha256'].items():
        if name.startswith('/'):                          # code may have moved on since, so look at the run's own commit
            path = name.split('Neural_SDF_BEM_AD_organised/')[1]
            blob = subprocess.check_output(['git', 'show', f"{state['revision']}:{path}"])
            assert hashlib.sha256(blob).hexdigest() == want, path
        else:
            assert digest(name) == want, name
    unchanged = ['experiments/joint-inversion/local/ring.py', 'experiments/choose_next_pair', 'solvers/bem_inverse']
    subprocess.run(['git', 'diff', '--quiet', state['revision'], '--', *unchanged], check=True)

    jobs = [(s, d) for s in SHAPES for d in DRAWS]
    with ProcessPoolExecutor(workers, initializer=M.W.one_thread) as pool:
        records = pool.submit(collect, [RUN/f'draw_{d}' for d in DRAWS], 5, state['limit'], DRAWS, hard_only=True)
        done = list(pool.map(one, jobs))
        records.result()                                  # the run's own checks of noise, readings, limits and answers
    runs, table = {s: {} for s in SHAPES}, {s: {m: [] for m in METHODS} for s in SHAPES}
    for (s, d), (run, rows, _) in zip(jobs, done):
        runs[s][d] = run
        for m in METHODS:
            table[s][m].append(rows[m])
        print(s, d, *(f"{m} {run[m]['E']:.4f}" for m in ('fixed', 'adaptive', 'late')))
    truths, worst = {s: outline(load(s)[1]) for s in SHAPES}, max(w for *_, w in done)
    data = dict(limit=state['limit'], reserve=.05, ghz=GHZ, ring=1000*S.RING_RADIUS, cell=CELL, noise_line=1.21, contrast=4,
                draws=DRAWS, methods=METHODS, truth=truths, runs=runs, table=table, revision=state['revision'][:9])
    out.write_text(json.dumps(data, separators=(',', ':'), default=lambda v: v.tolist() if hasattr(v, 'tolist') else str(v)))
    print('largest gap between a saved score and the same score here', worst, '· bytes', out.stat().st_size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    main(args.out, args.workers)
