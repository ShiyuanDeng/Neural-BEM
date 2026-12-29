"""Reviewer's single fits on saved rows (reviewer-fable, 29 December 2026). One row at a time, one thread, no batch run.

Question: why does the ladder of activity 17 lose rows that the all-at-once fit of activity 16 gets, and the reverse?
Each schedule below is one chain of stages on one saved row. A stage is (frequencies used, outline orders free); it starts
at the end of the stage before. No truth enters a fit. Truth scores the ends only.

ROWS, fixed before any fit ran: for every shape, draw 2 at six pairs and draw 3 at three pairs (12 rows), and two star
rows that both finished searches miss (draw 3 at six pairs, draw 2 at four). 14 of the 48 rows; the other 34 are untouched.

A stage frees one of these sets of the 28 numbers:

- ``circle``: centre, radius and material. The maintained warm-up (band 1 on the lowest frequency alone).
- ``order b``: every outline order up to size b. Order 2 is the ten numbers, order 7 all 28.
- ``normal b``: the orders that a normal move of harmonic up to b needs on a circle, 1-b to 1+b. This is how the
  maintained solver counts its band: harmonic 5 moves orders -4 and +6 together.

b follows the maintained solver's own rule, ``RealOnlyPolicy._ladder_band``: floor(3 * exterior wavenumber of the
highest frequency in the stage), in the solver's length unit of 0.05 m. On the ring's five frequencies: 2, 3, 5, 6, 7.

``noise stop``: a stage before the last ends as soon as its misfit is at most 1.21 per real value, the maintained
solver's discrepancy stop (``CumulativePolicy.noise_factor`` squared). The last stage always runs on as in 17, so its
cost can be compared with the cost reached from the right outline.

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/17_add_frequencies_from_a_circle/review_check_probe.py
"""
import json, sys, time
from pathlib import Path
import numpy as np
from bem_inverse.io import curve_from, read
from bem_inverse.real_only_policy import RealOnlyPolicy
from experiments.benchmark import campaign as B
from experiments.choose_next_pair import fitter, ladder_a as L, replay_wider_a as W, scene as S, score, table as T
from experiments.choose_next_pair.replay_fits import readings

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-29_add_frequencies_from_a_circle')
ROWS = [(s, r, n) for s in W.SHAPES for r, n in ((2, 6), (3, 3))]+[('star', 3, 6), ('star', 2, 4)]
if len(sys.argv) > 1:                                        # a named row, for a look at one case
    ROWS = [tuple([sys.argv[1], int(sys.argv[2]), int(sys.argv[3])])]
meta = W.verify_source()
full = L.stage_model(5)
truths = {s: S.State(curve_from(read(B.INPUTS/'inputs'/s/'truth.json')).coefficients*S.LENGTH, 16.) for s in W.SHAPES}
ORDERS = np.r_[0, 0, 1, np.repeat((-1, -2, 2)+W.EXTRA, 2), 0]   # the outline order behind each of the 28 numbers
HOLD = 1e40                                                   # stiffness that keeps a held number where it is


class Wavenumber:                                             # what the maintained rule reads from an observation
    def __init__(self, f):
        self.wavenumber = S.wavenumber(f)*S.LENGTH


BANDS = [RealOnlyPolicy()._ladder_band([Wavenumber(f) for f in S.FREQUENCIES_HZ[:n]]) for n in range(1, 6)]
assert BANDS == [2, 3, 5, 6, 7], BANDS


def free(kind, b=None):
    """Which of the 28 numbers a stage may move."""
    keep = np.zeros(28, bool)
    if kind == 'order':
        keep = np.abs(ORDERS) <= b
    elif kind == 'normal':
        keep = np.abs(ORDERS-1) <= b
    keep[[0, 1, 2, -1]] = True
    return keep


def stage(q, pairs, data, count, band, noise_stop=False):
    """One stage with the run's own loop on the first ``count`` frequencies; the other numbers stay put."""
    m = L.stage_model(count)
    held = ~free(*band)
    whole, whole_step = m.evaluate, m.step
    line = fitter.LINES['discrepancy'](2*data[:count].size)

    def evaluate(x, p, y, eta, fine=False):
        M0, cost, g, H = whole(x, p, y, eta, fine=fine)
        g, H = g.copy(), H.copy()
        g[held] = 0.
        H[held, :] = 0.
        H[:, held] = 0.
        H[held, held] = HOLD
        return M0, cost, g, H

    def step(x, values, damping):
        if noise_stop and damping == 0. and values[0] <= line:
            return None, 0.                                  # a predicted drop of zero ends the loop as converged
        try:
            return whole_step(x, values, damping)
        except np.linalg.LinAlgError:                        # the runner catches RuntimeError only; with few free numbers
            return None, np.inf                              # its bounded solve can be singular. Count it as "no step".

    m.evaluate = evaluate if held.any() else whole
    m.step = step
    try:
        first = m.evaluate(q, pairs, data[:count], T.ETA)
        fit = m.continue_fit(dict(q=q, valid=True, M=first[0], stationary=False), pairs, data[:count], T.ETA)
    finally:
        m.evaluate, m.step = whole, whole_step
    assert np.abs(np.asarray(fit['q'])[held]-q[held]).max(initial=0.) < 1e-15
    return fit


def slowest(q):
    pace = np.abs(full.model(28).check_speeds.numpy()@np.asarray(q)[:-1])
    return pace.min()/pace.mean()


area = lambda q, s: 100*score.errors(full.state(np.asarray(q)), truths[s])['area_error']
apart = lambda q, p: 100*score.errors(full.state(np.asarray(q)), full.state(np.asarray(p)))['area_error']

