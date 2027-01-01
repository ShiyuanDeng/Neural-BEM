"""R01. Pair complete single-start fits, continuations and replayed acquisitions."""
from time import perf_counter
START = perf_counter()
import argparse
import csv
import importlib.util
from pathlib import Path
import random
import subprocess
import traceback
import numpy as np
from ring import (DOC, ROOT, FIRST, L, M, N, S, Simulator, choose, digest, key, metrics,
                  read, rss, run_path, setup, write)

HERE = Path(__file__).parent
SPEC = importlib.util.spec_from_file_location('joint_score', HERE.parent/'score.py')
scoring = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scoring)
COLUMNS = 'case_id method status iou rel_q boundary95 pairs reads seconds factors rhs'.split()
HARD = ('c_shape','hook','cross','star')
COMPARISONS = [('fixed','sequential'), ('fixed','adaptive'),
               ('terminal_replay','chosen_replay'), ('chosen_replay','adaptive')]


def summarize(folder, pairs, cap, rows, comparisons=COMPARISONS):
    with (folder/'results.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    cases = scoring.load_csv(folder/'cases.csv', ['case_id','shape_id'])
    data = scoring.load_csv(folder/'results.csv', COLUMNS)
    summary = {}
    for base,candidate in comparisons:
        result = scoring.analyze(cases,data,base,candidate,[],pairs,5*pairs,cap)
        summary[f'{base}_vs_{candidate}'] = result
    write(folder/'summary.json',summary)
    return summary


def evaluate(r, truth):
    if 'error' in r:
        return dict(status='error',E=1.,failure=1)
    if r['answer'] is None:
        return dict(status='invalid',E=1.,failure=1)
    return metrics(r['answer']['q'],truth)


def uniform(pairs):
    order = {4:[0,2,1,3], 5:[0,2,4,1,3], 6:[0,2,4,1,3,5]}[pairs]
    return [(i*360./pairs,)*2 for i in order]


def replay(sequence):
    def take(links, end):
        np.testing.assert_array_equal(links,sequence[:len(links)])
        return dict(pair=sequence[len(links)],kind='public fixed' if sequence == uniform(len(sequence)) else 'borrowed')
    return take


def time_one(sim, pairs, method, paths, record):
    if method == 'adaptive':
        first, decide = FIRST, choose
    else:
        fixed = method in ('fixed','sequential','jitter')
        sequence = uniform(pairs) if fixed else paths['adaptive']['links']
        first = sequence if method in ('fixed','terminal_replay','jitter') else sequence[:3]
        decide = replay(sequence)
    start = perf_counter()
    try:
        run_path(sim.reveal,first,pairs,decide,300.,record)
        assert record['pairs']==pairs and record['reads']==5*pairs
        assert record['seconds'] < 300.
        assert len(record['checkpoints']) == 5+pairs-len(first)
        if method=='chosen_replay':
            actual = paths['adaptive']['checkpoints']
            np.testing.assert_array_equal([p['q'] for p in actual],[p['q'] for p in record['checkpoints']])
    except Exception:
        record.update(error=traceback.format_exc())
        record.setdefault('seconds',perf_counter()-start)
        print(method,record['error'],flush=True)
    record['method'] = method
    if 'links' in record:
        values = np.column_stack([sim.cache[key(p)]['data'] for p in record['links']])
        record['data_digest'] = __import__('hashlib').sha256(values.tobytes()).hexdigest()
        clean = np.column_stack([sim.cache[key(p)]['clean'] for p in record['links']])
        record['snr_db'] = 20*np.log10(np.linalg.norm(clean)/np.linalg.norm(values-clean))
        record['moves'] = len(record['links'])-1
        record['sweeps'] = len(record['links'])
        delta = np.abs(np.diff(record['links'], axis=0))
        record['tx_rx_travel_m'] = S.RING_RADIUS*np.deg2rad(np.minimum(delta,360.-delta).sum(axis=0))


def batch(pairs,resume):
    root = ROOT/('2027-01-01_time_paired_fits' if pairs==5 else f'2027-01-01_time_{pairs}_links')
    cases = setup()
    methods = read(root/'methods.json')
    state = root/'state.json'
    hashes = {str(p):digest(p) for p in [HERE/'ring.py',Path(__file__),DOC/'smoke.json',root/'methods.json',root/'cases.csv']}
    if state.exists():
        if not resume or read(state)['sha256']!=hashes or read(state)['status']=='complete':
            raise ValueError('Existing run, already completed or sources changed')
    info = dict(started=N.utc(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                sha256=hashes, pairs=pairs, methods=methods, seed=2027010103, setup_seconds=perf_counter()-START,
                status='running', completed=[], failures=[])
    start = perf_counter()
    for j in range(1,6):
        for fine in (False,True):
            L.stage_model(j).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
    info.update(warm_seconds=perf_counter()-start)
    rng = random.Random(info['seed'])
    rng.shuffle(cases)
    rows = []
    for i,case in enumerate(cases):
        case_id = case['case_id']
        order = list(methods)
        rng.shuffle(order)
        indices = [k for k,v in enumerate(order) if v in ('adaptive','chosen_replay','terminal_replay')]
        k = order.index('adaptive')
        order[indices[0]],order[k] = order[k],order[indices[0]]
        if i==0:
            order.append('jitter')
        path = root/case_id/'block.json'
        info.update(current=case_id)
        write(state,info)
        if not path.exists():
            block = dict(case_id=case_id, order=order, paths={}, started=N.utc())
            sim = Simulator(case)
            for method in order:
                r = {}
                block['paths'][method] = r
                time_one(sim,pairs,method,block['paths'],r)
            for family in [('fixed','sequential'),('adaptive','chosen_replay','terminal_replay')]:
                assert len({block['paths'][m].get('data_digest') for m in family})==1
            block.update(acquisitions=list(sim.cache.values()), simulation_seconds=sim.seconds)
            for r in block['paths'].values():
                r['scores'] = evaluate(r,sim.truth)
            write(path,dict(block,ended=N.utc()))
        paths = read(path)['paths']
        for method in methods:
            r = paths[method]
            if 'error' in r:
                info['failures'].append([case_id,method])
            rows.append(dict(case_id=case_id, method=method, **r['scores'],
                             **{k:r[k] for k in COLUMNS[-5:]}))
        info['completed'].append(case_id)
        print(case_id,'mean seconds',round(np.mean([r['seconds'] for r in paths.values()]),2),
              'elapsed',round(perf_counter()-START,1),flush=True)
        write(state,info)
    summarize(root,pairs,300.,rows)
    fixed = [r for r in rows if r['method']=='fixed']
    info.update(reference_seconds=np.quantile([r['seconds'] for r in fixed],.9),
                provisional=sum(r['status']!='ok' for r in fixed)>2,
                status='failed' if info['failures'] else 'complete',
                peak_rss_kib=rss(), ended=N.utc(), wall_seconds=perf_counter()-START)
    write(state,info)
    print(info['status'],info['reference_seconds'],info['wall_seconds'],flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pairs',type=int,required=True,choices=(4,5,6))
    parser.add_argument('--resume',action='store_true')
    args = parser.parse_args()
    batch(args.pairs,args.resume)
