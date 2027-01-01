"""Compare what the page showed in Chrome with the raw records of the run. Shares no code with build.py."""
import csv
from concurrent.futures import ProcessPoolExecutor
import json
from math import log10
from pathlib import Path
import re
import sys

import numpy as np
import shapely

RUN = Path('results/joint_inversion/2027-01-01_early_new')
ARMS = ['directstop_five', 'before_111', 'before_001']
NAMES = ['Tuned fixed', 'Repaired joint', 'Frequency only']
KIND = dict(concave_star='Concave star', fine_lobes='Fine lobes', narrow_notch='Narrow notch', smooth='Smooth')


def number(x):
    return float(x.rstrip('%s ')) / (100 if x.endswith('%') else 1)


def close(a, b, tol):
    return abs(a-b) <= tol*(1+1e-6)


def near(shown, want):
    """The page prints a loss with three figures, or two decimals below 10. It was stored with four figures."""
    return close(float(shown), want, max(.0051, .006*want)) if want < 100 else close(float(shown), want, .5+.0006*want)


def moments(r):
    """(clock, accepted steps, links, shape loss or None, loss per value or None, outline?) straight from the record."""
    joint = [a for a in r['actions'] if a['action'] == 'position']
    tune = [a for a in r['actions'] if a['action'] == 'frequency']
    out = [(0., 0, 4 if joint else 5, None, None)]
    if joint:
        out.append(([a for a in r['actions'] if a['action'] == 'reveal'][4]['at'], 0, 5, None, None))
    out.append((r['stages'][0]['at'], 6, 5, r['warmup']['E'], r['stages'][0]['entry_loss']/10))
    n = 6
    for s, c in zip(r['stages'], r['checkpoints']):
        if s['count'] == 3 and tune:
            out.append((tune[0]['at']+tune[0]['seconds'], n, 5, None, None))
        n += sum(t.get('cost', 1e99) < t['before'] for t in s['trace'])
        out.append((c['returned'], n, 5, c['E'] if c['valid'] else 'crossed', c['loss']/(2*5*s['count'])))
    out.append((r['seconds'], n, 5, r['scores']['E'], None))
    return out


