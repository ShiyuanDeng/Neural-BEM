"""The toy slider, with its start pin and speed restore: the user's ``stlib.py``, kept as it is.

Ported for docs/iterations/assess_space_time_fourier_shapes (plan of activity 01, "The port"). The
functions below are copied unchanged from ``toy-checks/stlib.py``; only the unused ``Truth`` class and
the two unused time bases are left out. ``methods.py`` uses them exactly as the toy's ``stb.py`` does.

A curve is the real vector x = [Re c ; Im c] of its 2K+1 complex Fourier coefficients. ``slider``
returns, among others: ``A`` (coefficient step per unit normal-move amplitude), ``Nrm`` (normal part
of a unit step in each coefficient, at the nodes) and ``rest`` (the speed-restore step).

This is not the solver's slider (``bem_inverse.geometry_update_methods.slider``). The plan lists the
differences: harmonics of the parameter instead of arclength, the pin, the restore step, a small ridge
with a direct solve, 96 nodes, and no curve checks.
"""
import numpy as np


def tnodes(Q):
    return 2*np.pi*np.arange(Q)/Q

def x2c(x):
    n = x.size//2
    return x[:n] + 1j*x[n:]

def c2x(c):
    return np.concatenate([c.real, c.imag])

def evalc(x, K, t):
    """curve z(t) and z'(t) from real coefficient vector x = [Re c_p ; Im c_p], p=-K..K"""
    p = np.arange(-K, K+1)
    E = np.exp(1j*np.outer(t, p))
    c = x2c(x)
    return E@c, E@(1j*p*c)

def unit_steps(K, t):
    """dz_n(t) and dz_n'(t) for a unit step in each real coefficient"""
    p = np.arange(-K, K+1)
    E = np.exp(1j*np.outer(t, p))
    DZ = np.hstack([E, 1j*E])
    DZp = np.hstack([1j*p*E, -p*E])
    return DZ, DZp

def psi_basis(M, t):
    cols = [np.ones_like(t)]
    for l in range(1, M+1):
        cols += [np.cos(l*t), np.sin(l*t)]
    return np.stack(cols, axis=1)

def slider(x, K, t, psi, xi=10.0, ridge=1e-10, pin=0.0):
    """B, U, H, S, A exactly as in the notes; also node data."""
    Q = t.size
    z, dz = evalc(x, K, t)
    Jg = np.abs(dz)
    That = dz/Jg
    nu = -1j*That
    w = Jg*2*np.pi/Q
    sw = np.sqrt(w)
    DZ, DZp = unit_steps(K, t)
    Nrm = np.real(np.conj(nu)[:, None]*DZ)          # normal part of unit steps
    B = sw[:, None]*Nrm
    R = np.real(np.conj(That)[:, None]*DZp)/Jg[:, None]   # dJ_n / J_g
    U = sw[:, None]*(R - (w@R)/w.sum())
    H = sw[:, None]*psi
    p = np.arange(-K, K+1)
    d = c2x(1j*p*x2c(x)); d = d/np.linalg.norm(d)        # pure start-shift direction dc_p = i p c_p
    Mat = B.T@B + xi*U.T@U + pin*np.outer(d, d) + ridge*np.eye(B.shape[1])
    S = np.linalg.solve(Mat, B.T)
    A = S@H
    lj = np.log(Jg); u = sw*(lj - (w@lj)/w.sum())        # current speed unevenness
    rest = -xi*np.linalg.solve(Mat, U.T@u)               # coefficient step that pulls the speed back to even
    return dict(z=z, dz=dz, Jg=Jg, nu=nu, w=w, sw=sw, Nrm=Nrm, B=B, U=U, H=H, S=S, A=A, d=d, u=u, rest=rest)


def arclength_fit(zd, K, start_index=0):
    """equal-arclength Fourier fit of a dense closed polygon zd, truncated to |p|<=K"""
    zd = np.roll(zd, -start_index)
    seg = np.abs(np.diff(np.append(zd, zd[0])))
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    n = zd.size
    sq = L*np.arange(n)/n
    zz = np.append(zd, zd[0])
    zq = np.interp(sq, s, zz.real) + 1j*np.interp(sq, s, zz.imag)
    c = np.fft.fft(zq)/n
    p = np.arange(-K, K+1)
    return c2x(c[p % n])
