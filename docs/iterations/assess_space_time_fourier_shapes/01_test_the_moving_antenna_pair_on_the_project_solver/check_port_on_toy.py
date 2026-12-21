"""Activity 01, check 5: the ported methods on the toy's own forward model must give the toy's saved numbers.

The port (experiments/fit_space_time_shapes/methods.py and toy_slider.py) keeps the toy's methods and
slider and makes the forward model a slot. Here the slot is filled with the toy's own ``frame_forward``
(far-field stand-in, four wavenumbers), and setting B is run as ``verify_settings.py`` and
``verify_poly.py`` run it: five methods, the tuning grids, the table's start and its rule for the
number of time terms, seeds 0 to 5. Every per-frame error must equal the toy's saved result.

Run it on a scratch copy of the toy code, isolated, from anywhere:

    python -I check_port_on_toy.py <scratch copy of toy-checks> <toy-checks/results with the saved JSON>
"""
import json
import os
import sys
import time
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
os.environ["STB_NPROC"] = "1"
TOY, SAVED = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(TOY))

import numpy as np  # noqa: E402
import stb  # noqa: E402  (the toy)
import scenes  # noqa: E402  (the toy)
from experiments.fit_space_time_shapes import methods as PORT  # noqa: E402

TOLERANCE = 1e-8


class ToyModel(PORT.Model):
    """The toy's forward model in the port's slot, with the toy's own order of operations."""
    wavenumbers, stages, sweep_stages = stb.KES, stb.STAGES, stb.SWEEP_STAGES

    def check(self, x):
        return stb.curve_of(x)

    def forward(self, x, fr, wt):
        return stb.frame_forward(x, fr)

    def linearize(self, x, fr, wt):
        return stb.frame_forward(x, fr, jac=True)            # data, and sensitivity to a normal move at each node

    def reduce(self, Jh, scale, sl):
        return (Jh*scale[:, None])@sl["Nrm"]


def run_case(seed):
    """Setting B as verify_settings.run_case and verify_poly.run_case run it, with the ported functions."""
    frames, passes = scenes.frames_B()
    truth, noise, x0 = scenes.truthA, 0.05, PORT.circle_x(0.9)
    clean = [stb._truth_job((truth, fr)) for fr in frames]
    P = PORT.Problem(frames, clean, noise, seed, lambda fr: truth.dense(fr.t))
    out = {}
    Xs = np.zeros((P.W, PORT.NX))
    for g in passes: Xs[g] = PORT.run_static(P, x0, g)
    out["static"] = P.errs(Xs)
    for meth, fn in (("alone", PORT.run_alone), ("sweep", PORT.run_sweep)):
        rows, pars = [], []
        for lam in PORT.LAMS:
            for nit in PORT.NITS:
                with np.errstate(all="ignore"):
                    rows.append(P.errs(fn(P, x0, lam, nit))); pars.append([float(lam), int(nit)])
        best = PORT.best_against_truth(rows, need_finite=True)
        out[meth], out[meth + "_par"] = rows[best], pars[best]
    rows, misfits, Xstart = [], [], None
    for mu in PORT.MUS:
        X, mis = PORT.run_penalty(P, x0, mu)
        rows.append(P.errs(X)); misfits.append(float(mis))
        if mu == PORT.MU_START: Xstart = X
    best = PORT.best_against_truth(rows, need_finite=False)
    out["penalty"], out["penalty_par"] = rows[best], [float(PORT.MUS[best]), misfits[best]]
    for label, basis, counts in (("table", PORT.cos_time, (2, 3, 4, 5, 6)), ("table_poly", PORT.leg_time, (2, 3, 4, 5))):
        tab = []
        for n in counts:
            Z = basis(P.tt, n)
            X, mis = PORT.run_table(P, x0, Z, nit=(40,), stages=(len(stb.KES),), X0=PORT.proj(Xstart, Z))
            tab.append((int(Z.shape[1]), float(mis), P.errs(X)))
        pick = tab[PORT.pick_time_terms([t[1] for t in tab])]
        out[label], out[label + "_nt"], out[label + "_misfit"] = pick[2], pick[0], pick[1]
        out[label + "_all"] = [(t[0], t[1], float(t[2].mean())) for t in tab]
    return out


def main():
    PORT.use(ToyModel())
    saved = {r["seed"]: r for r in json.load(open(SAVED/"check2_B.json"))}
    poly = {r["seed"]: r for r in json.load(open(SAVED/"check2b.json")) if r["name"] == "B"}
    print("setting B on the toy's forward model: ported methods against the toy's saved results")
    print("seed | largest per-frame error difference: static, alone, sweep, penalty, cosine table, Legendre table"
          " | tuned settings and time terms equal | mean errors (port)")
    worst, same, started = 0.0, True, time.time()
    for seed in range(6):
        out, ref, refp = run_case(seed), saved[seed], poly[seed]
        diffs = [float(np.max(np.abs(out[k] - np.array(ref[k])))) for k in ("static", "alone", "sweep", "penalty", "table")]
        diffs.append(float(np.max(np.abs(out["table_poly"] - np.array(refp["table_poly"])))))
        equal = (out["alone_par"] == ref["alone_par"] and out["sweep_par"] == ref["sweep_par"]
                 and out["penalty_par"][0] == ref["penalty_par"][0] and out["table_nt"] == ref["table_nt"]
                 and out["table_poly_nt"] == refp["nt"]
                 and abs(out["penalty_par"][1] - ref["penalty_par"][1]) < TOLERANCE
                 and abs(out["table_misfit"] - ref["table_misfit"]) < TOLERANCE
                 and abs(out["table_poly_misfit"] - refp["misfit"]) < TOLERANCE
                 and all(a[0] == b[0] and abs(a[1] - b[1]) < TOLERANCE and abs(a[2] - b[2]) < TOLERANCE
                         for a, b in zip(out["table_all"], ref["table_all"]))
                 and all(a[0] == b[0] and abs(a[1] - b[1]) < TOLERANCE and abs(a[2] - b[2]) < TOLERANCE
                         for a, b in zip(out["table_poly_all"], refp["all"])))
        worst, same = max(worst, *diffs), same and equal
        means = " ".join(f"{np.mean(out[k]):.4f}" for k in ("static", "alone", "sweep", "penalty", "table", "table_poly"))
        print(f"   {seed} | " + " ".join(f"{d:.1e}" for d in diffs) + f" | {equal} | {means}"
              f" | alone {out['alone_par']} sweep {out['sweep_par']} mu {out['penalty_par'][0]:g}"
              f" n_t {out['table_nt']} (cosine) {out['table_poly_nt']} (Legendre)")
    passed = worst <= TOLERANCE and same
    print(f"largest difference {worst:.1e} (tolerance {TOLERANCE:.0e}); settings equal: {same}; "
          f"{'PASSED' if passed else 'FAILED'}; {time.time()-started:.0f} s")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
