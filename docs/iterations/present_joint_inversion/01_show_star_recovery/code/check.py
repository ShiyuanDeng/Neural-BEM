"""Compare what the page shows with values worked out here from the raw run records. Uses nothing from build.py."""
import argparse
import json
from pathlib import Path
import re

import numpy as np
import shapely

RUN = Path('results/joint_inversion/2027-01-01_check_late_on_fresh_noise')
SHAPES, DRAWS, GHZ = ('star', 'hook', 'cross', 'c_shape'), (2, 3, 4, 5), ('0.4', '0.6', '0.8', '1.0', '1.2')
good, bad = 0, []


def ok(test, what):
    global good
    good += bool(test)
    if not test:
        bad.append(what)


def percent(text):
    return float(re.search(r'-?[\d.]+(?=%)', text)[0])/100


def polygon(path, scale):
    """An outline read back from the drawing on screen, in mm."""
    return shapely.Polygon(np.array([[float(v) for v in p.split()] for p in re.split('[ML]', path.strip('Z'))[1:]])/scale)


def shape_loss(seen):
    a, b = (polygon(seen[k], seen['perMm']) for k in ('fit', 'truth'))
    return None if not a.is_valid else 1-a.intersection(b).area/a.union(b).area


def moment(r, t):
    """The state of one run at time t of its own clock, straight from the record."""
    picks = [a for a in r['actions'] if a['action'] == 'choose']
    reveals = [a for a in r['actions'] if a['action'] == 'reveal' and a['at'] <= t+3e-4]
    done = [c for c in r['checkpoints'] if c['returned'] <= t+1e-5]
    over = [a for a in picks if a['at']+a['seconds'] <= t+2e-4]
    marks = [0.]+[r['warmup_seconds']]*(t >= r['warmup_seconds']-1e-5)+[c['returned'] for c in done]+[a['at']+a['seconds'] for a in over]
    marks += [r['seconds']]*(t >= r['seconds']-1e-5)
    its = r['warmup']['iterations']*(t >= r['warmup_seconds']-1e-5)+sum(c['steps'] for c in done if not c['partial'])
    lost = any(c['partial'] for c in done) or (t >= r['seconds']-1e-5 and str(r.get('interrupted_phase')).startswith('fit'))
    return dict(t=max(marks), its=its, lost=lost, links=len(reveals), done=done, choosing=sum(a['seconds'] for a in over),
                picks=[a for a in over if 'pair' in a])


