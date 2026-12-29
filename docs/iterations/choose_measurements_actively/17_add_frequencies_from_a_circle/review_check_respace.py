"""Reviewer's check of the stuck ends (reviewer-fable, 29 December 2026). The same 14 rows as review_check_probe.py.

Question: a stuck search sits at the speed floor (slowest point 0.1 of the mean) and every trial is refused. Is the
outline really cornered there, or are its points only bunched along a smooth outline?

For each stuck end of 17 (ladder) and of 16 (all at once) on the 14 rows:
1. Space the same outline evenly along its length and keep orders -7 to +6. Report how far the outline moved and its
   new slowest point. Forward only.
2. Continue once from the evenly spaced state with the run's own loop on all five frequencies, and repeat both steps up
   to four times. No truth enters. Truth scores the ends only.

The maintained solver does step 1 inside every trial (Geometry update: "spectral arclength reset"). The ring fit has
no such step: its 28 numbers are raw outline orders, so the spacing of the points is part of the state.

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/17_add_frequencies_from_a_circle/review_check_respace.py
"""
import json, time
from pathlib import Path
import numpy as np
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as B
from experiments.choose_next_pair import ladder_a as L, replay_wider_a as W, scene as S, score, table as T
from experiments.choose_next_pair.replay_fits import readings

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-29_add_frequencies_from_a_circle')
ROWS = [(s, r, n) for s in W.SHAPES for r, n in ((2, 6), (3, 3))]+[('star', 3, 6), ('star', 2, 4)]
meta = W.verify_source()
model = L.stage_model(5)
truths = {s: S.State(curve_from(read(B.INPUTS/'inputs'/s/'truth.json')).coefficients*S.LENGTH, 16.) for s in W.SHAPES}
orders, basis = model.model(28).shape_basis()                 # stored orders -7..7 and the 27 outline numbers
FAMILY = (-1, -2, 2)+W.EXTRA
FINE = 8192
area = lambda q, s: 100*score.errors(model.state(np.asarray(q)), truths[s])['area_error']
apart = lambda q, p: 100*score.errors(model.state(np.asarray(q)), model.state(np.asarray(p)))['area_error']


def slowest(q):
    pace = np.abs(model.model(28).check_speeds.numpy()@np.asarray(q)[:-1])
    return pace.min()/pace.mean()


def respace(q):
    """The same outline with its points evenly spaced along its length, cut to the family's orders."""
    c = basis@np.asarray(q)[:-1]
    t = 2*np.pi*np.arange(FINE)/FINE
    z = np.exp(1j*np.outer(t, orders))@c
    length = np.r_[0., np.cumsum(np.abs(np.diff(np.r_[z, z[0]])))]
    at = np.interp(length[-1]*np.arange(FINE)/FINE, length, np.r_[t, 2*np.pi])
    even = np.exp(1j*np.outer(at, orders))@c
    spectrum = np.fft.fft(even)/FINE
    by_order = {k: spectrum[k % FINE] for k in range(-7, 7)}
    turn = np.angle(by_order[1])                              # start point: order 1 real and positive, as the family has it
    by_order = {k: v*np.exp(-1j*k*turn) for k, v in by_order.items()}
    out = [by_order[0].real, by_order[0].imag, by_order[1].real]
    for k in FAMILY:
        out.extend((by_order[k].real, by_order[k].imag))
    return np.array(out+[q[-1]])


def carry_on(q, pairs, data):
    first = model.evaluate(q, pairs, data, T.ETA)
    return model.continue_fit(dict(q=q, valid=True, M=first[0], stationary=False), pairs, data, T.ETA)


tally, fits = {}, 0
print('each round: outline moved by spacing it evenly (area %), slowest point before > after; then the continuation: steps, cost, area error %')
for key in ROWS:
    row = W.saved(meta, *key)
    pairs, data = S.AnglePairs(row['pairs']), readings(row)
    name = f'{key[0]}_{key[1]}_{key[2]}_A.json'
    sc = json.loads((OUT/'scores'/name).read_text())
    ref = sc['diagnostic']
    ends = dict(ladder=json.loads((OUT/'fits'/name).read_text())['stages'][-1]['q'],
                previous=json.loads((L.B.ROOT/L.PREVIOUS/'fits'/name).read_text())['fit']['q'])
    for label, title in (('ladder', '17 ladder'), ('previous', '16 all at once')):
        x = sc[label]
        if max(abs(x['cost']-ref['cost']), abs(x['cost_fine']-ref['cost_fine'])) <= 1. or x['cost'] < ref['cost']:
            continue                                         # only the ends that cost more than the right valley's
        q = np.asarray(ends[label])
        print(f"\n{key[0]} draw {key[1]}, {key[2]} pairs, end of {title}: cost {x['cost']:.1f}, area {100*x['area']:.2f}%, slowest {x['slowest']:.3f}; right valley {ref['cost']:.1f}, {100*ref['area']:.2f}%")
        match, notes = False, []
        for round_ in range(4):
            even = respace(q)
            reason = model.problem(even)
            note = f"moved {apart(even, q):.2f}%, slowest {slowest(q):.3f} > {slowest(even):.3f}"
            if reason:
                notes.append(note+f', not allowed ({reason})')
                break
            fit = carry_on(even, pairs, data)
            fits += 1
            q = np.asarray(fit['q'])
            cost, fine = fit['objective'], fit['M_fine']+fit['penalty']
            match = max(abs(cost-ref['cost']), abs(fine-ref['cost_fine'])) <= 1.
            notes.append(note+f"; {fit['steps']} steps, cost {cost:.1f}, area {area(q, key[0]):.2f}%{' MATCH' if match else ''}")
            if match or fit['steps'] == 0:
                break
        print('   ' + '\n   '.join(notes))
        hit = tally.setdefault(title, [0, 0])
        hit[0] += match
        hit[1] += 1
print('\nStuck ends that reach the right valley after even spacing and continuing:')
for title, (hit, n) in tally.items():
    print(f'  {title}: {hit} of {n}')
print(f'{fits} continuations, {time.time()-t0:.0f} seconds')
