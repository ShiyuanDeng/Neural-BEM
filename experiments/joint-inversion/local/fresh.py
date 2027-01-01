"""Paired, single-start tests on supplied and independent blind contours."""
from time import perf_counter
START = perf_counter()
import argparse
import csv
import fcntl
import hashlib
import multiprocessing as mp
import os
import random
import subprocess
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely
from decisions import MenuSimulator, MENU
from followup import register
from release import path, LIMIT
from ring import (D, FIRST, L, M, N, ROOT, S, T, curve_from, digest, key,
                  polygon, read, rss, timely, write)
from timing import HERE, uniform

CORE = ['fixed','fixed_quarter','fixed_quarter_freq','000','adaptive','111']
ALL = CORE + ['001','010','011','100','101','110','frozen']
SPLITS = dict(smoke=(1,8,1,CORE), dev=(2,32,2,ALL), validation=(3,32,2,CORE))
MANIFEST = {'smoke':'e8dc6c3dda6093636e4178b2f44bbac5c81fcebe3b373b14d9feffb9ae543ba0',
            'dev':'03adda2d590cd1c025b59a5c1b5796d7c986873f9974d7a605105ac330f5e8e1'}


def folder(split):
    return ROOT/('2027-01-01_fresh_'+split+('_checked' if split=='smoke' else ''))


def cases(split):
    code,n,_,_ = SPLITS[split]
    base = folder(split)/'contours' if split=='validation' else HERE.parent/'starter'/split
    manifest = base/'manifest.csv'
    if split in MANIFEST:
        assert digest(manifest)==MANIFEST[split]
    with manifest.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows)==len({r['sha256'] for r in rows})==n
    for i,row in enumerate(rows):
        src = base/row['geometry_file']
        assert row['split']==split and int(row['index'])==i and digest(src)==row['sha256']
        rng = np.random.default_rng([20270117,code,i])
        ident = hashlib.sha256(('fresh:'+row['sha256']).encode()).hexdigest()[:16]
        row.update(case_id=ident, source=str(src), radius=rng.uniform(.055,.075),
                   offset=rng.uniform(.022,.038), theta=rng.uniform(0,2*np.pi),
                   rotation=rng.uniform(0,2*np.pi))
    return rows


def geometry(row):
    xy = np.loadtxt(row['source'],skiprows=1,delimiter=',')
    assert xy.shape==(512,2)
    z = (xy[:,0]+1j*xy[:,1])*row['radius']*np.exp(1j*row['rotation'])
    z += row['offset']*np.exp(1j*row['theta'])
    truth = shapely.Polygon(np.c_[z.real,z.imag])
    assert truth.is_valid and truth.exterior.is_ccw and abs(z).max()<S.REACH
    assert abs(truth.area-np.pi*row['radius']**2)<1e-12
    c = (np.fft.fft(z)/len(z))[np.arange(-48,49)]
    err = abs(np.fft.ifft(np.fft.fft(z)* (abs(np.fft.fftfreq(512)*512)<=48))-z).max()
    assert err<1.e-6, err
    return curve_from(dict(real=c.real/S.LENGTH,imag=c.imag/S.LENGTH)),truth,err


def evaluate(r,b):
    if r.get('error') or not r['answer']:
        return dict(status='error' if r.get('error') else 'invalid',E=1.,failure=1)
    state = L.stage_model(5).state(np.asarray(r['answer']['q']))
    a = polygon(state)
    assert a.is_valid and a.area>0
    def distance(x,y):
        pts=shapely.line_interpolate_point(x.exterior,np.arange(1024)/1024,normalized=True)
        return np.percentile(shapely.distance(pts,y.exterior),95)
    p95=max(distance(a,b),distance(b,a))
    iou=a.intersection(b).area/a.union(b).area
    rel=abs(state.permittivity/(4*S.BACKGROUND_PERMITTIVITY)-1)
    return dict(status='ok',iou=iou,E=1-iou,rel_q=rel,failure=int(1-iou>=.25 or rel>.2),
                boundary95=p95/np.sqrt(b.area/np.pi),boundary95_mm=p95*1000,
                historical_area=a.symmetric_difference(b).area/b.area)


class Fresh(MenuSimulator):
    def __init__(self,ring,ident):
        self.ring,self.case,self.cache,self.seconds=ring,ident,{},0.


