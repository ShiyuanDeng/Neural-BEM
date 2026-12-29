"""Reviewer's read-only check of the expanded passing ranges (reviewer-fable, 29 December 2026).

Forward evaluations and recounts only, no fits. About a minute on one thread. Run from the root with EMNerf:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python \
        docs/iterations/quantify_shape_uncertainty/15_expand_the_passing_range/review_check.py

A. Every shape of the range: misfit at 48 and 96 nodes, allowed geometry, speed floor, no self-crossing.
B. The four starts recomputed from the earlier endpoints (no truth is read for this).
C. A stand-in for the coverage test: shapes drawn around the saved fit as fresh truths would scatter, kept when
   they pass the data check. How often does the found range hold their whole outline?
D. How much of the range rests on shapes near the sharp-corner limit.
E. Where the truth sits in the range, against a plain band of constant width round the fit.
"""
import json, time
from pathlib import Path
import numpy as np, shapely
from experiments.choose_next_pair import checked_fit as K, scene as S, table as T
from experiments.quantify_shape_uncertainty import family as F
from experiments.profile_the_outline.run import inputs, read_case
from experiments.profile_the_outline.profile import Readings
from experiments.expand_the_passing_range import search as X

t0 = time.time()
OLD = Path('results/shape_uncertainty/2026-12-29_profile_the_outline/zero')
OUT = Path('results/shape_uncertainty/2026-12-29_expand_the_passing_range')
cases, meta = inputs(Path('results/active_sensing/2026-12-29_zero_gap_start'))
frozen = json.loads((OUT/'classification.json').read_text())
scores = json.loads((OUT/'scores.json').read_text())
rng = np.random.default_rng(20261229)
N = 2048

def poly(q, n=N):
    z = 1000*S.state(np.asarray(q)).points(n)
    return shapely.Polygon(np.column_stack((z.real, z.imag)))

def band_of(polys):
    return shapely.union_all(polys), shapely.intersection_all(polys)

def width(polys, length):
    outer, inner = band_of(polys)
    return (outer.area-inner.area)/length

def held(band, q, n=1024):
    z = 1000*S.state(np.asarray(q)).points(n)
    pts = shapely.points(np.column_stack((z.real, z.imag)))
    miss = ~shapely.covers(band, pts)
    return int(miss.sum()), float(shapely.distance(band, pts[miss]).max(initial=0.))

def misfit(rd, q, fine):
    value, _ = K.fields(np.asarray(q), rd.pairs, fine=fine)
    r = S.rows(value-rd.data)/T.ETA
    return float(r@r)

