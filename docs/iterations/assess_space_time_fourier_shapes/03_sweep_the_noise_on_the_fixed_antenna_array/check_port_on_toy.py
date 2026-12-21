"""Activity 03, before the go: setting A, ported, on the toy's own forward model; and the toy's noise sweep.

1. Setting A at 30% noise as the toy runs it (``verify_settings.py``: one static shape for the window,
   the two frame-wise methods and the change penalty on their grids, the cosine table with 2 to 6 time
   terms; ``verify_poly.py``: the Legendre table with 2 to 5), seeds 0 to 5. The ported methods must
   equal **the toy code as shipped, run here** (every per-frame error, tuned setting and misfit). The
   toy run here against its saved results is reported beside it, without a pass rule.
2. The same ported methods on the toy's model at the five noise levels of E2 (5, 10, 30, 60, 100%),
   seeds 0 to 5. The toy's saved results hold 30% only. This gives what the toy itself says about the
   sweep, and the setting each baseline's tuning picks most often at each level. It is written to
   ``toy_noise_sweep.json`` beside this file.

The slot of the ported methods is filled with the toy's ``frame_forward`` (far-field stand-in, four
wavenumbers). No project solver is called. Run it isolated, from inside a scratch copy of the toy
code that has a ``results`` folder (the toy writes its seed-0 curves there by relative path):

    cd <scratch copy of toy-checks> && python -I <this file> . <toy-checks/results with the saved JSON>
"""
import json
import os
import sys
import time
from collections import Counter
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
import verify_poly  # noqa: E402  (the toy)
import verify_settings  # noqa: E402  (the toy)
from experiments.fit_space_time_shapes import methods as PORT  # noqa: E402

TOLERANCE = 1e-8
NOISES, SEEDS, TOY_NOISE = (0.05, 0.1, 0.3, 0.6, 1.0), range(6), 0.30
COSINE_TERMS, LEGENDRE_TERMS = (2, 3, 4, 5, 6), (2, 3, 4, 5)       # verify_settings.setting("A"), verify_poly.py
WORKERS = 4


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


def run_port(job):
    """Setting A as verify_settings.run_case and verify_poly.run_case run it, with the ported functions."""
    noise, seed = job
    PORT.use(ToyModel())
    truth, frames = scenes.truthA, scenes.frames_A()
    clean = [stb._truth_job((truth, fr)) for fr in frames]
    P, x0 = PORT.Problem(frames, clean, noise, seed, lambda fr: truth.dense(fr.t)), PORT.circle_x(0.9)
    out = dict(noise=noise, seed=seed, static=P.errs(np.tile(PORT.run_static(P, x0, list(range(P.W))), (P.W, 1))))
    for meth, fn in (("alone", PORT.run_alone), ("sweep", PORT.run_sweep)):
        rows, pars = [], []
        for lam in PORT.LAMS:
            for nit in PORT.NITS:
                with np.errstate(all="ignore"):
                    rows.append(P.errs(fn(P, x0, lam, nit))); pars.append([float(lam), int(nit)])
        best = PORT.best_against_truth(rows, need_finite=True)
        out[meth], out[meth + "_par"] = rows[best], pars[best]
        out[meth + "_grid"] = {f"lam{lam:g}_nit{nit}": float(np.mean(row)) for (lam, nit), row in zip(pars, rows)}
    rows, misfits, Xstart = [], [], None
    for mu in PORT.MUS:
        X, mis = PORT.run_penalty(P, x0, mu)
        rows.append(P.errs(X)); misfits.append(float(mis))
        if mu == PORT.MU_START: Xstart = X
    best = PORT.best_against_truth(rows, need_finite=False)
    out["penalty"], out["penalty_par"] = rows[best], [float(PORT.MUS[best]), misfits[best]]
    out["penalty_grid"] = {f"mu{mu:g}": float(np.mean(row)) for mu, row in zip(PORT.MUS, rows)}
    for key, make, counts in (("table", PORT.cos_time, COSINE_TERMS), ("table_poly", PORT.leg_time, LEGENDRE_TERMS)):
        tab = []
        for n in counts:
            Z = make(P.tt, n)
            X, mis = PORT.run_table(P, x0, Z, nit=(40,), stages=(len(stb.KES),), X0=PORT.proj(Xstart, Z))
            tab.append((int(Z.shape[1]), float(mis), P.errs(X)))
        pick = tab[PORT.pick_time_terms([t[1] for t in tab])]
        out[key], out[key + "_nt"], out[key + "_misfit"] = pick[2], pick[0], pick[1]
        out[key + "_all"] = [(t[0], t[1], float(t[2].mean())) for t in tab]
    return out