def worker(job):
    cpu,split,rows=job
    os.sched_setaffinity(0,{cpu})
    code,_,count,methods=SPLITS[split]
    responsive=N.private(M)
    for row in rows:
        ident=row['case_id']
        curve,b,err=geometry(row)
        ring=D.Ring(curve,4.)
        ring.physics=D.context(96)
        tic=perf_counter()
        pairs=S.AnglePairs(list(dict.fromkeys(uniform(5)+FIRST+[(a,a) for a in (90.,180.,270.,45.)])))
        with patch.object(S,'FREQUENCIES_HZ',MENU):
            y=ring.signal(pairs)
            ref=D.fields(curve,4.,pairs,D.context(128))
        refinement=float(abs(y-ref).max()/T.ETA)
        prep=perf_counter()-tic
        write(folder(split)/'checks'/(ident+'.json'),dict(vertex_error_m=err,refinement_sd=refinement,
                                                        seconds=prep,cpu=cpu))
        assert refinement<.1, (ident,refinement)
        for draw in range(count):
            dest=folder(split)/f'draw_{draw}'/ident/'block.json'
            if dest.exists():
                continue
            order=random.Random(20270117+code*10000+100*draw+int(row['index'])).sample(methods,len(methods))
            sim=Fresh(ring,ident+(f':{draw}' if draw else ''))
            paths={}
            for m in order:
                driver=M
                if m=='frozen' or (m.isdigit() and m[1]=='1'):
                    responsive.BANDS=M.BANDS
                    driver=responsive
                paths[m]=r={}
                path(m,sim.reveal,driver,r,bound_warmup=True)
            stamp=perf_counter()
            for r in paths.values():
                r['scores']=evaluate(r,b)
                obs=[(sim.cache[key(a['pair'])],MENU.index(f)) for a in r['actions']
                     if a['action']=='reveal' for f in a['frequencies']]
                if obs:
                    def norm(k):
                        return np.linalg.norm([rec[k][j] for rec,j in obs])
                    r['snr_db']=20*np.log10(norm('clean')/norm('noise'))
            write(dest,dict(case_id=ident,cpu=cpu,draw=draw,paths=paths,order=order,
                            acquisitions=list(sim.cache.values()),simulation_seconds=sim.seconds,
                            scoring_seconds=perf_counter()-stamp))
            print(split,ident,draw,round(perf_counter()-START,2),[m for m,r in paths.items() if 'error' in r],flush=True)
    return rss()


def run(split,resume):
    root=folder(split)
    root.mkdir(parents=True,exist_ok=True)
    lock=(root.parent/('.fresh-'+split+'.lock')).open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    code,n,count,methods=SPLITS[split]
    rows=cases(split)
    state=root/'state.json'
    files=[HERE/(x+'.py') for x in ['fresh','release','ring','menu','decisions','timing','followup']]
    hashes={str(p):digest(p) for p in files}
    if resume:
        old=read(state)
        assert old['status']!='complete' and old['sha256']==hashes and read(root/'cases.json')==rows
    else:
        if state.exists():
            raise FileExistsError(state)
        write(root/'cases.json',rows)
        register(root,rows,methods,range(count))
    info=dict(status='running',started=N.utc(),split=split,sha256=hashes,limit=LIMIT,
              revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              numpy=np.__version__,cases_sha256=digest(root/'cases.json'),pid=os.getpid())
    write(state,info)
    M.W.one_thread()
    for j in range(1,6):
        for fine in (False,True):
            L.stage_model(j).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
    random.Random(20270117+code).shuffle(rows)
    ncpu=min(n,16)
    info.update(setup_seconds=perf_counter()-START,workers=ncpu)
    try:
        with mp.get_context('fork').Pool(ncpu) as pool:
            info['peak_worker_kib']=max(pool.map(worker,[(k,split,rows[k::ncpu]) for k in range(ncpu)]))
        blocks=sorted(root.glob('draw_*/*/block.json'))
        assert len(blocks)==count*n
        errors=[]
        for p in blocks:
            data=read(p)
            assert set(data['paths'])==set(methods)
            for m,r in data['paths'].items():
                if 'error' in r:
                    errors.append([str(p),m,r['error']])
                assert r['pairs']<=5 and r['reads']<=25 and r['answer']==timely(r['checkpoints'],LIMIT)
        info.update(status='complete' if not errors else 'errors',errors=errors,blocks=len(blocks))
    except BaseException as exc:
        info.update(status='failed',exception=repr(exc))
        raise
    finally:
        info.update(wall_seconds=perf_counter()-START,ended=N.utc())
        write(state,info)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('split',choices=SPLITS)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    run(args.split,args.resume)
