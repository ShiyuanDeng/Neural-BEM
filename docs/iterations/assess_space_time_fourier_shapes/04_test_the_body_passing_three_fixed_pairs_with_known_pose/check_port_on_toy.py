"""Activity 04, before the go: setting C (turns 0 and 1), ported, on the toy's own forward model.

1. Setting C as ``verify_settings.py`` runs it: one rigid shape for the window, the two frame-wise
   methods and the change penalty on their grids, the table with the two-cycle time functions
   {1, t, cos and sin of 2 pi 2 m t}, m up to 1, 2 and 3 (4, 6 and 8 terms), seeds 0 to 5. The ported
   methods must equal **the toy code as shipped, run here** (every per-frame error, tuned setting
   and misfit). The toy run here against its saved results is reported beside it, without a pass rule.
2. The cosine table, which the toy does not run for setting C and the instructions ask for as a
   comparison: ported, on the toy's model, with 4, 6, 8 and 10 terms. This only shows which counts
   are worth running; it is written to ``toy_cosine_counts.json`` beside this file.
3. The toy's own answer to "does turning help the lower half of the body?": the one-way error of the
   two-cycle table on the half of the true boundary whose outward normal points up in the body's own
   frame (towards the antennas at closest approach when the body does not turn) and on the lower half.

The slot of the ported methods is filled with the toy's ``frame_forward`` (far-field stand-in, four
wavenumbers). No project solver is called. Run it isolated, from inside a scratch copy of the toy
code that has a ``results`` folder (the toy writes its seed-0 curves there by relative path):

    cd <scratch copy of toy-checks> && python -I <this file> . <toy-checks/results with the saved JSON>
"""
import json
import os
import sys
import time
from multiprocessing import get_context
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
from experiments.fit_space_time_shapes import methods as PORT  # noqa: E402

TOLERANCE = 1e-8
CASES, SEEDS = dict(C0=0.0, C1=1.0), range(6)
HARMONICS, COSINE_TERMS = (1, 2, 3), (4, 6, 8, 10)     # verify_settings.setting("C0"); the cosine counts are this check's
WORKERS = 3


class ToyModel(PORT.Model):
    """The toy's forward model in the port's slot, with the toy's own order of operations."""
    wavenumbers, stages, sweep_stages = stb.KES, stb.STAGES, stb.SWEEP_STAGES

    def check(self, x):
        return stb.curve_of(x)

    def forward(self, x, fr, wt):
        return stb.frame_forward(x, fr)

    def linearize(self, x, fr, wt):
        return stb.frame_forward(x, fr, jac=True)

    def reduce(self, Jh, scale, sl):
        return (Jh*scale[:, None])@sl["Nrm"]


def run_port(job):
    """Setting C as verify_settings.run_case runs it, with the ported functions; then the cosine tables."""
    name, seed = job
    PORT.use(ToyModel())
    truth, frames = scenes.truthC, scenes.frames_C(turns=CASES[name])
    clean = [stb._truth_job((truth, fr)) for fr in frames]
    P, x0 = PORT.Problem(frames, clean, 0.05, seed, lambda fr: truth.dense(fr.t)), PORT.circle_x(1.0)
    rigid = np.tile(PORT.run_static(P, x0, list(range(P.W))), (P.W, 1))
    out = dict(name=name, seed=seed, static=P.errs(rigid), static_halves=P.sides(rigid).mean(axis=0).tolist())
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
    for key, bases in (("table", [PORT.four_time(P.tt, n, scenes.CYC) for n in HARMONICS]),
                       ("cosine", [PORT.cos_time(P.tt, n) for n in COSINE_TERMS])):
        tab = []
        for Z in bases:
            X, mis = PORT.run_table(P, x0, Z, nit=(40,), stages=(len(stb.KES),), X0=PORT.proj(Xstart, Z))
            tab.append((int(Z.shape[1]), float(mis), P.errs(X), P.sides(X).mean(axis=0).tolist()))
        pick = tab[PORT.pick_time_terms([t[1] for t in tab])]
        out[key + "_halves"] = pick[3]
        out[key], out[key + "_nt"], out[key + "_misfit"] = pick[2], pick[0], pick[1]
        out[key + "_all"] = [(t[0], t[1], float(t[2].mean())) for t in tab]
    return out


def run_toy(job):
    return verify_settings.run_case(job)


def largest(a, b):
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b))))