def run_toy(seed):
    return verify_settings.run_case(("A", seed)), verify_poly.run_case(("A", seed))


def largest(a, b):
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b))))


def same_tables(a, b):
    return all(x[0] == y[0] and abs(x[1] - y[1]) < TOLERANCE and abs(x[2] - y[2]) < TOLERANCE for x, y in zip(a, b))


def check_at_toy_noise(port, toy, saved, saved_poly):
    print("1. setting A at 30% on the toy's forward model: ported methods against the toy as shipped, run here")
    print("seed | port against the toy run here, largest per-frame error difference: static, alone, sweep, penalty, cosine table, "
          "Legendre table | settings, time terms and misfits equal | the toy run here against its saved results, same columns")
    keys, worst, same, drift = ("static", "alone", "sweep", "penalty", "table"), 0.0, True, np.zeros(6)
    for seed in SEEDS:
        out, (here, here_poly), ref, ref_poly = port[seed], toy[seed], saved[seed], saved_poly[seed]
        diffs = [largest(out[k], here[k]) for k in keys] + [largest(out["table_poly"], here_poly["table_poly"])]
        equal = (out["alone_par"] == here["alone_par"] and out["sweep_par"] == here["sweep_par"]
                 and out["penalty_par"][0] == here["penalty_par"][0] and abs(out["penalty_par"][1] - here["penalty_par"][1]) < TOLERANCE
                 and out["table_nt"] == here["table_nt"] and abs(out["table_misfit"] - here["table_misfit"]) < TOLERANCE
                 and same_tables(out["table_all"], here["table_all"]) and out["table_poly_nt"] == here_poly["nt"]
                 and abs(out["table_poly_misfit"] - here_poly["misfit"]) < TOLERANCE and same_tables(out["table_poly_all"], here_poly["all"]))
        to_saved = [largest(here[k], ref[k]) for k in keys] + [largest(here_poly["table_poly"], ref_poly["table_poly"])]
        worst, same, drift = max(worst, *diffs), same and equal, np.maximum(drift, to_saved)
        print(f"   {seed} | " + " ".join(f"{d:.1e}" for d in diffs) + f" | {equal} | " + " ".join(f"{d:.1e}" for d in to_saved))
    print("   the toy run here against its saved results, largest over the seeds: "
          + ", ".join(f"{name} {d:.1e}" for name, d in zip(keys + ("Legendre table",), drift)))
    return worst, same


def most_often(pars):
    """The setting chosen in most seeds; ties go to the first in grid order, as the tuning itself does."""
    counts = Counter(tuple(p) for p in pars)
    top = max(counts.values())
    order = [(lam, nit) for lam in PORT.LAMS for nit in PORT.NITS] if len(pars[0]) == 2 else [(mu,) for mu in PORT.MUS]
    first = next(o for o in order if counts.get(tuple(float(v) if i == 0 else v for i, v in enumerate(o)), 0) == top)
    return list(first), top


