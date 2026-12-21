"""The five methods of the space-time Fourier shape experiments: the user's toy ``stb.py``, with the forward model as a slot.

Ported for docs/iterations/assess_space_time_fourier_shapes (plan of activity 01, "The port"). The
solvers, the noise model, the error measures and the time functions are the toy's, line for line.
What changed is only where the physics enters:

- the toy's ``frame_forward`` is ``MODEL``, chosen with ``use(model)``: the toy's far-field stand-in
  (for the port check) or the project solver (``project_model.ProjectModel``);
- the wavenumbers and the stages come from the model (the toy: four wavenumbers, stages 2 then 4);
- the clean data are handed to ``Problem`` (the toy computes them from its own formula);
- ``run_static`` tells the model which frames share its one curve, so it can solve them together;
- a failed evaluation is caught as ``MODEL.refusals`` (the toy: any exception; the project model: only
  ``Refused``, so a code error is not mistaken for a solver refusal);
- the three joint loops raise ``StartRefused`` when a stage's first cost is not finite. The toy has no
  step to reject there and fails while unpacking a missing linearization.

A curve is the real vector x = [Re c ; Im c] (34 numbers for K = 8). Data and residuals are in units
of the noise. "Misfit" is the mean of the squared residuals, 1 for a perfect fit.

Methods
  static      one shape for a whole group of frames (what a normal survey does)
  alone       each frame by itself
  sweep       frame after frame, warm start, fixed damping (forward, backward, forward)
  penalty     all frames at once, every frame free, a penalty on the change between neighbours
  table       all frames at once, the normal moves of all frames tied to a few functions of time
"""
from contextlib import nullcontext

import numpy as np

from .toy_slider import tnodes, x2c, c2x, evalc, psi_basis, slider

K, N, M = 8, 96, 6                      # shape band limit, nodes, normal-move harmonics
SG = tnodes(N); PSI = psi_basis(M, SG); NX = 2*(2*K + 1); NA = 2*M + 1
PIN, XI = 1e4, 10.0                      # start pin and speed weight of the slider
LAMS, NITS, MUS, MU_START = (1e-2, 1e-1, 1.0, 10.0), (2, 4), (1e2, 1e3, 1e4, 1e5), 1e4   # verify_settings.py
MISFIT_LIMIT = 1.1                       # the table takes the fewest time terms that fit the data this well

MODEL = None


class Refused(ValueError):
    """The forward model cannot evaluate this curve (an invalid curve, or a refusal of the solver)."""


class StartRefused(Refused):
    """A joint solve cannot begin a stage: its starting curves cannot all be evaluated."""


class Model:
    """What the methods need from the physics. ``wt`` holds one weight per real datum (0 or 1 by stage)."""
    wavenumbers = ()
    stages = ()                # number of wavenumbers switched on in each stage (low ones first)
    sweep_stages = ()          # one entry per sweep of the frame-after-frame method
    refusals = (Exception,)    # what counts as a failed evaluation; the toy catches everything

    def check(self, x):
        """Return x, or raise if the curve cannot be evaluated."""
        raise NotImplementedError

    def forward(self, x, fr, wt):
        """Predicted data of one frame as [real parts ; imaginary parts], every wavenumber."""
        raise NotImplementedError

    def linearize(self, x, fr, wt):
        """Predicted data and whatever ``reduce`` needs for the sensitivity."""
        raise NotImplementedError

    def reduce(self, handle, scale, sl):
        """Change of the scaled data per unit change of each real coefficient, axes (datum, 2(2K+1))."""
        raise NotImplementedError

    def group(self, frames):
        """Context: the frames that share one curve until it closes (the static method)."""
        return nullcontext()


def use(model):
    """Choose the forward model of this process."""
    global MODEL
    MODEL = model
    return model


def circle_x(radius, centre=0j):
    c = np.zeros(2*K + 1, complex); c[K + 1] = radius; c[K] = centre
    return c2x(c)


