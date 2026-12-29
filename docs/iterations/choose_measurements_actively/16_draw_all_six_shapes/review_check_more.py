"""Second part of the reviewer's check of the wider paired replay (reviewer-fable, 29 December 2026).

Forward evaluations, linear algebra and two single fits on saved rows, one thread, under a minute. Truth for diagnosis only.

A. The line for the unused readings when the answer carries its own noise: at each six-pair answer the local linear
   model gives the spread of the unused score for a right answer fitted to noisy paired readings.
B. What all 36 saved links at the same six sites would fix (arm B of activity 15), against the six paired ones.
C. Why every move was refused on C shape, draw 2, three pairs.
D. Two single fits of the wider family on all 36 saved links: star and C shape, draw 2, six pairs.
"""
import json, time
from pathlib import Path
import numpy as np
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as B
from experiments.choose_next_pair import fitter, model as MODEL, replay_wider_a as W, scene as S, score, table as T
from experiments.choose_next_pair.replay_fits import readings

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-29_replay_wider_a')
meta = read(B.ROOT/W.SOURCE)
REF = Path(meta['reference'])
name = lambda k: f'{k[0]}_{k[1]}_{k[2]}'
sc = lambda k: json.loads((OUT/'scores'/f'{name(k)}_A.json').read_text())
ft = lambda k: json.loads((OUT/'fits'/f'{name(k)}_A.json').read_text())
row = lambda k: json.loads((REF/'fits'/f'{name(k)}_A.json').read_text())
rowB = lambda k: json.loads((B.ROOT/W.SOURCE.parent/'fits'/f'{name(k)}_B.json').read_text())
model = W.wider_model()
truth = lambda s: S.State(curve_from(read(B.INPUTS/'inputs'/s/'truth.json')).coefficients*S.LENGTH, 16.)
area = lambda q, s: 100*score.errors(model.state(np.asarray(q)), truth(s))['area_error']
cross_of = lambda k: W.unused(row(k), B.ROOT/W.SOURCE.parent/'fits'/f'{name(k)}_B.json')
rng = np.random.default_rng(16)


def local(q, k):
    q = np.asarray(q, float)
    u = np.r_[np.full(len(q)-1, 1.e-3), .01]
    stack = lambda j: np.concatenate((j.real, j.imag), axis=0).reshape(-1, len(q))/T.ETA
    A = stack(model.fields(q, S.AnglePairs(row(k)['pairs']), jacobian=True)[1])*u
    Ac = stack(model.fields(q, cross_of(k)[0], jacobian=True)[1])*u
    lam = np.zeros(len(q))
    if len(q) == 28:
        lam[S.NUMBERS-1:-1] = (u[S.NUMBERS-1:-1]/model.SCALES)**2
    return A, Ac, lam


def unused_line(q, k, draws=20000):
    """Mean and 95% point of the unused score of a right answer that was fitted to noisy paired readings."""
    A, Ac, lam = local(q, k)
    G = Ac@np.linalg.solve(A.T@A+np.diag(lam), A.T)
    r = rng.standard_normal((draws, len(Ac)))-rng.standard_normal((draws, len(A)))@G.T
    value = (r**2).mean(1)
    return float(value.mean()), float(np.quantile(value, .95))


def scatter(q, k):
    """Root mean square move of the outline in mm from noise alone, paired readings against all links, and numbers fixed."""
    q = np.asarray(q, float)
    A, Ac, lam = local(q, k)
    mm = model.model(len(q))
    v = mm.check_speeds.numpy()@q[:-1]
    D = (np.conj(-1j*v/np.abs(v))[:, None]*mm.check_points.numpy()).real        # mm of normal move per mm of each number
    w = np.abs(v)/np.abs(v).sum()
    out = []
    for rows in (A, np.vstack((A, Ac))):
        H = rows.T@rows
        C = np.linalg.inv(H+np.diag(lam))
        cov = (C@H@C)[:-1, :-1]
        var = np.einsum('ti,ij,tj->t', D, cov, D)
        out += [float(np.sqrt(w@var)), float(np.sqrt(var.max())), float(np.trace(C@H))]
    return out


print('A. The unused score at six pairs against the line for an answer that carries its own noise (plain line 1.138)')
cases = [(s, r, 6) for s in ('peanut', 'c_shape', 'asymmetric', 'circle', 'kite') for r in W.DRAWS]
for k in cases:
    w = sc(k)
    if k[0] in ('circle', 'kite'):
        m10, l10 = unused_line(row(k)['fit']['q'], k)
        m28, l28 = unused_line(ft(k)['fit']['q'], k)
        print(f"  {k[0]} draw {k[1]}: ten numbers scored {w['saved']['cross_mse']:.2f}, expected {m10:.2f}, 95% line {l10:.2f}; "
              f"28 numbers scored {w['wider']['cross_mse']:.2f}, expected {m28:.2f}, 95% line {l28:.2f}")
    else:
        m, l = unused_line(ft(k)['fit']['q'], k)
        print(f"  {k[0]} draw {k[1]}: wider answer scored {w['wider']['cross_mse']:.2f} ({'passes' if w['wider']['passes'] else 'fails'} its own check), "
              f"expected {m:.2f}, 95% line {l:.2f}, inside {w['wider']['cross_mse'] <= l}; right outline scored {w['right']['cross_mse']:.2f}")

