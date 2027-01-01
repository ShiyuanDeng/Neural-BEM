"""Read saved fits only. No forward, gradient, warm-up or inversion calls."""
from collections import Counter
from pathlib import Path
import numpy as np
import shapely
from fresh import evaluate
from ring import ROOT, L, read, polygon, digest
from release import LIMIT

OUT = Path(__file__).parent
lines = []
add = lines.append


def truth(row):
    assert digest(row['source']) == row['sha256']
    x,y = np.loadtxt(row['source'],skiprows=1,delimiter=',').T
    z = (x+1j*y)*row['radius']*np.exp(1j*row['rotation']) + row['offset']*np.exp(1j*row['theta'])
    return shapely.Polygon(np.c_[z.real,z.imag])


def score(q,target):
    region = polygon(L.stage_model(5).state(np.asarray(q)))
    if not region.is_valid or region.area<=0:
        return None, None
    return region, 1-region.intersection(target).area/region.union(target).area


def counts(r, phase=None):
    return tuple(sum(w['count'] for w in r['work']
                     if w['kind'].endswith(s) and (phase is None or w['phase']==phase))
                 for s in ('factor','rhs'))


def fmt(x,n=3):
    return '—' if x is None else f'{x:.{n}f}'


def detail(row,draw,r,path):
    target = truth(row)
    s = r['scores']
    if r['answer']:
        saved = evaluate(r,target)
        for k in ('E','historical_area','rel_q','boundary95_mm'):
            assert abs(s[k]-saved[k])<1e-9
    assert counts(r)==(r['factors'],r['rhs']) and r['seconds']<=LIMIT
    reason = r.get('interrupted_phase','complete')
    if r.get('error'):
        assert r['error'].strip().endswith('release.Deadline') and not r.get('warmup')
        reason = 'warm-up deadline'
    if r['answer'] and 'repair_' in str(path):
        a,_ = score(r['answer']['q'],target)
        excess = a.difference(target).area/target.area
        missing = target.difference(a).area/target.area
        shift = a.centroid.distance(target.centroid)*1000
        print('outline',row['index'],draw,'excess/missing/centroid mm',round(excess,4),round(missing,4),round(shift,2))
    name = f"{row['family']} {row['index']}, draw {draw}"
    add(f"### [{name}](../../../../{path})\n")
    add(f"Returned loss {s['E']:.5f}, area {fmt(s.get('historical_area'),5)}, material error {fmt(s.get('rel_q'),5)}, boundary p95 {fmt(s.get('boundary95_mm'),2)} mm. "
        f"{r['pairs']} links, {r['reads']} readings, {r['seconds']:.4f} s online including {r['selection_seconds']:.4f} s choosing. "
        f"{r['factors']} factors, {r['rhs']} RHS. Exit {reason}.\n")
    add('| Stage | Free | Steps / trials | Fit ms | Factors / RHS | Residual / value | Fine / value | Loss | Move | Ratio | Relative error | Exit |')
    add('|---|'+'---:|'*10+'---|')
    seen = set()
    prev = None
    warm = r.get('warmup',{})
    for c in [None]+r['checkpoints']:
        if c is None:
            phase = 'warmup'
            q = warm.get('q')
            it = str(warm.get('iterations','—'))+' / —'
            free = '—'
            ms = r['warmup_seconds']*1000
            loss = fine = None
            stop = warm.get('stop','no return')
        else:
            phase = f"fit_{c['links']}_{c['count']}"
            q = c['q']
            it = f"{c.get('steps','—')} / {c.get('trials','—')}"
            free = c['free']
            ms = c['seconds']*1000 if 'seconds' in c else None
            n = 2*c['count']*c['links']
            loss = c['loss']/n
            fine = c['fine']/n if 'fine' in c else None
            stop = c.get('stop','partial')
            if c==r['answer']:
                stop += ' · returned'
        seen.add(phase)
        e = move = ratio = err = None
        if q is not None:
            region,e = score(q,target)
            ratio = np.exp(q[-1])/4
            err = abs(ratio/4-1)
            if prev is not None and region is not None:
                move = 1-region.intersection(prev).area/region.union(prev).area
            prev = region
        f,h = counts(r,phase)
        add(f'| {phase} | {free} | {it} | {fmt(ms,1)} | {f} / {h} | {fmt(loss,2)} | {fmt(fine,2)} | {fmt(e,4)} | {fmt(move,4)} | {fmt(ratio)} | {fmt(err,4)} | {stop} |')
    add('')
    for phase in sorted({w['phase'] for w in r['work']}-seen):
        f,h = counts(r,phase)
        add(f'Other work in {phase} used {f} factors and {h} RHS without a fit checkpoint.\n')


