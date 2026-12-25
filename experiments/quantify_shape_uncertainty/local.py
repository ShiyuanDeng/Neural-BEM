"""The local check at a candidate: H = J^T J, whether J, H and the minimum hold, and whether S rises as H predicts (plan 01).

The one verdict here is ``minimum``. It needs, at both resolutions: S and J finite, no zero column of J, the weakest singular
value of J with unit columns above 1e-4 and a predicted drop of at most 1e-6; and no descent in the small steps. Each
failure has its own reason, a known numerical failure at the centre included; any other error is raised. No state is called trusted or not, and no weight is formed.
C = H^-1 is the covariance of q in the linear model, without damping and without a weak prior.
"""
from time import perf_counter

from . import refit as R                          # first: limits the threads

import numpy as np

from . import family as F

METRE_STEP, LOG_CHECK_STEP = 1e-6, 1e-5           # J's own permittivity column is a difference at 1e-6, so the check uses another
PROBE = 2.                                        # standard deviations of the 16 probes
SMALL, DESCENT = 0.1, -1e-6                       # standard deviations of the 16 small steps, and the drop of S that shows no minimum
AT = dict(fit="the fit's resolution", fine='twice the resolution')
CENTRE = (                                        # why the first member of a group is no candidate after all: at the centre,
    'S or J failed', 'S or J is not finite', 'a column of J is zero', 'weakest singular value at or below 1e-4',
    'predicted drop above 1e-6')                  # each at one of the two resolutions,
NOT_SOLVED, NOT_FINITE, ZERO_COLUMN, WEAK, DROP = CENTRE
DESCENDS = 'a small step descends'                # or around it
END_POINT = 1.96                                  # and of the four at the ends of the 95% ranges


def covariance(H):
    """H^-1, through H with unit diagonal: metres and log permittivity differ in size."""
    d = np.sqrt(np.diag(H))
    return np.linalg.inv(H/np.outer(d, d))/np.outer(d, d)


def axes(H):
    """The principal axes of H with unit diagonal, one a column, each one standard deviation long: u^T H u = 1."""
    d = np.sqrt(np.diag(H))
    values, vectors = np.linalg.eigh(H/np.outer(d, d))
    return vectors/d[:, None]/np.sqrt(values)


class _Solves:
    """``evaluate`` at one resolution, with the work added up."""

    def __init__(self, family, case, fine=False):
        self.family, self.case, self.fine, self.works = family, case, fine, []
        self.context = R.X.physics(R.X.DEFAULT, fine=fine)

    def __call__(self, q, jacobian=False):
        point = R.evaluate(q, self.family, self.case, self.fine, jacobian, self.context)
        self.works.append(point.work)
        return point

    @property
    def work(self):
        return R.add(R.NO_WORK, *self.works)


def difference_errors(q, J, solve):
    """The relative difference of each column of J from a central difference of the residual; None where it has none."""
    errors = []
    for k in range(len(q)):
        step = np.zeros(len(q))
        step[k] = LOG_CHECK_STEP if k == len(q)-1 else METRE_STEP
        up, down = solve(q+step), solve(q-step)
        errors.append(float(np.linalg.norm((up.r-down.r)/(2*step[k])-J[:, k])/np.linalg.norm(J[:, k]))
                      if up.solved and down.solved else None)
    return errors


def probe(q, S, move, predicted, solve):
    """S at q + move: its rise over the predicted one, or why there is none."""
    point = solve(q+move)
    return dict(allowed=point.problem is None, problem=point.problem or ('solve failed' if not point.solved else None),
                rise_over_predicted=(point.S-S)/predicted if point.solved else None, area=point.state.area,
                permittivity=point.state.permittivity)


def centre_problem(point):
    """Why S and J at one resolution do not show a minimum: one of ``CENTRE``, or None."""
    if not point.solved:
        return NOT_SOLVED
    if not (np.isfinite(point.S) and np.isfinite(point.r).all() and np.isfinite(point.J).all()):
        return NOT_FINITE
    if not np.linalg.norm(point.J, axis=0).all():
        return ZERO_COLUMN
    if not R.weakest(point.J) > R.WEAKEST:
        return WEAK
    return DROP if not R.predicted_drop(point.J, point.r) <= R.MINIMUM_DROP else None