def one(job):
    row, draw, seen = job
    bad, good = [], 0
    def ok(c, what):
        nonlocal good
        if c:
            good += 1
        else:
            bad.append(f"{row['index']}/{draw} {what}")
    b = json.loads((RUN/f'draw_{draw}'/row['case_id']/'block.json').read_text())
    ok(seen['name'] == f"{KIND[row['family']]} {row['index']}, draw {draw}", 'name '+seen['name'])
    z = np.array([[float(v) for v in x] for x in list(csv.reader(open(row['source'])))[1:]])
    z = (z[:, 0]+1j*z[:, 1])*row['radius']*np.exp(1j*row['rotation'])+row['offset']*np.exp(1j*row['theta'])
    truth = shapely.Polygon(1000*np.c_[z.real, z.imag])
    facts = []
    for i, arm in enumerate(ARMS):
        r, v = b['paths'][arm], b['paths'][arm]['scores']
        m = moments(r)
        joint = next((a for a in r['actions'] if a['action'] == 'position'), None)
        tune = next((a for a in r['actions'] if a['action'] == 'frequency'), None)
        for t, sides in zip(seen['at'], seen['seen']):
            s, tag = sides[i], f'{arm} at {t:.3f}'
            k = max((j for j, x in enumerate(m) if round(x[0], 5) <= t+1e-6), default=-1)
            if t < 0:
                ok(s['E'] == '–' and s['time'] == '0.000 s' and s['links'] == str(m[0][2]) and not s['tries'], tag+' intro')
                continue
            clock, its, links, _, _ = m[k]
            ok(close(number(s['time']), clock, .00115) and s['its'] == str(its) and s['links'] == str(links), tag+f" clock {s['time']} {clock} {s['its']} {its}")
            E = next((x[3] for x in reversed(m[:k+1]) if x[3] is not None), None)
            if E is None:
                ok(re.fullmatch(r'[\d.]+%', s['E']), tag+' start circle')
            elif E == 'crossed':
                ok(s['E'] == 'crossed', tag+' crossed')
            else:
                ok(close(number(s['E']), E, .00052), tag+f" shape loss {s['E']} {E}")
            loss = next((x[4] for x in reversed(m[:k+1]) if x[4] is not None), None)
            at = r['checkpoints'].index(r['answer'])
            if k == len(m)-1:                             # at the end the chart marks the fit that was returned
                loss = r['answer']['loss']/(10*r['answer']['count'])
                ok(s['last'].startswith('returned ') == (at < len(r['checkpoints'])-1), tag+' returned fit')
            ok(s['last'] is None if loss is None else near(s['last'].removeprefix('returned '), loss), tag+f" loss {s['last']} {loss}")
            ok(s['dots'] == sum(x[4] is not None for x in m[:k+1]), tag+' dots')
            # scores: only the ones the run saved
            want = []
            if joint and k >= 1:
                want += [(f'{round(a)%360}° → {round(c)%360}°', x, j == joint['selected']) for j, ((a, c), x) in reversed(list(enumerate(zip(np.round(joint['candidates'], 1), joint['scores']))))]
                ok(s['value'] == f"score {joint['scores'][joint['selected']]:.3f}" or close(float(s['value'][6:]), joint['scores'][joint['selected']], .00056), tag+' pinned score')
                a, c = np.round(r['links'][4], 1)
                ok(s['pair'] == f'Link 5: {round(a)%360}° → {round(c)%360}°' or '.5' in f'{a} {c}', tag+' pinned pair '+s['pair'])
            else:
                ok(s['value'] == ('no score yet' if joint else 'no score, places fixed'), tag+' no score')
            if tune and t+1e-6 >= round(tune['at']+tune['seconds'], 5):
                want += [(f'{(7+2*j+q)/10:.1f}', g, round(r['frequencies'][2+j]/1e8) == 7+2*j+q) for j, gs in enumerate(tune['gains']) for q, g in enumerate(gs)]
            ok(len(want) == len(s['tries']), tag+f" number of scores {len(want)} {len(s['tries'])}")
            for (name, x, on), (n2, x2, on2) in zip(want, s['tries']):
                ok((name == n2 or '→' in name) and close(float(x2), x, .0006 if x < 1 and '→' in name else .056) and on == on2, tag+f' score {name} {x} {n2} {x2}')
            want = [a % 360 for pair in zip(*r['links'][:links]) for a in pair]
            got = [x[1] for x in s['sensors']]
            ok(len(got) == len(want) and all(min(abs((g-w) % 360) for w in want) < 1.5 or min(360-abs((g-w) % 360) for w in want) < 1.5 for g in got), tag+' sensors')
        s = seen['seen'][-1][i]
        drawn = np.array([[float(x) for x in p.split()] for p in s['fit'][1:-1].split('L')])
        drawn = shapely.Polygon(np.c_[drawn[:, 0]-s['o'], s['o']-drawn[:, 1]]/s['perMm']).buffer(0)
        ok(close(1-drawn.intersection(truth).area/drawn.union(truth).area, v['E'], .006), f'{arm} drawn outline')
        ok(('failed' in s['what']) == bool(v['failure']) and ('Stopped' in s['now']) == r['deadline_stop'], arm+' verdict')
        reasons = ' and '.join(w for w, x in (('shape', v['E'] >= .25), ('material', v['rel_q'] > .2)) if x)
        found = re.fullmatch(r'Contrast ([\d.]+), true 4.00, ([\d.]+)% off\.(?: Failed on (.+)\.)?', s['more'])
        ok(found and close(float(found[2])/100, v['rel_q'], .00056) and close(abs(float(found[1])/4-1), v['rel_q'], .0026) and (found[3] or '') == reasons, f"{arm} material {s['more']}")
        # the table
        rows = seen['table'][i]
        ok(len(rows) == len(m), arm+' rows')
        fit, choose, last = 0., 0., 0.
        orders = {a['action']: a['seconds'] for a in r['actions'] if a['action'] != 'reveal'}
        for x, (clock, its, *_), q in zip(rows[1:-1], m[1:-1], range(99)):
            f, c = (float(x[j] or 0) for j in (1, 2))
            ok(close(float(x[3]), clock, .00115) and close(f+c, clock-last, .0022) and x[5] == str(its), f'{arm} table row {x}')
            fit, choose, last = fit+f, choose+c, clock
        ok(close(choose, sum(orders.values()), .0035) and close(float(rows[-1][2]), r['selection_seconds'], .0006) and close(float(rows[-1][1]), r['seconds']-r['selection_seconds'], .0006), arm+' choosing')
        stages = [x for x in rows if '/' in x[4]]
        for x, st, cp in zip(stages, r['stages'], r['checkpoints'], strict=True):
            a, n = x[4].split(' / ')
            before, after = x[7].split(' → ')
            ok(int(n) == len(st['trace']) and int(a) == sum('q' in t for t in st['trace']) and x[6] == str(st['free']), f'{arm} trials {x}')
            ok(near(before, st['entry_loss']/(10*st['count'])) and near(after, cp['loss']/(10*st['count'])), f'{arm} losses {x}')
        E = [c['E'] if c['valid'] else 1. for c in r['checkpoints']]
        at = r['checkpoints'].index(r['answer'])
        facts.append(dict(E=v['E'], mat=v['rel_q'], sec=r['seconds'], fail=v['failure'], path=E, cut=r['deadline_stop'], back=at < len(E)-1,
                          loss=r['answer']['loss']/(10*r['answer']['count'])))
    return bad, good, (row['family'], f"{KIND[row['family']]} {row['index']}, draw {draw}", facts)


