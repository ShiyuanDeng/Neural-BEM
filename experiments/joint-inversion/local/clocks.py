"""Match the two registered shared draws without pooling different deadlines."""
import numpy as np

from followup import BATCHES, RIVALS
from release import LIMIT
from ring import DOC, ROOT, key, read
from timing import HARD


def matched():
    objs = {o['shape']:o['case_id'] for o in read(DOC/'smoke.json')}
    blocks = {}
    observed = {}
    for batch,scale in [(15,.5),(14,1.),(16,2.)]:
        root = ROOT/('2027-01-01_'+BATCHES[batch][0])
        state = read(root/'state.json')
        assert state['status']=='complete' and state['limit']==scale*LIMIT
        for shape in HARD:
            for draw in (10,11):
                rec = read(root/f'draw_{draw}'/objs[shape]/'block.json')
                for a in rec['acquisitions']:
                    k = (shape,draw,key(a['pair']))
                    assert observed.setdefault(k,a)==a
                for m,r in rec['paths'].items():
                    assert r['seconds']<=state['limit'] and r['reads']<=25 and r['pairs']<=5
                    blocks[scale,shape,draw,m] = r
    return blocks


def report():
    b = matched()
    print('# Sensitivity to available time\n')
    print('Same four objects, draws 10 and 11 only. Each cell follows the order half, standard, double. '
          'Clock limits are 0.463259, 0.926518 and 1.853037 seconds (rounded). '
          'All three allow five ordered placements and 25 readings. '
          'Repeated requests match on the same draw, including their noise.\n')
    print('| Method | Mean loss | Failures / 8 | Mean seconds | Mean paid links | Mean links in answer | Stops / 8 |')
    print('|---|'+'---:|'*6)
    scales = (.5,1.,2.)
    def format_triple(values,fmt='.4f'):
        return ' / '.join(format(v,fmt) for v in values)
    for m in RIVALS:
        runs = [[b[k,s,d,m] for s in HARD for d in (10,11)] for k in scales]
        def avg(fn):
            return [np.mean([fn(r) for r in v]) for v in runs]
        def counts(fn):
            return [sum(fn(r) for r in v) for v in runs]
        cols = [format_triple(avg(lambda r:r['scores']['E'])),
                format_triple(counts(lambda r:r['scores']['failure']),'d'),
                format_triple(avg(lambda r:r['seconds']),'.3f'),
                format_triple(avg(lambda r:r['pairs']),'.2f'),
                format_triple(avg(lambda r:(r['answer'] or {}).get('links',0)),'.2f'),
                format_triple(counts(lambda r:r['deadline_stop']),'d')]
        print('| '+m+' | '+' | '.join(cols)+' |')
    print('\n## Object means\n')
    print('| Method | '+' | '.join(HARD)+' |\n|---|'+'---:|'*4)
    for m in RIVALS:
        cols = [format_triple([np.mean([b[k,s,d,m]['scores']['E'] for d in (10,11)])
                               for k in scales]) for s in HARD]
        print('| '+m+' | '+' | '.join(cols)+' |')


if __name__=='__main__':
    report()
