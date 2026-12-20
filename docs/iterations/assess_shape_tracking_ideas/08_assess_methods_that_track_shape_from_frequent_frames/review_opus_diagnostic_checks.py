"""Review checks for activity 08 (opus-diagnostic). CPU only, read-only: recount timings, repeat the
turn forecast with and without the rotated centroid shift, and turn truth outlines about off-centroid pivots."""
import json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[4]
CLEAN = ROOT/'results/bem/turning_target/2026-12-20'
rd = lambda p: json.loads(Path(p).read_text())
co = lambda d: np.array(d['real']) + 1j*np.array(d['imag'])
N = 16384

def pts(c, n=N):
    # Direct evaluation z(t) = sum_k c_k e^{ikt}, independent of the FFT padding used in checks.py.
    k = np.arange(len(c)) - len(c)//2
    t = 2*np.pi*np.arange(n)/n
    out = np.zeros(n, complex)
    for kk, ck in zip(k, c):
        out += ck*np.exp(1j*kk*t)
    return out
poly = lambda z: Polygon(np.column_stack((z.real, z.imag)))
def centroid(z):
    p = poly(z).centroid; return complex(p.x, p.y)
def err(z, truth):
    p, q = poly(z), poly(truth)
    return 100*p.symmetric_difference(q).area/q.area if p.is_valid else float('nan')
def eqarc(z):
    w = np.append(z, z[0]); s = np.r_[0, np.cumsum(abs(np.diff(w)))]
    return np.interp(np.arange(len(z))*s[-1]/len(z), s, w)
def turn(old, new):
    # Rotation from old to new by least-squares Procrustes over cyclic labels (equal-arc samples).
    x, y = eqarc(old) - centroid(old), eqarc(new) - centroid(new)
    cc = np.fft.ifft(np.fft.fft(y)*np.conj(np.fft.fft(x)))
    return np.angle(cc[np.argmax(abs(cc))])

# 1. Recount timings
seq = [rd(CLEAN/f'sequence/{s}/{f}/previous/record.json')['seconds'] for s in ('asymmetric','hook') for f in range(1,6)]
moves = [rd(p)['seconds'] for p in (CLEAN/'moves').glob('*/*/record.json')]
cold = [rd(p)['seconds'] for p in sorted((ROOT/'results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup').glob('*__c4.json'))]
for name, v in (('sequence', seq), ('moves', moves), ('cold c4', cold)):
    print(f'{name}: n={len(v)} median={np.median(v):.2f} mean={np.mean(v):.2f} range={min(v):.2f}-{max(v):.2f}')

# 2. Saved 03 endpoints: centroid-pivot turn (as in 08) versus full rigid repeat (adds the rotated centroid shift)
print('scene frame | carry | centroid-pivot turn | full rigid repeat | centroid shift between endpoints / R_eq')
for s in ('asymmetric', 'hook'):
    for f in range(2, 6):
        a, b = [pts(co(rd(CLEAN/f'sequence/{s}/{i}/previous/record.json')['final_curve'])) for i in (f-2, f-1)]
        truth = pts(co(rd(CLEAN/f'frames/{s}/{f}/truth.json')))
        th = turn(a, b); ca, cb = centroid(a), centroid(b)
        req = np.sqrt(poly(b).area/np.pi)
        about = cb + (b-cb)*np.exp(1j*th)
        rigid = about + np.exp(1j*th)*(cb-ca)
        print(s, f, f'{err(b,truth):.4f} {err(about,truth):.4f} {err(rigid,truth):.4f} {abs(cb-ca)/req:.2e}')

# 3. Synthetic turns about a pivot away from the area centroid (truth geometry only, no data)
print('pivot offset / R_eq | steps | centroid-pivot turn err % | full rigid err %')
for s in ('asymmetric', 'hook'):
    z0 = pts(co(rd(CLEAN/f'frames/{s}/1/truth.json')))
    c0 = centroid(z0); req = np.sqrt(poly(z0).area/np.pi)
    for off in (0.0, 0.25, 0.5, 1.0):
        p = c0 + off*req
        rot = lambda z, deg: p + (z-p)*np.exp(1j*np.deg2rad(deg))
        for angles in ((0, 5, 10), (10, 25, 40)):
            a, b, t = (rot(z0, d) for d in angles)
            th = turn(a, b); ca, cb = centroid(a), centroid(b)
            about = cb + (b-cb)*np.exp(1j*th)
            rigid = about + np.exp(1j*th)*(cb-ca)
            print(s, off, angles, f'{err(about,t):.3f} {err(rigid,t):.3f}')
