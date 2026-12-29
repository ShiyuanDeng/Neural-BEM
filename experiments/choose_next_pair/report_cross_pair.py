"""Summarise saved ring histories, without forward solves or refitting."""
import argparse
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from bem_inverse.io import read, write
from . import cross_pair as X

DOC = Path('docs/iterations/choose_measurements_actively/12_test_cross_pair_reception')
ZERO_DOC = DOC.parent/'14_start_with_coincident_sensors'
ORDERED_DOC = DOC.parent/'15_keep_every_ordered_reading'
COLORS = ['#475569', '#13796b', '#ba4c1c', '#6555a3']
LABELS = ['A   Paired', 'B   Cross, A positions', 'C   Cross, joint placement']


def load(out):
    run = read(out/'state.json')
    assert run['status'] == 'complete' and all(c['passed'] for c in read(out/'checks.json').values())
    data = {}
    arms = run.get('arms','ABC')
    if run.get('ordered') and not run['baseline']:
        assert run['identical_a'] == 48
        for s in run['shapes']:
            for r in run['draws']:
                for n in range(3,7):
                    path = Path(run['reference'])/'fits'/f'{s}_{r}_{n}_A.json'
                    assert X.digest(path) == run['sha256'][str(path)]
                    data[s,r,n,'A'] = read(path)
    first = read(Path(run['resumed_from'])/'steps.jsonl') if 'resumed_from' in run else None
    if run.get('baseline'):
        with (Path(run['baseline'])/'steps.jsonl').open() as stream:
            for row in map(json.loads, stream):
                if row['policy'] in ('old_free', 'shared'):
                    data[row['shape'], row['repeat'], row['n'], 'A'] = row
    gains = {}
    with (out/'steps.jsonl').open() as stream:
        for record in map(json.loads, stream):
            key = record['shape'], record['repeat'], record['n']
            gains[key] = record['gains']
            for arm in arms:
                if key+(arm,) in data:
                    continue
                if arm == 'C' and key[-1] == 3:
                    row = data[key+('B',)]
                elif first and key == (first['shape'], first['repeat'], 3) and arm == 'B':
                    row = first['B']
                elif arm == 'B' and not record['B']:
                    assert list(key)+[arm] == run['missing']
                    continue
                else:
                    row = read(out/'fits'/f'{key[0]}_{key[1]}_{key[2]}_{arm}.json')
                data[key+(arm,)] = row
    assert len(gains) == 48 and len(data) == 48*len(arms)-int('missing' in run)
    for (s, r, n, arm), row in data.items():
        assert row['fit']['N'] == 10*len(row['pairs'])
        if run.get('ordered') and arm != 'A':
            layout = X.layout(row['stations'], repeats=arm=='R')
            assert len(row['pairs']) == n*n and row['exact'] == layout.exact
            np.testing.assert_array_equal(row['slots'],layout.slots)
            np.testing.assert_array_equal(row['pairs'],X.S.canonical_degrees(layout.links))
            # Subtract the independent draws. Repeated slots must recover the same clean value.
            draws = X.noise(run['shapes'].index(s),r)
            clean = {}
            for pair, slot, value in zip(row['pairs'], layout.slots, X.readings(row).T):
                field = value-draws[slot]
                first = clean.setdefault(tuple(pair), field)
                np.testing.assert_allclose(field, first, atol=1.e-12, rtol=0.)
            assert len(clean) == row['exact']
        if arm in ('B','R'):
            paired = data[s, r, n, 'A']
            own = [row['slots'].index([i, i]) for i in range(n)]
            np.testing.assert_array_equal(X.readings(row)[:, own], X.readings(paired))
        if n > 3 and (s, r, n-1, arm) in data:
            old = data[s, r, n-1, arm]
            np.testing.assert_array_equal(X.readings(row)[:, :len(old['pairs'])], X.readings(old))
    return run, data, gains


