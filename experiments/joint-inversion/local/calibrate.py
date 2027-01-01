"""R01 fixed timings for the smaller and larger reference caps."""
from time import perf_counter
START = perf_counter()
import argparse
import random
import subprocess
import numpy as np
from ring import DOC, FIRST, L, M, N, ROOT, S, Simulator, digest, read, rss, setup, write
from timing import HERE, evaluate, time_one

FOLDER = ROOT/'2027-01-01_calibrate_four_and_six_links'


def run(resume):
    cases = setup()
    methods = read(FOLDER/'methods.json')
    state = FOLDER/'state.json'
    inputs = [HERE/(x+'.py') for x in ('calibrate','timing','ring')]
    hashes = {str(p):digest(p) for p in inputs+[DOC/'smoke.json',FOLDER/'methods.json',FOLDER/'cases.csv']}
    if state.exists() and (not resume or read(state)['sha256']!=hashes or read(state)['status']=='complete'):
        raise FileExistsError(state)
    info = dict(status='running',started=N.utc(),sha256=hashes,failures=[],
                revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                seed=2027010109,completed=[])
    for j in range(1,6):
        for fine in (False,True):
            L.stage_model(j).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
    info.update(setup_seconds=perf_counter()-START)
    rng = random.Random(info['seed'])
    rng.shuffle(cases)
    blocks = []
    for i,case in enumerate(cases):
        ident = case['case_id']
        info.update(current=ident)
        write(state,info)
        order = rng.sample(methods,len(methods))
        if not i:
            order += [m.replace('fixed','jitter') for m in order]
        dest = FOLDER/ident/'block.json'
        if not dest.exists():
            paths = {}
            sim = Simulator(case)
            for name in order:
                method,n = name.split('_')
                paths[name] = r = {}
                time_one(sim,int(n),method,paths,r)
            stamp = perf_counter()
            for r in paths.values():
                r['scores'] = evaluate(r,sim.truth)
            write(dest,dict(case_id=ident,paths=paths,order=order,acquisitions=list(sim.cache.values()),
                            simulation_seconds=sim.seconds,scoring_seconds=perf_counter()-stamp))
        block = read(dest)['paths']
        for name,r in block.items():
            if 'error' in r:
                info['failures'].append([ident,name,r['error']])
        blocks.append(block)
        info['completed'].append(ident)
        write(state,info)
        print(ident,round(perf_counter()-START,2),len(info['failures']))
    for m in methods:
        j = blocks[0][m.replace('fixed','jitter')]
        assert j['data_digest']==blocks[0][m]['data_digest'] and j['scores']==blocks[0][m]['scores']
        info[m] = dict(reference_seconds=np.quantile([b[m]['seconds'] for b in blocks],.9),
                       provisional=sum(b[m]['scores']['status']!='ok' for b in blocks)>2,
                       jitter_seconds=j['seconds']-blocks[0][m]['seconds'])
    info.update(status='failed' if info['failures'] else 'complete',ended=N.utc(),
                wall_seconds=perf_counter()-START,peak_rss_kib=rss())
    write(state,info)


def report():
    info = read(FOLDER/'state.json')
    assert info['status']=='complete' and len(info['completed'])==8
    print('# Fixed reference clocks\n')
    for m in read(FOLDER/'methods.json'):
        rows = []
        print('## '+m+'\n')
        print('| Object | Loss | Area | Material error | Boundary p95 mm / radii | Fail | Pairs / reads | Seconds | Factors / RHS | Residual |')
        print('|---|'+'---:|'*9)
        for o in read(DOC/'smoke.json'):
            dest = FOLDER/o['case_id']/'block.json'
            r = read(dest)['paths'][m]
            x = r['scores']
            rows.append(r)
            assert r['pairs']==int(m[-1]) and r['reads']==5*r['pairs'] and r['selection_seconds']>=0
            print('| [%s](../../../../%s) | %.5f | %.5f | %.5f | %.2f / %.4f | %d | %d / %d | %.4f | %d / %d | %.2f |'%(
                o['shape'],dest,x['E'],x.get('historical_area',np.nan),x.get('rel_q',np.nan),
                x.get('boundary95_mm',np.nan),x.get('boundary95',np.nan),x['failure'],r['pairs'],r['reads'],
                r['seconds'],r['factors'],r['rhs'],(r['answer'] or {}).get('loss',np.nan)))
        loss = [r['scores']['E'] for r in rows]
        print('\nLoss mean %.5f, median %.5f, p90 %.5f. Median %.4f s, p90 %.16f s. First timing repeat minus original %.4f s. Mean factors / RHS %.1f / %.1f.\n'%(
            np.mean(loss),*np.quantile(loss,[.5,.9]),np.median([r['seconds'] for r in rows]),
            info[m]['reference_seconds'],info[m]['jitter_seconds'],np.mean([r['factors'] for r in rows]),
            np.mean([r['rhs'] for r in rows])))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--report',action='store_true')
    args = parser.parse_args()
    if args.report:
        report()
    else:
        run(args.resume)
