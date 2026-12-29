"""Data of the page in activity 14, from the saved records of activities 13, 15, 16 and 17. No fits: each shape is scored once again.

Every saved shape must give back its recorded misfits, and the drawn regions their recorded widths, cover and misses.
The true outline is scored on the same readings with the same formula, at the true material.

cases: the four cases, each with its range and with the band from its fit (one sensitivity solve). bands: the 100 kite draws
that tested that band, rebuilt from the frozen fits. fresh: the 100 kite draws that tested the range, every range rebuilt from
its shapes. text: only the typed sentences.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from math import erfc, sqrt
from pathlib import Path
import tarfile
import tempfile

import numpy as np
import shapely
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points

from experiments.choose_next_pair import scene as S
from experiments.expand_the_passing_range.run import OLD, OUT, SOURCE
from experiments.expand_the_passing_range.search import anchors
from experiments.quantify_shape_uncertainty import family as F
from experiments.test_bands_from_the_fit import band as B
from .profile import Readings
from .run import inputs, read_case
from .score import NODES, samples, xy

FRESH = Path('results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage')
TESTED = Path('results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/coverage')
PAGE = Path('docs/iterations/quantify_shape_uncertainty/14_show_the_passing_shapes/page')
TRUE_PERMITTIVITY = 16.                                    # contrast 4 in the background of 4
SMOOTH = .5                                                # slowest over mean speed, the reviewer's class of smooth shapes
GRID = dict(grid_size=1e-6)
FLOOR, WIDE = .101, 20                                     # speed ratio of a fit at the floor, full width in mm that is no distance


def true_state(shape):
    saved = json.loads((Path('development_results/TG-002/inputs')/shape/'truth.json').read_text())
    z = S.LENGTH*(np.array(saved['real'])+1j*np.array(saved['imag']))
    orders = np.arange(len(z))-len(z)//2
    z[abs(z) < 1e-12] = 0
    kept = abs(orders) <= F.BAND
    assert not z[~kept].any()
    full = np.zeros(2*F.BAND+1, complex)
    full[orders[kept]+F.BAND] = z[kept]
    return z, F.numbers(F.S.State(full, TRUE_PERMITTIVITY), F.C)


def svg(region):
    parts = []
    for part in shapely.get_parts(region):
        polygon = orient(part)
        for ring in (polygon.exterior, *(hole for hole in polygon.interiors if shapely.Polygon(hole).area > 1e-3)):
            parts.append('M'+'L'.join(f'{x:.2f} {y:.2f}' for x, y in ring.coords[:-1])+'Z')
    return ''.join(parts)


def numbers_mm(q):
    return [round(v, 4) for v in 1000*np.asarray(q)[:-1]]


def wrong(gap):
    """How often the best test between two known shapes picks the wrong one, their predictions being gap noise units apart."""
    return erfc(gap/sqrt(8))/2


def corner(q):
    """Smallest radius of curvature in mm."""
    c = 1000*S.state(np.asarray(q)).coefficients
    k = 1j*(np.arange(len(c))-len(c)//2)
    v, a = samples(k*c, NODES), samples(k**2*c, NODES)
    return float((abs(v)**3/np.maximum(abs((v.conj()*a).imag), 1e-30)).min())


def contact(q, point, mm):
    """Where the outline comes nearest to the pushed point, as its parameter."""
    c = 1000*S.state(np.asarray(q)).coefficients
    t = 2*np.pi*np.argmin(abs(samples(c, NODES)-point))/NODES
    fine = t+np.linspace(-1, 1, 401)*2*np.pi/NODES
    away = abs(np.exp(1j*np.outer(fine, np.arange(len(c))-len(c)//2)) @ c-point)
    assert abs(away.min()-abs(mm)) < 1e-3
    return round(float(fine[away.argmin()] % (2*np.pi)), 5)


class Range:
    """Where a set of outlines disagrees, the fit being the first of them."""

    def __init__(self, polygons, truth):
        self.area = shapely.union_all(polygons).difference(shapely.intersection_all(polygons))
        self.width = self.area.area/polygons[0].length
        shapely.prepare(self.area)
        self.distance = shapely.distance(self.area, truth)
        self.covered = int(shapely.covers(self.area, truth).sum())

    def path(self):
        drawn = self.area.simplify(.004)
        assert drawn.is_valid and drawn.symmetric_difference(self.area).area < .002*self.area.area
        return svg(drawn)

    def meta(self):
        return dict(region=self.path(), width=self.width, covered=self.covered, miss=float(self.distance.max()))


def strip(z, end, keep):
    """The area swept between the outline and its shifted copy, over the kept points only."""
    corners = np.stack([xy(z), xy(np.roll(z, -1)), xy(np.roll(end, -1)), xy(end)], axis=1)[keep]
    return shapely.union_all(shapely.make_valid(shapely.polygons(corners)))


def band_from_fit(q, root, truth, split=False):
    """The band of activity 17 round one fit. Split: at the speed floor its very wide stretch is kept apart, to be drawn without an end."""
    info = {}
    region, fit = B.local_band(q, root, info), shapely.Polygon(xy(1000*samples(S.state(q).coefficients, NODES)))
    shapely.prepare(region)
    found = dict(region=svg(region.simplify(.03)), width=region.area/fit.length, covered=int(shapely.covers(region, truth).sum()),
                 widest=info['max_width_mm'], speed=F.slowest(q, F.C))
    if split and found['speed'] <= FLOOR:
        normal, rows, speed = B.normal_rows(q)
        half, z = 1000*B.MULTIPLIER*np.linalg.norm(rows @ root, axis=1), 1000*(B.BASIS @ q[:-1])
        wide = 2*half > WIDE
        assert (np.diff(np.r_[wide[-1], wide].astype(int)) == 1).sum() == 1                   # one stretch
        rest = shapely.union_all([strip(z, z+side*normal*half, ~wide) for side in (-1, 1)])
        assert shapely.difference(region, rest.union(strip(z, z+normal*half, wide)).union(strip(z, z-normal*half, wide))).area < .01
        line = z[wide]
        found['floor'] = dict(region=svg(rest.simplify(.03)), out=svg(strip(z, z+120*normal, wide).simplify(.03)),
                              inside=svg(strip(z, z-60*normal, wide).simplify(.03)), share=(speed*wide).sum()/speed.sum(),
                              line='M'+'L'.join(f'{v.real:.2f} {v.imag:.2f}' for v in np.r_[line[::30], line[-1]]),
                              mid=[round(line.mean().real, 2), round(line.mean().imag, 2)])
    return found


def case(job):
    key, row = job
    readings = Readings(row)
    saved, old, sides, positions = read_case(OLD/key)
    first = json.loads((OLD/'scores.json').read_text())[key]['combined']
    frozen = json.loads((OUT/'classification.json').read_text())[key]
    scored = json.loads((OUT/'scores.json').read_text())[key]
    seeds = [json.loads((OUT/key/f'seed-{n}.json').read_text())['sides'] for n in range(1, 5)]
    new = sum(seeds, [])
    where = [(4*p['position'], s['sign']) for p in positions for s in p['sides']
             for part in (s, s['rise']) for r in part['targets'] if r['passes']]
    assert len(old) == len(saved)+len(where) == first['shapes'] and len(new) == 256
    fit = np.array(old[0]['q'])
    pushed = 1000*anchors(fit)

    records, polygons, predictions, speed = [], [], [], []
    for i, state in enumerate(old+new):
        q = np.array(state['q'])
        points = [readings.point(q, False, fine, archived=i < len(old)) for fine in (False, True)]
        for point, name in zip(points, ('M', 'M_fine')):
            assert abs(point.S-state[name]) < 1e-6 and point.S <= readings.line
        record = dict(i=i, m=round(max(state['M'], state['M_fine']), 2), q=numbers_mm(q))
        if i >= len(old):
            p = state['position']
            record.update(p=p, s=state['sign'], d=round(state['mm'], 3), a=contact(q, pushed[p], state['mm']),
                          n=1+(i-len(old))//64)
            assert state['mm'] > 0 and state['stop'] in ('small gain', 'budget')
            if state['stop'] == 'budget':
                record['b'] = 1
        elif i >= len(saved):
            p, sign = where[i-len(saved)]
            record.update(p=p, s=sign, d=round(abs(state['mm']), 3), a=round(state['angle'], 5))
            assert np.sign(state['mm']) == sign
        records.append(record)
        predictions.append([point.r for point in points])
        polygons.append(shapely.Polygon(xy(1000*samples(S.state(q).coefficients, NODES))))
        speed.append(F.slowest(q, F.C))
    speed, count = np.array(speed), len(old)

    z, truth = true_state(key.split('-')[0])
    outline = shapely.points(xy(1000*samples(z, 4096)))
    earlier, wider = Range(polygons[:count], outline), Range(polygons, outline)
    assert np.isclose(earlier.width, first['mean_width_mm'], rtol=1e-6) and earlier.covered == first['covered']
    assert abs(earlier.distance.max()-first['worst_mm']) < 1e-6
    assert np.isclose(wider.width, scored['width_mm'], rtol=1e-6) and wider.covered == scored['covered'] == 4096
    # The page adds the shapes one by one, as the union of their differences from the fit. Checked on lighter outlines.
    light = [shapely.Polygon(shapely.get_coordinates(p)[:-1:8]) for p in polygons]
    steps = shapely.union_all([shapely.symmetric_difference(p, light[0], **GRID) for p in light[1:]], **GRID)
    assert shapely.symmetric_difference(steps, Range(light, outline).area, **GRID).area < 1e-4*wider.area.area
    # The same four starts, but only at the eight points of the first search.
    eight = [p for i, p in enumerate(polygons) if i < count or records[i]['p'] % 4 == 0]

    found = first['closest_predictions']
    i, j = found['indices']
    gap = max(np.linalg.norm(a-b) for a, b in zip(predictions[i], predictions[j]))
    assert abs(gap-found['max_gap']) < 1e-6
    # A stuck side of the first search never got a settled shape away from the fit.
    stuck = sum(s['inner_mm'] == 0 for s in sides)
    assert stuck == sum(s['outcome'] == 'geometry edge while passing' and s['inner_mm'] == 0 for s in sides)

    band = band_from_fit(fit, B.covariance_factor(B.residual_jacobian(fit, readings.pairs), {}), outline, split=True)
    meta = dict(limit=readings.line, shapes=len(records), **wider.meta(), first=dict(width=earlier.width, covered=earlier.covered, miss=float(earlier.distance.max())),
                eight=Range(eight, outline).covered, far=float(shapely.distance(polygons[0].exterior, outline).max()), band=band, stable=frozen['stable'],
                rounds=[dict(width=r['width_mm'], added=r['added_mm'], push=r['max_probe_gain_mm']) for r in frozen['rounds']],
                budget=sum(r['stop'] == 'budget' for r in new), at_limit=sum(r['m'] >= 43.7 for r in records[count:]), stuck=stuck, fit=numbers_mm(fit), truth=numbers_mm(truth),
                truth_misfit=max(readings.point(truth, False, fine, archived=True).S for fine in (False, True)),
                alike=dict(shapes=[i, j], apart=found['lower_mm'], gap=gap, wrong=wrong(gap)),
                anchors=[[round(v.real, 3), round(v.imag, 3)] for v in pushed])
    if key.startswith('circle'):
        radius = np.array([corner(r['q']) for r in old+new])
        keep = speed > SMOOTH
        smooth = Range([p for i, p in enumerate(polygons) if keep[i] or i == 0], outline)
        blunt = Range([p for i, p in enumerate(polygons) if radius[i] > 5 or i == 0], outline)
        meta['smooth'] = dict(width=smooth.width, radius=float(radius[1:][keep[1:]].min()), without_5mm=blunt.width)
    return key, meta, records


def outlines(states):
    return [shapely.Polygon(xy(1000*samples(S.state(np.array(s['q'])).coefficients, NODES))) for s in states]


def fresh(job):
    """One fresh kite draw: its fit, how far the truth was from it, and its range rebuilt from the saved shapes."""
    folder, saved, clean = job
    read = lambda name: json.loads((folder/name).read_text())
    q, row = read('fit.json')['fit']['q'], read('readings.json')
    _, first, _, _ = read_case(folder/'profiles/expanded')
    assert first[0]['q'] == q and read('score.json') == saved
    shapes = outlines(first+[s for n in range(1, 5) for s in read(f'expanded/seed-{n}.json')['sides']])
    truth = shapely.points(xy(1000*samples(true_state('kite')[0], 4096)))
    found, edge = Range(shapes, truth), shapes[0].exterior
    assert abs(found.width-saved['expanded']['width_mm']) < 1e-6 and found.covered == saved['expanded']['covered']
    assert (found.covered == 4096) == saved['expanded']['hit'] and abs(found.distance.max()-saved['expanded']['worst_mm']) < 1e-6
    away = shapely.distance(edge, truth)
    assert abs(away.max()-saved['required_half_mm']) < 1e-6
    assert (away.max() <= saved['fixed_radius_mm']) == saved['fixed']['hit']
    noise = (np.array([row['real'], row['imag']])-np.array([clean['real'], clean['imag']]))/clean['sigma']
    assert abs((noise**2).sum()-saved['noise_sum_squares']) < 1e-6
    assert saved['truth_pass'] == (max(saved['truth_misfits']) <= saved['limit'])
    return dict(n=saved['draw'], far=away.max(), width=found.width, noise=(noise**2).sum(), hit=saved['expanded']['hit'])


def tested(job):
    """One draw that tested the band from the fit: the band rebuilt from the frozen fit, and how far the truth was."""
    frozen, saved = job
    q = np.array(frozen['record']['fit']['q'])
    truth = shapely.points(xy(1000*samples(true_state(frozen['shape'])[0], 4096)))
    band, edge = band_from_fit(q, np.array(frozen['root']), truth), shapely.Polygon(xy(1000*samples(S.state(q).coefficients, NODES))).exterior
    assert abs(band['width']-frozen['local']['width_mm']) < 1e-9 and frozen['local']['width_mm'] == saved['local']['width_mm']
    assert band['covered'] == saved['local']['covered'] and (band['covered'] == 4096) == saved['local']['hit']
    assert abs(band['speed']-frozen['speed_ratio']) < 1e-9 and (band['speed'] <= FLOOR) == frozen['speed_floor']
    away = shapely.distance(edge, truth)
    assert abs(away.max()-saved['needed_half_mm']) < 1e-6
    worst = truth[away.argmax()]
    ends = [round(v, 3) for point in (worst, nearest_points(edge, worst)[0]) for v in point.coords[0]]
    return dict(shape=frozen['shape'], n=frozen['draw'], q=numbers_mm(q), far=away.max(), at=ends, width=band['width'], band=band['region'],
                hit=saved['local']['hit'], floor=band['speed'] <= FLOOR)


def write_bands(page):
    frozen, scores = (json.loads((TESTED/name).read_text()) for name in ('classification.json', 'scores.json'))
    assert [(r['shape'], r['draw']) for r in frozen] == [(r['shape'], r['draw']) for r in scores]
    with ProcessPoolExecutor(max_workers=4) as pool:
        draws = list(pool.map(tested, zip(frozen, scores), chunksize=5))
    kites = [{k: v for k, v in d.items() if k not in ('shape', 'floor')} for d in draws if d['shape'] == 'kite']
    assert not any(d['floor'] for d in draws if d['shape'] == 'kite')
    (page/'bands.js').write_text('const BANDS='+json.dumps(kites, separators=(',', ':'), default=float)+';\n')
    for shape in ('kite', 'circle'):
        rows = [d for d in draws if d['shape'] == shape]
        print(shape, len(rows), 'whole', sum(d['hit'] for d in rows), 'at the floor', sum(d['floor'] for d in rows),
              'mean width %.3f' % np.mean([d['width'] for d in rows]), 'mean distance %.3f' % np.mean([d['far'] for d in rows]))


def quarters(rows):
    noise = np.array([r['noise_sum_squares'] for r in rows])
    cuts = np.percentile(noise, [0, 25, 50, 75, 100])
    where = np.minimum(np.searchsorted(cuts, noise, side='right')-1, 3)
    groups = [[r for r, w in zip(rows, where) if w == k] for k in range(4)]
    return [dict(lo=cuts[k], hi=cuts[k+1], width=np.mean([r['expanded']['width_mm'] for r in g]), draws=len(g),
                 far=np.mean([r['required_half_mm'] for r in g]), hits=sum(r['expanded']['hit'] for r in g))
            for k, g in enumerate(groups)]


def write_fresh(page):
    rows, clean = (json.loads((FRESH/name).read_text()) for name in ('scores.json', 'signal.json'))
    with tempfile.TemporaryDirectory() as folder, ProcessPoolExecutor(max_workers=4) as pool:
        with tarfile.open(FRESH/'receipts.tar.xz') as saved:
            saved.extractall(folder)
        draws = list(pool.map(fresh, [(Path(folder)/str(r['draw']), r, clean) for r in rows]))
    data = dict(limit=rows[0]['limit'], fixed=rows[0]['fixed_radius_mm'], quarters=quarters(rows), draws=draws)
    (page/'fresh.js').write_text('const FRESH='+json.dumps(data, separators=(',', ':'), default=float)+';\n')
    print('fresh draws', len(draws), 'whole', sum(d['hit'] for d in draws), 'mean width %.3f' % np.mean([d['width'] for d in draws]),
          'mean distance %.3f' % np.mean([d['far'] for d in draws]))


def check_text(page):
    """The typed sentences of the page against the records."""
    text = (page/'index.html').read_text()
    cases, kites, data = (json.loads((page/name).read_text().split('=', 1)[1][:-2]) for name in ('cases.js', 'bands.js', 'fresh.js'))
    roster = json.loads((OLD/'inputs.json').read_text())
    tests, sums = (json.loads((TESTED/name).read_text()) for name in ('scores.json', 'summary.json'))
    rows, total = (json.loads((FRESH/name).read_text()) for name in ('scores.json', 'summary.json'))
    hits = {(shape, name): sum(r[name]['hit'] for r in tests if r['shape'] == shape) for shape in ('kite', 'circle') for name in ('local', 'fixed')}
    circle = [r for r in tests if r['shape'] == 'circle']
    outside = sorted(r['local']['worst_mm'] for r in circle if not r['local']['hit'])
    far, wide = np.sort([d['far'] for d in kites]), [d['width'] for d in kites]
    draws, parts = data['draws'], data['quarters']
    missed = [d for d in draws if not d['hit']]
    even = [q['local']['width_mm']['mean'] for q in sums['kite']['quarters']]
    two, three = cases['circle-2'], cases['circle-3']
    circles, every = (two, three), list(cases.values())
    unsure = [c['alike'] for k, c in cases.items() if k != 'circle-3']
    right = sorted(100*(1-p['wrong']) for p in unsure)
    for part in ('held the whole true kite in %d of 100 fresh draws' % hits['kite', 'local'], '<b>%d of 100</b>' % hits['kite', 'local'],
                 '<b>%d of 100</b>' % hits['circle', 'local'], 'whole true circle in %d draws' % hits['circle', 'local'],
                 'two misses were %.1f and %.1f mm outside' % tuple(outside),
                 '%d of 100 within 2.6 mm</text>' % (far <= 2.6).sum(), 'never beyond %.1f mm' % far[-1],
                 'within 2 mm of the fit in %d of the 100' % (far <= 2).sum(),
                 'every draw, %.1f to %.1f mm wide on average' % (min(wide), max(wide)),
                 'stays at %.1f to %.1f mm in every quarter' % (min(even), max(even)),
                 '%d of the 100 circle fits' % sum(r['speed_floor'] for r in circle),
                 '%.2f mm wide held %d kites but only %d circles' % (
                     tests[0]['fixed']['width_mm'], hits['kite', 'fixed'], hits['circle', 'fixed']),
                 'runs %.2f local standard deviations' % B.MULTIPLIER,
                 'held the whole kite in %d of 100 draws' % sum(r['expanded']['hit'] for r in rows),
                 'mean width falls from %.2f to %.2f mm' % (parts[0]['width'], parts[3]['width']),
                 'takes %.0f CPU seconds a draw' % np.mean([r['cpu_s'] for r in rows]),
                 'at most %.0f to %.0f%% of the time' % (right[0], right[-1])):
        assert part in text, part
    assert 'ettled' not in text
    # The band: at least 90% shown for each shape, every fit passes its check, no kite at the floor, circle draw 3 is.
    assert all(sums[shape]['overall']['local']['wilson95'][0] > .9 for shape in ('kite', 'circle')) and min(hits['kite', 'local'], hits['circle', 'local']) >= 96
    assert len(tests) == 200 and all(r['fit_pass'] and not r['errors'] for r in tests) and len(kites) == 100 and all(d['hit'] for d in kites)
    assert not any(r['speed_floor'] for r in tests if r['shape'] == 'kite')
    assert [k for k, c in cases.items() if c['band']['speed'] <= FLOOR] == ['circle-3'] == [k for k, c in cases.items() if 'floor' in c['band']]
    assert all(c['band']['covered'] == 4096 for c in every)
    # The range: at least 90% shown, 95% not confirmed, three misses, all in the noisiest quarter.
    low, high = total['counts']['all_attempts']['expanded']['wilson95']
    assert .9 < low < .95 < high and len(missed) == 3
    assert [q['hits'] for q in parts] == [25, 25, 25, 22] and all(q['draws'] == 25 for q in parts)
    assert max(q['far'] for q in parts) == parts[3]['far'] and parts[0]['width'] == max(q['width'] for q in parts)
    # The four cases: kites stopped growing, circles did not, all four inside after two misses.
    push = [max(r['push'] for r in c['rounds'][2:]) for c in every]
    assert [c['stable'] for c in every] == [False, False, True, True]
    assert push[0] > .25 < push[1] and max(push[2:]) <= .25 and max(r['added'] for c in every[2:] for r in c['rounds'][2:]) <= .1
    assert all(c['covered'] == 4096 and not c['miss'] for c in every)
    assert [k for k, c in cases.items() if c['first']['covered'] < 4096] == ['circle-3', 'kite-2']
    assert all(.23 < 1-c['smooth']['width']/c['width'] < .28 for c in circles)                                      # a quarter
    assert all(c['at_limit'] > 160 for c in every)                                              # most stop at the data limit
    assert right[-1] < 95 < 100-100*three['alike']['wrong'] and all(4 < p['apart'] < 5 for p in unsure)          # 4 to 5 mm
    assert len(roster['selected']) == 4 and len(roster['excluded']) == 8                                             # 4 of 12
    print('every checked sentence agrees with the records')


def write_cases(page):
    selected, roster = inputs(SOURCE)
    assert roster == json.loads((OLD/'inputs.json').read_text())
    with ProcessPoolExecutor(max_workers=4) as pool:
        done = list(pool.map(case, [(key, value[0]) for key, value in sorted(selected.items())]))
    (page/'cases.js').write_text('const CASES='+json.dumps({key: c for key, c, _ in done}, separators=(',', ':'))+';\n')
    for key, _, records in done:
        lines = [json.dumps(r, separators=(',', ':')) for r in records]
        (page/f'shapes_{key}.json').write_text('[\n'+',\n'.join(lines)+'\n]\n')
    for key, c, _ in done:
        print(key, c['shapes'], 'inside', c['first']['covered'], c['covered'], 'width %.2f to %.2f' % (c['first']['width'], c['width']),
              'stopped growing', c['stable'], 'push', *('%.2f' % r['push'] for r in c['rounds']), 'truth within %.2f' % c['far'], 'band %.2f holds %d, speed %.4f' % (c['band']['width'], c['band']['covered'], c['band']['speed']),
              'work limit', c['budget'], 'alike %.3f mm, wrong %.2f%%' % (c['alike']['apart'], 100*c['alike']['wrong']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('part', choices=('cases', 'bands', 'fresh', 'text'))
    parser.add_argument('--page', type=Path, default=PAGE)
    args = parser.parse_args()
    dict(cases=write_cases, bands=write_bands, fresh=write_fresh, text=check_text)[args.part](args.page)
