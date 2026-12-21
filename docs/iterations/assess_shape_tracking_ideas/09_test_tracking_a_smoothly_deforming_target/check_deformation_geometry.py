"""Activity 09, before any fit: size the stretch steps, check the frames, and try the forecast on truths.

Geometry only: no forward solve, no fit, no GPU. Run from the repository root:

    CUDA_VISIBLE_DEVICES="" PYTHONPATH=solvers:. python \
        docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target/check_deformation_geometry.py

1. Each step is a stretch about the frame-0 area centroid: by e^s along the lab x axis and e^-s along y.
   Each step's s is set so that the area error between consecutive truths equals 07's turn of the same
   frame (5, 5, 15, 15 and 45 degrees). A stretch keeps area and centroid, has no turn, and its step
   error does not depend on where on the path it is applied.
2. The rejected quadratic bend (y += k (x^2 - mean x^2)), sized the same way: smallest over mean speed per frame.
3. 08's registered normal-displacement forecast on consecutive truths: start error against carrying.
"""
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree

from bem_inverse.continuation.geometry import FourierCurve, resize
from bem_inverse.geometry_update_methods.slider import SliderUpdate, geometry_update
from bem_inverse.io import curve_from, curve_record, read
from experiments.benchmark import campaign as C
from experiments.comparison import check_truth_band_starts as starts, track_turning_target as T

CASES = ('asymmetric', 'hook', 'c_shape')
TURNS = (5, 5, 15, 15, 45)               # 07's steps, frame by frame
FIGURE = Path(__file__).resolve().parent/'figures'/'deforming_frames.png'
MM = 1000*C.S.LENGTH                     # package unit in mm


def truth(scene):
    return curve_from(read(C.ROOT/C.row(f'{scene}__c4')['truth']))


def area_error(curve, target):
    return starts.area_score(curve_record(curve), starts.curve_region(target))


def centroid(curve):
    p = starts.polygon(curve, 8192)
    return complex(p.centroid.x, p.centroid.y)


def stretch(curve, s, centre):
    """x by e^s and y by e^-s about ``centre``: z -> cosh(s) z + sinh(s) conj(z), linear in the coefficients."""
    q = curve.coefficients.copy()
    q[curve.band] -= centre
    q = np.cosh(s)*q + np.sinh(s)*np.conj(q[::-1])
    q[curve.band] += centre
    return FourierCurve(q)


