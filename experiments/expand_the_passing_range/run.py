"""Freeze stability decisions for all four cases before scoring."""
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import os
from time import perf_counter, process_time

import numpy as np
import shapely
import torch

from experiments.profile_the_outline.run import inputs, read_case, require_cpu, atomic_json
from experiments.profile_the_outline.score import xy, S, NODES
from .search import Readings, anchors, seeds, push, probe_distances

OLD = Path('results/shape_uncertainty/2026-12-29_profile_the_outline/zero')
SOURCE = Path('results/active_sensing/2026-12-29_zero_gap_start')
OUT = Path('results/shape_uncertainty/2026-12-29_expand_the_passing_range')


def polygon(q):
    poly = shapely.Polygon(1000*xy(S.state(np.array(q)).points(NODES)))
    if not poly.is_valid:
        raise ValueError('invalid polygon')
    return poly


def side_counts(groups):
    by_side = np.asarray([[r['mm'] for r in group] for group in groups])
    stuck = by_side.max(axis=0).reshape(32, 2) <= .03125
    return dict(original=int(stuck[::4].sum()), all=int(stuck.sum()),
                indices=np.flatnonzero(stuck).tolist())


def profile(key, data, *, old_root=OLD, out=OUT):
    folder = out/key
    folder.mkdir()
    start, cpu = perf_counter(), process_time()
    readings = Readings(data)
    _, old, _, _ = read_case(old_root/key)
    fit = np.array(old[0]['q'])
    points = anchors(fit)
    probes = xy(1000*S.state(fit).points(256))
    proposed = seeds(old)
    groups = []
    stats = []
    polygons = [polygon(r['q']) for r in old]
    length = polygons[0].length
    inner, outer = shapely.intersection_all(polygons), shapely.union_all(polygons)
    width = (outer.area-inner.area)/length
    distance = np.asarray([probe_distances(p, probes) for p in polygons])
    lo, hi = distance.min(0), distance.max(0)
    for n, (index, q, speed, _) in enumerate(proposed, 1):
        seed = (q, readings.point(q, True), readings.point(q, False, fine=True))
        if max(seed[1].S, seed[2].S) > readings.line:
            raise ValueError('seed did not pass')
        group = []
        for j, point in enumerate(points):
            if j % 4 == 0:
                atomic_json(folder/'state.json', dict(pid=os.getpid(), seed=n, position=j))
            for sign in (-1, 1):
                row = push(readings, seed, point, sign)
                if max(row['M'],row['M_fine']) > readings.line or row['speed'] < .1:
                    raise ValueError('unverified shape')
                group.append(dict(position=j, **row))
        groups.append(group)
        atomic_json(folder/f'seed-{n}.json', dict(index=index, q=q.tolist(), speed=speed, sides=group))
        extra = [polygon(r['q']) for r in group]
        outer = outer.union(shapely.union_all(extra))
        inner = inner.intersection(shapely.intersection_all(extra))
        current = (outer.area-inner.area)/length
        distances = np.asarray([probe_distances(p, probes) for p in extra])
        next_lo = np.minimum(lo, distances.min(0))
        next_hi = np.maximum(hi, distances.max(0))
        gain = max((lo-next_lo).max(), (next_hi-hi).max())
        item = dict(seed=n, source_index=index, speed=speed, previous_mm=width, width_mm=current,
                    added_mm=current-width, max_probe_gain_mm=gain,
                    stable=bool(current-width <= .1 and gain <= .25),
                    stuck=side_counts(groups), alone=side_counts([group]),
                    edge=sum(r['speed'] <= .101 for r in group),
                    budget=sum(r['stop']=='budget' for r in group),
                    evaluations=2+sum(r['working']+r['fine'] for r in group))
        print(key, n, item['added_mm'], gain, item['stuck'], flush=True)
        stats.append(item)
        lo, hi, width = next_lo, next_hi, current
    result = dict(rounds=stats, stable=all(s['stable'] for s in stats[-2:]),
                  calls=dict(readings.calls), cpu_s=process_time()-cpu, wall_s=perf_counter()-start)
    if sum(readings.calls.values()) != sum(s['evaluations'] for s in stats):
        raise ValueError('work mismatch')
    atomic_json(folder/'state.json', dict(status='complete', **result))
    return result


def region(key, *, old_root=OLD, out=OUT):
    _, old, _, _ = read_case(old_root/key)
    groups = [json.loads((out/key/f'seed-{i}.json').read_text())['sides'] for i in range(1, 5)]
    curves = [polygon(r['q']) for r in old+sum(groups, [])]
    return shapely.union_all(curves), shapely.intersection_all(curves), curves[0]


def score(key, width):
    outer, inner, fit = region(key)
    np.testing.assert_allclose((outer.area-inner.area)/fit.length, width, atol=1.e-6)
    truth = Path('development_results/TG-002/inputs')/key.rsplit('-',1)[0]/'truth.json'
    from experiments.profile_the_outline.score import samples
    r = json.loads(truth.read_text())
    z = samples(1000*S.LENGTH*(np.array(r['real'])+1j*np.array(r['imag'])), 4096)
    pts = shapely.points(xy(z))
    band = outer.difference(inner)
    shapely.prepare(band)
    miss = ~shapely.covers(band, pts)
    return dict(covered=int((~miss).sum()), hit=not miss.any(), width_mm=width,
                worst_mm=float(shapely.distance(band, pts[miss]).max(initial=0.)))


def main():
    require_cpu()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    start = perf_counter()
    path = OUT/'state.json'
    path.touch(exist_ok=False)

    def state(status, **kw):
        atomic_json(path, dict(status=status, utc=datetime.now(timezone.utc).isoformat(),
                               pid=os.getpid(), elapsed=perf_counter()-start, **kw))

    try:
        state('running')
        cases, meta = inputs(SOURCE)
        if meta != json.loads((OLD/'inputs.json').read_text()):
            raise ValueError('source mismatch')
        with ProcessPoolExecutor(max_workers=4) as pool:
            jobs = {k: pool.submit(profile,k,v[0]) for k,v in cases.items()}
            results = {k:j.result() for k,j in jobs.items()}
            atomic_json(OUT/'classification.json', results)
            state('scoring')
            jobs = {k: pool.submit(score,k,r['rounds'][-1]['width_mm']) for k,r in results.items()}
            atomic_json(OUT/'scores.json', {k:j.result() for k,j in jobs.items()})
        state('complete')
    except BaseException as e:
        state('failed', reason=repr(e))
        raise


if __name__ == '__main__':
    main()
