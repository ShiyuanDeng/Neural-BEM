"""The fit-side forward model of the ring scene: many states at once, on the CPU or the GPU.

Owner: investigator-fits. Brief: docs/iterations/choose_measurements_actively/brief_next_sensor_pair.md.

One body with one permittivity in a uniform background, E-polarisation: the field u and its normal derivative w are
continuous across the outline. They solve the Müller system on the outline,

    u - (D_e - D_i) u + (S_e - S_i) w = u_inc,        w - (T_e - T_i) u + (K'_e - K'_i) w = d u_inc / d nu,

with the layer operators of the outer (e) and inner (i) wavenumber. Each difference kernel is split as
K = K1 ln(4 sin^2((t - tau)/2)) + K2 and integrated by Kress's rule on ``nodes`` equal steps of the outline's own
parameter. The scattered field at an antenna is Green's formula with the outer kernel. Time factor e^{-i w t}; a unit
source is (i/4) H0^(1)(k |x - x_i|).

The data are made by another route (modal_muller, Fourier-Galerkin); this module shares no code with it.

In the terms of docs/reference/inverse_information_chain.md this is A1-A4 (outline, system, solve, field at the
antennas) and B7 (the data Jacobian), written again for a batch; it is not on the project's default path.

The Jacobian in the outline numbers needs no further solve: with U_t the field on the outline for a source at antenna t,

    d F[t, r] = (k_i^2 - k_e^2) * integral of h U_t U_r ds,      h: the outward normal move,

by reciprocity. The log-permittivity column is one more back-substitution with the matrix's own derivative in k_i.

A state is q of ``scene.FAMILY``: x0, y0, r, Re/Im of the further orders, log permittivity. Tables have the axes
(frequency, i, j) and are symmetric; the diagonal i = j is the scattered field back at the source.
"""
import numpy as np
import torch
from scipy import special

from experiments.quantify_shape_uncertainty import family as F

from . import scene as S

NODES = 48                                        # the data route has no nodes; its nodal check uses 256
CHECK_NODES = 128                                 # polygon of the quick crossing test of a trial state
CUSP = 0.1                                        # slowest point of an allowed outline over its mean speed
EULER = 0.5772156649015329
REAL, COMPLEX = torch.float64, torch.complex128


def bessel(x):
    """J0, Y0, J1, Y1 of a positive float64 tensor. SciPy on the CPU; on the GPU the project's port of the same Cephes
    routines (``torch.special`` is wrong near 1e-6 and is not used)."""
    if x.device.type == 'cpu':
        a = x.numpy()
        return tuple(torch.from_numpy(f(a)) for f in (special.j0, special.y0, special.j1, special.y1))
    from gpr_bem_kress import cuda_assembly
    return cuda_assembly.bessel012(x.contiguous())[:4]


class _OneThread:
    """torch's LU on the CPU is wrong here with more than one thread once a matrix has about 150 rows (torch 2.8 with MKL:
    'Parameter 6 was incorrect on entry to ZLASWP', pivots and factors are garbage, no error is raised). 96 rows were right
    at every thread count. A batch of small matrices gains nothing from threads, so every CPU factorisation and
    back-substitution runs on one; ``Model.solve`` checks each solve by its residual besides."""

    def __init__(self, device):
        self.cpu = device.type == 'cpu'

    def __enter__(self):
        if self.cpu:
            self.threads = torch.get_num_threads()
            torch.set_num_threads(1)

    def __exit__(self, *error):
        if self.cpu:
            torch.set_num_threads(self.threads)


RESIDUAL = 1e-9                                   # largest allowed |A x - b| of a solve, over the largest |b|


class Solved:
    """The fields of a batch of states for a set of antennas, and what the Jacobian needs."""
    __slots__ = ('U', 'W', 'Bu', 'Bw', 'weight', 'normal', 'ki', 'factors', 'derivative', 'residual')


