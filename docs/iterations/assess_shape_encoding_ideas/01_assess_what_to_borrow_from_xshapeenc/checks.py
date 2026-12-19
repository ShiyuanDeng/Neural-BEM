"""Small numeric checks of the formulas in the user's XShapeEnc doc.

No solver, no network, no author code. Shapes are analytic (discs, a ring, a
kite, a perturbed circle). Check 5 also reads the stage frontiers saved on
19 November 2026; it solves nothing.

Run from the repository root, EMNerf environment:
    python docs/iterations/assess_shape_encoding_ideas/01_assess_what_to_borrow_from_xshapeenc/checks.py
"""
import json
from math import factorial
from pathlib import Path

import numpy as np
from scipy.special import eval_jacobi, jv

ROOT = Path(__file__).resolve().parents[4]


def radial(n, m, r):
    """Zernike radial polynomial R_n^|m|(r), stable at high order."""
    m = abs(m)
    s = (n-m)//2
    return (-1)**s*r**m*eval_jacobi(s, m, 0, 1-2*r*r)


def orders(top):
    return [(n, m) for n in range(top+1) for m in range(n % 2, n+1, 2)]   # m >= 0 only


# ---------------------------------------------------------------- check 1
def boundary_code(z, n, m):
    """z_n^m of the region inside the closed curve z(t), by a boundary integral.

    conj(V_n^m) = sum_j c_j z^a zbar^b; Green: area integral of z^a zbar^b
    = (1/(2i(b+1))) * contour integral of z^a zbar^(b+1) dz.
    """
    count = len(z)
    dz = np.fft.ifft(1j*np.fft.fftfreq(count, 1/count)*np.fft.fft(z))*2*np.pi/count
    total = 0
    for j in range((n-m)//2+1):
        c = (-1)**j*factorial(n-j)/(factorial(j)*factorial((n+m)//2-j)*factorial((n-m)//2-j))
        a, b = (n-2*j-m)//2, (n-2*j+m)//2
        total += c*np.sum(z**a*np.conj(z)**(b+1)*dz)/(2j*(b+1))
    return (n+1)/np.pi*total


def raster_code(mask, x, y, n, m):
    r, th = np.hypot(x, y), np.arctan2(y, x)
    cell = (x[0, 1]-x[0, 0])**2
    return (n+1)/np.pi*np.sum(mask*radial(n, m, r)*np.exp(-1j*m*th)*(r <= 1))*cell


def check_1():
    print('CHECK 1 (E0): the code of a disc of radius 0.5, two routes')
    t = 2*np.pi*np.arange(256)/256
    disc = .5*np.exp(1j*t)
    for res in (300, 1200):
        g = (np.arange(res)+.5)/res*2-1
        x, y = np.meshgrid(g, g)
        mask = np.hypot(x, y) <= .5
        print(f'  raster {res:5d}: z00 = {raster_code(mask, x, y, 0, 0).real:+.6f}   z20 = {raster_code(mask, x, y, 2, 0).real:+.6f}')
    print(f'  boundary    : z00 = {boundary_code(disc, 0, 0).real:+.6f}   z20 = {boundary_code(disc, 2, 0).real:+.6f}')
    print('  exact       : z00 = +0.250000   z20 = -0.562500')
    kite = (np.cos(t)+.65*np.cos(2*t)-.65+1.5j*np.sin(t))*.4   # the literature kite, scaled into the unit disc
    g = (np.arange(1200)+.5)/1200*2-1
    x, y = np.meshgrid(g, g)
    from matplotlib.path import Path as MplPath
    inside = MplPath(np.c_[kite.real, kite.imag]).contains_points(np.c_[x.ravel(), y.ravel()]).reshape(x.shape)
    worst = max(abs(boundary_code(kite, n, m)-raster_code(inside, x, y, n, m)) for n, m in orders(8))
    print(f'  kite, orders 0 to 8: largest |boundary - raster 1200| = {worst:.2e}')


# ---------------------------------------------------------------- checks 2, 3
def polar_code(radius_of_theta, top, nodes=400, angles=2048):
    """Codes of a region star-shaped about the origin, r < radius_of_theta(theta)."""
    th = 2*np.pi*np.arange(angles)/angles
    rho = radius_of_theta(th)
    u, w = np.polynomial.legendre.leggauss(nodes)
    r = .5*(u[None]+1)*rho[:, None]
    wr = .5*w[None]*rho[:, None]
    out = {}
    for n, m in orders(top):
        inner = np.sum(radial(n, m, r)*r*wr, axis=1)
        out[n, m] = (n+1)/np.pi*np.sum(inner*np.exp(-1j*m*th))*2*np.pi/angles
    return out


def split(a, b, top):
    """E_n of the doc's E1 identity, and the same energy binned by angular order."""
    by_n, by_m = np.zeros(top+1), np.zeros(top+1)
    for (n, m), value in a.items():
        e = np.pi/(n+1)*abs(value-b[n, m])**2*(1 if m == 0 else 2)   # m and -m
        by_n[n] += e
        by_m[m] += e
    return by_n, by_m


def check_2():
    print('\nCHECK 2 (E1): two centred discs, radius 0.5 and 0.6')
    top = 60
    a, b = polar_code(lambda th: .5+0*th, top), polar_code(lambda th: .6+0*th, top)
    by_n, _ = split(a, b, top)
    area = np.pi*(.36-.25)
    print(f'  mismatch area = {area:.4f}; order 0 carries {by_n[0]:.4f} ({by_n[0]/area:.1%}); order 2 carries {by_n[2]:.4f} ({by_n[2]/area:.1%})')
    for cut in (2, 4, 10, 20, 40, 60):
        print(f'  share of the mismatch area at radial orders up to {cut:2d}: {by_n[:cut+1].sum()/area:.1%}')
    print('  So a pure size error, the coarsest there is, keeps most of its area above order 4.')


def angular_share(radius_of_theta, p, rings=6000, angles=4096):
    """Exact share of the mismatch area at angular order p (Parseval in the angle, ring by ring)."""
    th = 2*np.pi*np.arange(angles)/angles
    r = (np.arange(rings)+.5)/rings
    diff = (r[:, None] < radius_of_theta(th)[None]).astype(float)-(r[:, None] < .5)
    spectrum = np.abs(np.fft.fft(diff, axis=1)/angles)**2
    energy = 2*np.pi*np.sum(spectrum*r[:, None], axis=0)/rings
    return 2*energy[p]/energy.sum(), 2*energy[1:p].sum()/energy.sum(), energy.sum()


def check_3():
    print('\nCHECK 3 (E1 decision rule): a disc against the same disc bent by one boundary harmonic')
    top = 10
    base = polar_code(lambda th: .5+0*th, top)
    print('  harmonic p, relative size | share at radial orders <= 4, <= 10 | share at angular order p, at orders 1 to p-1')
    for p, eps in ((2, .1), (3, .1), (8, .05)):
        norm = 1/np.sqrt(1+eps*eps/2)                     # equal area

        def bent(th):
            return .5*norm*(1+eps*np.cos(p*th))
        by_n, _ = split(base, polar_code(bent, top), top)
        share, below, area = angular_share(bent, p)
        print(f'  p = {p}, {eps:.2f}: {by_n[:5].sum()/area:6.1%}, {by_n[:11].sum()/area:6.1%} | {share:6.1%}, {below:6.1%}   (mismatch area {area:.4f})')
    print('  The radial order does not tell a coarse boundary error from a fine one.')
    print('  By angular order the error starts at p: nothing below it, the rest at multiples of p.')


# ---------------------------------------------------------------- check 4
def check_4():
    print('\nCHECK 4 (E6, idea 6): error of a truncated mask code on shapes sized like our disc scenes')
    print('  Unit disc = the circle around the 2 m square (radius 1.414 m). Lengths below in metres.')
    res, scale = 640, np.sqrt(2)
    g = (np.arange(res)+.5)/res*2-1
    x, y = np.meshgrid(g, g)
    keep = np.hypot(x, y) <= 1
    x, y = x[keep], y[keep]
    r, th = np.hypot(x, y), np.arctan2(y, x)

    def discs(items):
        f = np.zeros(len(x))
        for cx, cy, rad in items:
            f[np.hypot(x-cx/scale, y-cy/scale) <= rad/scale] = 1
        return f
    ring = discs([(.1, .1, .45)])-discs([(.1, .1, .25)])
    scenes = {
        'one disc, radius 0.16': discs([(.3, -.2, .16)]),
        'one disc, radius 0.39': discs([(.3, -.2, .39)]),
        'three discs, 0.20 0.30 0.25': discs([(-.45, .35, .2), (.4, .3, .3), (0, -.5, .25)]),
        'ring, 0.25 to 0.45': ring,
    }
    cuts = (7, 10, 20, 30, 44, 62)
    cell = (2/res)**2
    recon = {k: np.zeros(len(x)) for k in scenes}
    rows = {k: [] for k in scenes}
    for n in range(max(cuts)+1):
        for m in range(n % 2, n+1, 2):
            basis = radial(n, m, r)*np.exp(1j*m*th)
            for k, f in scenes.items():
                z = (n+1)/np.pi*np.sum(f*np.conj(basis))*cell
                recon[k] += (1 if m == 0 else 2)*(z*basis).real
        if n in cuts:
            for k, f in scenes.items():
                image = np.linalg.norm(recon[k]-f)/np.linalg.norm(f)
                support = recon[k] >= .5
                area = (np.sum(support & (f < .5))+np.sum(~support & (f >= .5)))/np.sum(f >= .5)
                rows[k].append((image, area))
    print('  numbers in the code:      '+''.join(f'{(n+1)*(n+2)//2:>14d}' for n in cuts))
    print('  (highest order)           '+''.join(f'{n:>14d}' for n in cuts))
    for k in scenes:
        print(f'  {k:<27s}'+''.join(f'   {i:.2f} / {a:.2f}' for i, a in rows[k]))
    print('  Each cell: image error of the decoded map / area error after a cut at one half.')
    print('  Three discs as curves need 12 numbers and have no such floor. One view gives 64 real numbers.')


# ---------------------------------------------------------------- check 5
def check_5():
    print('\nCHECK 5 (E2): the visibility limit')
    print('  (a) where the transform of a Zernike polynomial of order n turns on: |J_(n+1)(q)|/q')
    q = np.linspace(1e-6, 80, 400001)
    line = '      n, first q at 10% of its peak, at 50%, at the peak: '
    for n in (0, 2, 5, 10, 20):
        v = abs(jv(n+1, q))/q
        peak = v.argmax()
        line += f'[{n}: {q[np.argmax(v >= .1*v[peak])]:.1f}, {q[np.argmax(v >= .5*v[peak])]:.1f}, {q[peak]:.1f}] '
    print(line)
    c = 299792458.
    path = ROOT/'development_results/TG-002/inputs/circle/c4/damped.json'
    sealed = json.loads(path.read_text())
    k_package = np.array(sealed['wavenumbers_real'])            # per 0.05 m
    freq = np.array(sealed['frequencies_hz'])
    k = k_package/.05
    index = k[0]/(2*np.pi*freq[0]/c)
    print(f'  (b) sealed TG-002 catalog: k = {k[0]:.2f} rad/m at {freq[0]/1e9} GHz; free space would be {2*np.pi*freq[0]/c:.2f}.'
          f' Background index {index:.3f}, permittivity {index**2:.2f}')
    for a, name in ((.065, 'start circle, 65 mm'), (.05, 'true circle, 50 mm')):
        print(f'      2ka for the {name}: '+', '.join(f'{2*k[i]*a:.2f} at {freq[i]/1e9:g} GHz' for i in (0, 6, 18))
              + f'   (the doc: 0.68, 2.7, 6.8)')
    print('  (c) the saved 1% frontiers of 19 November against two closed forms, circle scene, 19 frequencies')
    base = ROOT/'results/bem/stage_scheduling/2026-11-19/stage_frontiers'
    for name, radius in (('circle__c4__truth', .05), ('circle__c4__start', .065)):
        d = json.loads((base/f'{name}.json').read_text())
        front = np.array([f['frontier'] for f in d['frequencies']])
        ratio = np.sqrt(d['contrast'])                           # k inside over k outside
        born = 2*k*radius-1
        both = (1+ratio)*k*radius
        slope, shift = np.polyfit(both, front, 1)
        print(f'      {name}: contrast {d["contrast"]:.2f}, radius {radius*1e3:.0f} mm')
        for i in (0, 2, 6, 12, 18):
            print(f'        {freq[i]/1e9:5.2f} GHz: saved frontier {front[i]:2d} | doc rule 2ka-1 = {born[i]:5.1f} | (k_out + k_in) a = {both[i]:5.1f}')
        print(f'        doc rule: mean shortfall {np.mean(front-born):.1f} harmonics, never above the saved frontier: {bool(np.all(born < front))}')
        print(f'        line through (k_out + k_in) a: frontier = {slope:.2f} x + {shift:.1f}, largest miss {np.max(abs(front-slope*both-shift)):.1f}')
    d = json.loads((base/'measured_cylinder__best_circle.json').read_text())   # air, radius 15.2662 mm (stage_frontiers.md)
    f_m = np.array([f['frequency_hz'] for f in d['frequencies']])
    front = np.array([f['frontier'] for f in d['frequencies']])
    k_m = 2*np.pi*f_m/c
    both = (1+np.sqrt(d['contrast']))*k_m*.0152662
    slope, shift = np.polyfit(both, front, 1)
    print(f'      measured_cylinder__best_circle: permittivity {d["contrast"]:.2f} in air, radius 15.3 mm, 1 to 8 GHz')
    print(f'        saved frontiers {front.tolist()} | doc rule 2ka-1 from {2*k_m[0]*.0152662-1:.1f} to {2*k_m[-1]*.0152662-1:.1f}')
    print(f'        line through (k_out + k_in) a: frontier = {slope:.2f} x + {shift:.1f}, largest miss {np.max(abs(front-slope*both-shift)):.1f}')
    print('  (d) the default ladder against the doc rule, for the 65 mm start circle')
    d = json.loads((base/'circle__c4__start.json').read_text())
    for stage in d['stages']:
        top_hz = max(stage['frequencies_hz'])
        ka2 = 2*k[list(freq).index(top_hz)]*.065
        print(f'        {stage["stage"]:<22s} default band {stage["default_band"]:<18s} 2ka = {ka2:5.2f}, doc rule 2ka-1 = {ka2-1:5.2f}')
    for name in ('kite__c4__truth', 'aphex_twin__c4__truth', 'c_shape__c4__truth'):
        d = json.loads((base/f'{name}.json').read_text())
        front = [f['frontier'] for f in d['frequencies']]
        print(f'      {name}: saved frontier {front[0]}, {front[6]}, {front[18]} at 0.25, 1, 2.5 GHz (on its own outline)')


if __name__ == '__main__':
    check_1()
    check_2()
    check_3()
    check_4()
    check_5()
