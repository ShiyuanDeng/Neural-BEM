"""Data of the page in activity 14, from the saved shapes of activity 13. No fits: each shape is scored once again.

Every saved shape must give back its recorded misfit, and the drawn region its recorded width, cover and miss.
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
from experiments.quantify_shape_uncertainty import family as F
from .profile import Readings
from .run import inputs, read_case
from .score import NODES, samples, xy

DATA = Path('results/shape_uncertainty/2026-12-29_profile_the_outline')
SOURCES = dict(zero=Path('results/active_sensing/2026-12-29_zero_gap_start'),
               ten=Path('results/active_sensing/2026-12-29_ring_pairs_no_material_limit'))
PAGE = Path('docs/iterations/quantify_shape_uncertainty/14_show_the_passing_shapes/page')
TRUE_PERMITTIVITY = 16.                                    # contrast 4 in the background of 4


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


def case(job):
    label, key, row = job
    readings, folder = Readings(row), DATA/label/key
    saved, states, sides, positions = read_case(folder)
    result = json.loads((DATA/label/'scores.json').read_text())[key]
    counts = json.loads((DATA/label/'classification.json').read_text())[key]['counts']
    combined = result['combined']
    where = [(p['position'], s['sign']) for p in positions for s in p['sides']
             for part in (s, s['rise']) for r in part['targets'] if r['passes']]
    assert len(states) == len(saved)+len(where) == combined['shapes']

    records, polygons, predictions = [], [], []
    for i, state in enumerate(states):
        q = np.array(state['q'])
        points = [readings.point(q, False, fine, archived=True) for fine in (False, True)]
        for point, name in zip(points, ('M', 'M_fine')):
            assert abs(point.S-state[name]) < 1e-6 and point.S <= readings.line
        record = dict(c=key, i=i, m=round(max(state['M'], state['M_fine']), 2), q=numbers_mm(q),
                      e=round(float(np.exp(q[-1])), 2), r=[round(v, 2) for v in points[0].r.tolist()])
        if i >= len(saved):
            record.update(p=where[i-len(saved)][0], s=where[i-len(saved)][1], d=round(abs(state['mm']), 3),
                          a=round(state['angle'], 5))
            assert np.sign(state['mm']) == record['s']
        records.append(record)
        predictions.append([point.r for point in points])
        polygons.append(shapely.Polygon(xy(1000*samples(S.state(q).coefficients, NODES))))

    region = shapely.union_all(polygons).difference(shapely.intersection_all(polygons))
    assert np.isclose(region.area/polygons[0].length, combined['mean_width_mm'], rtol=1e-6)
    # The page rebuilds the region as the union of the differences from the fit.
    grid = dict(grid_size=1e-6)
    steps = shapely.union_all([shapely.symmetric_difference(p, polygons[0], **grid) for p in polygons[1:]], **grid)
    assert shapely.symmetric_difference(steps, region, **grid).area < 1e-4*region.area
    drawn = region.simplify(.004)
    assert drawn.is_valid and drawn.symmetric_difference(region).area < .002*region.area

    pairs = {}
    for name, field in (('alike', 'closest_predictions'), ('wide', 'widest_found')):
        found = combined[field]
        i, j = found['indices']
        gap = max(np.linalg.norm(a-b) for a, b in zip(predictions[i], predictions[j]))
        assert abs(gap-found['max_gap']) < 1e-6
        pairs[name] = dict(shapes=[i, j], apart=found['lower_mm'], gap=gap, wrong=wrong(gap))
    # A stuck side never got a settled shape away from the fit.
    stuck = sum(s['outcome'] == 'geometry edge while passing' and s['inner_mm'] == 0 for s in sides)
    assert stuck == sum(s['inner_mm'] == 0 for s in sides)

    z, truth = true_state(key.split('-')[0])
    outline = xy(1000*samples(z, 4096))
    distance = shapely.distance(region, shapely.points(outline))
    assert abs(distance.max()-combined['worst_mm']) < 1e-6
    meta = dict(limit=readings.line, shapes=len(states), covered=combined['covered'], width=combined['mean_width_mm'],
                miss=combined['worst_mm'], verdict=result['verdict'], sides=counts, stuck=stuck, truth=numbers_mm(truth),
                truth_misfit=max(readings.point(truth, False, fine, archived=True).S for fine in (False, True)),
                pairs=pairs, region=svg(drawn))
    if not result['combined']['hit']:
        worst = shapely.Point(outline[distance.argmax()])
        meta['worst'] = [[round(v, 3) for v in p.coords[0]] for p in
                         (worst, nearest_points(region, worst)[0])]
    return label, key, meta, records


def check_text(page, cases, rosters):
    """The typed sentences of the page against the records."""
    text = (page/'index.html').read_text()
    zero, both = cases['zero'], list(cases.values())
    three = zero['circle-3']
    kite, sides = zero['kite-2'], three['sides']
    share = {k: '%.0f%%' % (c['covered']/40.96) for k, c in zero.items()}
    unsure = [c['pairs']['alike'] for group in both for k, c in group.items() if k != 'circle-3']
    right = sorted(100*(1-p['wrong']) for p in unsure)
    for part in ('up to %.2f mm' % three['miss'], '>%.2f mm</text>' % three['miss'],
                 'misfit of %.2f against the limit of %.2f' % (three['truth_misfit'], three['limit']),
                 'the truth passes at %.2f' % kite['truth_misfit'], 'missed it by up to %.2f mm' % kite['miss'],
                 'stuck on %d of 16 sides' % three['stuck'], 'Only %d sides ended' % sides['bracket'],
                 'holds only %s and %s of it' % (share['circle-3'], share['kite-2']),
                 'at most %.0f to %.0f%% of the time' % (right[0], right[-1]),
                 'told apart %.0f%% of the time' % (100-100*three['pairs']['alike']['wrong'])):
        assert part in text, part
    assert set(sides) == {'bracket', 'geometry edge while passing'}
    assert right[-1] < 95 < 100-100*max(group['circle-3']['pairs']['alike']['wrong'] for group in both)
    assert all(4 < p['apart'] < 5 for p in unsure)                                                       # 4 to 5 mm
    wide = [zero[k]['pairs']['wide']['apart'] for k in zero if k != 'circle-3']
    assert 'They are %.1f to %.1f mm apart' % (min(wide), max(wide)) in text
    assert all(c['pairs']['wide']['wrong'] < .005 for group in both for c in group.values())
    for group in both:
        assert [k for k, c in group.items() if c['covered'] == 4096] == ['circle-2', 'kite-3']           # 2 of 4
        assert all(c['truth_misfit'] <= c['limit'] for c in group.values())
        assert min(group, key=lambda k: group[k]['width']) == max(group, key=lambda k: group[k]['miss']) == 'circle-3'
    assert all(len(found['selected']) == 4 and len(found['excluded']) == 8 for found in rosters)          # 4 of 12


def main(page):
    jobs, rosters = [], []
    for label, source in SOURCES.items():
        selected, found = inputs(source)
        assert found == json.loads((DATA/label/'inputs.json').read_text())
        rosters.append(found)
        jobs += [(label, key, value[0]) for key, value in sorted(selected.items())]
    with ProcessPoolExecutor(max_workers=4) as pool:
        done = list(pool.map(case, jobs))
    cases = {label: {k: meta for l, k, meta, _ in done if l == label} for label in SOURCES}
    check_text(page, cases, rosters)
    (page/'cases.js').write_text('const CASES='+json.dumps(cases, separators=(',', ':'))+';\n')
    for label in SOURCES:
        lines = [json.dumps(r, separators=(',', ':')) for l, _, _, records in done if l == label for r in records]
        (page/f'shapes_{label}.json').write_text('[\n'+',\n'.join(lines)+'\n]\n')
    for label, key, meta, _ in done:
        print(label, key, meta['shapes'], 'inside', meta['covered'], 'width %.2f miss %.2f truth %.2f of %.2f' % (
            meta['width'], meta['miss'], meta['truth_misfit'], meta['limit']), 'stuck', meta['stuck'],
              *('%s %.3f mm, %.3f units, wrong %.2f%%' % (n, p['apart'], p['gap'], 100*p['wrong'])
                for n, p in meta['pairs'].items()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--page', type=Path, default=PAGE)
    main(parser.parse_args().page)
