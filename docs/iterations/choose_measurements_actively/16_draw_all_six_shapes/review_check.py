"""Reviewer's check of the wider paired replay (reviewer-fable, 29 December 2026).

Part 1 recounts the report from the saved records and recomputes every wider answer's numbers from its saved state.
Parts 2 to 4 are diagnosis: forward evaluations, and single fits on a few saved rows, one at a time on one thread.
The truth enters scoring and diagnosis only. Under a minute. From the root in EMNerf:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/16_draw_all_six_shapes/review_check.py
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
keys = [(s, r, n) for s in W.SHAPES for r in W.DRAWS for n in W.COUNTS]
sc = {k: json.loads((OUT/'scores'/f'{k[0]}_{k[1]}_{k[2]}_A.json').read_text()) for k in keys}
ft = {k: json.loads((OUT/'fits'/f'{k[0]}_{k[1]}_{k[2]}_A.json').read_text()) for k in keys}
row = lambda k: json.loads((REF/'fits'/f'{k[0]}_{k[1]}_{k[2]}_A.json').read_text())
model = W.wider_model()
truths = {s: S.State(curve_from(read(B.INPUTS/'inputs'/s/'truth.json')).coefficients*S.LENGTH, 16.) for s in W.SHAPES}
cross_of = lambda k: W.unused(row(k), B.ROOT/W.SOURCE.parent/'fits'/f'{k[0]}_{k[1]}_{k[2]}_B.json')
area = lambda q, s: 100*score.errors(model.state(np.asarray(q)), truths[s])['area_error']
other = W.SHAPES[2:]


def cross_mse(q, k, m=None):
    links, seen = cross_of(k)
    return float(np.mean((S.rows((m or model).fields(np.asarray(q), links, fine=True)[0]-seen)/T.ETA)**2))


def slowest(q):
    pace = np.abs(model.model(len(q)).check_speeds.numpy()@np.asarray(q)[:-1])
    return pace.min()/pace.mean()


print('PART 1. Recount from the saved records')
chosen = lambda k, rule: sc[k][ft[k]['choices'][rule]]
for s in other:
    a = {m: np.mean([100*(sc[s, r, 6]['saved'] if m == 'saved' else chosen((s, r, 6), m))['area'] for r in W.DRAWS]) for m in ('saved', 'cost', 'settled')}
    cr = [chosen((s, r, 6), 'cost')['cross_mse'] for r in W.DRAWS]
    print(f"  {s} at six pairs: saved {a['saved']:.2f}%, cost rule {a['cost']:.2f}% (halved {a['cost'] <= a['saved']/2}), old rule {a['settled']:.2f}% "
          f"(halved {a['settled'] <= a['saved']/2}); unused readings {cr[0]:.3f} / {cr[1]:.3f}, limit {sc[s, 2, 6]['right']['cross_line']:.3f}, "
          f"recovered {all(c <= 1.138 for c in cr)}; right outline {sc[s, 2, 6]['right']['cross_mse']:.3f} / {sc[s, 3, 6]['right']['cross_mse']:.3f}")
problem = [k for k in keys if k[0] in other]
outcome = lambda x: 'fails' if not x['passes'] else ('passes, settled' if x['stationary'] else 'passes, not settled')
print('  cost rule adopted', sum(ft[k]['choices']['cost'] == 'wider' for k in problem), 'of', len(problem), '; old rule', sum(ft[k]['choices']['settled'] == 'wider' for k in problem))
for rule in ('cost', 'settled'):
    counts = {}
    for k in problem:
        counts[outcome(chosen(k, rule))] = counts.get(outcome(chosen(k, rule)), 0)+1
    print(f"  outcomes under the {rule} rule:", counts)
fails = [k for k in problem if not sc[k]['wider']['passes']]
print(f"  wider answers failing the data check: {len(fails)}, by shape { {s: sum(k[0] == s for k in fails) for s in other} }; of these cost above the right outline "
      f"at both resolutions {sum(sc[k]['wider']['above_right'] and sc[k]['wider']['above_right_fine'] for k in fails)}; "
      f"of the other {48-len(fails)} wider answers, above at either {sum(sc[k]['wider']['above_right'] or sc[k]['wider']['above_right_fine'] for k in keys if k not in fails)}")
easy = [k for k in keys if k[0] in W.SHAPES[:2]]
print(f"  circle and kite: wider area error larger in {sum(sc[k]['wider']['area'] > sc[k]['saved']['area'] for k in easy)} of {len(easy)}; adopted by either rule "
      f"{sum(ft[k]['choices'][m] == 'wider' for k in easy for m in ('cost', 'settled'))}; saved answers passing the unused check at six "
      f"{sum(sc[k]['saved']['cross_pass'] for k in easy if k[2] == 6)} of 4, wider {sum(sc[k]['wider']['cross_pass'] for k in easy if k[2] == 6)} of 4")
worst = [0., 0., 0., 0.]
for k in keys:                                               # every wider answer again from its saved state
    q, x = np.asarray(ft[k]['fit']['q']), sc[k]['wider']
    r = row(k)
    pairs, data = S.AnglePairs(r['pairs']), readings(r)
    mis = [float(np.sum(np.abs((model.fields(q, pairs, fine=f)[0]-data)/T.ETA)**2)) for f in (False, True)]
    worst = np.maximum(worst, [abs(mis[0]-x['M']), abs(mis[1]-x['M_fine']), abs(area(q, k[0])-100*x['area']), abs(cross_mse(q, k)-x['cross_mse'])])
print('  all 48 wider answers recomputed from their saved states: largest difference in misfit at 48 and 96 nodes, area % and unused score:', np.array2string(worst, precision=2))
print('  seconds', round(time.time()-t0, 1))

print('\nPART 2. The 13 failing wider answers: where the search stopped')
for k in fails:
    f, w, s0 = ft[k]['fit'], sc[k]['wider'], sc[k]['saved']
    top = sorted(w['by_order'].items(), key=lambda kv: -kv[1])[:2]
    print(f"  {k[0]} draw {k[1]}, {k[2]} pairs: slowest point start {s0['slowest']:.3f} end {w['slowest']:.3f}; steps {f['steps']}, trials {f['trials']}, refused {f['refused']}, stop '{f['stop']}', "
          f"drop still predicted {f['predicted_drop']:.3g}; misfit {w['M']:.0f} at 48 nodes, {w['M_fine']:.0f} at 96; penalty {w['penalty']:.0f} (largest: "
          + ', '.join(f"order {o} {v:.0f}" for o, v in top) + f"); right outline costs {sc[k]['right']['cost']:.0f}; area {100*w['area']:.1f}%")
print('  slowest point of the other 19 wider answers of the four shapes:', np.round(sorted(sc[k]['wider']['slowest'] for k in problem if k not in fails), 3).tolist())


def fit_from(m, q, k):
    """One continuation with the run's own loop from a given 28-number state."""
    r = row(k)
    pairs, data = S.AnglePairs(r['pairs']), readings(r)
    start = m.evaluate(np.asarray(q, float), pairs, data, T.ETA)
    out = m.continue_fit(dict(valid=True, M=start[0], q=list(q), stationary=False, at_limit=False), pairs, data, T.ETA)
    return out