CIRCLE, SAVED = 'circle of the saved answer', 'saved ten-number answer'
ALL, WARM = ('order', 7), ('circle',)
by_order = [(n, ('order', BANDS[n-1])) for n in range(1, 6)]
by_normal = [(n, ('normal', BANDS[n-1])) for n in range(1, 5)]+[(5, ALL)]
SCHEDULES = [                                                 # label, start, stages (frequencies, numbers free), noise stop
    ('A as run in 17: all 28 numbers from 0.4 GHz on', CIRCLE, [(n, ALL) for n in range(1, 6)], False),
    ('B warm-up, then orders by frequency', CIRCLE, [(1, WARM)]+by_order, False),
    ('C orders by frequency, no warm-up', CIRCLE, by_order, False),
    ('D ten numbers on 0.4 GHz, then all 28', CIRCLE, [(1, ('order', 2))]+[(n, ALL) for n in range(2, 6)], False),
    ('E as 17, from the saved answer', SAVED, [(n, ALL) for n in range(1, 6)], False),
    ('F all frequencies at once, orders in steps, from the saved answer', SAVED, [(5, ('order', b)) for b in (3, 5, 6, 7)], False),
    ('G as 17, with the noise stop', CIRCLE, [(n, ALL) for n in range(1, 6)], True),
    ('H circle on 0.4 GHz, then all 28', CIRCLE, [(1, WARM)]+[(n, ALL) for n in range(2, 6)], False),
    ('I circle on 0.4 GHz, then all 28, with the noise stop', CIRCLE, [(1, WARM)]+[(n, ALL) for n in range(2, 6)], True),
    ('J warm-up, then normal bands by frequency (maintained schedule)', CIRCLE, [(1, WARM)]+by_normal, False),
    ('K maintained schedule with its noise stop', CIRCLE, [(1, WARM)]+by_normal, True),
    ('L as 17, from the saved answer, with the noise stop', SAVED, [(n, ALL) for n in range(1, 6)], True),
    ('M ten numbers on 0.4 GHz, then all 28, with the noise stop', CIRCLE, [(1, ('order', 2))]+[(n, ALL) for n in range(2, 6)], True),
]

tally = {label: [0, 0, 0] for label, *_ in SCHEDULES}
fits = 0
print('bands of the maintained rule on 0.4 to 1.2 GHz:', BANDS, '| numbers free: circle', int(free(*WARM).sum()), '| by order', [int(free('order', b).sum()) for b in BANDS],
      '| by normal harmonic', [int(free('normal', b).sum()) for b in BANDS])
print('each stage: frequencies/numbers free: slowest point, area error %, material, steps; * marks a stage that ended at the speed floor (0.105 or less)')
for key in ROWS:
    row = W.saved(meta, *key)
    pairs, data = S.AnglePairs(row['pairs']), readings(row)
    base = np.asarray(row['fit']['q'])
    name = f'{key[0]}_{key[1]}_{key[2]}_A.json'
    sc = json.loads((OUT/'scores'/name).read_text())
    ref = sc['diagnostic']
    ref_q = json.loads((OUT/'diagnostic'/name).read_text())['q']
    print(f"\n{key[0]} draw {key[1]}, {key[2]} pairs ({2*data.size} real values). Reached from the right outline: cost {ref['cost']:.1f}, area {100*ref['area']:.2f}%. "
          f"Saved ten numbers: misfit {sc['saved']['M']:.0f}, area {100*sc['saved']['area']:.1f}%. 16 all at once: cost {sc['previous']['cost']:.1f}, {100*sc['previous']['area']:.2f}%. "
          f"17 ladder: cost {sc['ladder']['cost']:.1f}, {100*sc['ladder']['area']:.2f}%.")
    for label, start, stages, noise_stop in SCHEDULES:
        q = L.circle(base) if start == CIRCLE else full.extend(base)
        notes = []
        for count, band in stages:
            fit = stage(q, pairs, data, count, band, noise_stop and count < 5)
            fits += 1
            q = np.asarray(fit['q'])
            notes.append(f"{count}/{int(free(*band).sum())}: {slowest(q):.3f}{'*' if slowest(q) <= .105 else ''}, {area(q, key[0]):.1f}, {np.exp(q[-1]):.1f}, {fit['steps']}")
        cost, fine = fit['objective'], fit['M_fine']+fit['penalty']
        match = max(abs(cost-ref['cost']), abs(fine-ref['cost_fine'])) <= 1.
        lower = max(cost-ref['cost'], fine-ref['cost_fine']) < -1.
        tally[label][0] += match
        tally[label][1] += lower
        tally[label][2] += 1
        if label[0] == 'A':                                   # my loop must give the saved answer of 17 again
            assert abs(cost-sc['ladder']['cost']) < 1e-6*max(1., cost), (cost, sc['ladder']['cost'])
        print(f"  {label}: cost {cost:.1f} at 48, {fine:.1f} at 96 ({'MATCH' if match else 'LOWER' if lower else 'no match'}), misfit {fit['M']:.1f}, penalty {fit['penalty']:.1f}, "
              f"area {area(q, key[0]):.2f}%, from the right valley's answer {apart(q, ref_q):.2f}%, slowest {slowest(q):.3f}, passes {fit['passes']}, stop '{fit['stop']}'")
        print('      ' + ' | '.join(notes))
print('\nCost against the cost reached from the right outline, at both resolutions: within one unit (match), or more than one unit lower')
for label, (hit, low, n) in tally.items():
    print(f'  {label}: {hit} match, {low} lower, of {n}')
print(f'{len(ROWS)} rows, {fits} stage fits, {time.time()-t0:.0f} seconds')
