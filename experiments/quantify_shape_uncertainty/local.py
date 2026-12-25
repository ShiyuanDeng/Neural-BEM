"""The local check at a candidate: H = J^T J, whether J, H and the minimum hold, and whether S rises as H predicts (plan 01).

The one verdict here is ``minimum``: the last two conditions of a candidate, the predicted drop at both resolutions and no
descent in the small steps. No state is called trusted or not, and no weight is formed.
C = H^-1 is the covariance of q in the linear model, without damping and without a weak prior.
"""
from time import perf_counter

from . import refit as R                          # first: limits the threads

import numpy as np

from . import family as F

METRE_STEP, LOG_CHECK_STEP = 1e-6, 1e-5           # J's own permittivity column is a difference at 1e-6, so the check uses another
PROBE = 2.                                        # standard deviations of the 16 probes
SMALL, DESCENT = 0.1, -1e-6                       # standard deviations of the 16 small steps, and the drop of S that shows no minimum
NO_FINE, DROP, DESCENDS = REASONS = (             # why the first member of a group is no candidate after all
    'S or J at twice the resolution failed', 'predicted drop above 1e-6', 'a small step descends')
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


def local_check(q, family, case):
    """One JSON record of a candidate. ``q`` is the end of a refit."""
    started, q = perf_counter(), np.asarray(q, float)
    solve, solve_fine, check = _Solves(family, case), _Solves(family, case, fine=True), _Solves(family, case)
    now, fine = solve(q, jacobian=True), solve_fine(q, jacobian=True)
    if not now.solved:
        raise ValueError(f'The end of a refit has S and J: {now.problem or now.traceback}')
    if not fine.solved:
        return dict(seed=case.seed, layout=case.layout, family=list(family), count=case.count, q=q.tolist(), S=now.S, minimum=False,
                    reason=NO_FINE, traceback=fine.traceback, work=solve.work, work_fine=solve_fine.work, seconds=perf_counter()-started)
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
    reason = DROP if max(drops) > R.MINIMUM_DROP else DESCENDS if lowest is not None and lowest < DESCENT else None
    end_points = [dict(of=name, sd=sign*END_POINT, **probe(q, now.S, sign*END_POINT*(C@g/sd), END_POINT**2, check))
                  for name, g, sd in (('log area', of_area, sd_area), ('log permittivity', of_permittivity, sd_permittivity))
                  for sign in (1, -1)]
    errors = difference_errors(q, now.J, check)
    return dict(seed=case.seed, layout=case.layout, family=list(family), count=case.count, q=q.tolist(), S=now.S, S_fine=fine.S,
                area=area, permittivity=now.state.permittivity, H=H.tolist(), H_fine=H_fine.tolist(),
                H_difference=float(np.abs((H_fine-H)/np.outer(d, d)).max()), weakest=R.weakest(now.J),
                predicted_drop=drops[0], predicted_drop_fine=drops[1], small_steps=len(rises), lowest_small_step=lowest,
                minimum=reason is None, reason=reason, J_errors=errors, probes=probes, end_points=end_points,
                sd_log_area=float(sd_area), sd_log_permittivity=float(sd_permittivity),
                correlation=float(of_area@C@of_permittivity/(sd_area*sd_permittivity)),
                sd_normal_move=[float('%.5g' % v) for v in sd_move], mean_radius=float(np.sqrt(area/np.pi)),
                largest_sd_move_over_radius=float(sd_move.max()/np.sqrt(area/np.pi)),
                normal_move_rank=rank, normal_move_ratio=ratio, slowest=F.slowest(q, family),
                work=R.add(solve.work, check.work), work_fine=solve_fine.work, seconds=perf_counter()-started)
