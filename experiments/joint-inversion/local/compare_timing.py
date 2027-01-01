"""Post-fit comparisons of the locked methods, using paired returns only."""
import json
from pathlib import Path
import numpy as np


def read(path):
    return json.loads(path.read_text())


def table(header):
    print('\n| '+header+' |')
    print('|---|'+'---:|'*header.count('|'))


def line(*fields):
    print('| '+' | '.join(map(str,fields))+' |')


def compare():
    root = Path('results/joint_inversion/2027-01-01_early_new')
    state = read(root/'state.json')
    assert state['status'] in ('complete','errors')
    methods = state['methods']
    new, old, fixed = 'before_111','stop_111','directstop_five'
    rows = [(c['family'], read(root/f'draw_{d}'/c['case_id']/'block.json')['paths'])
            for c in read(root/'cases.json') for d in (0,1)]
    assert len(rows)==320
    print('# What changed when all five pairs entered warm-up?')
    print('\n[All outcomes](tables.md) · [Joint failure paths](checks.md). '
          'The early rule changes both when and how the fifth pair is chosen. '
          'Differences below cannot isolate timing from the score or the resulting observations.')
    table('Shape family | Method | Loss | Fail / draws | Mean material error | Warm loss | Mean s')
    for family in sorted({f for f,_ in rows}):
        for m in [old,new,fixed,'before_001']:
            runs = [p[m] for f,p in rows if f==family]
            good = [r['scores'] for r in runs if r['scores']['status']=='ok']
            line(family,m,round(np.mean([r['scores']['E'] for r in runs]),5),
                 f'{sum(r["scores"]["failure"] for r in runs)} / {len(runs)}',
                 round(np.mean([s['rel_q'] for s in good]),4),
                 round(np.mean([r['warmup']['E'] for r in runs if 'warmup' in r]),4),
                 round(np.mean([r['seconds'] for r in runs]),4))
    print('\n## Failures on the same draws\n\nRecovered means the first method failed and the second passed. '
          'New failures are the opposite. Each row covers all 320 cases.')
    table('Reference | Candidate | Both pass | Recovered | Both fail | New failures | Fewer than 25 readings for candidate')
    for ref,m in [(old,new)]+[(fixed,m) for m in methods if m!=fixed]:
        flags = np.array([[p[k]['scores']['failure'] for k in (ref,m)] for _,p in rows])
        line(ref,m,*[np.all(flags==pair,axis=1).sum() for pair in [(0,0),(1,0),(1,1),(0,1)]],
             sum(p[m]['reads']<25 for _,p in rows))
    print('\n## Stage costs\n\nTimes are means in milliseconds over entered stages, excluding decisions and acquisition. '
          'Trials include rejected moves. A tail rejection is a proposal after the last accepted step in that stage. '
          'Such a proposal can still be useful in detecting that no better move was available. '
          'The plateau count records a stop after a small accepted drop. It is not a count of saved trials.')
    table('Method | Stage | Entered | Mean ms | Accepted / tried | Tiny accepts | No accept with trials | Tail rejects | Plateau stops')
    for m in [old,new,fixed,'before_001']:
        runs = [p[m] for _,p in rows]
        line(m,'warm',len(runs),round(np.mean([r['warmup_seconds'] for r in runs])*1000,2),
             f'{sum(r["warmup"]["iterations"] for r in runs if "warmup" in r)} / —','—','—','—','—')
        for j in range(1,6):
            stages = [s for r in runs for s in r['stages'] if s['count']==j and 'seconds' in s]
            trials = [t for s in stages for t in s['trace']]
            accept = [t for t in trials if 'q' in t]
            tails = [next((k for k,t in enumerate(reversed(s['trace'])) if 'q' in t),len(s['trace'])) for s in stages]
            line(m,j,len(stages),round(1000*np.mean([s['seconds'] for s in stages]),2),
                 f'{len(accept)} / {len(trials)}',sum(t['cost']>.999*t['before'] for t in accept),
                 sum(k==len(s['trace']) and k>0 for s,k in zip(stages,tails)),sum(tails),
                 sum(s.get('plateau',False) for s in stages))


if __name__=='__main__':
    compare()
