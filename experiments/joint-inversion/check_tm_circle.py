"""Two independent checks of the 'Jointly adaptive inverse scattering' report.

Run with Python 3 + NumPy + SciPy. No files, network or random seeds are needed.
1. Recompute the 15 entries of Section 2 Stage B from the TM cylinder solution.
2. Exhibit a deliberately selected counterexample to treating the local curvature
   indicator as a certificate of convergence. This is not a failure-rate study.

Assume a lossless, nonmagnetic disk, continuous Ez and normal derivative, a
unit plane wave, and far-field data. q = eps_inside/eps_background, x = k*a.
An overall far-field constant independent of the trial radius is omitted.
The second check uses fixed k, known q and 72 equally spaced observation angles.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import hankel1, h1vp, jv, jvp

ANGLES = (30, 60, 90, 120, 180)
REPORTED = {1.01: (4, 7, 9, 11, 12), 1.5: (10, 11, 11, 12, 13),
            4.0: (12, 14, 15, 15, 12)}


def coefficients(x, q, n):
    """Match the exterior J_n + s_n H_n to the interior c_n J_n(sqrt(q)*x)."""
    p = np.sqrt(q)
    u = jv(n, p * x)
    v = p * jvp(n, p * x)
    den = u * h1vp(n, x) - v * hankel1(n, x)
    scattered = (v * jv(n, x) - u * jvp(n, x)) / den
    # Wronskian eliminates cancellation in the total field on the boundary.
    boundary = (2j / (np.pi * x)) * u / den
    return scattered, boundary


def sensitivity(x, q, theta, cutoff=36, nmax=24):
    """Absolute shape derivative up to a factor independent of angle and mode.

    For the scalar transmission problem the first variation is the integral
    of the displacement times the product of the incident-state total field
    and the reciprocal total field on the boundary. Take Fourier coefficients
    of that product by convolution. The incident direction is 0. The reciprocal
    direction is theta - pi, with theta = pi denoting backscatter. This is the
    modulus for complex Fourier harmonics (equivalently the two quadratures
    combined), not the response of an arbitrary fixed cosine orientation.
    """
    n = np.arange(-cutoff, cutoff + 1)
    b = coefficients(x, q, n)[1] * (1j ** n)
    reverse = b * np.exp(-1j * n * np.deg2rad(theta - 180))
    return np.abs(np.convolve(b, reverse)[2*cutoff:2*cutoff + nmax + 1])


def check_modes():
    for cutoff in (30, 54):
        for theta in ANGLES:
            # In the zero-contrast limit the normalized product gives J_n(Ka).
            s = sensitivity(5., 1., theta, cutoff)
            ref = np.abs(jv(np.arange(len(s)), 10*np.sin(np.deg2rad(theta/2))))
            np.testing.assert_allclose(s, ref, atol=2e-12)
        print("Partial wave cutoff", cutoff, "| angles", ANGLES)
        for q, target in REPORTED.items():
            rows = [sensitivity(5., q, theta, cutoff) for theta in ANGLES]
            modes = tuple(int(np.flatnonzero(row >= .10 * row.max())[-1]) for row in rows)
            print(f"  q={q:4.2f}  last mode at 10% of each angle's peak   {modes}")
            assert modes == target
    s90, s180 = [sensitivity(5., 4., theta) for theta in (90, 180)]
    print("Mode 14, 90 and 180 degrees, common units", s90[14], s180[14])
    print("Mode 14 as fractions of each peak       ", s90[14]/max(s90), s180[14]/max(s180))


def far_field(x, q=4., cutoff=32, receivers=72):
    """Far field at uniform receivers using the Fourier series of the scattered wave."""
    n = np.arange(0, cutoff + 1)
    s = coefficients(x, q, n)[0]
    angle = np.arange(receivers) * (2*np.pi / receivers)
    return s[0] + 2 * (np.cos(np.outer(angle, n[1:])) @ s[1:])


def check_curvature(cutoff, h):
    start, truth = 9.323, 9.336
    def field(x):
        return far_field(x, cutoff=cutoff)
    y = field(truth)
    def loss(x):
        return .5 * np.mean(np.abs(field(x) - y)**2)
    def first(x):
        return (field(x + h) - field(x - h)) / (2*h)
    def slope(x):
        return np.vdot(first(x), field(x) - y).real / len(y)
    second = (field(start + h) - 2*field(start) + field(start - h)) / h**2
    delta = np.pi/4 * np.linalg.norm(first(start)) / np.linalg.norm(second)
    local_min = brentq(slope, 9.317, start)
    local_max = brentq(slope, 9.3355, 9.3359)
    print(f"M={cutoff:2d}, h={h:.0e}, |dx|={truth-start:.6f}, delta={delta:.8f}, "
          f"loss'={slope(start):.6f}, wrong min={local_min:.8f}, barrier={local_max:.8f}")
    assert 0 < truth - start < delta and slope(start) > 0
    assert local_min < start < local_max < truth
    assert 0 == loss(truth) < loss(local_min) < loss(start) < loss(local_max)
    assert slope(local_min - 1e-5) < 0 < slope(local_min + 1e-5)
    assert slope(local_max - 1e-5) > 0 > slope(local_max + 1e-5)


if __name__ == "__main__":
    check_modes()
    for cutoff in (29, 35, 44):
        for h in (1e-5, 1e-6):
            check_curvature(cutoff, h)
    print("All checks passed. The counterexample is not a test of posterior calibration.")