def _res_job(args):
    x, fr, y, sig, wt = args
    try:
        return (MODEL.forward(MODEL.check(x), fr, wt)/sig - y)*wt
    except MODEL.refusals:
        return None


def _lin_job(args):
    """residual, reduced sensitivity F = dy/da (through the slider), slider matrix A and speed-restore step"""
    x, fr, y, sig, wt = args
    try:
        yy, handle = MODEL.linearize(MODEL.check(x), fr, wt)
    except MODEL.refusals:
        return None
    sl = slider(x, K, SG, PSI, xi=XI, pin=PIN)
    Fc = MODEL.reduce(handle, wt/sig, sl)                 # d(data)/d(coefficients), through the normal part only
    # The speed-restore step: its normal part is taken out through the slider, so that it (nearly) only slides points
    # along the curve. The solvers apply it after each accepted step, as far as it keeps at least half of the decrease.
    sw = sl["sw"][:, None]
    a_r = np.linalg.lstsq(sw*PSI, sl["sw"]*(sl["Nrm"]@sl["rest"]), rcond=None)[0]
    rest = sl["rest"] - sl["A"]@a_r
    return (yy/sig - y)*wt, Fc@sl["A"], sl["A"], rest


def pmap(fn, jobs):
    """The toy with STB_NPROC=1: in order, in this process. Whole methods run in parallel instead (run_setting.py)."""
    return [fn(j) for j in jobs]


class Problem:
    """frames + noisy data (in units of the noise) + weights that switch wavenumbers on in stages (low first)

    ``clean`` holds the clean data of each frame as [real parts ; imaginary parts], wavenumber by
    wavenumber. ``dense(fr)`` gives the true curve of a frame at 2048 points; only the error measures use it.
    """
    def __init__(self, frames, clean, noise, seed, dense):
        self.frames, self.noise, self.dense = frames, noise, dense
        rng = np.random.default_rng(seed)
        nk = len(MODEL.wavenumbers); sig_k = np.zeros(nk)
        for i in range(nk):
            vals = []
            for fr, y in zip(frames, clean):
                n1 = y.size//(2*nk); h = y.size//2
                vals.append(np.concatenate([y[i*n1:(i + 1)*n1], y[h + i*n1:h + (i + 1)*n1]]))
            sig_k[i] = noise*np.sqrt(np.mean(np.concatenate(vals)**2))
        self.ys, self.sigs = [], []
        for fr, y in zip(frames, clean):
            n1 = y.size//(2*nk); sig = np.tile(np.repeat(sig_k, n1), 2)
            self.ys.append((y + sig*rng.standard_normal(y.size))/sig); self.sigs.append(sig)
        self.W = len(frames); self.tt = np.array([fr.t for fr in frames]); self.sig_k = sig_k
    def wts(self, nkeep):
        nk = len(MODEL.wavenumbers); out = []
        for y in self.ys:
            n1 = y.size//(2*nk)
            out.append(np.tile(np.repeat((np.arange(nk) < nkeep).astype(float), n1), 2))
        return out
    def jobs(self, X, wts, idx=None):
        idx = range(self.W) if idx is None else idx
        return [(X[f], self.frames[f], self.ys[f], self.sigs[f], wts[f]) for f in idx]
    def errs(self, X):
        return np.array([bdry_err(X[f], self.dense(fr)) for f, fr in enumerate(self.frames)])
    def sides(self, X, toward=1j):
        """facing-side and far-side error of every frame, axes (frame, 2)"""
        return np.array([side_err(X[f], self.dense(fr), toward) for f, fr in enumerate(self.frames)])
    def misfit(self, X):
        """mean squared residual on every wavenumber, in units of the noise; infinite if a frame cannot be evaluated"""
        wts = self.wts(len(MODEL.wavenumbers))
        return _cost(self, X, wts)/sum(w.sum() for w in wts)


# ---------- error measures ----------
def bdry_err(x, zt):
    """rms two-sided distance between the stored curve and the dense true curve zt"""
    z = evalc(x, K, tnodes(256))[0]
    D = np.abs(z[:, None] - zt[None, ::4])
    return np.sqrt(0.5*(np.mean(D.min(axis=1)**2) + np.mean(D.min(axis=0)**2)))