def bend(curve, k, centre):
    """The rejected rule: y += k (x^2 - mean x^2 over the area), x unchanged. Doubles the band."""
    n = 8*curve.band+8
    z = curve.values(n)-centre
    p = starts.polygon(curve, 8192)
    xy = np.asarray(p.exterior.coords)[:-1]-np.array([centre.real, centre.imag])
    x, y = xy[:, 0], xy[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x*y1-x1*y
    mean_x2 = ((x*x+x*x1+x1*x1)*cross).sum()/12/(cross.sum()/2)
    moved = centre+z+1j*k*(z.real**2-mean_x2)
    spectrum = np.fft.fft(moved)/n
    band = 2*curve.band
    return FourierCurve(spectrum[np.arange(-band, band+1) % n])


def sized(rule, curve, centre, target):
    return brentq(lambda s: area_error(rule(curve, s, centre), curve)-target, 1e-9, 8., xtol=1e-12)


def narrowest_gap_mm(curve, n=4000, apart_mm=60.):
    """Smallest distance between two points more than ``apart_mm`` apart along the outline."""
    z = MM*curve.values(n)
    s = np.r_[0, np.cumsum(abs(np.diff(z)))]
    length = s[-1]+abs(z[-1]-z[0])
    best = np.inf
    for i, j in cKDTree(np.c_[z.real, z.imag]).query_pairs(r=40.):
        along = abs(s[i]-s[j])
        if min(along, length-along) > apart_mm:
            best = min(best, abs(z[i]-z[j]))
    return best


def equal_arc(curve, n):
    z = curve.values(16*n)
    s = np.r_[0, np.cumsum(abs(np.diff(np.r_[z, z[0]])))]
    u = np.linspace(0, s[-1], n, endpoint=False)
    return np.interp(u, s, np.r_[z.real, z[0].real])+1j*np.interp(u, s, np.r_[z.imag, z[0].imag])


def forecast(older, latest, band=11, samples=8192, storage=192):
    """08's rank 3: repeat the registered normal move from ``older`` to ``latest`` once, through the slider.

    Equal-arc samples, cyclic start of ``older`` matched to ``latest`` by least point RMS, matched
    displacement projected on the latest outward normals, fitted with the slider's band-11 normal basis
    (normalised arclength from the latest curve's t = 0), applied once to the latest curve. Reads no truth.
    """
    a, b = equal_arc(older, samples), equal_arc(latest, samples)
    a = np.roll(a, -int(np.argmax(np.real(np.fft.ifft(np.fft.fft(a)*np.conj(np.fft.fft(b)))))))
    tangent = np.roll(b, -1)-np.roll(b, 1)
    normal = -1j*tangent/abs(tangent)                               # outward, counterclockwise outline
    move_m = np.real((b-a)*np.conj(normal))*C.S.LENGTH
    theta = 2*np.pi*np.arange(samples)/samples
    harmonics = np.arange(1, band+1)
    basis = np.column_stack((np.ones(samples), np.cos(np.outer(theta, harmonics)), np.sin(np.outer(theta, harmonics))))
    coefficients = np.linalg.lstsq(basis, move_m, rcond=None)[0]
    settings = SliderUpdate(C.S.LENGTH, device='cpu')
    prepared = settings.prepare(resize(latest, storage), band, storage)
    candidate, _ = geometry_update(coefficients, prepared=prepared, settings=settings)
    return candidate


def draw(rows):
    """One row per case: each frame (solid) over frame 0 (dashed), in mm about the scene centre."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    figure, axes = plt.subplots(len(rows), 6, figsize=(13.3, 7.5))
    for r, (scene, frames, steps) in enumerate(rows):
        first = MM*frames[0].values(2048)
        for i, f in enumerate(frames):
            z = MM*f.values(2048)
            ax = axes[r, i]
            ax.plot(first.real, first.imag, '--', color='0.55', lw=.8)
            ax.plot(z.real, z.imag, color='#1f5fa8', lw=1.4)
            ax.set_aspect('equal')
            ax.set_xlim(-160, 160)
            ax.set_ylim(-110, 140)
            ax.tick_params(labelsize=7)
            label = 'frame 0' if i == 0 else f'frame {i}: step {100*steps[i-1]:.1f}%'
            ax.set_title(f'{scene} · {label}' if i == 0 else label, fontsize=8)
    figure.suptitle('Activity 09 frames: stretch along lab x, squeeze along y, about the frame-0 centroid. '
                    'Step = area error between consecutive truths (07\'s turn of the same frame). Dashed: frame 0. mm.',
                    fontsize=9)
    figure.tight_layout()
    FIGURE.parent.mkdir(exist_ok=True)
    figure.savefig(FIGURE, dpi=150)


def main():
    rows = []
    for scene in CASES:
        t = truth(scene)
        c = centroid(t)
        sizes = [area_error(T.moved(t, T.pivot_of(t), d), t) for d in TURNS]
        steps = [sized(stretch, t, c, e) for e in sizes]
        path = np.cumsum([0., *steps])
        frames = [t]+[stretch(t, s, c) for s in path[1:]]
        rows.append((scene, frames, sizes))
        print(f'{scene}')
        print('  step  turn  area error %   s          check %')
        for i, (d, e, s) in enumerate(zip(TURNS, sizes, steps), 1):
            print(f'  {i}     {d:>2}    {100*e:8.4f}   {s:.6f}   {100*area_error(frames[i], frames[i-1]):8.4f}')
        print('  frame  s_total   x/y factor  area/frame0  centroid shift mm  from frame 0 %  farthest mm  gap mm  valid')
        for i, f in enumerate(frames):
            p = starts.polygon(f, 8192)
            print(f'  {i}      {path[i]:.6f}  {np.exp(2*path[i]):6.2f}      {p.area/starts.polygon(t, 8192).area:.9f}  '
                  f'{MM*abs(centroid(f)-c):.1e}            {100*area_error(f, t):7.2f}         '
                  f'{MM*abs(f.values(4096)).max():5.0f}        {narrowest_gap_mm(f):5.1f}   {p.is_valid}')
        bends = np.cumsum([0., *[sized(bend, t, c, e) for e in sizes]])
        ratio = lambda f: abs(f.values(4096, 1)).min()/abs(f.values(4096, 1)).mean()
        print('  smallest/mean speed by frame, stretch:', ' '.join(f'{ratio(f):.3f}' for f in frames))
        print('  the same for the rejected bend:      ', ' '.join(f'{ratio(bend(t, k, c)):.3f}' for k in bends))
        print('  frame  carry %   forecast %   seconds (forecast from the two previous truths)')
        for i in range(2, len(frames)):
            clock = perf_counter()
            guess = forecast(frames[i-2], frames[i-1])
            seconds = perf_counter()-clock
            print(f'  {i}      {100*area_error(frames[i-1], frames[i]):7.3f}   {100*area_error(guess, frames[i]):7.3f}      {seconds:.2f}')

    draw(rows)


if __name__ == '__main__':
    main()
