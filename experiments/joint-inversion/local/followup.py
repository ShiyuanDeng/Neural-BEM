"""Run registered paired blocks, one folder per noise draw, with the original path."""
from time import perf_counter
START = perf_counter()
import argparse
from pathlib import Path
import random
import subprocess
import numpy as np

from paired import collect, table
from release import LIMIT, path
from ring import DOC, FIRST, L, M, N, ROOT, S, Simulator, digest, key, read, rss, setup, write
from timing import HARD, HERE, evaluate, summarize

RIVALS = ['000','fixed','fixed_hold','adaptive','001','111','fixed_quarter_freq','fixed_quarter']
BATCHES = {
    14: ('recheck_nonuniform_layout', [10,11,12,13], RIVALS, 'fixed_quarter'),
    15: ('test_half_time', [10,11], RIVALS, 'fixed_quarter'),
    16: ('test_double_time', [10,11], RIVALS, 'fixed_quarter'),
    13: ('cross_position_order_and_frequency', [8,9],
         [f'{i:03b}' for i in range(8)]+['fixed','fixed_hold','adaptive','fixed_quarter','frozen'], '111'),
    8: ('check_late_on_fresh_noise', [2,3,4,5],
        ['fixed','fixed_hold','adaptive','late_hold','late'], 'late'),
    10: ('compare_at_four_links', [6,7],
         ['fixed','fixed_hold','adaptive','late_hold','late'], 'late'),
    11: ('compare_at_six_links', [6,7],
         ['fixed','fixed_hold','adaptive','late_hold','late'], 'late')
}


def register(root, cases, methods, draws):
    for draw in draws:
        folder = root/f'draw_{draw}'
        folder.mkdir(parents=True)
        (folder/'cases.csv').write_text('case_id,shape_id\n'+''.join(
            f"{o['case_id']},{o['shape_id']}\n" for o in cases))
        write(folder/'methods.json', methods)


def score(paths, sim):
    for r in paths.values():
        r['scores'] = evaluate(r,sim.truth)
        def observed(field):
            pieces = []
            for action in r['actions']:
                if action['action']=='reveal':
                    entry = sim.cache[key(action['pair'])]
                    menu = list(entry.get('frequencies',action['frequencies']))
                    pieces.extend(entry[field][menu.index(f)] for f in action['frequencies'])
            assert len(pieces)==r['reads']
            return np.asarray(pieces)
        clean, noise = observed('clean'), observed('noise')
        r['snr_db'] = 20*np.log10(np.linalg.norm(clean)/np.linalg.norm(noise))
        diff = np.abs(np.diff(r['links'],axis=0))
        r['tx_rx_travel_m'] = S.RING_RADIUS*np.deg2rad(np.minimum(diff,360-diff).sum(axis=0))