class Model:
    def shape_basis(self):
        """Stored orders and the coefficient change for each outline number."""
        return F.STORED, F.directions(self.family)

    def __init__(self, nodes=NODES, device='cpu', family=S.FAMILY, frequencies=None):
        """``frequencies``: indices into ``scene.FREQUENCIES_HZ`` of the ones this model has; all of them by default.
        Its tables and rows have those frequencies only, in that order."""
        if nodes % 2:
            raise ValueError('An even number of nodes.')
        self.nodes, self.device, self.family = nodes, torch.device(device), F.check_family(family)
        self.frequencies = tuple(range(len(S.FREQUENCIES_HZ))) if frequencies is None else tuple(int(f) for f in frequencies)
        n, N = nodes//2, nodes
        t = 2*np.pi*np.arange(N)/N
        orders, directions = self.shape_basis()
        waves = np.exp(1j*np.outer(t, orders))
        gap = np.subtract.outer(np.arange(N), np.arange(N))
        m = np.arange(1, n)
        kress = -(2*np.pi/n)*(np.cos(np.pi*np.outer(np.arange(N), m)/n)/m).sum(1)-np.pi/n**2*np.cos(np.pi*np.arange(N))
        with np.errstate(divide='ignore'):
            logs = np.log(4*np.sin(np.pi*gap/N)**2)
        logs[np.diag_indices(N)] = 0.
        step = np.pi/n
        upper = np.triu_indices(N, 1)
        index = np.zeros((N, N), int)
        index[upper] = np.arange(len(upper[0]))
        index = index+index.T                                                    # the diagonal reads entry 0 and is overwritten
        put = lambda a, kind=None: torch.as_tensor(a, dtype=kind, device=self.device)
        self.step = step
        self.points = put(waves@directions, COMPLEX)                             # z = points @ outline numbers
        self.speeds = put((waves*1j*orders)@directions, COMPLEX)
        fine_waves = np.exp(1j*np.outer(2*np.pi*np.arange(CHECK_NODES)/CHECK_NODES, orders))
        self.check_points, self.check_speeds = put(fine_waves@directions, COMPLEX), put((fine_waves*1j*orders)@directions, COMPLEX)
        self.point_parts = self._parts(self.points)
        self.log_weight = put(kress[np.abs(gap)]-step*logs, REAL)                # multiplies K1 off the diagonal
        self.kress_0 = float(kress[0])
        self.upper, self.index = put(upper[0]), put(index.ravel())
        self.upper_2 = put(upper[1])
        self.k_e = put([S.wavenumber(S.FREQUENCIES_HZ[f]) for f in self.frequencies], REAL)
        self.ring = put(S.positions()@[1, 1j], COMPLEX)
        self.eye = torch.eye(2*N, dtype=COMPLEX, device=self.device)

    # --- the outline ---------------------------------------------------------------------------------

    def tensor(self, q):
        q = torch.as_tensor(np.asarray(q, float), dtype=REAL, device=self.device)
        return q[None] if q.ndim == 1 else q

    def outline(self, q):
        """z, dz/dt at the nodes (B, N) and the permittivity (B,)."""
        c = q[:, :-1].to(COMPLEX)
        return c@self.points.T, c@self.speeds.T, torch.exp(q[:, -1])

    @staticmethod
    def _parts(v):
        """Real and imaginary part as tensors of their own: the kernels are real arithmetic until the Hankel values enter."""
        return v.real.clone(), v.imag.clone()

    def allowed(self, q, chunk=512):
        """A quick test of trial states, (B,) bool: radius and area positive, finite permittivity at least the minimum,
        inside the reach, no point slower than ``CUSP`` of the mean speed, and the polygon of ``CHECK_NODES`` points
        does not cross itself. The last word on an end state is ``scene.problem``, with 512 points.

        The speed rule is the fit's own and is not in ``scene.problem``. Near a cusp the nodes thin out and the fields lose
        their accuracy (M at twice the nodes moved by up to 0.4% there, against 3e-8 at converged ends), so a fit that
        walks into one stalls on numbers it cannot trust. Of 300 development truths the slowest has 0.165."""
        return torch.cat([self._allowed(q[low:low+chunk]) for low in range(0, len(q), chunk)]) if len(q) else torch.zeros(0, dtype=torch.bool, device=self.device)

    def _allowed(self, q):
        z, dz, permittivity = self.outline(q)
        fine = (q[:, 2] > 0) & torch.isfinite(permittivity) & (permittivity >= S.MIN_PERMITTIVITY)
        fine &= z.abs().amax(1) <= S.REACH
        (zx, zy), (vx, vy) = self._parts(z), self._parts(dz)
        fine &= torch.isfinite(q).all(1) & ((zx*vy-zy*vx).sum(1) > 0)
        ax, ay = self._parts(q[:, :-1].to(COMPLEX)@self.check_points.T)
        fine &= torch.sqrt(ax**2+ay**2).amax(1) <= S.REACH
        pace = (q[:, :-1].to(COMPLEX)@self.check_speeds.T).abs()
        fine &= pace.amin(1) >= CUSP*pace.mean(1)
        bx, by = torch.roll(ax, -1, 1), torch.roll(ay, -1, 1)
        ex, ey = (bx-ax)[:, :, None], (by-ay)[:, :, None]                         # edge i
        first = ex*(ay[:, None, :]-ay[:, :, None])-ey*(ax[:, None, :]-ax[:, :, None])
        second = ex*(by[:, None, :]-ay[:, :, None])-ey*(bx[:, None, :]-ax[:, :, None])
        sides = first*second < 0                                                 # edge j has its ends on both sides of edge i
        return fine & ~(sides & sides.transpose(1, 2)).flatten(1).any(1)

    # --- the system ----------------------------------------------------------------------------------

    def solve(self, q, antennas, derivative=True, strict=True):
        """Factorise each state at each frequency and solve for the antennas, complex positions (A,) or (B, A).

        ``residual`` (B,) is the largest |A x - b| over the largest |b| of the first antenna. Above ``RESIDUAL`` the state's
        fields are not to be used: ``strict`` raises, a fit passes False and treats the state as a failed trial."""
        N, step, out = self.nodes, self.step, Solved()
        z, dz, permittivity = self.outline(q)
        B = len(z)
        (zx, zy), (vx, vy) = self._parts(z), self._parts(dz)
        speed = torch.sqrt(vx**2+vy**2)
        nx, ny = vy/speed, -vx/speed                                             # outward unit normal
        dx, dy = zx[:, :, None]-zx[:, None, :], zy[:, :, None]-zy[:, None, :]    # target i, source j
        r = torch.sqrt(dx**2+dy**2)+torch.eye(N, dtype=REAL, device=self.device)
        a = ((nx*speed)[:, None, :]*dx+(ny*speed)[:, None, :]*dy)[:, None]       # nu_j . d times the speed at j
        b = (nx[:, :, None]*dx+ny[:, :, None]*dy)[:, None]                       # nu_i . d
        c = ((nx[:, :, None]*nx[:, None, :]+ny[:, :, None]*ny[:, None, :])*speed[:, None, :])[:, None]  # nu_i . nu_j, speed at j
        speed_j, r = speed[:, None, None, :], r[:, None]
        k_e = self.k_e[None, :, None, None]
        k_i = (self.k_e[None, :]*torch.sqrt(permittivity/S.BACKGROUND_PERMITTIVITY)[:, None])[:, :, None, None]
        apart = r[:, 0, self.upper, self.upper_2][:, None, :]                    # each distance once, (B, 1, pairs)

        def both(k):
            return tuple(v[..., self.index].reshape(B, -1, N, N) for v in bessel((k[..., 0]*apart).contiguous()))

        j0e, y0e, j1e, y1e = both(k_e)
        j0i, y0i, j1i, y1i = both(k_i)
        diagonal = torch.arange(N, device=self.device)
        frequencies = len(self.k_e)

        def rule(k1, k, k1_diagonal=None, k2_diagonal=None):
            """Kress's rule for K = K1 log + K2: the matrix (B, F, N, N)."""
            matrix = self.log_weight*k1+step*k
            value = torch.zeros((B, frequencies, N), dtype=COMPLEX, device=self.device)
            if k1_diagonal is not None:
                value = value+self.kress_0*k1_diagonal+step*k2_diagonal
            matrix[:, :, diagonal, diagonal] = value
            return matrix

        quarter, over = 0.25j, 1/(4*np.pi)
        ke, ki, sp = k_e[..., 0], k_i[..., 0], speed[:, None, :]                 # (1, F, 1), (B, F, 1), (B, 1, N)
        g1, gy = k_e*j1e-k_i*j1i, k_e*y1e-k_i*y1i
        h1 = torch.complex(g1, gy)
        single = rule(-over*(j0e-j0i)*speed_j, quarter*torch.complex(j0e-j0i, y0e-y0i)*speed_j,
                      0*sp, -torch.log(ke/ki)/(2*np.pi)*sp)
        double = rule(-over*g1*a/r, quarter*h1*a/r)
        adjoint = rule(over*g1*b/r*speed_j, -quarter*h1*b/r*speed_j)
        P = a*b/r**2
        bracket_j, bracket_y = k_e**2*j0e-k_i**2*j0i-2*g1/r, k_e**2*y0e-k_i**2*y0i-2*gy/r
        jump = ke**2-ki**2
        hyper = rule(-over*(bracket_j*P+g1/r*c), quarter*(torch.complex(bracket_j, bracket_y)*P+h1/r*c),
                     -jump*sp/(8*np.pi),
                     sp*(1j*jump/8-jump/(4*np.pi)*torch.log(sp/2)-(ke**2*torch.log(ke)-ki**2*torch.log(ki))/(4*np.pi)
                         + jump*(1-2*EULER)/(8*np.pi)))
        matrix = torch.cat((torch.cat((-double, single), 3), torch.cat((-hyper, adjoint), 3)), 2)+self.eye
        with _OneThread(self.device):
            factors = torch.linalg.lu_factor(matrix)

        antennas = torch.as_tensor(antennas, dtype=COMPLEX, device=self.device)
        antennas = antennas.expand(B, -1) if antennas.ndim == 1 else antennas
        px, py = self._parts(antennas)
        wx, wy = zx[:, :, None]-px[:, None, :], zy[:, :, None]-py[:, None, :]    # node minus antenna, (B, N, A)
        rho = torch.sqrt(wx**2+wy**2)[:, None]
        j0, y0, j1, y1 = bessel((k_e*rho).contiguous())
        Bu = quarter*torch.complex(j0, y0)
        Bw = -quarter*k_e*torch.complex(j1, y1)*((nx[:, :, None]*wx+ny[:, :, None]*wy)[:, None]/rho)
        right = torch.cat((Bu, Bw), 2)
        with _OneThread(self.device):
            X = torch.linalg.lu_solve(*factors, right)
        residual = ((matrix@X[..., :1]-right[..., :1]).abs().amax((1, 2, 3))/right[..., :1].abs().amax((1, 2, 3))).nan_to_num(nan=np.inf)
        if strict and not (residual <= RESIDUAL).all():
            raise FloatingPointError(f'A solve left a residual of {residual.max().item():.1e}: the factorisation is not to be trusted.')
        out.residual = residual
        out.U, out.W, out.Bu, out.Bw = X[:, :, :N], X[:, :, N:], Bu, Bw
        out.weight, out.normal, out.ki, out.factors = step*speed, (nx, ny), ki, factors
        out.derivative = None
        if derivative:                                                           # d matrix / d k_i, from the same Bessel values
            h0 = torch.complex(j0i, y0i)
            h1i = torch.complex(j1i, y1i)
            d_single = rule(over*r*j1i*speed_j, -quarter*r*h1i*speed_j, 0*sp, -sp/(2*np.pi*ki))
            d_double = rule(-over*k_i*j0i*a, quarter*k_i*h0*a)
            d_adjoint = rule(over*k_i*j0i*b*speed_j, -quarter*k_i*h0*b*speed_j)
            d_hyper = rule(-over*(-k_i**2*r*j1i*P+k_i*j0i*c), quarter*(-k_i**2*r*h1i*P+k_i*h0*c),
                           -ki*sp/(4*np.pi), quarter*ki*sp*(1+2j/np.pi*(torch.log(ki*sp/2)+EULER)))
            out.derivative = torch.cat((torch.cat((d_double, -d_single), 3), torch.cat((d_hyper, -d_adjoint), 3)), 2)
        return out

    # --- fields and Jacobians at the antennas -----------------------------------------------------------

    @staticmethod
    def _field(s, U, W, t, r):
        """Scattered field for the columns t (sources) seen at the columns r, by Green's formula: (B, F, len(t))."""
        w = s.weight[:, None, :, None]
        return (w*(s.Bw[..., r]*U[..., t]-s.Bu[..., r]*W[..., t])).sum(2)

    def rows(self, s, t, r, jacobian=False):
        """Fields (B, F, n) for the antenna columns t -> r, and their Jacobian (B, F, n, p)."""
        field = self._field(s, s.U, s.W, t, r)
        if not jacobian:
            return field, None
        N = self.nodes
        (nx, ny), (px, py) = s.normal, self.point_parts
        moves = nx[:, :, None]*px[None]+ny[:, :, None]*py[None]                  # normal move of each outline number, (B, N, p-1)
        jump = (s.ki**2-self.k_e[None, :, None]**2)[..., None]                    # (B, F, 1, 1)
        product = s.weight[:, None, :, None]*s.U[..., t]*s.U[..., r]             # (B, F, N, n)
        shape = jump*torch.einsum('bfjn,bjm->bfnm', product, moves.to(COMPLEX))
        X = torch.cat((s.U, s.W), 2)
        with _OneThread(self.device):
            dX = torch.linalg.lu_solve(*s.factors, -(s.derivative@X))*(s.ki/2)[..., None]
        material = self._field(s, dX[:, :, :N], dX[:, :, N:], t, r)
        return field, torch.cat((shape, material[..., None]), 3)

    def table_parts(self, q, jacobian=False):
        """torch: the whole table (B, F, 72, 72) and its Jacobian (B, F, 72, 72, p) or None."""
        A = len(self.ring)
        s = self.solve(q, self.ring, derivative=jacobian)
        t, r = (v.reshape(-1) for v in torch.meshgrid(torch.arange(A, device=self.device), torch.arange(A, device=self.device),
                                                      indexing='ij'))
        field, J = self.rows(s, t, r, jacobian)
        shape = field.shape[:2]+(A, A)
        return field.reshape(shape), None if J is None else J.reshape(shape+(-1,))

    # --- numpy in, numpy out --------------------------------------------------------------------------

    def _batched(self, q):
        q = np.asarray(q, float)
        return self.tensor(q), (lambda v: v[0]) if q.ndim == 1 else (lambda v: v)

    def predict(self, q):
        """The table (F, 72, 72) of one q, or (B, F, 72, 72) of a batch."""
        q, shaped = self._batched(q)
        return shaped(self.table_parts(q)[0].cpu().numpy())

    def jacobian_table(self, q):
        """(table, J): J is (F, 72, 72, p) complex for every pair, from the one factorisation a frequency."""
        q, shaped = self._batched(q)
        table, J = self.table_parts(q, jacobian=True)
        return shaped(table.cpu().numpy()), shaped(J.cpu().numpy())

    def pair_rows(self, q, pairs, jacobian=False):
        """torch: fields (B, F, n) and Jacobian (B, F, n, p) of a pair list (n, 2) shared by the batch."""
        pairs = torch.as_tensor(np.asarray(pairs), device=self.device).reshape(-1, 2)
        own, where = torch.unique(pairs, return_inverse=True)
        return self.rows(self.solve(q, self.ring[own], derivative=jacobian), where[:, 0], where[:, 1], jacobian)

    def predict_rows(self, q, pairs):
        """Data of a pair list, (F, n) or (B, F, n): only the antennas of the pairs are solved for."""
        q, shaped = self._batched(q)
        return shaped(self.pair_rows(q, pairs)[0].cpu().numpy())

    def jacobian(self, q, pairs):
        """(F, n, p) complex, or (B, F, n, p)."""
        q, shaped = self._batched(q)
        return shaped(self.pair_rows(q, pairs, jacobian=True)[1].cpu().numpy())
