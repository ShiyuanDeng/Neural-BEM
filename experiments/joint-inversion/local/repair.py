"""Matched runs with bounded work on the same centred start."""
from time import perf_counter
START=perf_counter()
import csv, hashlib, random, os, subprocess, sys
from multiprocessing import get_context
from dataclasses import replace
from contextlib import ExitStack
from unittest.mock import patch
import release
from fresh import cases, folder, geometry, evaluate, Fresh, D, FIRST, L, M, N, ROOT, S, T, LIMIT, MENU, read, write, digest, key, np, rss, HERE
from ring import timely

METHODS=['adaptive','short','bounded','three','five','mixed']
FIVE=[(float(a),float((a+120)%360)) for a in range(0,360,72)]
MIXED=FIRST+[(72.,72.),(216.,216.)]


def destination(split):
    return ROOT/('2027-01-01_repair_'+split)


def objects(split):
    if split!='new':
        return cases(split)
    base=destination(split)/'contours'
    with (base/'manifest.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==32
    for i,row in enumerate(rows):
        src=base/row['geometry_file']
        assert row['split']=='validation' and digest(src)==row['sha256']
        rng=np.random.default_rng([20270121,3,i])
        row.update(case_id=hashlib.sha256(('fresh:'+row['sha256']).encode()).hexdigest()[:16],
                   source=str(src),radius=rng.uniform(.055,.075),offset=rng.uniform(.022,.038),
                   theta=rng.uniform(0,2*np.pi),rotation=rng.uniform(0,2*np.pi))
    return rows


def fit(method,sim):
    r={}
    with ExitStack() as stack:
        def bind(obj,k,v):
            stack.enter_context(patch.object(obj,k,v))
        if method!='adaptive':
            ops=D._Warmup.operations
            def limited(*args,**kwargs):
                first=ops(*args,**kwargs)[0]
                return [replace(first,stage=replace(first.stage,iterations=6))]
            bind(D._Warmup,'operations',limited)
        if method not in ('adaptive','short'):
            for i in range(1,6):
                model=L.stage_model(i)
                bind(model,'SETTINGS',replace(model.SETTINGS,most_steps=6,most_trials=12))
        fixed=method in ('three','five','mixed')
        if fixed:
            pairs={'three':FIRST,'five':FIVE,'mixed':MIXED}[method]
            bind(release,'uniform',lambda n:pairs)
            if method=='mixed':
                warm=M.warmup
                bind(M,'warmup',lambda c,p,y:warm(c,S.AnglePairs(FIRST),y[:,:3]))
        release.path('fixed' if fixed else 'adaptive',sim.reveal,M,r,
                     cap=3 if method=='three' else 5,bound_warmup=True)
    return r


def worker(args):
    cpu,split,rows,methods=args
    os.sched_setaffinity(0,{cpu})
    root=destination(split)
    for row in rows:
        ident=row['case_id']
        curve,truth,err=geometry(row)
        ring=D.Ring(curve,4.)
        ring.physics=D.context(96)
        tic=perf_counter()
        pairs=S.AnglePairs(list(dict.fromkeys(FIRST+FIVE+MIXED)))
        with patch.object(S,'FREQUENCIES_HZ',MENU):
            y=ring.signal(pairs)
            diff=float(abs(y-D.fields(curve,4.,pairs,D.context(128))).max()/T.ETA)
        assert diff<.1
        write(root/'checks'/(ident+'.json'),dict(vertex_error_m=err,refinement_sd=diff,seconds=perf_counter()-tic))
        for draw in (0,1):
            order=random.Random(20270120+draw*100+int(row['index'])).sample(methods,len(methods))
            sim=Fresh(ring,ident+(':1' if draw else ''))
            paths={m:fit(m,sim) for m in order}
            stamp=perf_counter()
            for r in paths.values():
                r['scores']=evaluate(r,truth)
            dest=root/f'draw_{draw}'/ident/'block.json'
            write(dest,dict(case_id=ident,draw=draw,cpu=cpu,paths=paths,order=order,
                            acquisitions=list(sim.cache.values()),simulation_seconds=sim.seconds,
                            scoring_seconds=perf_counter()-stamp))
            saved=read(dest)
            for r in saved['paths'].values():
                assert r['pairs']==len(set(map(key,r['links'])))<=5 and r['reads']==5*r['pairs']
                assert timely(r['checkpoints'],LIMIT)==r['answer']
                assert r['seconds']<=LIMIT or r['scores']['E']==1
            if split!='new':
                prior=read(folder(split)/f'draw_{draw}'/ident/'block.json')
                old={key(a['pair']):a for a in prior['acquisitions']}
                for a in saved['acquisitions']:
                    if key(a['pair']) in old:
                        b=old[key(a['pair'])]
                        assert a['noise']==b['noise']
                        for x,y in zip(a['clean'],b['clean']):
                            assert abs(x['real']-y['real'])+abs(x['imag']-y['imag'])<1e-10
            print(ident,draw,round(perf_counter()-START,2),flush=True)
    return rss()


def run(split,methods):
    root=destination(split)
    root.mkdir(parents=True,exist_ok=True)
    state=root/'state.json'
    state.touch(exist_ok=False)
    rows=objects(split)
    write(root/'cases.json',rows)
    info=dict(status='running',started=N.utc(),pid=os.getpid(),methods=methods,limit=LIMIT,
              revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              hashes={str(p):digest(p) for p in [root/'cases.json',*[HERE/(n+'.py') for n in
                      ['repair','fresh','release','ring','decisions','menu']]]})
    write(state,info)
    M.W.one_thread()
    for i in range(1,6):
        for fine in (False,True):
            L.stage_model(i).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
    random.Random(20270120).shuffle(rows)
    try:
        with get_context('fork').Pool(16) as pool:
            info['peak_worker_kib']=max(pool.map(worker,[(i,split,rows[i::16],methods) for i in range(16)]))
        assert len(list(root.glob('draw_*/*/block.json')))==64
        info.update(status='complete')
    except BaseException as exc:
        info.update(status='failed',error=repr(exc))
        raise
    finally:
        info.update(wall_seconds=perf_counter()-START,ended=N.utc())
        write(state,info)


if __name__=='__main__':
    run(sys.argv[1],sys.argv[2:] or METHODS)