def local_check(q, family, case):
    """One JSON record of a candidate. ``q`` is the end of a refit."""
    started, q = perf_counter(), np.asarray(q, float)
    solve, solve_fine, check = _Solves(family, case), _Solves(family, case, fine=True), _Solves(family, case)
    now = solve(q, jacobian=True)
    if now.problem is not None:
        raise ValueError(f'The end of a refit is an allowed state: {now.problem}')
    fine = solve_fine(q, jacobian=True)
    problems = {name: centre_problem(point) for name, point in (('fit', now), ('fine', fine))}
    reason = next((f'{problem} at {AT[name]}' for name, problem in problems.items() if problem), None)
    if set(problems.values()) & {NOT_SOLVED, NOT_FINITE, ZERO_COLUMN, WEAK}:              # H has no inverse to go on with
        number = lambda point: point.S if point.solved and np.isfinite(point.S) else None
        return dict(seed=case.seed, layout=case.layout, family=list(family), count=case.count, q=q.tolist(), S=number(now), S_fine=number(fine),
                    minimum=False, reason=reason, traceback=now.traceback or fine.traceback, work=solve.work, work_fine=solve_fine.work,
                    seconds=perf_counter()-started)
    H, H_fine, area = now.J.T@now.J, fine.J.T@fine.J, now.state.area
    C, d = covariance(H), np.sqrt(np.diag(H))
    of_area, of_permittivity = F.log_area_gradient(q, family), np.eye(len(q))[-1]
    sd_area, sd_permittivity = np.sqrt(of_area@C@of_area), np.sqrt(C[-1, -1])
    moves, rank, ratio = F.normal_moves(q, family)
    sd_move = np.sqrt(np.einsum('ij,jk,ik->i', moves, C[:-1, :-1], moves))
    along = lambda size: [dict(axis=k, sd=sign*size, **probe(q, now.S, sign*size*u, size**2, check))
                          for k, u in enumerate(axes(H).T) for sign in (1, -1)]
    probes, small = along(PROBE), along(SMALL)
    rises = [p['rise_over_predicted']*SMALL**2 for p in small if p['rise_over_predicted'] is not None]
    drops, lowest = (R.predicted_drop(now.J, now.r), R.predicted_drop(fine.J, fine.r)), min(rises, default=None)
    reason = reason or (DESCENDS if lowest is not None and lowest < DESCENT else None)
    end_points = [dict(of=name, sd=sign*END_POINT, **probe(q, now.S, sign*END_POINT*(C@g/sd), END_POINT**2, check))
                  for name, g, sd in (('log area', of_area, sd_area), ('log permittivity', of_permittivity, sd_permittivity))
                  for sign in (1, -1)]
    errors = difference_errors(q, now.J, check)
    return dict(seed=case.seed, layout=case.layout, family=list(family), count=case.count, q=q.tolist(), S=now.S, S_fine=fine.S,
                area=area, permittivity=now.state.permittivity, H=H.tolist(), H_fine=H_fine.tolist(),
                H_difference=float(np.abs((H_fine-H)/np.outer(d, d)).max()), weakest=R.weakest(now.J), weakest_fine=R.weakest(fine.J),
                predicted_drop=drops[0], predicted_drop_fine=drops[1], small_steps=len(rises), lowest_small_step=lowest,
                minimum=reason is None, reason=reason, J_errors=errors, probes=probes, end_points=end_points,
                sd_log_area=float(sd_area), sd_log_permittivity=float(sd_permittivity),
                correlation=float(of_area@C@of_permittivity/(sd_area*sd_permittivity)),
                sd_normal_move=[float('%.5g' % v) for v in sd_move], mean_radius=float(np.sqrt(area/np.pi)),
                largest_sd_move_over_radius=float(sd_move.max()/np.sqrt(area/np.pi)),
                normal_move_rank=rank, normal_move_ratio=ratio, slowest=F.slowest(q, family),
                work=R.add(solve.work, check.work), work_fine=solve_fine.work, seconds=perf_counter()-started)