for key in sorted(cases):
    row, fit, _ = cases[key]
    rd = Readings(row)
    shape = key.rsplit('-', 1)[0]
    _, old, _, _ = read_case(OLD/key)
    seedfiles = [json.loads((OUT/key/f'seed-{i}.json').read_text()) for i in range(1, 5)]
    new = [r for s in seedfiles for r in s['sides']]
    qfit = np.array(old[0]['q'])
    print(f"\n=== {key}: old shapes {len(old)}, new endpoints {len(new)}, frozen stable {frozen[key]['stable']}")

    # A. every shape
    worst, mismatch, bad_geometry, slow, crossing = 0., 0., 0, 0, 0
    for r in old+new:
        q = np.array(r['q'])
        m = [misfit(rd, q, f) for f in (False, True)]
        worst = max(worst, *m)
        mismatch = max(mismatch, abs(m[0]-r['M']), abs(m[1]-r['M_fine']))
        archived = 'mm' not in r and 'status' not in r
        bad_geometry += K.problem(q) is not None
        slow += (F.slowest(q, F.C) < K.M.CUSP) and not archived
        p = poly(q, 20000)
        crossing += not (p.is_valid and p.exterior.is_simple)
    eps = np.exp([r['q'][-1] for r in new])
    moved = sum(r['moves'] > 0 for r in new)
    print(f"A. largest misfit at either resolution {worst:.3f} (limit {rd.line:.3f}); largest difference from the saved misfits {mismatch:.1e}; "
          f"refused geometry {bad_geometry}; under the speed floor {slow}; self-crossing at 20,000 points {crossing}; permittivity {eps.min():.2f} to {eps.max():.2f}; endpoints that moved {moved}/256")

    # B. starts
    again = X.seeds(old)
    print(f"B. starts recomputed {[x[0] for x in again]} saved {[s['index'] for s in seedfiles]}; their speeds {[round(x[2], 2) for x in again]}; misfits {[round(x[3], 1) for x in again]}")

    # geometry of the ranges
    P_old, P_new = [poly(r['q']) for r in old], [poly(r['q']) for r in new]
    length = poly(qfit, 8192).length
    full = [poly(r['q'], 8192) for r in old+new]
    outer, inner = band_of(full)
    print(f"   width at 8,192 points {(outer.area-inner.area)/length:.3f} (frozen {frozen[key]['rounds'][-1]['width_mm']:.3f}); old width {width([poly(r['q'], 8192) for r in old], length):.3f}")
    bands = {}
    for name, polys in (('old', P_old), ('new', P_old+P_new)):
        o, i = band_of(polys)
        b = o.difference(i); shapely.prepare(b); bands[name] = b

    # E. truth in the range
    t = json.loads((Path('development_results/TG-002/inputs')/shape/'truth.json').read_text())
    c = S.LENGTH*(np.array(t['real'])+1j*np.array(t['imag'])); bnd = len(c)//2
    tz = 1000*np.exp(1j*np.outer(2*np.pi*np.arange(4096)/4096, np.arange(-bnd, bnd+1))) @ c
    tpts = shapely.points(np.column_stack((tz.real, tz.imag)))
    tpoly = shapely.Polygon(np.column_stack((tz.real, tz.imag)))
    probes = 1000*np.column_stack((S.state(qfit).points(256).real, S.state(qfit).points(256).imag))
    d_old = np.array([X.probe_distances(p, probes) for p in P_old])
    d_all = np.array([X.probe_distances(p, probes) for p in P_old+P_new])
    d_true = X.probe_distances(tpoly, probes)
    lo, hi = d_all.min(0), d_all.max(0)
    used = np.where(d_true >= 0, d_true/np.maximum(hi, 1e-9), d_true/np.minimum(lo, -1e-9))
    local = hi-lo
    print(f"E. truth points in the range: old {int(shapely.covers(bands['old'], tpts).sum())}, new {int(shapely.covers(bands['new'], tpts).sum())} of 4,096 (saved {scores[key]['covered']}). "
          f"Truth is at most {np.abs(d_true).max():.2f} mm from the fit, so a plain band of +-{np.abs(d_true).max():.2f} mm (width {2*np.abs(d_true).max():.2f}) holds it; the range is {frozen[key]['rounds'][-1]['width_mm']:.2f} mm wide")
    print(f"   local width of the range at 256 probes: least {local.min():.2f}, median {np.median(local):.2f}, most {local.max():.2f} mm (old: median {np.median(d_old.max(0)-d_old.min(0)):.2f}); "
          f"share of the local reach the truth uses: median {np.median(used):.2f}, most {used.max():.2f}; correlation of local width with the fit's local error {np.corrcoef(local, np.abs(d_true))[0, 1]:+.2f}")

    # D. sharp corners
    speeds_new = np.array([r['speed'] for r in new]); speeds_old = np.array([F.slowest(np.array(r['q']), F.C) for r in old])
    stops = {s: sum(r['stop'] == s for r in new) for s in sorted({r['stop'] for r in new})}
    print(f"D. new endpoints by slowest speed: <=0.101: {(speeds_new <= .101).sum()}, <=0.2: {(speeds_new <= .2).sum()}, <=0.3: {(speeds_new <= .3).sum()}, <=0.5: {(speeds_new <= .5).sum()} of 256; old shapes <=0.101: {(speeds_old <= .101).sum()} of {len(old)}; stops {stops}; "
          f"reach mm median {np.median([r['mm'] for r in new]):.2f} most {max(r['mm'] for r in new):.2f}")
    allp, alls = P_old+P_new, np.r_[speeds_old, speeds_new]
    for floor in (.101, .2, .3, .5):
        keep = [p for p, s in zip(allp, alls) if s > floor or p is allp[0]]
        o, i = band_of(keep); b = o.difference(i)
        dk = np.array([X.probe_distances(p, probes) for p in keep])
        print(f"   keeping only shapes with slowest speed above {floor}: {len(keep)} shapes, width {(o.area-i.area)/length:.2f} mm, truth points inside {int(shapely.covers(b, tpts).sum())}, "
              f"probes where the reach shrinks by more than 0.25 mm: {int((((hi-dk.max(0)) > .25) | ((dk.min(0)-lo) > .25)).sum())}/256")

    # C. stand-in for the coverage test
    centre = rd.point(qfit, True, archived=True)
    Js = centre.J*X.SCALE
    lam, V = np.linalg.eigh(Js.T@Js)
    root = V/np.sqrt(lam)
    def state_of(z):
        return qfit+X.SCALE*(root@z)
    def passes(q, fine=False):
        p = rd.point(q, False, fine=fine)
        return p.solved and p.S <= rd.line
    draws = rng.standard_normal((150, 10))
    kept, refused = [], 0
    for z in draws:
        q = state_of(z)
        if rd.point(q, False).problem:
            refused += 1
        elif passes(q) and passes(q, True):
            kept.append(q)
    res = {name: [held(b, q) for q in kept] for name, b in bands.items()}
    line = f"C. 150 draws scattered as fresh truths would be: {refused} refused (geometry or speed), {len(kept)} pass the data check. Whole outline held: "
    for name in ('old', 'new'):
        h = [m == 0 for m, _ in res[name]]
        line += f"{name} range {sum(h)}/{len(kept)} ({100*np.mean(h):.0f}%), largest miss {max(d for _, d in res[name]):.2f} mm; "
    print(line)
    # the same directions pushed to the edge of the data check
    edge = []
    for z in draws[:100]:
        u = z/np.linalg.norm(z)
        low, high = 0., None
        t1 = np.sqrt(max(rd.line-centre.S, 0.))
        for _ in range(8):
            trial = t1 if high is None else (low+high)/2
            if passes(state_of(trial*u)):
                low = trial
                if high is None:
                    t1 *= 1.3
            else:
                high = trial
        if low > 0 and passes(state_of(low*u), True):
            edge.append(state_of(low*u))
    res = {name: [held(b, q) for q in edge] for name, b in bands.items()}
    line = f"   100 of those directions pushed to the edge of the data check: {len(edge)} passing shapes. Whole outline held: "
    for name in ('old', 'new'):
        h = [m == 0 for m, _ in res[name]]
        miss = [d for m, d in res[name] if m]
        line += f"{name} range {sum(h)}/{len(edge)} ({100*np.mean(h):.0f}%), median miss {np.median(miss) if miss else 0:.2f}, largest {max([d for _, d in res[name]]):.2f} mm; "
    print(line)
    print(f"   weakest and strongest direction of the readings (scaled): {lam.min():.2e}, {lam.max():.2e}; fit misfit {centre.S:.2f}")
print('\nseconds', round(time.time()-t0, 1))
