"""Describe executed decisions and paired regressions using completed runs only."""
import sys
from pathlib import Path
import numpy as np
from ring import DOC, read, key
from timing import HARD

folder = Path(sys.argv[1])
state = read(folder/'state.json')
assert state['status']=='complete'
draws = sorted(folder.glob('draw_*'),key=lambda f:int(f.name.split('_')[-1]))
methods = read(draws[0]/'methods.json')
objs = {o['shape']:o['case_id'] for o in read(DOC/'smoke.json')}
blocks = {(s,d.name):read(d/objs[s]/'block.json') for s in HARD for d in draws}
default = (400000000,600000000,800000000,1000000000,1200000000)
print('# Executed decisions\n')
print('Means include all draws on each object. Fallback uses fewer links or bands than paid for. '
      'Sweeps count requested blocks of frequencies at one ordered pair. '
      'Decision time includes each attempted position, order or frequency choice.\n')
print('| Method | C shape loss | Hook loss | Cross loss | Star loss | Fallbacks | Mean sweeps | Choice ms median / p90 | Mean SNR dB |')
print('|---|'+'---:|'*8)
for m in methods:
    runs = [b['paths'][m] for b in blocks.values()]
    losses = np.array([r['scores']['E'] for r in runs]).reshape(len(HARD),-1).mean(1)
    fallback = sum(r['answer'] is None or r['answer']['links']<r['pairs'] or r['answer']['count']<5 for r in runs)
    choices = [1000*a['seconds'] for r in runs for a in r['actions'] if 'seconds' in a]
    q = '—' if not choices else '%.2f / %.2f'%tuple(np.quantile(choices,[.5,.9]))
    sweeps = np.mean([sum(a['action']=='reveal' for a in r['actions']) for r in runs])
    print('| %s | %.5f | %.5f | %.5f | %.5f | %d | %.2f | %s | %.2f |'%(
        m,*losses,fallback,sweeps,q,np.mean([r['snr_db'] for r in runs])))
print('\n## Choice checks\n')
for m in methods:
    runs = [b['paths'][m] for b in blocks.values()]
    actions = [a for r in runs for a in r['actions']]
    f = [tuple(a['frequencies']) for a in actions if a['action']=='frequency']
    o = [a for a in actions if a['action'].startswith('order_')]
    p = [a for a in actions if a['action'].startswith('position_')]
    if not (f or o or p):
        continue
    print(f'- {m}',end='')
    if f:
        print(f' changed the standard set {sum(x!=default for x in f)}/{len(f)} times.',end='')
    if o:
        print(f" Deferred {sum(a['free']<a['requested'] for a in o)}/{len(o)} releases.",end='')
    if p:
        gaps = [a['gap_deg'] for a in p]
        print(f" Moved {sum(a['selected']>0 for a in p)}/{len(p)} choices. Median Tx/Rx separation {np.median(gaps):.2f}°, {sum(g<1.e-6 for g in gaps)} coincident.",end='')
    print()
if '111' in methods and 'frozen' in methods:
    pairs = []
    for b in blocks.values():
        paths = b['paths']
        for m in ('111','frozen'):
            assert paths[m]['links'][:3]==paths['000']['links'][:3]
            assert paths[m]['checkpoints'][0]['q']==paths['000']['checkpoints'][0]['q']
        assert paths['111']['frequencies']==paths['frozen']['frequencies']
        if min(paths[m]['pairs'] for m in ('111','frozen'))>=4:
            pairs.append([key(paths[m]['links'][3]) for m in ('111','frozen')])
    print(f'\nChanging the state used by the position score changed link four in {sum(x!=y for x,y in pairs)} of {len(pairs)} cases with both links acquired.')
print('\n## Offline costs\n')
print('Total simulator %.2f s and scoring %.2f s.'%tuple(sum(b[k] for b in blocks.values()) for k in ('simulation_seconds','scoring_seconds')))
if all(f'{i:03b}' in methods for i in range(8)):
    print('\n## Interaction by object\n')
    print('Positive means that the two decisions together reduced loss more than their separate gains predict.\n')
    print('| Object | Position × order at fixed frequencies | At selected frequencies | Change |\n|---|---:|---:|---:|')
    contrasts = []
    for s in HARD:
        def loss(m):
            return np.mean([blocks[s,d.name]['paths'][m]['scores']['E'] for d in draws])
        a,b = [loss('10'+f)+loss('01'+f)-loss('00'+f)-loss('11'+f) for f in '01']
        contrasts.append(b-a)
        print(f'| {s} | {a:.5f} | {b:.5f} | {b-a:.5f} |')
    idx = np.random.default_rng(20261231).integers(4,size=(5000,4))
    print('\nMean interaction change %.5f [%.5f, %.5f].'%(np.mean(contrasts),
           *np.quantile(np.array(contrasts)[idx].mean(1),[.025,.975])))