def sweep_summary(results):
    print("\n2. the noise sweep on the toy's forward model, ported methods, seeds 0 to 5 (six-seed mean errors)")
    print("noise | static | alone, tuned | sweep, tuned | penalty, tuned | penalty mu 1e4 | cosine table (terms) | Legendre table (terms) "
          "| Legendre best with the truth | tuned most often: alone, sweep, mu")
    summary = {}
    for noise in NOISES:
        rs = [results[(noise, seed)] for seed in SEEDS]
        mean = lambda key: float(np.mean([np.mean(r[key]) for r in rs]))
        grids = {m: {name: float(np.mean([r[m + "_grid"][name] for r in rs])) for name in rs[0][m + "_grid"]}
                 for m in ("alone", "sweep", "penalty")}
        often = dict(alone=most_often([r["alone_par"] for r in rs]), sweep=most_often([r["sweep_par"] for r in rs]),
                     penalty=most_often([[r["penalty_par"][0]] for r in rs]))
        best_leg = float(np.mean([min(t[2] for t in r["table_poly_all"]) for r in rs]))
        summary[f"{noise:g}"] = dict(
            static=mean("static"), alone_tuned=mean("alone"), sweep_tuned=mean("sweep"), penalty_tuned=mean("penalty"),
            cosine_table=mean("table"), cosine_terms=[r["table_nt"] for r in rs], cosine_misfit=[r["table_misfit"] for r in rs],
            legendre_table=mean("table_poly"), legendre_terms=[r["table_poly_nt"] for r in rs],
            legendre_misfit=[r["table_poly_misfit"] for r in rs], legendre_best_with_truth=best_leg,
            legendre_all_seed0=rs[0]["table_poly_all"], grid_means=grids,
            tuned_by_seed=dict(alone=[r["alone_par"] for r in rs], sweep=[r["sweep_par"] for r in rs],
                               penalty=[r["penalty_par"][0] for r in rs]),
            tuned_most_often={m: dict(setting=v[0], seeds=v[1]) for m, v in often.items()})
        s = summary[f"{noise:g}"]
        print(f"   {noise:4.0%} | {s['static']:.4f} | {s['alone_tuned']:.4f} | {s['sweep_tuned']:.4f} | {s['penalty_tuned']:.4f} | "
              f"{grids['penalty']['mu10000']:.4f} | {s['cosine_table']:.4f} {s['cosine_terms']} | {s['legendre_table']:.4f} "
              f"{s['legendre_terms']} | {best_leg:.4f} | " + ", ".join(f"{m} {v[0]} in {v[1]}" for m, v in often.items()))
    return summary


def main():
    started = time.time()
    saved = {r["seed"]: r for r in json.load(open(SAVED/"check2_AC0C1D.json")) if r["name"] == "A"}
    saved_poly = {r["seed"]: r for r in json.load(open(SAVED/"check2b.json")) if r["name"] == "A"}
    jobs = [(noise, seed) for noise in NOISES for seed in SEEDS]
    with get_context("fork").Pool(WORKERS) as pool:
        results = dict(zip(jobs, pool.map(run_port, jobs, chunksize=1)))
        toy = dict(zip(SEEDS, pool.map(run_toy, list(SEEDS), chunksize=1)))
    worst, same = check_at_toy_noise({seed: results[(TOY_NOISE, seed)] for seed in SEEDS}, toy, saved, saved_poly)
    summary = sweep_summary(results)
    target = Path(__file__).with_name("toy_noise_sweep.json")
    target.write_text(json.dumps(dict(note="Ported methods on the toy's own forward model (far-field stand-in, four wavenumbers), "
                                           "setting A, seeds 0 to 5. Written by check_port_on_toy.py. No project solver.",
                                      noise=summary), indent=1))
    passed = worst <= TOLERANCE and same
    print(f"\nlargest difference of the port from the toy run here: {worst:.1e} (tolerance {TOLERANCE:.0e}); settings equal: {same}; "
          f"{'PASSED' if passed else 'FAILED'}; {time.time()-started:.0f} s on {WORKERS} processes; wrote {target.name}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