def line(label, out, k, m=None):
    q = np.asarray(out['q'])
    lim = fitter.LINES['p95'](out['N'])
    return (f"    {label}: cost {out['objective']:.1f} (misfit {out['M']:.1f} at 48, {out['M_fine']:.1f} at 96, limit {lim:.1f}, penalty {out['penalty']:.1f}), area {area(q, k[0]):.2f}%, "
            f"unused readings {cross_mse(q, k, m):.2f}, slowest point {slowest(q):.3f}, steps {out['steps']}, trials {out['trials']}, refused {out['refused']}, stop '{out['stop']}', "
            f"drop still predicted {W.settled(out) if out['predicted_drop'] is None else format(max(out['predicted_drop'], out['predicted_drop_fine']), '.2g')}")


def refusal(q):
    """Which test of the trial check refuses this state."""
    mm = model.model(len(q))
    t = mm.tensor(q)
    z, dz, _ = mm.outline(t)
    pace = np.abs(mm.check_speeds.numpy()@q[:-1])
    reasons = []
    if pace.min() < MODEL.CUSP*pace.mean():
        reasons.append(f'speed {pace.min()/pace.mean():.4f}')
    if np.abs(mm.check_points.numpy()@q[:-1]).max() > S.REACH:
        reasons.append('reach')
    if not mm.allowed(t).item() and not reasons:
        reasons.append('crossing at 128 points')
    return reasons or [str(model.problem(q))]