def summary(run, data, gains):
    shapes, draws = run['shapes'], run['draws']
    counts, contrasts, gaps = {}, {}, {}
    for n in range(3, 7):
        block = {}
        for arm in run.get('arms','ABC'):
            rows = [v for k, v in data.items() if k[2:] == (n, arm)]
            block[arm] = dict(total=len(rows), area=100*np.mean([v['capped_area'] for v in rows]),
                              passes=sum(v['fit']['passes'] for v in rows),
                              valid=sum(v['valid'] for v in rows),
                              stationary=sum(v['fit']['stationary'] for v in rows),
                              contrast=100*np.mean([abs(v['errors']['permittivity_ratio']-1)
                                                   for v in rows if v['valid']]),
                              firings=X.firings(n,arm),
                              links=sorted(len(v['pairs']) for v in rows),
                              exact=sorted(v.get('exact', n) for v in rows))
        block['gains'] = {a: np.mean([v[a] for k, v in gains.items() if k[2] == n]) for a in ('count','B','C')}
        counts[n] = block
    comparisons = [('B','A',range(3,7)), ('C','B',range(4,7)), ('C','A',range(4,7)),
                   ('B','A',[3]), ('B','A',[6]), ('C','B',[6]), ('C','A',[6])]
    if run.get('ordered'):
        comparisons.extend([('R','A',range(3,7)), ('B','R',range(3,7)), ('C','R',range(4,7)),
                            ('B','R',[6]), ('R','A',[6]), ('C','R',[6])])
    for left, right, ns in comparisons:
        hardware = (left, right, ns) == ('B', 'A', [3])
        by_shape = {}
        for s in shapes:
            means = []
            for n in ns:
                m = 6 if hardware else n
                matched = [(data[s,r,n,left],data[s,r,m,right]) for r in draws
                           if (s,r,n,left) in data and (s,r,m,right) in data]
                means.append(np.mean([[a['capped_area'], b['capped_area']] for a,b in matched], axis=0))
            by_shape[s] = 100*np.mean(means, axis=0)
        score = np.array(list(by_shape.values()))
        wins = int((score[:,0]<score[:,1]).sum())
        name = 'hardware' if hardware else f'{left}-{right}_{ns[0]}to{ns[-1]}'
        contrasts[name] = dict(by_shape=by_shape, mean=score.mean(0), wins=wins,
                               promising=wins >= 4 and score[:,0].mean() < score[:,1].mean())
    for arm in 'AC':
        picks = [row['pick'] for k,row in data.items() if k[3] == arm and k[2]>3]
        angles = np.array([p['gap_deg'] for p in picks])
        gaps[arm] = dict(quantiles=np.percentile(angles,[0,25,50,75,100]), over90=sum(angles>90),
                         over1=sum(angles>1),
                         winner_warnings=sum(any(t['status'] and t['end']==p['pair'] for t in p['refinements'])
                                             for p in picks),
                         warnings=sum(t['status'] != 0 for p in picks for t in p['refinements']),
                         choices_with_warning=sum(any(t['status'] != 0 for t in p['refinements']) for p in picks),
                         fallback=sum(p['reason']=='fallback' for p in picks),
                         seconds=sum(p['seconds'] for p in picks))
    return dict(counts=counts, comparisons=contrasts, gaps=gaps)


