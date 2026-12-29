"""Data of the page in activity 14, from the saved shapes of activities 13 and 15. No fits: each shape is scored once again.

Every saved shape must give back its recorded misfits, and the drawn regions their recorded widths, cover and misses.
The true outline is scored on the same readings with the same formula, at the true material.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from math import erfc, sqrt
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points

from experiments.choose_next_pair import scene as S
from experiments.expand_the_passing_range.run import OLD, OUT, SOURCE
from experiments.expand_the_passing_range.search import anchors
from experiments.quantify_shape_uncertainty import family as F
from .profile import Readings
from .run import inputs, read_case
from .score import NODES, samples, xy

PAGE = Path('docs/iterations/quantify_shape_uncertainty/14_show_the_passing_shapes/page')
TRUE_PERMITTIVITY = 16.                                    # contrast 4 in the background of 4
SMOOTH = .5                                                # slowest over mean speed, the reviewer's class of smooth shapes
GRID = dict(grid_size=1e-6)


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
        for ring in (polygon.exterior, *polygon.interiors):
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
        self.distance = shapely.distance(self.area, truth)
        self.covered = int(shapely.covers(self.area, truth).sum())

    def path(self):
        drawn = self.area.simplify(.004)
        assert drawn.is_valid and drawn.symmetric_difference(self.area).area < .002*self.area.area
        return svg(drawn)

    def meta(self):
        return dict(region=self.path(), width=self.width, covered=self.covered, miss=float(self.distance.max()))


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
        record = dict(i=i, m=round(max(state['M'], state['M_fine']), 2), q=numbers_mm(q),
                      r=[round(v, 2) for v in points[0].r.tolist()])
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

    # The narrowest even band round the fit that holds the truth: sized with the truth, so only a yardstick.
    ring = polygons[0].exterior
    plain = float(shapely.distance(ring, outline).max())
    band = ring.buffer(plain, quad_segs=64)
    assert shapely.distance(band, outline).max() < .005
    meta = dict(limit=readings.line, shapes=len(records), **wider.meta(), first=dict(earlier.meta(), shapes=count),
                eight=Range(eight, outline).covered, plain=plain, band=svg(band.simplify(.004)), stable=frozen['stable'],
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
        sharp = max((i for i in range(count, len(records)) if radius[i] < 5), key=lambda i: records[i]['d'])
        meta['smooth'] = dict(smooth.meta(), radius=float(radius[1:][keep[1:]].min()), without_5mm=blunt.width)
        meta['sharp'] = dict(q=records[sharp]['q'], radius=float(radius[sharp]))
    if first['worst_mm']:
        worst = shapely.get_coordinates(outline)[earlier.distance.argmax()]
        meta['worst'] = [[round(v, 3) for v in p.coords[0]] for p in
                         (shapely.Point(worst), nearest_points(earlier.area, shapely.Point(worst))[0])]
    return key, meta, records


def check_text(page, cases, roster):
    """The typed sentences of the page against the records."""
    text = (page/'index.html').read_text()
    two, three, kite, last = (cases[k] for k in ('circle-2', 'circle-3', 'kite-2', 'kite-3'))
    circles, every = (two, three), list(cases.values())
    ten = json.loads((OLD.parent/'ten'/'scores.json').read_text())
    unsure = [c['alike'] for k, c in cases.items() if k != 'circle-3']
    right = sorted(100*(1-p['wrong']) for p in unsure)
    bands = sorted(c['plain'] for c in every)
    widths = sorted(c['width'] for c in every)
    old_ten = sorted(c['combined']['mean_width_mm'] for c in ten.values())
    push = [max(r['push'] for r in c['rounds'][2:]) for c in every]
    for part in ('%.1f to %.1f mm either side of the fit' % (bands[0], bands[-1]),
                 '%.1f to %.1f mm wide in total' % (2*bands[0], 2*bands[-1]),
                 'shading averages %.1f to %.1f mm' % (widths[0], widths[-1]),
                 '%.1f and %.1f mm wide instead of %.1f and %.1f' % (
                     two['smooth']['width'], three['smooth']['width'], two['width'], three['width']),
                 '%d and %d of 256 pushes' % (two['budget'], three['budget']),
                 'missed the truth by up to %.2f mm' % three['first']['miss'],
                 '>%.2f mm</text>' % three['first']['miss'], 'missed by up to %.2f mm' % kite['first']['miss'],
                 'stuck on %d of 16 sides' % three['stuck'],
                 'at most %.0f to %.0f%% of the time' % (right[0], right[-1]),
                 'told apart %.0f%% of the time' % (100-100*three['alike']['wrong']),
                 'were %.1f to %.1f mm wide' % (old_ten[0], old_ten[-1])):
        assert part in text, part
    assert [c['stable'] for c in every] == [False, False, True, True]                         # kites settled, circles not
    assert push[0] > .25 < push[1] and max(push[2:]) <= .25 and max(r['added'] for c in every[2:] for r in c['rounds'][2:]) <= .1
    assert all(c['covered'] == 4096 and not c['miss'] for c in every)                                                 # 4 of 4
    assert [k for k, c in cases.items() if c['first']['covered'] < 4096] == ['circle-3', 'kite-2']           # missed two before
    assert [c['eight'] for c in (three, kite)] == [4025, 3919]                       # both misses remain with the eight points
    for c in circles:
        assert .23 < 1-c['smooth']['width']/c['width'] < .28 and c['smooth']['covered'] == 4096                  # a quarter
        assert .14 < 1-c['smooth']['without_5mm']/c['width'] < .18                                                  # a sixth
        assert c['smooth']['radius'] > 20 and abs(c['truth'][2]-50) < 1e-6
        assert c['budget'] > 128                                                                            # more than half
    assert all(c['at_limit'] > 160 for c in every)                                              # most stop at the data limit
    assert right[-1] < 95 < 100-100*three['alike']['wrong'] and all(4 < p['apart'] < 5 for p in unsure)          # 4 to 5 mm
    assert all(c['truth_misfit'] <= c['limit'] for c in every)
    narrow = min(cases, key=lambda k: cases[k]['first']['width'])
    assert narrow == max(cases, key=lambda k: cases[k]['first']['miss']) == 'circle-3'
    assert len(roster['selected']) == 4 and len(roster['excluded']) == 8                                             # 4 of 12


def main(page, only_text):
    if only_text:
        cases = json.loads((page/'cases.js').read_text()[len('const CASES='):-2])
        return check_text(page, cases, json.loads((OLD/'inputs.json').read_text()))
    selected, roster = inputs(SOURCE)
    assert roster == json.loads((OLD/'inputs.json').read_text())
    with ProcessPoolExecutor(max_workers=4) as pool:
        done = list(pool.map(case, [(key, value[0]) for key, value in sorted(selected.items())]))
    cases = {key: meta for key, meta, _ in done}
    (page/'cases.js').write_text('const CASES='+json.dumps(cases, separators=(',', ':'))+';\n')
    for key, _, records in done:
        lines = [json.dumps(r, separators=(',', ':')) for r in records]
        (page/f'shapes_{key}.json').write_text('[\n'+',\n'.join(lines)+'\n]\n')
    for key, c, _ in done:
        print(key, c['shapes'], 'inside', c['first']['covered'], c['eight'], c['covered'],
              'width %.2f to %.2f' % (c['first']['width'], c['width']), 'settled', c['stable'],
              'push', *('%.2f' % r['push'] for r in c['rounds']), 'plain band +-%.2f' % c['plain'], 'work limit', c['budget'],
              'truth %.2f of %.2f' % (c['truth_misfit'], c['limit']),
              'alike %.3f mm, wrong %.2f%%' % (c['alike']['apart'], 100*c['alike']['wrong']),
              *(['smooth %.2f (corners over %.0f mm), without corners under 5 mm %.2f, sharp shape %.1f mm' % (
                  c['smooth']['width'], c['smooth']['radius'], c['smooth']['without_5mm'], c['sharp']['radius'])]
                if 'smooth' in c else []))
    check_text(page, cases, roster)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--page', type=Path, default=PAGE)
    parser.add_argument('--text', action='store_true', help='only check the typed sentences against the saved cases.js')
    args = parser.parse_args()
    main(args.page, args.text)