def main(folder):
    rows = json.loads((RUN/'cases.json').read_text())
    seen = {}
    for p in range(4):
        seen.update(json.loads((folder/f'shown_walk{p}.json').read_text()))
    jobs = [(r, d, seen[f"{int(r['index'])}/{d}"]) for r in rows for d in (0, 1)]
    assert len(seen) == len(jobs) == 320
    with ProcessPoolExecutor(8) as pool:
        done = list(pool.map(one, jobs, chunksize=8))
    bad, good, facts = [x for d in done for x in d[0]], sum(d[1] for d in done), [d[2] for d in done]
    def ok(c, what):
        nonlocal good
        if c:
            good += 1
        else:
            bad.append(what)
    page = json.loads((folder/'shown_use.json').read_text())['text']
    filters = json.loads((folder/'shown_use.json').read_text())['filters']
    lists = [[f[2][i] for f in facts] for i in range(3)]
    for i, runs in enumerate(lists):
        n, mean = sum(r['fail'] for r in runs), lambda k: np.mean([r[k] for r in runs])
        a, s, e = page['over'][i]
        ok(a == f'{n} of 320' and close(number(s), mean('sec'), .0006) and close(number(e), mean('E'), .0006), f'overview {page["over"][i]}')
        ok(page['dots'][i] == [320, n], 'dots')
        for row, kind in zip(page['families'], [*KIND, None]):
            part = [f[2][i] for f in facts if kind in (None, f[0])]
            x, y, z = row[1+3*i:4+3*i]
            ok(x == f"{sum(r['fail'] for r in part)} of {len(part)}" and close(number(y), np.mean([r['E'] for r in part]), .0006) and close(number(z), np.mean([r['sec'] for r in part]), .0006), f'family {row}')
    failed = {f[1]: [r['fail'] for r in f[2]] for f in facts if any(r['fail'] for r in f[2])}
    groups = dict(any=set(failed), three={k for k, v in failed.items() if all(v)}, **{k: {n for n, v in failed.items() if v[i]} for i, k in enumerate(('fixed', 'joint', 'freq'))})
    for k, want in groups.items():
        ok(set(filters[k]) == want and len(filters[k]) == len(want), 'filter '+k)
    for card in page['cards']:
        runs = next(f[2] for f in facts if f[1] == card['name'])
        for (e, name, what), r in zip(card['minis'], runs):
            ok(close(number(e), r['E'], .00056) and what.startswith('failed' if r['fail'] else 'passed') and close(number(what.split(', ')[1]), r['sec'], .0006), f"card {card['name']} {name}")
        ok(len(card['why']) == sum(r['fail'] for r in runs), 'reasons')
        for text in card['why']:
            r = runs[NAMES.index(text.split(':')[0])]
            always = min(r['path']) >= .25
            first = len(r['path'])-next((i for i, x in enumerate(reversed(r['path'])) if x < .25), len(r['path']))
            ok(('from the first fit' in text) == always and ('rose past' in text) == (not always) and ('contrast' in text) == (r['mat'] > .2) and ('cross themselves' in text) == r['back'], text)
            ok(near(re.search(r'final loss ([\d.]+?)[.,](?!\d)', text)[1], r['loss']) and (always or first > 0), 'loss in '+text)
    F, P = [r for l in lists for r in l if r['fail']], [r for l in lists for r in l if not r['fail']]
    v = page['values']
    want = dict(fails=len(F), passes=len(P), early=sum(r['path'][0] >= .25 for r in F), rescued=sum(r['path'][0] >= .25 for r in P), third=sum(r['path'][2] > r['path'][1] for r in F),
                crossed=sum(r['back'] for r in F), cuts=sum(r['cut'] for r in P), warned=sum(r['loss'] > 20 for r in F), alarm=sum(r['loss'] > 20 for r in P), material=sum(r['mat'] > .2 for r in F))
    for k, x in want.items():
        ok(v[k] == str(x), f'text {k}: {v[k]} {x}')
    ok(close(number(v['slow']), max(r['sec'] for r in F), .0006) and not any(r['cut'] for r in F), 'slowest failure')
    print('text', v)
    print(good, 'comparisons passed,', len(bad), 'failed')
    print('\n'.join(bad[:25]))
    sys.exit(bool(bad))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