def side_err(x, zt, toward=1j):
    """rms distance from true points to the stored curve, split into the side facing `toward` and the far side"""
    z = evalc(x, K, tnodes(256))[0]
    zs = zt[::4]; d = np.abs(z[:, None] - zs[None, :]).min(axis=0)
    tang = np.roll(zs, -1) - np.roll(zs, 1); nu = -1j*tang/np.abs(tang)
    lit = np.real(np.conj(toward)*nu) > 0
    return np.sqrt(np.mean(d[lit]**2)), np.sqrt(np.mean(d[~lit]**2))

# ---------- solvers ----------
def _cost(P, X, wts, idx=None):
    rs = pmap(_res_job, P.jobs(X, wts, idx))
    return np.inf if any(r is None for r in rs) else sum(np.sum(r**2) for r in rs)

def _started(c_old, nk):
    """Not in the toy: a stage whose start cannot be evaluated has no step to reject, so it is refused by name."""
    if not np.isfinite(c_old):
        raise StartRefused(f"the start of the stage with {nk} wavenumbers cannot be evaluated")
    return c_old

def run_static(P, x0, idx=None, nit=8, lam0=1e-2):
    """one shape for all the frames in idx (default: all), adaptive damping, wavenumbers switched on in stages"""
    idx = list(range(P.W)) if idx is None else list(idx); x = x0.copy()
    with MODEL.group([P.frames[f] for f in idx]):
        for nk in MODEL.stages:
            wts = P.wts(nk); lam = lam0
            Xs = lambda x_: {f: x_ for f in idx}
            c_old = _started(_cost(P, Xs(x), wts, idx), nk)
            for _ in range(nit):
                lin = pmap(_lin_job, P.jobs(Xs(x), wts, idx))
                F = np.vstack([l[1] for l in lin]); r = np.concatenate([l[0] for l in lin]); A, rest = lin[0][2], lin[0][3]
                FtF = F.T@F; Ftr = F.T@r; ok = False
                for _ in range(8):
                    a = -np.linalg.solve(FtF + lam*np.trace(FtF)/NA*np.eye(NA), Ftr)
                    xn = x + A@a; cn = _cost(P, Xs(xn), wts, idx)
                    if cn < c_old:
                        for gam in (1.0, 0.5, 0.25):                     # speed restore, kept only if half the decrease survives
                            xr = xn + gam*rest; cr = _cost(P, Xs(xr), wts, idx)
                            if cr <= cn + 0.5*(c_old - cn): xn, cn = xr, cr; break
                        rel = (c_old - cn)/c_old; x, c_old, lam, ok = xn, cn, max(lam/3, 1e-6), True; break
                    lam *= 4
                if not ok or rel < 1e-5: break
    return x

def step_fixed(x, job, lam, nit):
    """the per-frame step with fixed damping (the damping is the only thing that holds a thin frame)"""
    _, fr, y, sig, wt = job
    for _ in range(nit):
        lin = _lin_job((x, fr, y, sig, wt))
        if lin is None: break
        r, F, A, rest = lin
        FtF = F.T@F
        a = -np.linalg.solve(FtF + lam*np.trace(FtF)/NA*np.eye(NA), F.T@r)
        xn = x + A@a + rest
        try: MODEL.check(xn)
        except MODEL.refusals: break
        x = xn
    return x

def _alone_job(args):
    x0, jobs_by_stage, lam, nit = args
    x = x0.copy()
    for job in jobs_by_stage:
        x = step_fixed(x, job, lam, nit)
    return x

def run_alone(P, x0, lam, nit):
    """each frame by itself from the same start"""
    W3 = [P.wts(nk) for nk in MODEL.stages]
    jobs = [(x0, [(None, P.frames[f], P.ys[f], P.sigs[f], W3[i][f]) for i in range(len(MODEL.stages))], lam, nit) for f in range(P.W)]
    return np.array(pmap(_alone_job, jobs))