print('\nB. Outline move from noise alone at the wider six-pair answers: six paired links against all 36 saved links')
for k in [(s, r, 6) for s in ('peanut', 'c_shape', 'asymmetric') for r in W.DRAWS]:
    a = scatter(ft(k)['fit']['q'], k)
    print(f"  {k[0]} draw {k[1]} (area error {100*sc(k)['wider']['area']:.2f}%): paired: typical {a[0]:.2f} mm, worst place {a[1]:.2f} mm, numbers fixed {a[2]:.1f} of 28; "
          f"all links: typical {a[3]:.2f} mm, worst place {a[4]:.2f} mm, numbers fixed {a[5]:.1f}")
for s in ('star',):
    k = (s, 2, 6)
    a = scatter(sc(k)['right_q'], k)
    print(f"  {s} draw 2, at the right outline: paired: typical {a[0]:.2f} mm, worst place {a[1]:.2f} mm, numbers fixed {a[2]:.1f}; all links: typical {a[3]:.2f} mm, worst {a[4]:.2f} mm, fixed {a[5]:.1f}")

print('\nC. C shape, draw 2, three pairs: why each trial is refused')
k = ('c_shape', 2, 3)
r = row(k)
f = r['fit']
print(f"  saved answer: permittivity {np.exp(f['q'][-1]):.4f} (least allowed {S.MIN_PERMITTIVITY}), held at the limit {f.get('at_limit')}, stationary {f['stationary']}, stop '{f['stop']}', "
      f"before its continuation: {'yes, ' + r['before_continuation']['stop'] if 'before_continuation' in r else 'none'}")
q = model.extend(np.asarray(f['q']))
pairs, data = S.AnglePairs(r['pairs']), readings(r)
values = model.evaluate(q, pairs, data, T.ETA)
mm = model.model(len(q))
for damping in (1e-3, 1e3, 1e9):
    move, drop = model.step(q, values, damping)
    trial = q+move
    trial[-1] = max(trial[-1], fitter.LOW+fitter.INSIDE)
    t = mm.tensor(trial)
    z, dz, eps = (x.numpy()[0] if hasattr(x, 'numpy') else x for x in mm.outline(t))
    pace = np.abs(mm.check_speeds.numpy()@trial[:-1])
    pts = mm.check_points.numpy()@trial[:-1]
    tests = dict(radius=trial[2] > 0, permittivity=float(np.exp(trial[-1])) >= S.MIN_PERMITTIVITY, turning=float((z.real*dz.imag-z.imag*dz.real).sum()) > 0,
                 reach=np.abs(pts).max() <= S.REACH and np.abs(z).max() <= S.REACH, speed=pace.min() >= MODEL.CUSP*pace.mean())
    print(f"  damping {damping:g}: largest move {1000*np.abs(move[:-1]).max():.3g} mm, material move {move[-1]:.3g}; fit's own check allows it {bool(mm.allowed(t).item())}; "
          f"single tests {tests}; permittivity of the trial {np.exp(trial[-1]):.6f}; reason given by the fit: {model.problem(trial)}")
start = mm.tensor(q)
pts = mm.check_points.numpy()@q[:-1]
print(f"  the start itself: allowed {bool(mm.allowed(start).item())}, permittivity {np.exp(q[-1]):.9f}, exp(lower limit + margin) {np.exp(fitter.LOW+fitter.INSIDE):.9f}")

print('\nD. Two single fits of the wider family on all 36 saved links (six sites), start as in the run')
for k in (('star', 2, 6), ('c_shape', 2, 6)):
    cross = rowB(k)
    links, data = S.AnglePairs(cross['pairs'], repeated=True), readings(cross)
    q0 = model.extend(np.asarray(row(k)['fit']['q']))
    first = model.evaluate(q0, links, data, T.ETA)
    out = model.continue_fit(dict(valid=True, M=first[0], q=q0.tolist(), stationary=False, at_limit=False), links, data, T.ETA)
    qe = np.asarray(out['q'])
    pace = np.abs(model.model(28).check_speeds.numpy()@qe[:-1])
    right = np.asarray(sc(k)['right_q'])
    ref = model.evaluate(right, links, data, T.ETA)
    print(f"  {k[0]} draw 2: {out['N']} values, limit {fitter.LINES['p95'](out['N']):.0f}; start misfit {first[0]:.0f}; end misfit {out['M']:.0f} at 48 nodes, {out['M_fine']:.0f} at 96, penalty {out['penalty']:.1f}, "
          f"area {area(qe, k[0]):.2f}% (paired wider answer {100*sc(k)['wider']['area']:.2f}%), slowest point {pace.min()/pace.mean():.3f}, steps {out['steps']}, trials {out['trials']}, refused {out['refused']}, "
          f"stop '{out['stop']}', {out['seconds']:.1f} s; right outline on these links: misfit {ref[0]:.0f}, cost {ref[1]:.0f}")
print('seconds', round(time.time()-t0, 1))
