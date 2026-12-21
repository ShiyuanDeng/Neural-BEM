"""Curves for the E1 space-time tube page (setting B, 5% noise, noise draw 0), from saved records only.

No fit and no solve. Each fitted curve is rebuilt with ``figures.stored`` from its record's stored
coefficients; the truth is body 1 of ``scene.py`` at the frame times. Lengths are written in metres
(a = 0.30 m). Each fitted point also carries its distance to the true curve, in millimetres.

Drawing only: every ring is turned counterclockwise and started at the point nearest the ray at
angle 0 from the mean of its points, so that rings join index to index into a tube. The points
themselves are unchanged.

    PYTHONPATH=solvers:. ~/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_space_time_fourier_shapes/one_pagers/export_e1_tube_curves.py
"""
import json
from pathlib import Path

import numpy as np

from experiments.fit_space_time_shapes import figures as FG
from experiments.fit_space_time_shapes import scene as S

RUN = Path('results/bem/space_time_shapes/2026-12-21/setting_B/noise_0.05/draw_0')
OUT = Path(__file__).resolve().parent/'e1_tube_curves.json'
A = S.A_METRES
EVERY = 4                       # stored() gives 256 nodes; every 4th keeps 64 a ring
METHODS = [
    ('table', 'Legendre table, 3 terms (the selected fit)', 'table_leg_nt3.json'),
    ('static', 'normal processing, one shape per pass', 'static.json'),
    ('alone', 'each frame alone, lam 1 with 4 steps (the fixed setting)', 'alone_lam1_nit4.json'),
]


def ring(z):
    if np.sum(z.real*np.roll(z.imag, -1)-np.roll(z.real, -1)*z.imag) < 0:
        z = z[::-1]
    return np.roll(z, -int(np.argmin(np.abs(np.angle(z-z.mean())))))


def flat(z):
    return [round(float(v), 4) for p in z for v in (p.real*A, p.imag*A)]


def main():
    setting = S.setting_b()
    frames = setting.frames
    dense = [setting.truth(f).values(4096) for f in frames]
    out = {
        'about': 'E1, setting B, 5% noise, noise draw 0. From ' + str(RUN) + ' and scene.py; no fit, no solve.',
        'unit': 'm', 'a': A, 'points': 256//EVERY,
        'frames': [{'t': round(f.time, 5), 'pass': S.pass_of(f)+1, 'position': f.index % 12 + 1,
                    'tx': [round(float(v)*A, 4) for v in f.sources[0]],
                    'rx': [round(float(v)*A, 4) for v in f.receivers[0]]} for f in frames],
        'positions': [round(float(x)*A, 4) for x in np.linspace(-S.LINE_HALF_WIDTH, S.LINE_HALF_WIDTH, 12)],
        'truth': [flat(ring(setting.truth(f).values(256//EVERY))) for f in frames],
        'fits': {},
    }
    for key, label, name in METHODS:
        record = json.loads((RUN/name).read_text())
        curves, dist = [], []
        for i in range(len(frames)):
            z = ring(FG.stored(record, i)[::EVERY])
            curves.append(flat(z))
            dist.append([round(float(np.abs(dense[i]-p).min()*A*1000), 1) for p in z])
        error = [round(float(e), 5) for e in record['error']]
        assert abs(np.mean(record['error'])-record['mean_error']) < 1e-9
        out['fits'][key] = {'label': label, 'record': name, 'mean_error': round(record['mean_error'], 5),
                            'misfit': round(record['misfit'], 3), 'error': error, 'curves': curves, 'dist': dist}
        print(f"{key}: mean error {record['mean_error']:.4f} a, largest point distance {max(map(max, dist)):.1f} mm")
    OUT.write_text(json.dumps(out, separators=(',', ':')))
    print(OUT, OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
