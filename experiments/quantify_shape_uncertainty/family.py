"""One fixed family of outlines and its numbers q (plan 01 of quantify_shape_uncertainty, "What an answer is").

    z(t) = sum over the family's orders k of c_k e^{ikt},   c_1 real (this fixes the start point)

A family is the tuple of its orders. ``A`` has 7 outline numbers: centre, radius, ellipse part and three-lobed part; on
a circle they are the default fit's 7 normal-move harmonics. ``C`` adds c_2 and ``D`` adds c_-3, 9 outline numbers each.

q = (x0, y0, r, then the real and imaginary part of each further order, in the family's order), in metres, and last the
log permittivity. Nothing in this module runs a solve.
"""
import numpy as np
from scipy.spatial import cKDTree

from experiments.tell_missed_from_ambiguous import line_scene as S

A = (0, 1, -1, -2)
C = A+(2,)
D = A+(-3,)
FAMILIES = dict(A=A, C=C, D=D)
BAND = 3                                          # every family's outline is stored with c_-3..c_3
STORED = np.arange(-BAND, BAND+1)
NODES = 512                                       # nodes of the normal moves
FINE_NODES = 4096


def check_family(family):
    if tuple(family[:2]) != (0, 1) or len(set(family)) != len(family) or max(map(abs, family)) > BAND:
        raise ValueError(f'A family starts with the orders 0 and 1 and has distinct orders from -{BAND} to {BAND}.')
    return tuple(family)


def size(family):
    """p: the outline numbers and log permittivity."""
    return 2*len(family)


def directions(family):
    """The change of c_-3..c_3 for one metre of each outline number, (7, outline numbers)."""
    columns = []
    for order in check_family(family):
        unit = (STORED == order).astype(complex)
        columns += [unit] if order == 1 else [unit, 1j*unit]
    return np.column_stack(columns)


def state(q, family):
    q = np.asarray(q, float)
    if q.shape != (size(family),):
        raise ValueError(f'This family has {size(family)} numbers.')
    return S.State(directions(family)@q[:-1], np.exp(q[-1]))


def problem(q, family):
    """Why q is not allowed, or None: r must be positive (it fixes the start point), then E2's tests of a state."""
    return 'radius not positive' if not q[2] > 0 else S.state_problem(state(q, family))


def cut(stored, family):
    """The numbers of the stored coefficients of the family's orders; the other orders are left out.

    The start point is turned first, so that c_1 is real and positive.
    """
    band = len(stored.coefficients)//2
    if band < max(map(abs, check_family(family))):
        raise ValueError('The stored outline has fewer orders than the family.')
    c = {order: stored.coefficients[band+order] for order in family}
    turn = np.angle(c[1])
    q = [c[0].real, c[0].imag, abs(c[1])]
    for order in family[2:]:
        turned = c[order]*np.exp(-1j*order*turn)
        q += [turned.real, turned.imag]
    return np.array(q+[np.log(stored.permittivity)])


def numbers(stored, family):
    """q of a state that lies in the family: the way back from ``state``. Any other state is refused."""
    band = len(stored.coefficients)//2
    outside = [k for k in range(-band, band+1) if k not in family and stored.coefficients[band+k] != 0]
    if outside:
        raise ValueError(f'The outline has orders outside the family: {outside}.')
    return cut(stored, family)


def nearest(stored, family, rounds=40):
    """(q, gap): the family outline nearest to the stored one, and the largest gap from a stored point to it in metres.

    Closest points, then least squares over the family's coefficients, repeated. 512 stored points, weighted by arc
    length, against 4096 points of the family outline.
    """
    own, band = np.array(sorted(check_family(family))), len(stored.coefficients)//2
    orders, t = np.arange(-band, band+1), 2*np.pi*np.arange(NODES)/NODES
    waves = np.exp(1j*np.outer(t, orders))
    z, weight = waves@stored.coefficients, np.sqrt(np.abs(waves@(1j*orders*stored.coefficients)))
    table = np.exp(1j*np.outer(2*np.pi*np.arange(FINE_NODES)/FINE_NODES, own))

    def closest(a):
        points = table@a
        return cKDTree(np.column_stack((points.real, points.imag))).query(np.column_stack((z.real, z.imag)))

    a = stored.coefficients[band+own]
    for _ in range(rounds):
        at = closest(a)[1]
        a = np.linalg.lstsq(weight[:, None]*table[at], weight*z, rcond=None)[0]
    full = np.zeros(2*BAND+1, complex)
    full[BAND+own] = a
    return cut(S.State(full, stored.permittivity), family), float(closest(a)[0].max())


def _velocity(q, family, nodes):
    t = 2*np.pi*np.arange(nodes)/nodes
    return np.exp(1j*np.outer(t, STORED))@(1j*STORED*state(q, family).coefficients)


def slowest(q, family):
    """The smallest speed of the outline's point over its mean speed: near 0 at a cusp."""
    speed = np.abs(_velocity(q, family, FINE_NODES))
    return float(speed.min()/speed.mean())


def normal_moves(q, family):
    """(moves, rank, ratio): the outward normal move at 512 nodes for one metre of each outline number, (512, numbers).

    ``rank`` counts the independent ones; ``ratio`` is the smallest over the largest singular value, measured along the
    arc length. A ratio near 0 means that some change of the numbers only slides points along the outline.
    """
    velocity = _velocity(q, family, NODES)
    speed = np.maximum(np.abs(velocity), np.finfo(float).tiny)
    normal = -1j*velocity/speed
    t = 2*np.pi*np.arange(NODES)/NODES
    moves = (np.conj(normal)[:, None]*(np.exp(1j*np.outer(t, STORED))@directions(family))).real
    along = np.sqrt(speed/speed.sum())[:, None]*moves
    values = np.linalg.svd(along, compute_uv=False)
    return moves, int(np.linalg.matrix_rank(along)), float(values[-1]/values[0])


def log_area_gradient(q, family):
    """The exact gradient of log area in q. The area is pi times the sum of k |c_k|^2; permittivity plays no part."""
    now = state(q, family)
    area_gradient = 2*np.pi*(np.conj(STORED*now.coefficients)@directions(family)).real
    return np.append(area_gradient/now.area, 0.)
