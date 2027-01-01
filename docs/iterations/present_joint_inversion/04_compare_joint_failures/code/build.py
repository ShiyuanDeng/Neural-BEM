"""Collect the three methods of the final 320 cases for the page, and check them against the saved run. No fits."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

sys.path.insert(0, 'experiments/joint-inversion/local')
from fresh import geometry
from ring import L, M, S, digest, polygon, read

RUN = Path('results/joint_inversion/2027-01-01_early_new')
METHODS = dict(fixed='directstop_five', joint='before_111', freq='before_001')
# failures, mean shape loss and mean seconds as printed in activity 30
REPORTED = dict(fixed=(9, .05200, .3731), joint=(7, .05300, .4026), freq=(6, .04700, .3853))
ACCEPTED = 'q'                                            # an accepted trial keeps its state


def same(a, b, what, atol=1e-9):
    np.testing.assert_allclose(a, b, rtol=0, atol=atol, err_msg=str(what))


def loss_of(state, truth):
    a = polygon(state)
    return 1-a.intersection(truth).area/a.union(truth).area if a.is_valid else None


def look(q, truth, saved=None, what=''):
    """One saved state: outline coefficients in 0.01 mm, contrast and shape loss. None means that the outline crosses itself."""
    state = L.stage_model(5).state(np.asarray(q))
    E = loss_of(state, truth)
    if saved is not None:
        same(1. if E is None else E, saved, (what, 'shape loss'))
    c = np.round(1e5*np.asarray(state.coefficients))
    return dict(c=np.c_[c.real, c.imag].astype(int).ravel().tolist(), E=None if E is None else round(float(E), 5),
                k=round(float(state.permittivity/S.BACKGROUND_PERMITTIVITY), 3))


def path(r, truth, where):
    """Every saved moment of one run with the clock time the run itself wrote down."""
    assert 'error' not in r and r['scores']['status'] == 'ok' and r['pairs'] == 5 and r['reads'] == 25, where
    acts = [a for a in r['actions'] if a['action'] != 'reveal']
    reveals = [a for a in r['actions'] if a['action'] == 'reveal']
    detail = {int(a['action'][6:]): a for a in acts if a['action'].startswith('order_')}
    place = next((a for a in acts if a['action'] == 'position'), None)
    tune = next((a for a in acts if a['action'] == 'frequency'), None)
    assert len(acts) == len(detail)+(place is not None)+(tune is not None)
    steps = [dict(w='start', t=0., its=0, links=4 if place else 5, **look(M.circle(), truth))]
    if place:
        bought = reveals[4]
        same(bought['pair'], place['pair'], where, 1e-5)
        same(place['candidates'][place['selected']], place['pair'], where)
        assert place['selected'] == int(place['scores'][1] > place['scores'][0])
        steps.append(dict(w='place', t=bought['at'], ch=place['seconds'], its=0, links=5, scores=np.round(place['scores'], 4).tolist(),
                          places=np.round(place['candidates'], 1).tolist(), pick=place['selected']))
    its = r['warmup']['iterations']
    first = r['stages'][0]
    steps.append(dict(w='warm', t=first['at'], its=its, links=5, acc=its, loss=first['entry_loss']/10,
                      **look(r['warmup']['q'], truth, r['warmup']['E'], where)))
    assert len(r['stages']) == len(r['checkpoints'])
    for s, cp in zip(r['stages'], r['checkpoints']):
        j = s['count']
        assert cp['count'] == j and cp['links'] == s['links'] == 5 and cp['partial'] == ('stop' not in s)
        if j == 3 and tune:
            got = [round(f/1e8) for f in r['frequencies']]
            menu = [[7, 8], [9, 10], [11, 12]]
            for pair, gain, f in zip(menu, tune['gains'], got[2:]):
                assert pair[int(np.argmax(gain))] == f, where
            steps.append(dict(w='freq', t=tune['at']+tune['seconds'], ch=tune['seconds'], its=its, links=5,
                              gains=np.round(tune['gains'], 2).tolist(), got=got[2:]))
        accepted = sum(ACCEPTED in t for t in s['trace'])
        its += accepted
        view = look(cp['q'], truth, cp['E'], where)
        assert cp['valid'] == (view['E'] is not None)
        if j in detail:
            assert detail[j]['free'] == s['free']
        steps.append(dict(w='fit', j=j, t=cp['returned'], ch=detail[j]['seconds'] if j in detail else 0., its=its, links=5, acc=accepted,
                          tried=len(s['trace']), free=s['free'], loss=cp['loss']/(10*j), before=s['entry_loss']/(10*j),
                          cut=cp['partial'], flat=s.get('stop') == 'plateau', **view))
    times = [s['t'] for s in steps]
    assert times == sorted(times) and times[-1] <= r['seconds'] < .9265184944088105, where
    same(sum(s.get('ch', 0) for s in steps), r['selection_seconds'], (where, 'choosing'), 1e-5)
    at = r['checkpoints'].index(r['answer'])
    assert not any(c['valid'] for c in r['checkpoints'][at+1:])
    v, end = r['scores'], look(r['answer']['q'], truth, r['scores']['E'], where)
    same(abs(end['k']/4-1), v['rel_q'], where, 1e-3)
    assert v['failure'] == int(v['E'] >= .25 or v['rel_q'] > .2)
    for s in steps:
        for k in ('loss', 'before'):
            if k in s:
                s[k] = float(f'{s[k]:.4g}')
        for k in ('t', 'ch'):
            if k in s:
                s[k] = round(s[k], 5)
    return dict(E=round(v['E'], 5), mat=round(v['rel_q'], 5), p95=round(v['boundary95_mm'], 2), fail=v['failure'], sec=round(r['seconds'], 5),
                ch=round(r['selection_seconds'], 5), ghz=[round(f/1e8) for f in r['frequencies']], cut=r['deadline_stop'],
                back=at+1 if at+1 < len(r['checkpoints']) else 0, links=np.round(r['links'], 1).tolist(),
                busy=[[round(a['at'], 5), round(a['seconds'], 5)] for a in acts], steps=steps)


def one(row):
    _, truth, _ = geometry(row)
    xy = np.round(1e4*np.asarray(truth.exterior.coords)[:-1]).astype(int).ravel().tolist()
    draws = []
    for d in (0, 1):
        r = read(RUN/f'draw_{d}'/row['case_id']/'block.json')
        assert r['case_id'] == row['case_id'] and r['draw'] == d
        draws.append({k: path(r['paths'][m], truth, (row['index'], d, k)) for k, m in METHODS.items()})
    return dict(n=int(row['index']), family=row['family'], truth=xy, draws=draws)


def main(out, workers):
    state = read(RUN/'state.json')
    assert state['status'] == 'complete' and not state['errors']
    for name, want in state['hashes'].items():
        if name.startswith('/'):
            code = name.split('Neural_SDF_BEM_AD_organised/')[1]
            blob = subprocess.check_output(['git', 'show', f"{state['revision']}:{code}"])
            assert hashlib.sha256(blob).hexdigest() == want, code
        else:
            assert digest(name) == want, name
    rows = read(RUN/'cases.json')
    assert len(rows) == 160
    with ProcessPoolExecutor(workers, initializer=M.W.one_thread) as pool:
        cases = sorted(pool.map(one, rows, chunksize=4), key=lambda c: c['n'])
    for k, (failures, loss, seconds) in REPORTED.items():
        runs = [d[k] for c in cases for d in c['draws']]
        assert len(runs) == 320 and sum(r['fail'] for r in runs) == failures
        same(np.mean([r['E'] for r in runs]), loss, k, 1e-5)
        same(np.mean([r['sec'] for r in runs]), seconds, k, 6e-5)
    data = dict(limit=state['limit'], ring=1000*S.RING_RADIUS, revision=state['revision'][:9], cases=cases)
    out.write_text(json.dumps(data, separators=(',', ':')))
    print('bytes', out.stat().st_size, '· highest loss', max(s['loss'] for c in cases for d in c['draws'] for r in d.values() for s in r['steps'] if 'loss' in s))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    main(args.out, args.workers)
