"""Steps of E1's table fit (setting B, 5% noise, noise draw 0) for part 2 of the tube page, from the history file only.

No fit and no solve. The history file is Fable's rerun of this one fit with the curves saved at the start and
after every accepted step (commit e95544e9b). This keeps each state's stored curves (the records' 34 numbers a
frame, in units of a, rounded to 1e-5 a), its per-frame and mean error and its misfit.

The page rebuilds a curve as ``figures.stored`` does, the Fourier sum at 256 nodes, and draws every 4th node.
This script checks that formula against ``stored`` on every state and frame, and checks that the last states
equal the saved records of the change penalty (mu 1e4) and the table.

    PYTHONPATH=solvers:. ~/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_space_time_fourier_shapes/one_pagers/export_e1_tube_history.py
"""
import json
from pathlib import Path

import numpy as np

from experiments.fit_space_time_shapes import figures as FG
from experiments.fit_space_time_shapes import methods as M
from experiments.fit_space_time_shapes.toy_slider import tnodes

RUN = Path('results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/draw_0')
OUT = Path(__file__).resolve().parent/'e1_tube_history.json'
NAMES = ['change penalty, 2 wavenumbers', 'change penalty, 3 wavenumbers', 'table, 3 Legendre terms, 3 wavenumbers']


def page_formula(x):
    """What the page computes: z at every 4th of the 256 nodes from the 2K+1 complex coefficients in x."""
    p = np.arange(-M.K, M.K+1)
    return np.exp(1j*np.outer(tnodes(256)[::4], p))@(x[:2*M.K+1]+1j*x[2*M.K+1:])


def main():
    history = json.loads((RUN/'table_leg_nt3_history.json').read_text())
    worst = 0.0
    states = []
    for g, stage in enumerate(history['stages']):
        for s in stage['states']:
            for f, x in enumerate(s['X']):
                worst = max(worst, np.abs(page_formula(np.array(x))-FG.stored({'X': s['X']}, f)[::4]).max())
            misfit = s.get('misfit_over_noise_squared_on_these_wavenumbers')
            states.append({'g': g, 'step': s['step'], 'kind': s['kind'], 'mean': round(s['mean_error'], 5),
                           'misfit': None if misfit is None else round(misfit, 4),
                           'error': [round(e, 5) for e in s['error']],
                           'X': [[round(v, 5) for v in x] for x in s['X']]})
    assert worst < 1e-12, worst
    for g, name in ((1, 'penalty_mu10000.json'), (2, 'table_leg_nt3.json')):
        saved = np.array(json.loads((RUN/name).read_text())['X'])
        gap = np.abs(np.array([h for h in history['stages'][g]['states'][-1]['X']])-saved).max()
        assert gap == 0.0, (name, gap)
    out = {'about': 'E1, setting B, 5% noise, noise draw 0: the table fit rerun with its curves at every accepted '
                    'step. From ' + str(RUN/'table_leg_nt3_history.json') + '; no fit, no solve.',
           'unit_of_X': 'a', 'a': 0.30, 'K': M.K, 'nodes': 256, 'every': 4,
           'stages': [{'name': n, 'wavenumbers': s['wavenumbers_on'], 'part': s['part'], 'states': len(s['states'])}
                      for n, s in zip(NAMES, history['stages'])],
           'seconds': history['seconds'], 'states': states}
    OUT.write_text(json.dumps(out, separators=(',', ':')))
    print(f'{len(states)} states; page formula against stored(): largest difference {worst:.1e}; '
          f'last states equal the saved records; means {states[0]["mean"]} -> {states[-1]["mean"]}')
    print(OUT, OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
