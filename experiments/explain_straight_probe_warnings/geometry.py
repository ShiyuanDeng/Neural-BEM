"""Geometric predictions from a stored outline and information matrix alone."""
from dataclasses import dataclass

import numpy as np

from experiments.quantify_shape_uncertainty import family as F, local

TAU = 2*np.pi
ANGLES = TAU*np.arange(F.NODES)/F.NODES
WAVES = np.exp(1j*np.outer(ANGLES, F.STORED))


@dataclass
class Displacement:
    first: np.ndarray            # original normal motion in metres
    second: np.ndarray           # signed second-order term in metres
    shift: np.ndarray            # first-order change in angle
    radius_step: np.ndarray      # even increment for the area calculation
    shape_step: np.ndarray       # even increment for all normal motions
    metrics: dict


def length2(H, step):
    return float(step@H@step)


class Curve:
    """All node quantities refer to the unperturbed fitted curve."""
    def __init__(self, q, family):
        self.q = np.array(q)
        self.family = tuple(family)
        self.state = F.state(self.q, family)
        self.coefficients = self.state.coefficients
        self.points = WAVES@self.coefficients
        velocity = WAVES@(1j*F.STORED*self.coefficients)
        self.speed = abs(velocity)
        if self.speed.min() <= 0:
            raise ValueError("Zero speed")
        self.weight = self.speed/self.speed.sum()
        self.tangent = velocity/self.speed
        self.normal = -1j*self.tangent
        self.acceleration = self.outward(WAVES@(-F.STORED**2*self.coefficients))
        self.basis = F.directions(family)
        self.moves = WAVES@self.basis
        self.derivatives = WAVES@(1j*F.STORED[:, None]*self.basis)
        self.B = (self.normal.conj()[:, None]*self.moves).real
        root = np.sqrt(self.weight)
        self.project = np.linalg.pinv(root[:, None]*self.B)*root[None, :]

    def outward(self, v):
        return (self.normal.conj()*v).real

    def along(self, v):
        return (self.tangent.conj()*v).real

    def rms(self, values):
        return float(np.sqrt(self.weight@abs(values)**2))

    def expand(self, delta):
        v = self.moves@delta[:-1]
        dv = self.derivatives@delta[:-1]
        first, slide = self.outward(v), self.along(v)
        shift = -slide/self.speed
        second = shift*self.outward(dv) + .5*shift**2*self.acceleration
        step = np.append(self.project@second, 0.)
        remainder = self.rms(second-self.B@step[:-1])
        # Area is quadratic in Cartesian Fourier coefficients. The part
        # even in delta is known exactly. Use the derivative in radius.
        quadratic = np.pi*np.sum(F.STORED*abs(self.basis@delta[:-1])**2)
        radius = np.zeros_like(self.q, dtype=float)
        radius[2] = quadratic/(2*np.pi*self.q[2])
        magnitude = self.rms(v)
        metrics = dict(slide_mm=1000*self.rms(slide), normal_mm=1000*self.rms(first),
                       slide_share=(self.rms(slide)/magnitude)**2 if magnitude else None,
                       area_even_mm2=1e6*quadratic, second_mm=1000*self.rms(second),
                       remaining_mm=1000*remainder)
        return Displacement(first, second, shift, radius, step, metrics)

    def normal_graph(self, step, shift):
        """Intersect the moved outline locally with the original normals."""
        coeff = self.coefficients+self.basis@step[:-1]
        t = ANGLES+shift
        series = np.column_stack([coeff, 1j*F.STORED*coeff])
        for k in range(9):
            z, v = (np.exp(1j*np.outer(t, F.STORED))@series).T
            gap, slope = self.along(z-self.points), self.along(v)
            if not np.all(slope > 0):
                return None
            if abs(gap).max() < 1e-11:
                increments = np.diff(np.r_[t, t[0]+TAU])
                if np.all(increments > 0):
                    return self.outward(z-self.points)
                return None
            if k < 8:
                t -= gap/slope
        return None


def align(q, family, delta, pair):
    """Use saved coordinates to determine the eigensolver's original sign."""
    for direction in (delta, -delta):
        points = [F.state(q+s*direction, family) for s in (1, -1)]
        if all(np.isclose(p.area, row["area"], rtol=1e-10, atol=1e-14)
               and np.isclose(p.permittivity, row["permittivity"], rtol=1e-10, atol=1e-13)
               for p, row in zip(points, pair)):
            return direction
    raise ValueError("Cannot reproduce archived probe")


def directions(check):
    q = np.array(check["q"])
    H = np.array(check["H"])
    family = tuple(check["family"])
    cov = local.covariance(H)
    vecs = list(local.axes(H).T)
    quantities = {"log area": F.log_area_gradient(q, family),
                  "log permittivity": np.eye(len(q))[-1]}
    for k, vec in enumerate(vecs):
        pair = [p for p in check["probes"] if p["axis"] == k]
        yield str(k), *paired_step(q, family, H, vec, local.PROBE, pair)
    for name, gradient in quantities.items():
        vec = cov@gradient/np.sqrt(gradient@cov@gradient)
        pair = [p for p in check["end_points"] if p["of"] == name]
        yield name, *paired_step(q, family, H, vec, local.END_POINT, pair)


def paired_step(q, family, H, vec, size, pair):
    if [p["sd"] for p in pair] != [size, -size]:
        raise ValueError("Expected a positive and negative step")
    delta = align(q, family, size*vec, pair)
    if not np.isclose(length2(H, delta), size**2, rtol=1e-7):
        raise ValueError("Incorrect linearized rise")
    return delta, pair, size**2
