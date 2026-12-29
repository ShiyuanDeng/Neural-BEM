"""Reviewer's look at the one timed wider fit and at the acceptance rule (reviewer-fable, 29 December 2026).

Forward evaluations and one local step problem at saved states. No fit and no accepted step. Seconds on one thread. From the root in EMNerf:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/16_draw_all_six_shapes/review_plan_check_rule.py

1. At the end of the timed fit (peanut, draw 2, three pairs): why could the settle check not be computed? It rebuilds the
   local step problem of ``checked_fit.step`` at zero damping, reports what SLSQP returned, and solves the same convex
   problem by a method that cannot fail (least distance by non-negative least squares, Lawson and Hanson).
2. Cross readings at the same sites, which no paired fit used (activity 15, arm B): mean square error of the saved
   ten-number fits of all six shapes, and of the timed wider fit.
"""
import json, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize, nnls
from scipy.stats import chi2
from experiments.choose_next_pair import cross_pair as X, fitter, replay_wider_a as W, scene as S, table as T
from experiments.quantify_shape_uncertainty import family as F

t0 = time.time()
model = W.wider_model()
OUT = Path('results/active_sensing/2026-12-29_ordered_readings')
run = json.loads((OUT/'state.json').read_text())
REF = Path(run['reference'])
rowA = lambda s, r, n: json.loads((REF/'fits'/f'{s}_{r}_{n}_A.json').read_text())
rowB = lambda s, r, n: json.loads((OUT/'fits'/f'{s}_{r}_{n}_B.json').read_text())


def local(q, values):
    """The scaled step problem of checked_fit.step at zero damping: minimise x.M.x/2 + l.x with C x + b >= 0."""
    _, _, g, H = values
    scale = np.sqrt(np.diag(H)).clip(min=1.e-15)
    matrix = H/scale[:, None]/scale[None, :] + fitter.CUT*np.eye(len(q))
    slack, derivative = model.speed_limits(q)
    eye = np.eye(len(q))
    changes = np.vstack((derivative, eye[-1], eye[2]))/scale
    room = np.r_[slack, q[-1]-fitter.LOW-fitter.INSIDE, q[2]]
    norm = np.linalg.norm(changes, axis=1)
    return matrix, g/scale, changes/norm[:, None], room.clip(min=0)/norm, slack, scale


def least_distance(matrix, linear, changes, room):
    """Exact minimiser of the convex step problem (Lawson and Hanson, least distance programming)."""
    L = np.linalg.cholesky(matrix)
    shift = np.linalg.solve(L, linear)                        # y = L^T x + shift
    G = np.linalg.solve(L, changes.T).T                       # C x = G (y - shift)
    h = G@shift-room                                          # G y >= h
    E = np.vstack((G.T, h))
    u, _ = nnls(E, np.r_[np.zeros(len(linear)), 1.], maxiter=20000)
    r = E@u-np.r_[np.zeros(len(linear)), 1.]
    if abs(r[-1]) < 1.e-14:
        return None
    return np.linalg.solve(L.T, -r[:-1]/r[-1]-shift)


timed = json.loads(Path('results/active_sensing/2026-12-29_time_one_wider_a/fits/peanut_2_3_A.json').read_text())['fit']
row = rowA('peanut', 2, 3)
pairs, data = S.AnglePairs(row['pairs']), X.readings(row)
q = np.array(timed['q'])
print(f"Timed wider fit: M {timed['M']:.2f}, penalty {timed['penalty']:.2f}, stop '{timed['stop']}', steps {timed['steps']}, trials {timed['trials']}, "
      f"local failures {timed['local_failures']}, predicted drop saved as {timed['predicted_drop']}")
for fine in (False, True):
    values = model.evaluate(q, pairs, data, T.ETA, fine=fine)
    matrix, linear, changes, room, slack, scale = local(q, values)
    pace = np.abs(model.model(len(q)).check_speeds.numpy()@q[:-1])
    free = np.linalg.solve(matrix, -linear)
    result = minimize(lambda x: (.5*x@matrix@x+linear@x, matrix@x+linear), np.zeros_like(q), method='SLSQP', jac=True,
                      constraints=dict(type='ineq', fun=lambda x: changes@x+room, jac=lambda x: changes),
                      options=dict(ftol=1.e-12, maxiter=100))
    exact = least_distance(matrix, linear, changes, room)
    drop = lambda x: float(max(0., -(2*linear@x+x@matrix@x)))
    print(f"  {'96' if fine else '48'} nodes: M {values[0]:.3f}, cost {values[1]:.3f}; slowest point {pace.min()/pace.mean():.5f} of the mean (floor 0.1), "
          f"speed limits within 1e-9 of the floor {int((slack < 1e-9*pace.mean()).sum())} of {len(slack)}, least slack {slack.min():.2e}")
    print(f"     step problem: condition {np.linalg.cond(matrix):.1e}; drop without the limits {drop(free):.3e}, that step keeps the limits {bool((changes@free+room >= 0).all())}")
    print(f"     SLSQP: success {result.success}, status {result.status} ({result.message}), iterations {result.nit}, worst limit {np.min(changes@result.x+room):.1e}, "
          f"drop of its point {drop(result.x):.3e}")
    print(f"     exact solve of the same problem: drop {drop(exact):.3e} (settled means at most 1e-6), worst limit {np.min(changes@exact+room):.1e}, "
          f"largest move {1000*np.abs(exact/scale)[:-1].max():.4f} mm")

print('\nCross readings never used by a paired fit: mean square error in noise units (a perfect prediction gives about 1)')
error = lambda value, seen: float(np.mean((S.rows(value-seen)/T.ETA)**2))
for s in run['shapes']:
    parts = []
    for n in (3, 6):
        for r in run['draws']:
            cross = rowB(s, r, n)
            unused = [i for i, (a, b) in enumerate(cross['slots']) if a != b]
            links, seen = S.AnglePairs(cross['pairs'], repeated=True), X.readings(cross)[:, unused]
            fit = rowA(s, r, n)['fit']
            parts.append(f"{n} pairs draw {r}: {error(model.fields(np.array(fit['q']), links, fine=True)[0][:, unused], seen):.2f}"
                         f" (own M {fit['M']:.0f} of limit {chi2.ppf(.95, fit['N']):.0f})")
    print(f"  saved ten-number fit, {s}: " + '; '.join(parts))
cross = rowB('peanut', 2, 3)
unused = [i for i, (a, b) in enumerate(cross['slots']) if a != b]
links, seen = S.AnglePairs(cross['pairs'], repeated=True), X.readings(cross)[:, unused]
print(f"  timed wider fit, peanut draw 2, three pairs: {error(model.fields(q, links, fine=True)[0][:, unused], seen):.2f} on {2*seen.size} values "
      f"(its own M 15.2 of limit 43.8; saved ten-number fit 13.8; nearest wider outline 1.24)")
print('seconds', round(time.time()-t0, 1))