def main():
    started = time.time()
    saved = {(r["name"], r["seed"]): r for r in json.load(open(SAVED/"check2_AC0C1D.json")) if r["name"] in CASES}
    jobs = [(name, seed) for name in CASES for seed in SEEDS]
    with get_context("fork").Pool(WORKERS) as pool:
        port = dict(zip(jobs, pool.map(run_port, jobs, chunksize=1)))
        toy = dict(zip(jobs, pool.map(run_toy, jobs, chunksize=1)))
    keys, worst, same = ("static", "alone", "sweep", "penalty", "table"), 0.0, True
    print("1. setting C on the toy's forward model: ported methods against the toy as shipped, run here")
    print("case seed | port against the toy run here, largest per-frame error difference: static, alone, sweep, penalty, table | "
          "settings, time terms and misfits equal | the toy run here against its saved results, same columns")
    for job in jobs:
        out, here, ref = port[job], toy[job], saved[job]
        diffs = [largest(out[k], here[k]) for k in keys]
        equal = (out["alone_par"] == here["alone_par"] and out["sweep_par"] == here["sweep_par"]
                 and out["penalty_par"][0] == here["penalty_par"][0] and abs(out["penalty_par"][1] - here["penalty_par"][1]) < TOLERANCE
                 and out["table_nt"] == here["table_nt"] and abs(out["table_misfit"] - here["table_misfit"]) < TOLERANCE
                 and all(a[0] == b[0] and abs(a[1] - b[1]) < TOLERANCE and abs(a[2] - b[2]) < TOLERANCE
                         for a, b in zip(out["table_all"], here["table_all"])))
        worst, same = max(worst, *diffs), same and equal
        print(f"   {job[0]} {job[1]} | " + " ".join(f"{d:.1e}" for d in diffs) + f" | {equal} | "
              + " ".join(f"{largest(here[k], ref[k]):.1e}" for k in keys))
    print("\n2. six-seed means on the toy's model (rows 2 to 4 tuned against the truth, as the toy reports them), and the cosine table")
    print("case | static | alone | sweep | penalty | two-cycle table (terms by seed) | cosine table by the misfit rule (terms by seed) | "
          "cosine table at each count: terms, misfit/noise, error (seed means)")
    summary = {}
    for name in CASES:
        rs = [port[(name, seed)] for seed in SEEDS]
        mean = lambda key: float(np.mean([np.mean(r[key]) for r in rs]))
        counts = [(n, float(np.mean([r["cosine_all"][i][1] for r in rs])), float(np.mean([r["cosine_all"][i][2] for r in rs])))
                  for i, n in enumerate(COSINE_TERMS)]
        summary[name] = dict(static=mean("static"), alone_tuned=mean("alone"), sweep_tuned=mean("sweep"), penalty_tuned=mean("penalty"),
                             table=mean("table"), table_terms=[r["table_nt"] for r in rs], cosine=mean("cosine"),
                             cosine_terms=[r["cosine_nt"] for r in rs], cosine_by_count=counts,
                             tuned=dict(alone=[r["alone_par"] for r in rs], sweep=[r["sweep_par"] for r in rs],
                                        penalty=[r["penalty_par"][0] for r in rs]))
        s = summary[name]
        print(f"   {name} | {s['static']:.4f} | {s['alone_tuned']:.4f} | {s['sweep_tuned']:.4f} | {s['penalty_tuned']:.4f} | {s['table']:.4f} "
              f"{s['table_terms']} | {s['cosine']:.4f} {s['cosine_terms']} | " + "; ".join(f"{n}: {m:.2f}, {e:.4f}" for n, m, e in counts))
    print("\n3. one-way error on the upper and the lower half of the body (body-fixed; seed means): rigid shape, two-cycle table, cosine table")
    for name in CASES:
        rs = [port[(name, seed)] for seed in SEEDS]
        halves = {key: np.mean([r[key + "_halves"] for r in rs], axis=0) for key in ("static", "table", "cosine")}
        summary[name]["halves_upper_lower"] = {key: value.tolist() for key, value in halves.items()}
        print(f"   {name} | " + " | ".join(f"{key}: upper {v[0]:.4f}, lower {v[1]:.4f}" for key, v in halves.items()))
    lower = [summary[name]["halves_upper_lower"]["table"][1] for name in CASES]
    print(f"   two-cycle table, lower half: not turning over turning = {lower[0]/lower[1]:.2f}")
    target = Path(__file__).with_name("toy_cosine_counts.json")
    target.write_text(json.dumps(dict(note="Ported methods on the toy's own forward model, setting C, seeds 0 to 5, 5% noise. "
                                           "Written by check_port_on_toy.py. No project solver.", cases=summary), indent=1))
    passed = worst <= TOLERANCE and same
    print(f"\nlargest difference of the port from the toy run here: {worst:.1e} (tolerance {TOLERANCE:.0e}); settings equal: {same}; "
          f"{'PASSED' if passed else 'FAILED'}; {time.time()-started:.0f} s on {WORKERS} processes; wrote {target.name}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
