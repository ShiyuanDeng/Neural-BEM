"""Activity 02, check 3: setting D and the information reading, ported, on the toy's own forward model.

1. Setting D as ``verify_settings.py`` runs it: one static shape for the window, the two frame-wise
   methods and the change penalty on their grids, the cosine table with 2, 3 and 4 time terms from
   the fixed-penalty start, seeds 0 to 5. The ported methods must equal **the toy code as shipped,
   run here in the same process** (every per-frame error, tuned setting and misfit).
   The difference between the toy run here and the toy's saved results
   (``toy-checks/results/check2_AC0C1D.json``) is reported beside it, without a pass rule: the two
   joint solves of setting D are so badly conditioned that they do not repeat to rounding on
   another machine.
2. The added reading (``experiments/fit_space_time_shapes/information.py``) must equal the toy's
   saved ``predicted`` and ``predicted_alone`` at seed 0, for settings D and B.

The slot of the ported methods is filled with the toy's ``frame_forward`` (far-field stand-in, four
wavenumbers). No project solver is called. Run it isolated, from inside a scratch copy of the toy
code that has a ``results`` folder (the toy writes its seed-0 curves there by relative path):

    cd <scratch copy of toy-checks> && python -I <this file> . <toy-checks/results with the saved JSON>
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
import verify_settings  # noqa: E402  (the toy)
from experiments.fit_space_time_shapes import information as INFO  # noqa: E402
from experiments.fit_space_time_shapes import methods as PORT  # noqa: E402

TOLERANCE = 1e-8
COSINE_TERMS_D = (2, 3, 4)                    # verify_settings.setting("D")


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


def problem(frames, seed):
    truth = scenes.truthA
    clean = [stb._truth_job((truth, fr)) for fr in frames]
    return PORT.Problem(frames, clean, 0.05, seed, lambda fr: truth.dense(fr.t))


def run_case(seed):
    """Setting D as verify_settings.run_case runs it, with the ported functions."""
    P, x0, out = problem(scenes.frames_D(), seed), PORT.circle_x(0.9), {}
    out["static"] = P.errs(np.tile(PORT.run_static(P, x0, list(range(P.W))), (P.W, 1)))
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
    tab = []
    for n in COSINE_TERMS_D:
        Z = PORT.cos_time(P.tt, n)
        X, mis = PORT.run_table(P, x0, Z, nit=(40,), stages=(len(stb.KES),), X0=PORT.proj(Xstart, Z))
        tab.append((int(Z.shape[1]), float(mis), P.errs(X)))
    pick = tab[PORT.pick_time_terms([t[1] for t in tab])]
    out["table"], out["table_nt"], out["table_misfit"] = pick[2], pick[0], pick[1]
    out["table_all"] = [(t[0], t[1], float(t[2].mean())) for t in tab]
    return out


def differences(out, ref):
    return [float(np.max(np.abs(np.asarray(out[k]) - np.asarray(ref[k])))) for k in ("static", "alone", "sweep", "penalty", "table")]


def same_choices(out, ref):
    return (out["alone_par"] == ref["alone_par"] and out["sweep_par"] == ref["sweep_par"]
            and out["penalty_par"][0] == ref["penalty_par"][0] and out["table_nt"] == ref["table_nt"]
            and abs(out["penalty_par"][1] - ref["penalty_par"][1]) < TOLERANCE
            and abs(out["table_misfit"] - ref["table_misfit"]) < TOLERANCE
            and all(a[0] == b[0] and abs(a[1] - b[1]) < TOLERANCE and abs(a[2] - b[2]) < TOLERANCE
                    for a, b in zip(out["table_all"], ref["table_all"])))


def check_methods(saved):
    print("1. setting D on the toy's forward model: ported methods against the toy as shipped, run here")
    print("seed | port against the toy run here, largest per-frame error difference: static, alone, sweep, penalty, cosine table"
          " | settings and time terms equal | the toy run here against its saved results, same columns | mean errors (port)")
    worst, same, drift = 0.0, True, np.zeros(5)
    for seed in range(6):
        out, here, ref = run_case(seed), verify_settings.run_case(("D", seed)), saved["D"][seed]
        diffs, equal, to_saved = differences(out, here), same_choices(out, here), differences(here, ref)
        worst, same, drift = max(worst, *diffs), same and equal, np.maximum(drift, to_saved)
        means = " ".join(f"{np.mean(out[k]):.4f}" for k in ("static", "alone", "sweep", "penalty", "table"))
        print(f"   {seed} | " + " ".join(f"{d:.1e}" for d in diffs) + f" | {equal} | " + " ".join(f"{d:.1e}" for d in to_saved)
              + f" | {means} | alone {out['alone_par']} sweep {out['sweep_par']} mu {out['penalty_par'][0]:g} n_t {out['table_nt']}"
              f" (saved: mu {ref['penalty_par'][0]:g} n_t {ref['table_nt']}, table {np.mean(ref['table']):.4f})")
    print("   the toy run here against its saved results, largest over the seeds: "
          + ", ".join(f"{name} {d:.1e}" for name, d in zip(("static", "alone", "sweep", "penalty", "table"), drift)))
    return worst, same


def check_information(saved):
    """The toy's seed-0 predictions: the table at its chosen cosine count, and each frame alone."""
    print("2. the information reading on the toy's forward model, against the toy's saved seed-0 predictions")
    print("setting | cosine terms | table noise part, floor, each frame alone, directions seen: port (toy) | largest difference")
    worst = 0.0
    for name, frames in (("D", scenes.frames_D()), ("B", scenes.frames_B()[0])):
        ref = saved[name][0]
        P = problem(frames, 0)
        fits, sensitivities = INFO.at_truth(P)
        table = INFO.table(P, fits, sensitivities, PORT.cos_time(P.tt, ref["table_nt"]))
        alone = INFO.alone(sensitivities)
        pairs = ((table["noise_part"], ref["pred_table_noise"]), (table["floor"], ref["pred_table_floor"]),
                 (alone["predicted_error"], ref["pred_alone"]), (alone["seen_mean"], ref["seen_alone"]))
        diff = max(abs(a - b) for a, b in pairs)
        worst = max(worst, diff)
        print(f"   {name} | {ref['table_nt']} | " + ", ".join(f"{a:.6f} ({b:.6f})" for a, b in pairs) + f" | {diff:.1e}"
              f" | table sees {table['seen']} of {table['unknowns']}; no data {INFO.no_data():.4f}")
    return worst


def main():
    PORT.use(ToyModel())
    started = time.time()
    saved = {"D": {r["seed"]: r for r in json.load(open(SAVED/"check2_AC0C1D.json")) if r["name"] == "D"},
             "B": {r["seed"]: r for r in json.load(open(SAVED/"check2_B.json"))}}
    worst, same = check_methods(saved)
    worst_information = check_information(saved)
    passed = worst <= TOLERANCE and same and worst_information <= TOLERANCE
    print(f"largest difference: methods {worst:.1e}, information {worst_information:.1e} (tolerance {TOLERANCE:.0e}); "
          f"settings equal: {same}; {'PASSED' if passed else 'FAILED'}; {time.time()-started:.0f} s")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