def summary(name,runs):
    if not runs:
        return
    mean = lambda k: np.mean([r[k] for r in runs])
    phases = Counter(r.get('interrupted_phase','warm deadline' if r.get('error') else 'complete') for r in runs)
    exits = Counter('none' if not r['answer'] else str(r['answer']['count']) for r in runs)
    trials = [c for r in runs for c in r['checkpoints'] if 'trials' in c]
    print(name,len(runs),'fail',sum(r['scores']['failure'] for r in runs),
          'means E/warm/time/choice/f/rhs/pairs',*(round(x,4) for x in
          [np.mean([r['scores']['E'] for r in runs]),*(mean(k) for k in
          ('warmup_seconds','seconds','selection_seconds','factors','rhs','pairs'))]),
          'known cp/steps/trials',len(trials),sum(c['steps'] for c in trials),sum(c['trials'] for c in trials))
    if name=='joint failures':
        print(dict(phases),dict(exits))


def main():
    add('# Saved checkpoint histories\n')
    add('Fit labels give link count then number of frequencies. Residual is squared misfit in noise units divided by the number of real components at that prefix. Fine uses the finer check. The ratio target is four. Loss is one minus IoU against truth. Move uses the same distance to the previous recorded outline. Invalid geometry has no intermediate overlap score.\n')
    add('Dashes mean unavailable or inapplicable. Partial stages lack trial totals and individual times. Counts include interrupted work. Warm-up reports iterations only. Failed warm-ups score one without geometry. Only final answers enter the comparisons.\n')
    failed = set()
    families = {}
    for root,method,title in [('repair_dev','five','20 · Development five'),
                              ('fresh_dev','111','18 · Development joint'),
                              ('repair_validation','five','21 · Regression star 29 only')]:
        base = ROOT/('2027-01-01_'+root)
        add(f'## {title}\n')
        records = {}
        for row in read(base/'cases.json'):
            if root=='repair_validation' and int(row['index'])!=29:
                continue
            for d in (0,1):
                path = base/f'draw_{d}'/row['case_id']/'block.json'
                r = read(path)['paths'][method]
                records[row['case_id'],d] = r
                families[row['case_id']] = row['family']
                if r['scores']['failure']:
                    detail(row,d,r,path)
        bad = {k for k,r in records.items() if r['scores']['failure']}
        if root=='repair_dev':
            five = records
            failed = bad
            summary('five failures',[records[k] for k in bad])
            summary('five successes',[r for k,r in records.items() if k not in bad])
        if method=='111':
            assert five.keys()==records.keys()
            print('family failures',Counter(families[k[0]] for k in bad))
            print('shared failures',len(failed & bad))
            print('zero-accept stages with trials, count / trials / seconds')
            for cohort in [bad,set(records)-bad]:
                no_move = [c for k in cohort for c in records[k]['checkpoints']
                           if not c['partial'] and c['trials'] and not c['steps']]
                print(len(no_move),sum(c['trials'] for c in no_move),round(sum(c['seconds'] for c in no_move),4))
            print('material failed among returns',sum(records[k]['scores'].get('rel_q',0)>.2 for k in bad))
            print('shape failed among returns',sum(records[k]['scores']['E']>=.25 for k in bad if records[k]['answer']))
            summary('joint failures',[records[k] for k in bad])
            summary('joint successes',[r for k,r in records.items() if k not in bad])
            summary('joint missing',[records[k] for k in bad if not records[k]['answer']])
            summary('joint returned failures',[records[k] for k in bad if records[k]['answer']])
            summary('five on joint failures',[five[k] for k in bad])
            summary('joint on five failures',[records[k] for k in failed])
            print('links',Counter(records[k]['pairs'] for k in bad))
            for j in range(1,6):
                cp=[c for k in bad for c in records[k]['checkpoints'] if c['count']==j and not c['partial']]
                print(j,len(cp),sum(c['steps'] for c in cp),sum(c['trials'] for c in cp),
                      round(sum(c['seconds'] for c in cp),3),max([0]+[c['trials'] for c in cp]))
    (OUT/'cases.md').write_text('\n'.join(lines).rstrip()+'\n')


if __name__=='__main__':
    main()
