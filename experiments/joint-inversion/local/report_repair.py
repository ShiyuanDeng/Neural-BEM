"""Paired comparison. Include the exact original failed draws in the regression table."""
import sys, json
from pathlib import Path
import numpy as np

def read(path):
    return json.loads(path.read_text())

def report(split):
    parent=Path('results/joint_inversion')
    root=parent/('2027-01-01_repair_'+split)
    state=read(root/'state.json')
    assert state['status']=='complete'
    methods=state['methods']
    rows=read(root/'cases.json')
    records=[]
    for row in rows:
        for j in range(2):
            suffix=Path(f'draw_{j}')/row['case_id']/'block.json'
            paths=read(root/suffix)['paths']
            if split!='new':
                paths['original']=read(parent/('2027-01-01_fresh_'+split)/suffix)['paths']['adaptive']
            records.append((row,j,paths,suffix))
    labels=methods+(['original'] if split!='new' else [])
    rng=np.random.default_rng(20261231)
    idx=rng.integers(32,size=(5000,32))
    def ci(x):
        a=x.reshape(32,2).mean(axis=1)
        lo,hi=np.quantile(a[idx].mean(axis=1),[.025,.975])
        return f'{a.mean():.4f} [{lo:.4f}, {hi:.4f}]'
    loss,fail={},{}
    print(f"# {split.capitalize()} · 32 shapes, two draws each\n")
    print(f"Wall {state['wall_seconds']:.2f} s. Peak worker {state['peak_worker_kib']/1024:.0f} MiB. Mean loss is one minus IoU. Lower is better. Invalid or late answers score one. Material and boundary errors use valid returns. Paired 95% intervals resample shapes 5,000 times.\n")
    print('| Method | Mean | Median / p90 | Fail / missing | Material | Boundary p95 mm | Pairs / reads | Seconds p50 / p90 | Fit / choose | Factors / RHS | Overruns |')
    print('|---|'+'---:|'*10)
    for m in labels:
        runs=[r[m] for _,_,r,_ in records]
        scores=[r['scores'] for r in runs]
        loss[m]=np.array([s['E'] for s in scores])
        fail[m]=np.array([int(s['failure']) for s in scores])
        good=[s for s in scores if s['status']=='ok']
        def err(k):return np.mean([s[k] for s in good]) if good else np.nan
        def avg(k):return np.mean([r[k] for r in runs])
        print('| %s | %.5f | %.4f / %.4f | %d / %d | %.4f | %.2f | %.2f / %.2f | %.3f / %.3f | %.3f / %.3f | %.0f / %.0f | %d |'%(
            m,loss[m].mean(),*np.quantile(loss[m],[.5,.9]),sum(fail[m]),64-len(good),err('rel_q'),err('boundary95_mm'),avg('pairs'),avg('reads'),
            *np.quantile([r['seconds'] for r in runs],[.5,.9]),avg('fit_seconds'),avg('selection_seconds'),avg('factors'),avg('rhs'),sum(r['seconds']>state['limit'] for r in runs)))
    print('\n| Reference | Method | Fixed | Newly failed | Loss gain [95%] | Added failure rate [95%] |\n|---|---|---:|---:|---:|---:|')
    for ref in ['adaptive','original']:
        if ref not in labels:continue
        for m in methods:
            if m==ref:continue
            delta=fail[m]-fail[ref]
            print(f'| {ref} | {m} | {(delta<0).sum()} | {(delta>0).sum()} | {ci(loss[ref]-loss[m])} | {ci(delta)} |')
    print('\nFailures marked with an asterisk.\n')
    print('| Shape / draw | '+' | '.join(labels)+' |\n|---|'+'---:|'*len(labels))
    for i,(o,d,p,f) in enumerate(records):
        cells=[f'{loss[m][i]:.4f}'+(' ∗' if fail[m][i] else '') for m in labels]
        print(f'| [{o["family"]} {o["index"]}/{d}](../../../../{root/f}) | '+' | '.join(cells)+' |')

if __name__=='__main__':report(sys.argv[1])
