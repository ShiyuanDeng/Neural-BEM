"""When is a per-shape pick of the next pair worth anything? A linear look with the truth, no fits.

Owner: investigator-pairs (the coordinator's point of 04:50 UTC). For a setting (how far from the centre the bodies
sit, how long they are, the noise) and a start layout, every candidate pair is scored by the area error that the linear
model at the truth predicts after adding it (``rules.predicted_area_error``, the information rules' weak prior). Then:

- the best pair of the shape: the lowest of its candidates;
- the best single fixed pair: the candidate with the lowest mean over the OTHER half of the shapes;
- the room: one minus the first over the second.

It reads the truth, so it is a ceiling and no rule. Where fits exist the linear look agreed with them: at five
frequencies it gave 13 to 23% at the third pair, the ceiling by fits about a fifth.

    python -m experiments.choose_next_pair.room [--shapes 96] [--workers 4]
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.tell_missed_from_ambiguous import line_scene as L

from . import rules as R
from . import scene as S
from . import table as T
from .run_round import OUT, SEQUENCES

# name: (largest distance of the centre from the ring's centre in metres, ellipse fraction, second-order fraction)
GEOMETRIES = {'as now': (S.SETTINGS['as now'], L.ELLIPSE_FRACTION, L.SECOND_FRACTION),
              'further out': (S.SETTINGS['further out'], L.ELLIPSE_FRACTION, L.SECOND_FRACTION),
              'longer': (S.SETTINGS['as now'], 0.60, L.SECOND_FRACTION),
              'further out and longer': (0.17, 0.60, L.SECOND_FRACTION)}
NOISES = {'5%': 1.0, '2%': 0.4, '1%': 0.2}                # times the fixed noise size
STARTS = {'third pair, from (0,2),(24,26)': SEQUENCES['kept12'][:2], 'fifth pair, from the kept four': SEQUENCES['kept12'][:4]}
CAP = 2.0
FIRST_SEED = 400                                          # development seeds 400 on: used by no other run


def draw(seed, geometry):
    """A truth as ``scene.draw_truth`` draws it, with the geometry's centre range and ellipse fraction."""
    centre_radius, ellipse, second = GEOMETRIES[geometry]
    generator = np.random.default_rng([20261226, 8, seed])
    for _ in range(10000):
        centre = centre_radius*np.sqrt(generator.uniform())*np.exp(2j*np.pi*generator.uniform())
        radius, permittivity = generator.uniform(*S.RADIUS), generator.uniform(*S.PERMITTIVITY)
        size = radius*np.sqrt(generator.uniform(size=3))*(ellipse, second, second)
        c = size*np.exp(2j*np.pi*generator.uniform(size=3))
        now = S.State([c[1], c[0], centre, radius, c[2]], permittivity)
        if S.outline_problem(now) is None:
            return now
    raise RuntimeError('No allowed truth in 10000 draws.')


def _one(item):
    seed, geometry, candidates = item
    q = np.asarray(S.numbers(draw(seed, geometry)), float)
    _, jacobian = T.modal_jacobian(q)
    rows = R.pair_rows(jacobian, candidates, T.ETA)                              # at the 5% noise size
    index = {tuple(c): k for k, c in enumerate(candidates.tolist())}
    out = {}
    for start_name, start in STARTS.items():
        A = rows[[index[p] for p in start]].reshape(-1, S.NUMBERS)
        for noise_name, scale in NOISES.items():
            H = A.T@A/scale**2+np.diag(1/R.PRIOR**2)
            after = np.linalg.inv(H+np.einsum('crp,crq->cpq', rows, rows)/scale**2)
            predicted = np.minimum(R.predicted_area_error(after, q), CAP)
            predicted[[index[p] for p in start]] = np.nan
            out[f'{start_name} | {noise_name}'] = dict(now=min(float(R.predicted_area_error(np.linalg.inv(H), q)), CAP), after=predicted.tolist())
    return seed, geometry, out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--shapes', type=int, default=96)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    candidates = S.all_pairs(2)
    width = S.separation(candidates)*360/S.ANGLES
    items = [(FIRST_SEED+k, geometry, candidates) for geometry in GEOMETRIES for k in range(args.shapes)]
    found = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for seed, geometry, out in pool.map(_one, items, chunksize=4):
            for case, values in out.items():
                found.setdefault((geometry, case), []).append(values)
    lines = ['| bodies | pair and start | noise | now | an average pair | best single fixed pair | best pair of the shape | room for a per-shape pick [95%] | the fixed pair | share of shapes whose best pair is 10 or 20 degrees wide |',
             '|---|---|---|---|---|---|---|---|---|---|']
    result = {}
    for (geometry, case), values in found.items():
        after, now = np.array([v['after'] for v in values]), np.array([v['now'] for v in values])
        half = np.arange(len(after)) % 2 == 0
        fixed = np.empty(len(after))
        fixed[half] = after[half][:, np.nanargmin(after[~half].mean(0))]         # each half scored on the pair chosen on the other
        fixed[~half] = after[~half][:, np.nanargmin(after[half].mean(0))]
        best = np.nanmin(after, 1)
        generator = np.random.default_rng(0)
        draws = generator.integers(0, len(best), (4000, len(best)))
        rooms = 1-best[draws].mean(1)/fixed[draws].mean(1)
        pair = candidates[int(np.nanargmin(after.mean(0)))].tolist()
        close = float(np.mean(width[np.nanargmin(after, 1)] <= 20))
        start_name, noise_name = case.split(' | ')
        result[f'{geometry} | {case}'] = dict(shapes=len(after), now=float(now.mean()), average=float(np.nanmean(after)), fixed=float(fixed.mean()), best=float(best.mean()),
                                               room=float(1-best.mean()/fixed.mean()), room_interval=[float(v) for v in np.quantile(rooms, [.025, .975])],
                                               fixed_pair=pair, best_is_close=close)
        lines.append(f'| {geometry} | {start_name} | {noise_name} | {now.mean():.3f} | {np.nanmean(after):.3f} | {fixed.mean():.3f} | {best.mean():.3f} | '
                     f'{100*(1-best.mean()/fixed.mean()):.0f}% [{100*np.quantile(rooms, .025):.0f}, {100*np.quantile(rooms, .975):.0f}] | {tuple(pair)} | {close:.2f} |')
    out = OUT/'room'
    out.mkdir(exist_ok=True)
    text = '\n'.join([f'Predicted area error in the linear model at the truth, {args.shapes} shapes a setting (seeds {FIRST_SEED} on), capped at {CAP}.', ''] + lines)
    (out/'room.md').write_text(text+'\n')
    (out/'room.json').write_text(json.dumps(result, indent=1))
    print(text)


if __name__ == '__main__':
    main()
