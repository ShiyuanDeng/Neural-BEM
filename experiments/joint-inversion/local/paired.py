"""Check the paired observations and summarize repeated draws by underlying object."""
import csv

import numpy as np

from ring import DOC, FREQ, key, noise, read, timely
from timing import HARD


def collect(folders, cap, limit, draws, hard_only=False):
    objects = read(DOC/'smoke.json')
    if hard_only:
        objects = [o for o in objects if o['shape'] in HARD]
    methods = read(folders[0]/'methods.json')
    paths = {o['shape']: [] for o in objects}
    clean = {}
    for folder, draw in zip(folders, draws, strict=True):
        state = read(folder/'state.json')
        assert state['status'] == 'complete' and not state['failures']
        assert state['limit'] == limit and state['draw'] == draw
        assert sorted(state['completed']) == sorted(o['case_id'] for o in objects)
        assert methods == read(folder/'methods.json')
        with (folder/'cases.csv').open() as src:
            assert list(csv.DictReader(src)) == [{k:o[k] for k in ('case_id','shape_id')} for o in objects]
        for obj in objects:
            ident = obj['case_id']
            block = read(folder/ident/'block.json')
            assert block['case_id'] == ident and sorted(block['paths']) == sorted(methods)
            acquisitions = {}
            for a in block['acquisitions']:
                k = key(a['pair'])
                assert k not in acquisitions
                acquisitions[k] = a.get("frequencies",FREQ)
                for j, f in enumerate(acquisitions[k]):
                    expected = noise(ident+(f':{draw}' if draw else ''),a['pair'],f)
                    def value(field):
                        x = a[field][j]
                        return complex(x['real'], x['imag'])
                    assert expected == value('noise') and value('data') == value('clean')+expected
                    assert abs(clean.setdefault((ident,k,f),value('clean'))-value('clean')) < 1e-13
            for r in block['paths'].values():
                links = set(map(key,r['links']))
                assert links <= acquisitions.keys() and len(links) == r['pairs'] <= cap
                seen = set()
                for action in r['actions']:
                    if action['action']!='reveal':
                        continue
                    k = key(action['pair'])
                    for f in action['frequencies']:
                        assert f in acquisitions[k] and (k,f) not in seen
                        seen.add((k,f))
                    assert len(seen)==action['reads']
                assert len(seen)==r['reads'] <= 5*r['pairs'] and r['seconds'] <= limit
                if 'frequencies' in r and r['answer']:
                    assert all((key(p),f) in seen for p in r['links'][:r['answer']['links']]
                               for f in r['frequencies'][:r['answer']['count']])
                assert timely(r['checkpoints'],limit) == r['answer']
                if r['answer']:
                    assert r['answer']['returned'] <= r['seconds']
                for field, suffix in [('factors','factor'), ('rhs','rhs')]:
                    assert r[field] == sum(w['count'] for w in r['work'] if w['kind'].endswith(suffix))
            paths[obj['shape']].append(block['paths'])
    return paths, methods


def table(paths, methods, base, contrasts, interactions=()):
    rng = np.random.default_rng(20261231)
    print('# Paired noise results\n')
    print('Loss is one minus IoU. Area is symmetric difference over true area. '
          'Means weight objects equally. Percentiles pool individual runs. '
          'Intervals use 5,000 paired object resamples after averaging draws. '
          'Distances and material errors use valid estimates. All times in seconds.\n')
    groups = [('Hard four', HARD)]
    if len(paths)>len(HARD):
        groups.insert(0, ('All eight', list(paths)))
    for title, names in groups:
        print('## '+title+'\n')
        index = rng.integers(len(names),size=(5000,len(names)))
        def ci(x):
            low, high = np.quantile(x[index].mean(axis=1),[.025,.975])
            return f'{x.mean():.5f} [{low:.5f}, {high:.5f}]'
        print('| Method | Mean loss | Gain vs '+base+' [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |')
        print('|---|'+'---:|'*13)
        loss, failure, seconds = {}, {}, {}
        for m in methods:
            runs = [d[m] for s in names for d in paths[s]]
            valid = [r['scores'] for r in runs if r['scores']['status']=='ok']
            def metric(k):
                return np.mean([x[k] for x in valid]) if valid else np.nan
            def avg(k):
                return np.mean([r[k] for r in runs])
            v = np.array([r['scores']['E'] for r in runs])
            loss[m] = v.reshape(len(names),-1).mean(1)
            failure[m] = np.array([r['scores']['failure'] for r in runs]).reshape(len(names),-1)
            seconds[m] = avg('seconds')
            delta = loss[base]-loss[m]
            print('| %s | %.5f | %s | %.1f%% | %.4f / %.4f | %.5f | %d / %d | %.5f | %.4f / %.2f | %.2f / %.2f | %.3f / %.3f | %.3f / %.3f | %.1f / %.1f | %d |'%(
                m,v.mean(),ci(delta),100*delta.mean()/loss[base].mean(),*np.quantile(v,[.5,.9]),
                metric('historical_area'),failure[m].sum(),len(runs)-len(valid),metric('rel_q'),
                metric('boundary95'),metric('boundary95_mm'),avg('pairs'),avg('reads'),
                *np.quantile([r['seconds'] for r in runs],[.5,.9]),avg('fit_seconds'),avg('selection_seconds'),
                avg('factors'),avg('rhs'),sum(r['deadline_stop'] for r in runs)))
        print('\n| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |\n|---|---|---:|---:|---:|---:|')
        for a,b in contrasts:
            diff = loss[a]-loss[b]
            print(f'| {a} | {b} | {ci(diff)} | {100*diff.mean()/loss[a].mean():.1f}% | {seconds[b]/seconds[a]:.3f} | {ci((failure[b]-failure[a]).mean(1))} |')
        for label, a,b,c,d in interactions:
            print(f'\n{label} {ci(loss[a]-loss[b]-loss[c]+loss[d])}.')
        print()
    print('## Loss by object and draw\n')
    print('| Object | '+' | '.join(methods)+' |\n|---|'+'---:|'*len(methods))
    for s, runs in paths.items():
        print('| '+s+' | '+' | '.join(' / '.join(f"{d[m]['scores']['E']:.5f}" for d in runs) for m in methods)+' |')


if __name__ == '__main__':
    from release import FOLDERS, LIMIT
    paths, methods = collect(FOLDERS,5,LIMIT,[0,1])
    table(paths, methods, 'fixed', [(a,b) for a in ('fixed','adaptive','late','fixed_hold')
                                   for b in ('early_hold','fixed_hold','late') if a!=b],
          [('Change in early gain with holding','late_hold','early_hold','late','early')])
