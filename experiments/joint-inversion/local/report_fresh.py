"""Check every acquired value and aggregate by contour before paired resampling."""
from collections import Counter
import sys
import numpy as np
from fresh import folder, cases, SPLITS, LIMIT, MENU
from ring import digest, key, noise, read, timely


def report(split):
    root=folder(split)
    info=read(root/'state.json')
    assert info['status'] in ('complete','errors')
    assert all(digest(p)==h for p,h in info['sha256'].items())
    rows=cases(split)
    assert read(root/'cases.json')==rows and digest(root/'cases.json')==info['cases_sha256']
    _,n,k,methods=SPLITS[split]
    errors=Counter()
    paths={m:[] for m in methods}
    sim=score=0.
    for row in rows:
        ident=row['case_id']
        clean={}
        for draw in range(k):
            block=read(root/f'draw_{draw}'/ident/'block.json')
            assert block['case_id']==ident and set(block['paths'])==set(methods)
            sim+=block['simulation_seconds']
            score+=block['scoring_seconds']
            acquired=set()
            for a in block['acquisitions']:
                pair=key(a['pair'])
                assert list(MENU)==a['frequencies']
                for j,f in enumerate(MENU):
                    def value(field):
                        x=a[field][j]
                        return complex(x['real'],x['imag'])
                    assert value('noise')==noise(ident+(f':{draw}' if draw else ''),a['pair'],f)
                    assert value('clean')+value('noise')==value('data')
                    assert abs(clean.setdefault((pair,f),value('clean'))-value('clean'))<1.e-11
                    acquired.add((pair,f))
            for m,r in block['paths'].items():
                seen=set()
                for a in r['actions']:
                    if a['action']=='reveal':
                        seen.update((key(a['pair']),f) for f in a['frequencies'])
                        assert len(seen)==a['reads']
                assert seen<=acquired and len(seen)==r['reads']<=25
                assert len(set(map(key,r['links'])))==r['pairs']<=5
                assert timely(r['checkpoints'],LIMIT)==r['answer']
                if r['seconds']>LIMIT:
                    assert r['scores']['E']==1
                    errors['overrun']+=1
                elif 'release.Deadline' in r.get('error',''):
                    errors['warm-up timeout']+=1
                elif 'error' in r:
                    errors[r['error'].strip().splitlines()[-1]]+=1
                for field,suffix in [('factors','factor'),('rhs','rhs')]:
                    assert r[field]==sum(w['count'] for w in r['work'] if w['kind'].endswith(suffix))
                if r['answer']:
                    assert r['answer']['returned']<=r['seconds']
                paths[m].append(r)
    print(f'# {split.capitalize()} comparison\n')
    print(f"{n} shapes, {k} draws each. Wall {info['wall_seconds']:.2f} s. Peak worker {info['peak_worker_kib']/1024:.1f} MiB.")
    print(f'Simulation during acquisition {sim:.2f} worker s, scoring {score:.2f} worker s. Forward preparation is separate.\n')
    print('Exceptions counted as failures',dict(errors),'\n')
    print('Mean loss is one minus IoU. Lower is better. Failure includes no answer, loss of at least 25% or material error over 20%. Missing or late returns score one. Other errors use valid returns. Times in seconds.\n')
    print('| Method | Mean loss | Median / p90 | Fail / invalid | Material | Boundary p95 mm | Area | Pairs / reads | Median / p90 s | Fit / choose s | Factors / RHS | Stops |')
    print('|---|'+'---:|'*11)
    loss,fail={},{}
    for m,rs in paths.items():
        valid=[r['scores'] for r in rs if r['scores']['status']=='ok']
        def metric(f):
            return np.mean([r[f] for r in valid]) if valid else np.nan
        def avg(f):
            return np.mean([r[f] for r in rs])
        loss[m]=np.array([r['scores']['E'] for r in rs]).reshape(n,k)
        fail[m]=np.array([r['scores']['failure'] for r in rs]).reshape(n,k)
        print('| %s | %.5f | %.4f / %.4f | %d / %d | %.4f | %.3f | %.4f | %.2f / %.2f | %.3f / %.3f | %.3f / %.3f | %.1f / %.1f | %d |'%(
            m,loss[m].mean(),*np.quantile(loss[m],[.5,.9]),fail[m].sum(),n*k-len(valid),metric('rel_q'),
            metric('boundary95_mm'),metric('historical_area'),avg('pairs'),avg('reads'),
            *np.quantile([r['seconds'] for r in rs],[.5,.9]),avg('fit_seconds'),avg('selection_seconds'),
            avg('factors'),avg('rhs'),sum(r['deadline_stop'] or 'release.Deadline' in r.get('error','') for r in rs)))
    index=np.random.default_rng(20261231).integers(n,size=(5000,n))
    def ci(a):
        values=a.mean(1)
        low,high=np.quantile(values[index].mean(1),[.025,.975])
        return f'{values.mean():.5f} [{low:.5f}, {high:.5f}]'
    print('\nPaired 95% intervals resample whole shapes after averaging draws. Positive gain favours the candidate. These intervals cannot rule out rare failures.\n')
    print('| Reference | Candidate | Gain [95%] | Relative | Extra failures [95%] | Time ratio |\n|---|---|---:|---:|---:|---:|')
    for a,b in [('fixed_quarter','111'),('fixed_quarter_freq','111'),('adaptive','111'),('fixed','adaptive'),
                ('fixed_quarter','adaptive'),('000','adaptive'),('fixed','fixed_quarter'),('adaptive','fixed_quarter'),('fixed','000')]+([('frozen','111')] if 'frozen' in paths else []):
        delta=loss[a]-loss[b]
        ratio=sum(r['seconds'] for r in paths[b])/sum(r['seconds'] for r in paths[a])
        print(f'| {a} | {b} | {ci(delta)} | {delta.mean()/loss[a].mean():.1%} | {ci(fail[b]-fail[a])} | {ratio:.3f} |')
    if '100' in paths:
        for f in '01':
            print('\nPosition × order at frequency setting',f,ci(loss['10'+f]+loss['01'+f]-loss['00'+f]-loss['11'+f]))
    print('\n| Mean loss | '+' | '.join(methods)+' |\n|---|'+'---:|'*len(methods))
    for family in sorted({o['family'] for o in rows}):
        mask=[o['family']==family for o in rows]
        print('| '+family+' | '+' | '.join(f'{v[mask].mean():.4f}' for v in loss.values())+' |')
    print('\n| Case by draw | '+' | '.join(methods)+' |\n|---|'+'---:|'*len(methods))
    for i,row in enumerate(rows):
        for j in range(k):
            p=root/f'draw_{j}'/row['case_id']/'block.json'
            print(f'| [{row["family"]} {i}/{j}](../../../../{p}) | '+' | '.join(f'{v[i,j]:.4f}' for v in loss.values())+' |')


if __name__=='__main__':
    report(sys.argv[1])