def run_sweep(P, x0, lam, nit):
    """frame after frame with a warm start: forward (low wavenumbers), backward (all), forward (all); the last sweep is kept"""
    X = np.tile(x0, (P.W, 1)); x = x0.copy(); order = list(range(P.W))
    for sw, nk in enumerate(MODEL.sweep_stages):
        wts = P.wts(nk)
        for f in (order if sw % 2 == 0 else order[::-1]):
            x = step_fixed(x, (None, P.frames[f], P.ys[f], P.sigs[f], wts[f]), lam, nit); X[f] = x
    return X

def run_table(P, x0, Z, nit=(12, 30), lam0=1e-2, verbose=False, X0=None, stages=None):
    """joint solve: normal-move amplitudes a^(f) = sum_m Z[f, m] ahat_m ; stored coefficients c^(f) += A^(f) a^(f)"""
    W, nt = Z.shape; X = np.tile(x0, (W, 1)) if X0 is None else X0.copy()
    for nk, nit_ in zip(MODEL.stages if stages is None else stages, nit):
        wts = P.wts(nk); lam = lam0; ndat = sum(w.sum() for w in wts)
        c_old = _started(_cost(P, X, wts), nk)
        for it in range(nit_):
            lin = pmap(_lin_job, P.jobs(X, wts))
            JtJ = np.zeros((nt*NA, nt*NA)); Jtr = np.zeros(nt*NA)
            for f, (r, F, A, rest) in enumerate(lin):
                JtJ += np.kron(np.outer(Z[f], Z[f]), F.T@F); Jtr += np.kron(Z[f], F.T@r)
            ok = False
            for _ in range(8):
                ah = -np.linalg.solve(JtJ + lam*np.trace(JtJ)/JtJ.shape[0]*np.eye(nt*NA), Jtr).reshape(nt, NA)
                Xn = np.array([X[f] + lin[f][2]@(Z[f]@ah) for f in range(W)]); cn = _cost(P, Xn, wts)
                if cn < c_old:
                    R = np.array([l[3] for l in lin])
                    for gam in (1.0, 0.5, 0.25):                     # speed restore, kept only if half the decrease survives
                        Xr = Xn + gam*R; cr = _cost(P, Xr, wts)
                        if cr <= cn + 0.5*(c_old - cn): Xn, cn = Xr, cr; break
                    rel = (c_old - cn)/c_old; X, c_old, lam, ok = Xn, cn, max(lam/3, 1e-6), True; break
                lam *= 4
            if verbose: print("  table nk", nk, "it", it, "misfit/noise %.3f" % (c_old/ndat), "lam %.1e" % lam, flush=True)
            if not ok or rel < 1e-5: break
    return X, c_old/ndat

