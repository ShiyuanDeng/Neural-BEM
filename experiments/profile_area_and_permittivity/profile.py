"""Fixed-coordinate maps, reduced least squares and local interval rules."""

from dataclasses import dataclass

import numpy as np

from experiments.quantify_shape_uncertainty import family as F, refit as R

OFFSETS = (0.5, 1., 1.5, 1.96, 2.5, 3.)
CUTOFF = 3.841
MAX_STEPS = 60
MAX_TRIALS = 20
BISECTIONS = 5


def log_value(q, family, quantity):
    if quantity == 'permittivity':
        return float(q[-1])
    return float(np.log(F.state(q, family).area))


@dataclass(frozen=True)
class Constraint:
    family: tuple
    quantity: str
    target: float

    @property
    def index(self):
        return 2 if self.quantity == 'area' else F.size(self.family) - 1

    def start(self, q):
        q = np.array(q, dtype=float, copy=True)
        if self.quantity == 'area':
            factor = np.exp((self.target - log_value(q, self.family, 'area')) / 2)
            q[2:-1] *= factor
        return np.delete(q, self.index)

    def expand(self, free):
        """Full coordinate and differential of the exact constraint map."""
        keep = np.arange(len(free) + 1) != self.index
        q = np.insert(free, self.index, self.target)
        tangent = np.eye(len(q))[:, keep]
        if self.quantity == 'area':
            q[2] = 0.
            radius_squared = (np.exp(self.target) - F.state(q, self.family).area) / np.pi
            if not np.isfinite(radius_squared) or radius_squared <= 0:
                raise ValueError('area constraint has no positive radius')
            q[2] = np.sqrt(radius_squared)
            gradient = F.log_area_gradient(q, self.family)
            tangent[2] = -gradient[keep] / gradient[2]
        if not np.isfinite(q).all() or abs(log_value(q, self.family, self.quantity) - self.target) > 1e-10:
            raise ValueError('constraint could not be restored')
        return q, tangent


def local_scales(q, family, hessian):
    """Standard deviations in the declared coordinates, using a scaled inverse."""
    hessian = np.asarray(hessian)
    scale = np.sqrt(np.diag(hessian))
    scaled = hessian / np.outer(scale, scale)
    gradients = (F.log_area_gradient(q, family), np.eye(len(q))[-1])
    scales = []
    for gradient in gradients:
        g = gradient / scale
        scales.append(float(np.sqrt(g @ np.linalg.solve(scaled, g))))
    if not all(np.isfinite(sd) and sd > 0 for sd in scales):
        raise ValueError('saved Hessian has no usable local scales')
    return dict(zip(('area', 'permittivity'), scales))


def diagnostics(point, tangent):
    if point.problem or not point.solved or not np.isfinite(point.S):
        return None, None
    jacobian = point.J @ tangent
    if not np.isfinite(jacobian).all() or not np.isfinite(point.r).all():
        return None, None
    return R.predicted_drop(jacobian, point.r), R.weakest(jacobian)


def minimize(constraint, initial, evaluate, note, max_steps=MAX_STEPS):
    """Constrained descent in free coordinates. Preserve the last feasible score."""
    free = constraint.start(initial)
    drop, weakest = None, None
    damping = R.FIRST_DAMPING
    accepted = 0
    status = 'invalid'
    try:
        q, tangent = constraint.expand(free)
    except ValueError as error:
        note('invalid', str(error))
        return dict(status=status, q=None, S=None, steps=0)
    current = evaluate(q, True)
    while current.solved and np.isfinite(current.S):
        jacobian = current.J @ tangent
        drop, weakest = diagnostics(current, tangent)
        if drop is None:
            status = 'nonfinite derivative'
            break
        if weakest > R.WEAKEST and drop <= R.MINIMUM_DROP:
            status = 'converged'
            break
        if accepted == max_steps:
            status = 'step limit'
            break
        hessian = jacobian.T @ jacobian
        gradient = jacobian.T @ current.r
        status = 'stalled' if weakest > R.WEAKEST else 'rank deficient'
        refused = 0
        for _ in range(MAX_TRIALS):
            try:
                step = np.linalg.solve(hessian + damping * np.diag(np.diag(hessian)), -gradient)
                trial_free = free + step
                trial_q, trial_tangent = constraint.expand(trial_free)
            except np.linalg.LinAlgError as error:
                note('step failed', str(error))
            except ValueError as error:
                note('trial map refused', str(error))
                refused += 1
            else:
                trial = evaluate(trial_q, False)
                refused += bool(trial.problem)
                if trial.solved and np.isfinite(trial.S) and trial.S < current.S:
                    free, q, tangent = trial_free, trial_q, trial_tangent
                    current = evaluate(q, True)
                    accepted += 1
                    damping = max(R.LEAST_DAMPING, 0.3 * damping)
                    if not current.solved or not np.isfinite(current.S):
                        return dict(status='accepted derivative failed', q=q.tolist(), S=float(trial.S),
                                    steps=accepted, drop=None, weakest=None)
                    break
            damping *= 10
        else:
            if refused == MAX_TRIALS:
                status = 'feasibility edge'
            break
    else:
        status = 'invalid' if current.problem else 'solve failed'
    termination = status
    if current.solved and F.slowest(q, constraint.family) < R.CUSP:
        status = 'near-cusp edge'
    return dict(status=status, termination=termination, q=q.tolist(),
                S=float(current.S) if current.solved and np.isfinite(current.S) else None,
                steps=accepted, drop=drop, weakest=weakest)


def possible_jump(previous, current, family):
    """A conservative continuation check in the previous curve's normals."""
    before = F.state(previous, family)
    after = F.state(current, family)
    velocity = F._velocity(previous, family, F.NODES)
    normal = -1j * velocity / np.maximum(np.abs(velocity), np.finfo(float).tiny)
    displacement = np.abs((np.conj(normal) * (after.points(F.NODES) - before.points(F.NODES))).real)
    return bool(displacement.max() > 0.3 * np.sqrt(before.area / np.pi)
                or abs(current[-1] - previous[-1]) > 0.25)


def first_bracket(points):
    """Points are ordered outward, beginning at a checked centre."""
    for inner, outer in zip(points, points[1:]):
        if inner['status'] != 'converged' or outer['status'] != 'converged':
            return None
        if inner['rise'] < CUTOFF <= outer['rise']:
            return [inner, outer]
    return None


def width_bounds(negative, positive):
    """Sum the distances of the two crossings from the shared centre."""
    return [abs(negative[i]['offset']) + abs(positive[i]['offset']) for i in (0, 1)]