def run(root, cases, methods, draws, candidate, batch, resume, cap, limit):
    state = root/'state.json'
    sources = [HERE/(n+'.py') for n in ('followup','release','ring','timing','paired')]
    simulator = Simulator
    if batch>=13:
        from decisions import MenuSimulator
        simulator = MenuSimulator
        sources += [HERE/(n+'.py') for n in ('menu','decisions')]
    inputs = [root/f'draw_{d}'/name for d in draws for name in ('cases.csv','methods.json')]
    hashes = {str(p):digest(p) for p in sources+[DOC/'smoke.json']+inputs}
    if state.exists() and (not resume or read(state)['sha256']!=hashes or read(state)['status']=='complete'):
        raise FileExistsError(state)
    info = dict(status='running',started=N.utc(),sha256=hashes,limit=limit,failures=[],
                revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                seed=2027010100+batch,completed=[])
    hold = N.private(M)
    hold.BANDS = N.HOLD
    responsive = N.private(M)
    for j in range(1,6):
        for fine in (False,True):
            L.stage_model(j).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
    info.update(setup_seconds=perf_counter()-START)
    rng = random.Random(info['seed'])
    for draw in draws:
        folder = root/f'draw_{draw}'
        assert methods == read(folder/'methods.json')
        progress = dict(status='running',started=N.utc(),draw=draw,limit=limit,failures=[],completed=[])
        rows = []
        tic = perf_counter()
        for case in rng.sample(cases,len(cases)):
            ident = case['case_id']
            info.update(current=[draw,ident])
            write(state,info)
            order = rng.sample(methods,len(methods))
            dest = folder/ident/'block.json'
            if not dest.exists():
                sim = simulator(case)
                if draw:
                    sim.case += f':{draw}'
                if batch in (15,16):
                    prior = read(ROOT/('2027-01-01_'+BATCHES[14][0])/folder.name/ident/'block.json')
                    for a in prior['acquisitions']:
                        sim.cache[key(a['pair'])] = {
                            k: np.array([complex(x['real'],x['imag']) for x in v])
                            if k in ('data','noise','clean') else v for k,v in a.items()}
                paths = {}
                for method in order:
                    paths[method] = r = {}
                    driver = hold if method.endswith('hold') else M
                    if method=='frozen' or (method.isdigit() and method[1]=='1'):
                        responsive.BANDS = M.BANDS
                        driver = responsive
                    path(method,sim.reveal,driver,r,cap=cap,limit=limit)
                stamp = perf_counter()
                score(paths,sim)
                write(dest,dict(case_id=ident,paths=paths,order=order,acquisitions=list(sim.cache.values()),
                                simulation_seconds=sim.seconds,scoring_seconds=perf_counter()-stamp))
            paths = read(dest)['paths']
            for method,r in paths.items():
                if 'error' in r:
                    progress['failures'].append([ident,method,r['error']])
                    info['failures'].append([draw,ident,method,r['error']])
                rows.append(dict(case_id=ident,method=method,**r['scores'],
                                 **{k:r[k] for k in ('pairs','reads','seconds','factors','rhs')}))
            progress['completed'].append(ident)
            info['completed'].append([draw,ident])
            print(draw,ident,round(perf_counter()-START,2),'errors',len(info['failures']))
            write(state,info)
        summarize(folder,cap,limit,rows,[(m,candidate) for m in methods if m!=candidate])
        progress.update(status='failed' if progress['failures'] else 'complete',ended=N.utc(),
                        wall_seconds=perf_counter()-tic,peak_rss_kib=rss())
        write(folder/'state.json',progress)
    info.update(status='failed' if info['failures'] else 'complete',ended=N.utc(),
                wall_seconds=perf_counter()-START,peak_rss_kib=rss())
    write(state,info)


def report(root, draws, candidate, cap, limit):
    folders = [root/f'draw_{d}' for d in draws]
    paths,methods = collect(folders,cap,limit,draws,hard_only=True)
    state = read(root/'state.json')
    assert state['status']=='complete' and not state['failures']
    interactions = []
    if candidate=='111':
        interactions = [(f'Position × order, F={f}', '10'+f, '00'+f, '11'+f, '01'+f) for f in '01']
    table(paths,methods,methods[0],[(m,candidate) for m in methods if m!=candidate],interactions)
    print('\nDraws in order', *draws)
    print(f"\nWall {state['wall_seconds']:.2f} s. Peak RSS {state['peak_rss_kib']/1024:.1f} MiB.\n")
    for s,ds in paths.items():
        print(f'## {s}\n')
        print('| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |')
        print('|---|---|'+'---:|'*11)
        for folder,draw,d in zip(folders,draws,ds):
            ident = next(o['case_id'] for o in read(DOC/'smoke.json') if o['shape']==s)
            for m in methods:
                r = d[m]
                a = r['answer'] or {}
                v = r['scores']
                print('| [%d](../../../../%s/%s/block.json) | %s | %.5f | %.5f | %.5f | %.2f | %d | %.4f | %.4f | %d / %d | %d | %.3f | %d / %d |'%(
                    draw,folder,ident,m,v['E'],v.get('historical_area',np.nan),v.get('rel_q',np.nan),
                    v.get('boundary95_mm',np.nan),v['failure'],r['seconds'],r['selection_seconds'],
                    r['pairs'],a.get('links',0),a.get('count',0),a.get('loss',np.nan),r['factors'],r['rhs']))
        print()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--batch',type=int,required=True,choices=BATCHES)
    mode = parser.add_mutually_exclusive_group()
    for flag in ['register','resume','report']:
        mode.add_argument('--'+flag,action='store_true')
    args = parser.parse_args()
    name,draws,methods,candidate = BATCHES[args.batch]
    root = ROOT/('2027-01-01_'+name)
    cases = [o for o in setup() if o['shape'] in HARD]
    cap = {10:4,11:6}.get(args.batch,5)
    limit = LIMIT*{15:.5,16:2.}.get(args.batch,1.)
    if cap!=5:
        clocks = read(ROOT/'2027-01-01_calibrate_four_and_six_links'/'state.json')
        assert clocks['status']=='complete' and not clocks[f'fixed_{cap}']['provisional']
        limit = clocks[f'fixed_{cap}']['reference_seconds']
    if args.register:
        register(root,cases,methods,draws)
    elif args.report:
        report(root,draws,candidate,cap,limit)
    else:
        run(root,cases,methods,draws,candidate,args.batch,args.resume,cap,limit)