def check_run(shape, d, shown, block):
    for j, m in enumerate(('fixed', 'adaptive')):
        r = block['paths'][m]
        for t, both in zip(shown['at'], shown['seen']):
            s, where = both[j], (shape, d, m, t)
            at = {'end': r['seconds'], -1: -1.}.get(t, t)
            now = moment(r, at)
            ok(abs(float(s['time'][:-2])-(r['seconds'] if t == 'end' else now['t'])) < 6.5e-4, (*where, 'time', s['time'], now['t']))
            ok(s['its'] == (f"{now['its']} +" if now['lost'] else str(now['its'])) or t == -1 and s['its'] == '0', (*where, 'iterations', s['its'], now['its']))
            links = len(r['links']) if t == 'end' else now['links'] if t != -1 else sum(a['at'] < .01 for a in r['actions'] if a['action'] == 'reveal')
            ok(s['links'] == str(links), (*where, 'links', s['links'], links))
            angles = [v for k in range(links) for v in r['links'][k]]
            ok(len(s['sensors']) == 2*links and all(abs((a[1]-v+180) % 360-180) < .6 for a, v in zip(s['sensors'], angles)), (*where, 'sensors'))
            if t == -1:
                ok(s['fit'] is None and s['name'] == 'Sensor grid' and s['E'] == '–', (*where, 'opening'))
                continue
            loss = shape_loss(s)
            q = r['answer'] if t == 'end' else now['done'][-1] if now['done'] else None
            if loss is None:
                ok(q and not q['valid'] and s['E'] == '–' and 'crosses itself' in s['more'], (*where, 'crossed'))
            else:
                ok(abs(percent(s['E'])-loss) < 9e-4, (*where, 'shape loss', s['E'], loss))
                ok(q is None or q['valid'], (*where, 'valid'))
            if t == 'end':
                ok(abs(loss-r['scores']['E']) < 4e-4 and s['E'] == f"{100*r['scores']['E']:.1f}%", (*where, 'final', s['E'], r['scores']['E']))
                ok(('failure' in s['more']) == bool(r['scores']['failure']), (*where, 'failure'))
                ok(('time limit' in s['now']) == r['deadline_stop'], (*where, 'stopped'))
                ok(('Returned from' in s['more']) == (r['answer'] != r['checkpoints'][-1]), (*where, 'returned'))
                if 'Returned from' in s['more']:
                    ok(GHZ[r['answer']['count']-1] in s['more'], (*where, 'returned band'))
            if q and loss is not None and 'Contrast' in s['more']:
                ok(abs(float(re.search(r'Contrast ([\d.]+\d)', s['more'])[1])-np.exp(q['q'][-1])/4) < .0051, (*where, 'contrast', s['more']))
            ok(s['dots'] == len(now['done']), (*where, 'loss dots'))
            if now['done']:
                c = now['done'][-1]
                loss = c['loss']/(2*c['count']*c['links'])
                ok(loss < .01 if s['last'] == '<0.01' else abs(float(s['last'])-loss) < (.0051 if loss < 9.99 else .051), (*where, 'loss', s['last'], loss))
            # the score panel
            if m == 'fixed':
                ok(not s['map'] and s['under'] == 'This side never chooses.' and len(s['spots']) == 5, (*where, 'no score'))
            elif now['picks']:
                a = now['picks'][-1]
                before = sum(x['action'] == 'reveal' and x['at'] < a['at'] for x in r['actions'])
                ok(s['map'] and s['pair'] == f"Link {before+1}: {round(a['pair'][0]) % 360}° → {round(a['pair'][1]) % 360}°", (*where, 'pair', s['pair'], a['pair']))
                ok(f"Score {a['gain']:.1f}." in s['under'], (*where, 'score', s['under'], a['gain']))
                used = [x for x in s['spots'] if x[0] == 5]
                ok(np.allclose([x[1:] for x in used], [[v % 360 for v in p] for p in r['links'][:before]], atol=.5), (*where, 'used links'))
                ok(np.allclose([x[1:] for x in s['spots'] if x[0] == 9], [a['pair']], atol=.5), (*where, 'marker'))
                if before+1 > len(r['links']):
                    ok('before it was read' in s['foot'], (*where, 'unread'))
            else:
                ok(not s['map'] and (s['under'] == 'No score yet.' or t == 'end' or 'cut the search off' in s['under']), (*where, 'empty map', s['under']))
            ok(s['row'] == ['end'] if t == 'end' else len(s['row']) == (now['t'] > 0), (*where, 'marked row', s['row']))
        rows = shown['table'][j]
        number = lambda x: float(x) if x else 0.
        fit, choose = (sum(number(row[k]) for row in rows[:-1]) for k in (1, 2))
        ok(abs(fit-(r['seconds']-r['selection_seconds'])) < .006 and abs(choose-r['selection_seconds']) < .0025, (shape, d, m, 'table sums', fit, choose))
        ok(abs(fit+choose-float(rows[-1][3])) < .006 and abs(float(rows[-1][3])-r['seconds']) < 5.1e-4, (shape, d, m, 'table end'))
        stages = [row for row in rows if row[0].startswith('Fit')]
        for row, c in zip(stages, r['checkpoints']):
            ok(abs(float(row[3])-c['returned']) < 5.1e-4 and ('not saved' in row[4]) == c['partial'] and ('cut off' in row[0]) == c['partial'], (shape, d, m, row))
            ok(('crosses' in row[6]) == (not c['valid']), (shape, d, m, row))