def figures(doc, run, data, result):
    root = doc/'figures'
    root.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':10, 'text.color':'#182d3d','axes.labelcolor':'#182d3d',
                         'axes.spines.top':False, 'axes.spines.right':False, 'axes.spines.left':False})
    fig, axes = plt.subplots(1, 2, figsize=(11,4.1))
    fig.subplots_adjust(left=.06,right=.98,bottom=.24,top=.80,wspace=.22)
    for i, ax in enumerate(axes):
        ax.set_axisbelow(True)
        ax.grid(axis='y', color='#dbe5ea')
        ax.set_title(['Area error  (%)', 'Extra information over A  (nats)'][i], loc='left', weight='bold', pad=14)
        arms = (['count','B','C'] if i else list(run.get('arms','ABC')))
        labels = ['A paired', 'B cross', 'C joint', 'R repeat'] if run.get('ordered') else LABELS
        for j, arm in enumerate(arms):
            values = [v[arm]['area'] if not i else v['gains'][arm] for v in result['counts'].values()]
            color = COLORS[3] if arm=='count' and run.get('ordered') else COLORS[j]
            label = 'Repeat A' if arm == 'count' else labels[j]
            ax.bar(np.arange(3,7)+(j-(len(arms)-1)/2)*.20, values, .18, color=color, label=label)
        ax.set_xticks(range(3,7))
        ax.set_xlabel('Pairs installed')
        ax.legend(loc='upper center', bbox_to_anchor=(.5,-.21), ncol=len(arms), frameon=False,
                  fontsize=8.5, handlelength=1, columnspacing=1.1)
    fig.savefig(root/'recovery.png',dpi=160)
    plt.close(fig)
    fig, axes = plt.subplots(1,3,figsize=(12,5.9),sharey=True)
    fig.subplots_adjust(left=.16,right=.97,bottom=.13,top=.79,wspace=.18)
    fig.text(.04,.93,'Where joint placement put the new sensors',weight='bold',fontsize=15)
    fig.text(.04,.875,'Ring angles in degrees    •    Triangles mark Tx and open circles mark Rx. Each shape has two noise draws.')
    labels = [s.replace('_',' ').capitalize()+'   /   '+str(r) for s in run['shapes'] for r in run['draws']]
    for ax,n in zip(axes,[4,5,6]):
        ax.set_title(f'Pair {n}', weight='bold')
        ax.set_xlim(-12,372)
        ax.set_xticks([0,90,180,270,360])
        ax.set_yticks(range(12),labels)
        ax.set_ylim(11.65,-.65)
        ax.tick_params(length=0, pad=7)
        ax.grid(axis='x', color='#dbe5ea')
        for y,(s,r) in enumerate((s,r) for s in run['shapes'] for r in run['draws']):
            t,u = data[s,r,n,'C']['stations'][-1]
            if y//2%2==0:
                ax.axhspan(y-.5,y+.5,color='#f2f6f8',zorder=-1)
            low, high = sorted((t,u))
            spans = [(low,high)] if high-low<=180 else [(0,low),(high,360)]
            for a,b in spans:
                ax.plot([a,b],[y,y],color='#85a3b4',lw=2)
            ax.scatter(t,y,marker='^',color=COLORS[2],s=47,zorder=3)
            ax.scatter(u,y,facecolor='none',edgecolor=COLORS[1],lw=1.6,s=83,zorder=4)
    fig.savefig(root/'angles.png',dpi=160)
    plt.close(fig)


def compare_starts(run, data, doc):
    """Match all noise draws and shapes to activity 11's original 10-degree start."""
    old = X.baseline()
    cases = [(s,r,n) for s in run['shapes'] for r in run['draws'] for n in range(3,7)]
    area = np.array([[data[key+('A',)]['capped_area'],old[key]['capped_area']] for key in cases])
    area = 100*area.reshape(len(run['shapes']),len(run['draws']),4,2)
    by_shape = area.mean(axis=(1,2))
    win = int(sum(by_shape[:,0] < by_shape[:,1]))
    change = area[...,0]-area[...,1]
    diff = change.mean(axis=1)
    fig, ax = plt.subplots(figsize=(8.4,4.6))
    fig.subplots_adjust(left=.19, right=.97, top=.76, bottom=.16)
    fig.text(.045,.91,'Paired area error with 0° starts compared with 10° starts',fontsize=14,weight='bold')
    fig.text(.045,.85,'Change in percentage points, averaged over two noise draws. Negative values favour 0°.')
    limit = max(1.,np.max(abs(diff)))
    ax.imshow(diff,cmap='BrBG_r',vmin=-limit,vmax=limit,aspect='auto')
    ax.set_xticks(range(4),['3 pairs','4 pairs','5 pairs','6 pairs'])
    ax.set_yticks(range(len(diff)),[s.replace('_',' ').capitalize() for s in run['shapes']])
    ax.tick_params(length=0,pad=9)
    for (i,j), v in np.ndenumerate(diff):
        ax.text(j,i,f'{v:+.2f}',ha='center',va='center',weight='bold',
                color='white' if abs(v)>.55*limit else '#162d3d')
    fig.savefig(doc/'figures'/'start.png',dpi=160)
    plt.close(fig)
    return dict(order=['zero_deg','ten_deg'], by_count=area.mean(axis=(0,1)),
                by_shape=dict(zip(run['shapes'],by_shape)), mean=by_shape.mean(0),
                by_shape_change_pp=dict(zip(run['shapes'],diff)), wins=win,
                promising=win>=4 and change.mean()<0)


def report(out):
    run, data, gains = load(out)
    result = summary(run,data,gains)
    doc = ORDERED_DOC if run.get('ordered') else (DOC if run.get('baseline') else ZERO_DOC)
    figures(doc,run,data,result)
    if doc == ZERO_DOC:
        result['starts'] = compare_starts(run,data,doc)
    write(out/'summary.json',result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    report(parser.parse_args().out)
