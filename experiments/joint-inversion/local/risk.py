"""R02. Read-only feature experiment on the saved continuations."""
from time import perf_counter
start = perf_counter()
import traceback
import numpy as np
from scipy.stats import rankdata
from ring import L, ROOT, S, T, Work, digest, key, metrics, read, rss, setup, Simulator, write
from timing import HARD

SOURCE = ROOT/'2027-01-01_time_paired_fits'
OUT = ROOT/'2027-01-01_check_action_risk/risk.json'


def features(p, links, data):
    q = np.array(p['q'])
    pairs = S.AnglePairs(links)
    m = L.stage_model(5)
    value,jac = m.fields(q,pairs,jacobian=True)
    loss = np.sum(abs((value-data)/T.ETA)**2)
    np.testing.assert_allclose(loss,p['loss'],rtol=1.e-8)
    scale = m.prior(28)
    J = np.vstack((jac.real,jac.imag)).reshape(-1,28)*scale/T.ETA
    _,s,V = np.linalg.svd(J,full_matrices=False)
    v = V[-1]*scale
    sd = 1/np.sqrt(1+s[-1]**2)
    h = 1.e-3
    plus,minus = [m.fields(q+sign*h*v,pairs)[0] for sign in (1,-1)]
    second = np.linalg.norm(plus+minus-2*value)/(T.ETA*h*h)
    motion = abs(m.state(q+sd*v).points(512)-m.state(q).points(512))
    return dict(loss=loss/data.size/2,condition=s[0]/max(s[-1],1.e-14),
                curvature=sd*second/max(s[-1],1.e-14)*4/np.pi,
                spread=np.percentile(motion,95),degenerate=s[-1]<1.e-14)


def summarize(rows):
    y = np.array([r['harm'] for r in rows],int)
    risk = {name:rankdata([r[name] for r in rows]) for name in ('loss','condition','curvature','spread')}
    risk['combined'] = np.mean(list(risk.values()),axis=0)
    summary = {}
    for name,x in risk.items():
        index = np.argsort(x,kind='stable')
        curve = []
        for k in range(len(rows)+1):
            a = y[index[:k]]
            curve.append(dict(kept=k,harm_approved=sum(a),good_rejected=sum(1-y[index[k:]]),
                              harm_recall=1-sum(a)/sum(y) if sum(y) else None,
                              harm_precision=np.mean(y[index[k:]]) if k<len(rows) else None))
        summary[name] = dict(at_13=curve[13],curve=curve)
    return dict(cases=len(rows), harms=int(sum(y)), harmed_objects=len({r['case'] for r in rows if r['harm']}),
                scores=summary)


def run(out):
    cases = setup()
    cases_by_id = {c['case_id']:c for c in cases}
    out['rows'] = rows = []
    work = Work()
    for case_id in cases_by_id:
        path = SOURCE/case_id/'block.json'
        block = read(path)
        cache = {key(r['pair']):np.array([complex(t['real'],t['imag']) for t in r['data']])
                 for r in block['acquisitions']}
        for method in ('sequential','adaptive'):
            trail = block['paths'][method]
            for i in (4,5):
                p = trail['checkpoints'][i]
                links = trail['links'][:p['links']]
                data = np.column_stack([cache[key(pair)] for pair in links])
                tic = perf_counter()
                with work.instrument():
                    feat = features(p,links,data)
                rows.append(dict(case=case_id,method=method,index=i,source_sha256=digest(path),**feat,
                                 seconds=perf_counter()-tic))
    out.update(**work.totals())
    for r in rows:
        case = cases_by_id[r['case']]
        truth = Simulator(case).truth
        cp = read(SOURCE/r['case']/'block.json')['paths'][r['method']]['checkpoints']
        prior = next(p for p in reversed(cp[:r['index']+1]) if p['valid'])
        before = metrics(prior['q'],truth)
        after = metrics(cp[r['index']+1]['q'],truth)
        r.update(before=before,after=after,hard=case['shape'] in HARD,
                 harm=bool(after['failure'] or after['E']>before['E']+.02))
    for hard in (False,True):
        out['hard' if hard else 'dev'] = summarize([r for r in rows if r['hard']==hard])


if __name__=='__main__':
    if OUT.exists():
        raise FileExistsError(OUT)
    out = {}
    try:
        run(out)
        out['status']='complete'
        for k in ('dev','hard'):
            print(k,out[k]['harms'],out[k]['harmed_objects'],[(n,v['at_13']['harm_approved']) for n,v in out[k]['scores'].items()])
    except Exception:
        out.update(error=traceback.format_exc(),status='failed')
        raise
    finally:
        out.update(wall_seconds=perf_counter()-start,peak_rss_kib=rss())
        write(OUT,out)
        print(out['wall_seconds'])
