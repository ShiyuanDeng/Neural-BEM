"""Third part of the reviewer's check (reviewer-fable, 29 December 2026): two probes, one thread, seconds.

1. C shape, draw 2, three pairs: how close the saved start is to touching itself at the fit's 128 check points.
2. A frequency ladder as a probe of the stuck searches on two saved rows: fit the 28 numbers to the lowest frequency,
   then add one frequency at a time, each stage from the last. No truth enters. Truth scores the end only.
"""
import json
from pathlib import Path
import numpy as np
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as B
from experiments.choose_next_pair import replay_wider_a as W, scene as S, score, table as T
from experiments.choose_next_pair.replay_fits import readings

OUT = Path('results/active_sensing/2026-12-29_replay_wider_a')
meta = read(B.ROOT/W.SOURCE)
name = lambda k: f'{k[0]}_{k[1]}_{k[2]}'
row = lambda k: json.loads((Path(meta['reference'])/'fits'/f'{name(k)}_A.json').read_text())
sc = lambda k: json.loads((OUT/'scores'/f'{name(k)}_A.json').read_text())
model = W.wider_model()
truth = lambda s: S.State(curve_from(read(B.INPUTS/'inputs'/s/'truth.json')).coefficients*S.LENGTH, 16.)

k = ('c_shape', 2, 3)
q = model.extend(np.asarray(row(k)['fit']['q']))
z = model.model(28).check_points.numpy()@q[:-1]
gap = np.abs(np.subtract.outer(np.arange(128), np.arange(128)))
far = np.minimum(gap, 128-gap) >= 3
d = np.abs(z[:, None]-z[None, :])
i, j = np.unravel_index(np.where(far, d, np.inf).argmin(), d.shape)
print(f"1. C shape draw 2, three pairs: nearest two check points that are not neighbours: {i} and {j}, {1000*d[i, j]:.2e} mm apart; "
      f"neighbouring points are {1000*np.abs(np.diff(z)).mean():.2f} mm apart on average; mirror image of itself in the x axis: "
      f"{np.allclose(np.sort_complex(z), np.sort_complex(z.conj()), atol=1e-12)}")

print('2. Frequency ladder on two stuck rows')
for k in (('star', 2, 6), ('asymmetric', 3, 4)):
    r = row(k)
    pairs, data = S.AnglePairs(r['pairs']), readings(r)
    base = np.asarray(r['fit']['q'])
    circle = np.zeros(len(base))
    circle[[0, 1, 2, -1]] = base[[0, 1, 2, -1]]
    for label, start in (('saved answer', base), ('its circle', circle)):
        lad = W.wider_model()
        whole = lad.evaluate
        qq, steps = lad.extend(start), 0

        def masked(keep):
            def evaluate(x, p, y, eta, fine=False):
                value, jac = lad.fields(x, p, fine=fine, jacobian=True)
                res = S.rows(value[:keep]-y[:keep])/eta
                A = np.concatenate((jac[:keep].real, jac[:keep].imag), axis=0).reshape(-1, len(x))/eta
                pre = np.zeros(len(x))
                pre[S.NUMBERS-1:-1] = 1/lad.SCALES**2
                return res@res, res@res+x@(pre*x), A.T@res+pre*x, A.T@A+np.diag(pre)
            return evaluate

        for keep in range(1, 6):
            lad.evaluate = whole if keep == 5 else masked(keep)
            first = lad.evaluate(qq, pairs, data, T.ETA)
            out = lad.continue_fit(dict(valid=True, M=first[0], q=qq.tolist(), stationary=False, at_limit=False), pairs, data, T.ETA)
            qq, steps = np.asarray(out['q']), steps+out['steps']
        pace = np.abs(model.model(28).check_speeds.numpy()@qq[:-1])
        links, seen = W.unused(r, B.ROOT/W.SOURCE.parent/'fits'/f'{name(k)}_B.json')
        unused = float(np.mean((S.rows(model.fields(qq, links, fine=True)[0]-seen)/T.ETA)**2))
        print(f"   {k[0]} draw {k[1]}, {k[2]} pairs, ladder from {label}: cost {out['objective']:.1f} (misfit {out['M']:.1f} at 48, {out['M_fine']:.1f} at 96, penalty {out['penalty']:.1f}), "
              f"area {100*score.errors(model.state(qq), truth(k[0]))['area_error']:.2f}%, unused {unused:.2f}, slowest point {pace.min()/pace.mean():.3f}, steps {steps}, last stop '{out['stop']}'; "
              f"as run: cost {sc(k)['wider']['cost']:.1f}, area {100*sc(k)['wider']['area']:.2f}%; right outline cost {sc(k)['right']['cost']:.1f}")