print('\nPART 3. Single fits on three rows: what holds the search up')
flat = W.wider_model()
flat.SCALES = np.full(len(model.SCALES), .005)
for k in (('star', 2, 6), ('asymmetric', 3, 4), ('c_shape', 2, 3)):
    r = row(k)
    base = np.asarray(r['fit']['q'])
    right = np.asarray(sc[k]['right_q'])
    pairs, data = S.AnglePairs(r['pairs']), readings(r)
    print(f"  {k[0]} draw {k[1]}, {k[2]} pairs. Right outline costs {sc[k]['right']['cost']:.1f}, area {100*sc[k]['right']['area']:.2f}%, unused {sc[k]['right']['cross_mse']:.2f}; "
          f"saved ten-number answer: misfit {r['fit']['M']:.0f}, area {100*r['capped_area']:.1f}%, slowest point {slowest(model.extend(base)):.3f}")
    again = model.continue_fit(r['fit'], pairs, data, T.ETA, detail=True)
    print(line('as run (start: saved answer, new numbers zero)', again, k), '| same as saved', np.allclose(again['q'], ft[k]['fit']['q']))
    print(line('start: right outline (truth, diagnosis only)', fit_from(model, right, k), k))
    circle = np.zeros(len(right))
    circle[[0, 1, 2, -1]] = base[[0, 1, 2, -1]]
    print(line('start: circle of the saved answer (centre, radius, material)', fit_from(model, circle, k), k))
    print(line('as run, every new order penalised at 5 mm', flat.continue_fit(r['fit'], pairs, data, T.ETA, detail=True), k, flat))
    MODEL.CUSP = .02
    try:
        print(line('as run, speed floor 0.02 instead of 0.1', model.continue_fit(r['fit'], pairs, data, T.ETA, detail=True), k))
    finally:
        MODEL.CUSP = .1
    q = model.extend(base)                                   # the first proposals at the start, and why they are refused
    values = model.evaluate(q, pairs, data, T.ETA)
    notes = []
    for damping in (1e-3, 1e0, 1e3, 1e6, 1e9):
        move, drop = model.step(q, values, damping)
        if move is None:
            notes.append(f'{damping:g}: no step')
            continue
        trial = q+move
        notes.append(f"{damping:g}: largest move {1000*np.abs(move[:-1]).max():.3g} mm, predicted drop {drop:.3g}, "
                     + ('allowed' if not model.problem(trial) else 'refused (' + ', '.join(refusal(trial)) + ')'))
    print('    first proposals at the start by damping:', '; '.join(notes))
print('  seconds', round(time.time()-t0, 1))

print('\nPART 4. Answers that pass their own check at six pairs and fail the unused readings')
unit = np.r_[np.full(27, 1.e-3), .01]