def run_penalty(P, x0, mu, nit=(12, 30), lam0=1e-2, verbose=False, X0=None, stages=None):
    """joint solve with every frame free and a penalty mu*|c^(f+1) - c^(f)|^2 between neighbours (the usual time-lapse way)"""
    W = P.W; X = np.tile(x0, (W, 1)) if X0 is None else X0.copy()
    pen = lambda X_: mu*np.sum(np.diff(X_, axis=0)**2)
    for nk, nit_ in zip(MODEL.stages if stages is None else stages, nit):
        wts = P.wts(nk); lam = lam0; ndat = sum(w.sum() for w in wts)
        c_old = _started(_cost(P, X, wts) + pen(X), nk)
        for it in range(nit_):
            lin = pmap(_lin_job, P.jobs(X, wts))
            Hm = np.zeros((W*NA, W*NA)); g = np.zeros(W*NA)
            Xr = X
            for f, (r, F, A, rest) in enumerate(lin):
                sl_ = slice(f*NA, (f + 1)*NA)
                Hm[sl_, sl_] += F.T@F; g[sl_] += F.T@r
            for f in range(W - 1):                                         # (X[f+1] + A[f+1] a[f+1]) - (X[f] + A[f] a[f])
                a0, a1 = slice(f*NA, (f + 1)*NA), slice((f + 1)*NA, (f + 2)*NA)
                A0, A1 = lin[f][2], lin[f + 1][2]; d = Xr[f + 1] - Xr[f]
                Hm[a0, a0] += mu*A0.T@A0; Hm[a1, a1] += mu*A1.T@A1
                Hm[a0, a1] -= mu*A0.T@A1; Hm[a1, a0] -= mu*A1.T@A0
                g[a0] -= mu*A0.T@d; g[a1] += mu*A1.T@d
            ok = False
            for _ in range(8):
                a = -np.linalg.solve(Hm + lam*np.trace(Hm)/Hm.shape[0]*np.eye(W*NA), g).reshape(W, NA)
                Xn = np.array([Xr[f] + lin[f][2]@a[f] for f in range(W)]); cn = _cost(P, Xn, wts) + pen(Xn)
                if cn < c_old:
                    R = np.array([l[3] for l in lin])
                    for gam in (1.0, 0.5, 0.25):                     # speed restore, kept only if half the decrease survives
                        Xq = Xn + gam*R; cq = _cost(P, Xq, wts) + pen(Xq)
                        if cq <= cn + 0.5*(c_old - cn): Xn, cn = Xq, cq; break
                    rel = (c_old - cn)/c_old; X, c_old, lam, ok = Xn, cn, max(lam/3, 1e-6), True; break
                lam *= 4
            if verbose: print("  penalty nk", nk, "it", it, "cost %.1f" % c_old, "lam %.1e" % lam, flush=True)
            if not ok or rel < 1e-5: break
    return X, (c_old - pen(X))/ndat

# ---------- time bases ----------
def cos_time(tt, nt):
    """cos(pi m t), m = 0..nt-1, for t in [0, 1] (no periodicity assumed)"""
    return np.cos(np.pi*np.outer(tt, np.arange(nt)))

def four_time(tt, nh, cycles, trend=True):
    """1, t, cos/sin(2 pi m cycles t), m = 1..nh : a repeating motion with a known number of cycles, plus a slow drift"""
    cols = [np.ones_like(tt)] + ([tt - 0.5] if trend else [])
    for m in range(1, nh + 1):
        cols += [np.cos(2*np.pi*m*cycles*tt), np.sin(2*np.pi*m*cycles*tt)]
    return np.stack(cols, axis=1)

def leg_time(tt, n):
    """Legendre polynomials of degree 0..n-1 on the window (verify_poly.py)"""
    return np.polynomial.legendre.legvander(2*tt - 1, n - 1)

def table_from_frames(X, tt, nt):
    """space-time table chat[n, m]: least-squares cosine-in-time fit of the stored per-frame coefficients"""
    Z = cos_time(tt, nt)
    C = np.array([x2c(x) for x in X])                # (W, 2K+1)
    return np.linalg.lstsq(Z, C, rcond=None)[0].T    # (2K+1, nt)

def proj(X, Z):
    """the stored frames projected on the time functions (verify_settings.py): the start of the table solve"""
    return Z@np.linalg.lstsq(Z, X, rcond=None)[0]

# ---------- the comparison rules of verify_settings.py and verify_poly.py ----------
def best_against_truth(rows, need_finite):
    """Index of the row with the smallest mean boundary error; ``rows`` holds per-frame errors, in grid order.

    The first of equal means wins, as in the toy. ``need_finite`` skips rows with a non-finite error
    (the toy does so for the two frame-wise methods, not for the penalty).
    """
    best = None
    for i, e in enumerate(rows):
        e = np.asarray(e)
        if need_finite and not np.all(np.isfinite(e)): continue
        if best is None or e.mean() < np.asarray(rows[best]).mean(): best = i
    return best

def pick_time_terms(misfits):
    """Index of the first run that fits the data to the noise level; if none does, the one with the smallest misfit."""
    ok = [i for i, m in enumerate(misfits) if m <= MISFIT_LIMIT]
    return ok[0] if ok else int(np.argmin(misfits))