def main(path):
    shown = json.loads(path.read_text())
    ids = {o['shape']: o['case_id'] for o in json.load(open('docs/iterations/test_joint_inversion/smoke.json'))}
    blocks = {(s, d): json.load(open(RUN/f'draw_{d}'/ids[s]/'block.json')) for s in SHAPES for d in DRAWS}
    for (s, d), block in blocks.items():
        check_run(s, d, shown[f'{s}{d}'], block)
    loss = lambda s, m: [blocks[s, d]['paths'][m]['scores']['E'] for d in DRAWS]
    pct = lambda v: f'{100*v:.1f}%'
    text = shown['text']
    ok([v.strip() for v in text['draws']] == [pct(v) for m in ('fixed', 'adaptive') for v in loss('star', m)], 'four draws')
    ok([percent(v) for v in text['means']] == [percent(pct(np.mean(loss('star', m)))) for m in ('fixed', 'adaptive')], 'means')
    # the third link's full fit: from the drawing of the last moment before the first choice
    three = []
    for d in DRAWS:
        run, r = shown[f'star{d}'], blocks['star', d]['paths']['adaptive']
        c = [c for c in r['checkpoints'] if c['links'] == 3][-1]
        k = max(i for i, t in enumerate(run['at']) if t != 'end' and t != -1 and t <= c['returned']+1e-5)
        three.append(shape_loss(run['seen'][k][1]))
    want = [np.mean(loss('star', 'fixed')), np.mean(three), np.mean(loss('star', 'adaptive')), np.mean(loss('star', 'late'))]
    ok(np.allclose([percent(v) for v in text['bars']], want, atol=8e-4), ('bars', text['bars'], want))
    ok(all(pct(w) == v for w, v in zip(np.array(want)[[0, 2, 3]], np.array(text['bars'])[[0, 2, 3]])), 'bars, saved ones')
    others = [(s, m) for s in SHAPES[1:] for m in ('fixed', 'adaptive')]
    ok(all(v.startswith(pct(np.mean(loss(*k)))) and v.endswith(f'draw 4: {pct(loss(*k)[2])}') for v, k in zip(text['others'], others)), ('others', text['others']))
    for row, m in zip(text['five'], ('fixed', 'fixed_hold', 'adaptive', 'late', 'late_hold')):
        paths = [b['paths'][m] for b in blocks.values()]
        means = [np.mean(loss(s, m)) for s in SHAPES]
        ok(row[1:] == [*map(pct, [*means, np.mean(means)]), str(sum(p['scores']['failure'] for p in paths)), f"{np.mean([p['seconds'] for p in paths]):.2f} s"], (m, row))
    v = text['values']
    adaptive = [blocks[s, d]['paths']['adaptive'] for s in SHAPES for d in DRAWS]
    wins = sum(a < f for s in SHAPES[1:] for a, f in zip(loss(s, 'adaptive'), loss(s, 'fixed')))
    ok(v['wins'] == str(wins), ('wins', v['wins'], wins))
    ok(v['meanlinks'] == f"{np.mean([r['pairs'] for r in adaptive]):.1f}" and all(r['deadline_stop'] for r in adaptive), 'adaptive links and stops')
    stops = [s for (s, d), b in blocks.items() if b['paths']['fixed']['deadline_stop']]
    ok(stops == ['star']*int(v['fixedstops']) and all(b['paths']['fixed']['pairs'] == 5 for b in blocks.values()), 'fixed stops')
    star = [blocks['star', d]['paths']['adaptive']['links'] for d in DRAWS]
    for k, to, name in ((3, 72, 'near4'), (4, 216, 'near5')):
        ok(v[name] == f'{max(abs(a-to) for x in star if len(x) > k for a in x[k]):.1f}°', (name, v[name]))
    ok(all(len(x) > 3 for x in star), 'link 4 on every star draw')
    print(good, 'passed,', len(bad), 'failed')
    for b in bad[:30]:
        print('FAIL', b)
    raise SystemExit(bool(bad))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shown', type=Path)
    main(parser.parse_args().shown)