def local(q, k, m=model):
    """Scaled sensitivities of the paired and of the unused readings, and the penalty, at q."""
    r = row(k)
    links, _ = cross_of(k)
    stack = lambda j: np.concatenate((j.real, j.imag), axis=0).reshape(-1, len(q))/T.ETA
    u = unit if len(q) == 28 else np.r_[np.full(9, 1.e-3), .01]
    A = stack(m.fields(np.asarray(q), S.AnglePairs(r['pairs']), jacobian=True)[1])*u
    Ac = stack(m.fields(np.asarray(q), links, jacobian=True)[1])*u
    lam = np.zeros(len(q))
    if len(q) == 28:
        lam[S.NUMBERS-1:-1] = (u[S.NUMBERS-1:-1]/model.SCALES)**2
    return A, Ac, lam, u


def excess(q, k, right=None):
    """Extra mean square error on the unused readings that the local model expects: noise carried through the
    fitted numbers, and the pull of the penalty on the right outline's own numbers."""
    A, Ac, lam, u = local(q, k)
    C = np.linalg.pinv(A.T@A+np.diag(lam), rcond=1e-12, hermitian=True)
    noise = float(np.trace(Ac@C@A.T@A@C@Ac.T))/len(Ac)
    pull = None
    if right is not None:
        shift = -C@(lam*(np.asarray(right)/u))
        pull = float(np.sum((Ac@shift)**2))/len(Ac)
    loose = np.linalg.eigvalsh(np.linalg.pinv(np.linalg.cholesky(A.T@A+np.diag(lam)+1e-9*np.eye(len(q))))@(Ac.T@Ac)@np.linalg.pinv(np.linalg.cholesky(A.T@A+np.diag(lam)+1e-9*np.eye(len(q)))).T)
    return noise, pull, int((loose > 1).sum())


def apart(q1, q2, k):
    r = row(k)
    links, _ = cross_of(k)
    d = lambda p, fine=True: float(np.sum(np.abs((model.fields(np.asarray(q1), p, fine=fine)[0]-model.fields(np.asarray(q2), p, fine=fine)[0])/T.ETA)**2))
    return d(S.AnglePairs(r['pairs'])), d(links)/(2*5*len(links.degrees))


for k in [(s, r, 6) for s in ('peanut', 'c_shape', 'asymmetric') for r in W.DRAWS]:
    w, right = sc[k]['wider'], np.asarray(sc[k]['right_q'])
    q = np.asarray(ft[k]['fit']['q'])
    near = fit_from(model, right, k)
    qn = np.asarray(near['q'])
    n1, _, l1 = excess(q, k)
    n2, pull, l2 = excess(qn, k, right)
    d_pair, d_cross = apart(q, qn, k)
    print(f"  {k[0]} draw {k[1]}: as run: cost {w['cost']:.1f}, {outcome(w)}, area {100*w['area']:.2f}%, unused {w['cross_mse']:.2f}, readings fix {w['fixed']:.1f} of 28; expected extra from noise {n1:.2f}, "
          f"directions the unused readings see better than the paired ones {l1}")
    print(line('start: right outline (diagnosis only)', near, k))
    print(f"      there: expected extra from noise {n2:.2f}, from the penalty's pull on the right outline {pull:.2f}, directions seen better by the unused readings {l2}; "
          f"the two answers differ by {d_pair:.1f} noise units squared on the 60 paired values and by {d_cross:.2f} per value on the 300 unused ones")
print('  For comparison, the ten-number answers of circle and kite at six pairs (unused score, expected extra from noise):')
for k in [(s, r, 6) for s in ('circle', 'kite') for r in W.DRAWS]:
    q10 = np.asarray(row(k)['fit']['q'])
    A, Ac, lam, u = local(q10, k)
    C = np.linalg.inv(A.T@A)
    qw = np.asarray(ft[k]['fit']['q'])
    print(f"    {k[0]} draw {k[1]}: ten numbers {sc[k]['saved']['cross_mse']:.2f}, expected extra {float(np.trace(Ac@C@Ac.T))/len(Ac):.2f}; "
          f"28 numbers {sc[k]['wider']['cross_mse']:.2f}, expected extra {excess(qw, k)[0]:.2f}")
print('seconds', round(time.time()-t0, 1))
