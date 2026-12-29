"""Reviewer's second check (reviewer-fable, 29 December 2026): the direction the readings barely see, whether
slow shapes have sharp corners, and a recount of the report's side counts and follow-up. Forward evaluations
only, a few seconds. Run as review_check.py, with this file's name.
"""
import json
from pathlib import Path
import numpy as np, shapely
from scipy.spatial import cKDTree
from experiments.choose_next_pair import scene as S
from experiments.quantify_shape_uncertainty import family as F
from experiments.profile_the_outline.run import inputs, read_case
from experiments.profile_the_outline.profile import Readings
from experiments.expand_the_passing_range import search as X

OLD = Path('results/shape_uncertainty/2026-12-29_profile_the_outline/zero')
OUT = Path('results/shape_uncertainty/2026-12-29_expand_the_passing_range')
cases, _ = inputs(Path('results/active_sensing/2026-12-29_zero_gap_start'))
NAMES = ['x0', 'y0', 'r', 'Re c-1', 'Im c-1', 'Re c-2', 'Im c-2', 'Re c2', 'Im c2', 'log eps']

def outline(q, n=8192):
    z = 1000*S.state(np.asarray(q)).points(n)
    return np.column_stack((z.real, z.imag))

def hausdorff(a, b):
    return max(cKDTree(b).query(a)[0].max(), cKDTree(a).query(b)[0].max())

def corner_radius(q, n=8192):
    """Smallest radius of curvature of the outline in mm."""
    c = 1000*S.state(np.asarray(q)).coefficients
    k = np.arange(-(len(c)//2), len(c)//2+1)
    w = np.exp(1j*np.outer(2*np.pi*np.arange(n)/n, k))
    d1, d2 = w@(1j*k*c), w@(-k**2*c)
    return float((np.abs(d1)**3/np.maximum(np.abs((d1.conj()*d2).imag), 1e-30)).min())

def roundness(q):
    """Half the spread of the distance from the centroid, in mm: 0 for a circle."""
    p = shapely.Polygon(outline(q, 2048))
    d = np.linalg.norm(outline(q, 2048)-np.array(p.centroid.coords[0]), axis=1)
    return float((d.max()-d.min())/2)

for key in sorted(cases):
    row, fit, _ = cases[key]
    rd = Readings(row)
    _, old, _, _ = read_case(OLD/key)
    qfit = np.array(old[0]['q'])
    centre = rd.point(qfit, True, archived=True)
    lam, V = np.linalg.eigh((centre.J*X.SCALE).T@(centre.J*X.SCALE))
    print(f"\n=== {key}: fit speed {F.slowest(qfit, F.C):.3f}, sharpest corner radius {corner_radius(qfit):.1f} mm, out of round by {roundness(qfit):.2f} mm")
    base = outline(qfit)
    for name, i in (('weakest', 0), ('second weakest', 1), ('strongest', -1)):
        v = V[:, i]
        moved = [hausdorff(outline(qfit+s*X.SCALE*v), base) for s in (1., -1.)]
        speed = [F.slowest(qfit+s*X.SCALE*v, F.C) for s in (1., -1.)]
        m = [rd.point(qfit+s*X.SCALE*v, False, archived=True).S-centre.S for s in (1., -1.)]
        top = np.argsort(-np.abs(v))[:3]
        print(f"  {name} direction: strength {lam[i]:.2e}; a 1 mm change of the numbers moves the outline {moved[0]:.3f} / {moved[1]:.3f} mm, misfit by {m[0]:+.2f} / {m[1]:+.2f}, speed to {speed[0]:.3f} / {speed[1]:.3f}; "
              f"mostly {', '.join(f'{NAMES[j]} {v[j]:+.2f}' for j in top)}")
    new = [r for i in range(1, 5) for r in json.loads((OUT/key/f'seed-{i}.json').read_text())['sides']]
    sp = np.array([r['speed'] for r in new])
    rad = np.array([corner_radius(r['q']) for r in new])
    rnd = np.array([roundness(r['q']) for r in new])
    for lo, hi in ((0, .101), (.101, .2), (.2, .5), (.5, 2)):
        m = (sp > lo) & (sp <= hi)
        if m.any():
            print(f"  new endpoints with slowest speed in ({lo}, {hi}]: {m.sum():3d}; sharpest corner radius median {np.median(rad[m]):5.1f} mm, least {rad[m].min():5.1f}; out of round median {np.median(rnd[m]):.2f} mm; reach median {np.median(np.array([r['mm'] for r in new])[m]):.2f} mm")
    shape = key.rsplit('-', 1)[0]
    t = json.loads((Path('development_results/TG-002/inputs')/shape/'truth.json').read_text())
    c = 1000*S.LENGTH*(np.array(t['real'])+1j*np.array(t['imag'])); k = np.arange(-(len(c)//2), len(c)//2+1)
    w = np.exp(1j*np.outer(2*np.pi*np.arange(8192)/8192, k)); d1, d2 = w@(1j*k*c), w@(-k**2*c)
    print(f"  truth: sharpest corner radius {(np.abs(d1)**3/np.maximum(np.abs((d1.conj()*d2).imag), 1e-30)).min():.1f} mm, slowest speed {np.abs(d1).min()/np.abs(d1).mean():.3f}")

    # recount of the report's side counts and of its follow-up on saved endpoints
    seeds = [json.loads((OUT/key/f'seed-{i}.json').read_text())['sides'] for i in range(1, 5)]
    reach = np.array([[r['mm'] for r in s] for s in seeds])
    limit = np.array([[r['speed'] <= .101 or r['stop'] == 'budget' for r in s] for s in seeds])
    every = limit.all(0).reshape(32, 2)
    print(f"  recount: least reach of any side over the four starts {reach.max(0).min():.2f} mm; sides at a limit on all starts {int(every.sum())}/64, of the original 16: {int(every[::4].sum())}; "
          f"stops on the evaluation limit {sum(r['stop'] == 'budget' for s in seeds for r in s)}/256")
    tz = w@c
    tpts = shapely.points(np.column_stack((tz.real, tz.imag))[::2])
    def inside(rows):
        polys = [shapely.Polygon(outline(r['q'])) for r in old+rows]
        band = shapely.union_all(polys).difference(shapely.intersection_all(polys))
        return int(shapely.covers(band, tpts).sum())
    print(f"  follow-up recount, truth points inside of 4,096: four starts at the original eight positions {inside([r for s in seeds for r in s if r['position'] % 4 == 0])}; "
          f"first start alone at all 32 positions {inside(seeds[0])}; original eight positions of the first start {inside([r for r in seeds[0] if r['position'] % 4 == 0])}")
