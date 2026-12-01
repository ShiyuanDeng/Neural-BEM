"""Air against a fitted core at the accepted boundary, for twelve saved endpoints of activity 19.

For each observation the saved outer curve, inner curve and host are kept. Three cores are evaluated: the saved
one (a reproducibility check), air at 1.00, and one number fitted to the 24 training receivers. The eight
held-back receivers are only read afterwards. Rules:
docs/iterations/recover_multiple_interfaces/20_check_the_core_estimate/plan.md.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/"results/multiple_interfaces/2026-12-01_test_the_fine_mesh"
RUN = ROOT/"results/multiple_interfaces/2026-12-01_check_the_core_estimate"
SCENES = (183, 271, 296)
NODES, BOUNDS, TIE, SAME_MODEL, SLOPE_STEP, MAX_ITERATIONS, CEILING = 64, (1., 2.5), .02, 1e-6, 1e-4, 50, 1.15
HELD = np.arange(3, 32, 4)
TRAIN = np.setdiff1d(np.arange(32), HELD)


def label(fitted_core, difference, resolved=True):
    """The plan's reading of fitted-minus-air on the held-back receivers. Incomplete evidence gets no sign."""
    if not resolved:
        return "unresolved"
    if abs(fitted_core-1.) <= SAME_MODEL or abs(difference) <= TIE:
        return "tie"
    return "air helps" if difference > 0 else "air hurts"


def follow_up_supported(rows):
    """Clean rows only: air ties or helps on at least two rings, and hurts on all three copies."""
    clean = [r for r in rows if r["noise_level"] == 0.]
    rings = sum(r["label"] in ("tie", "air helps") for r in clean if r["object"] == "ring")
    copies = sum(r["label"] == "air hurts" for r in clean if r["object"] == "copy")
    unresolved = [r["case"] for r in clean if r["label"] == "unresolved"]
    return dict(rings_where_air_ties_or_helps=rings, copies_where_air_hurts=copies, unresolved_clean_rows=unresolved,
                supported=None if unresolved else bool(rings >= 2 and copies == 3),
                note="withheld: incomplete evidence on a clean row" if unresolved else None)


def observations():
    cohort = json.loads((SOURCE/"cohort_source.json").read_text())["observations"]
    return {case: o for case, o in sorted(cohort.items()) if o["scene"] in SCENES}


def run():
    from bem_inverse import RegionScene, make_backend
    from bem_inverse.single_view import EXECUTION, _native_data, _subset
    from experiments.reconstruct_single_view.run import read_observation
    from scipy.optimize import minimize
    saved_calls = json.loads((SOURCE/"calls_original.json").read_text())["calls"]
    rows = []
    for case, observation in observations().items():
        with np.load(SOURCE/"inputs"/f"{case}.npz", allow_pickle=False) as archive:
            _, native, _, _, _, _ = read_observation(archive)
        result = json.loads((SOURCE/"cases/original"/case/"outer_plus_nested/result.json").read_text())
        record = result["scene"]
        data = _native_data(native)
        groups = {"train": _subset(native, *data, TRAIN), "held": _subset(native, *data, HELD)}
        counter = dict(forwards=0)

        def misfit(core, rows_name):
            scene = json.loads(json.dumps(record))
            scene["materials"]["core"] = float(core)
            context, forward = make_backend("nodal_kress", EXECUTION)
            try:
                field = forward(RegionScene.from_record(scene), groups[rows_name], contrast=None, resolution=NODES).prediction
            finally:
                context.close()
            counter["forwards"] += 1
            return float(np.linalg.norm(field-groups[rows_name].scattered)/np.linalg.norm(groups[rows_name].scattered))

        saved_core, host = record["materials"]["core"], record["materials"]["host"]
        reference = dict(train=result["training_replay"]["relative_residual"], held=saved_calls[case]["primary"]["nested_held"])
        saved, air = dict(train=misfit(saved_core, "train")), dict(train=misfit(1., "train"))      # training receivers only, so far
        before, started = counter["forwards"], perf_counter()

        def objective(x):
            return misfit(x[0], "train")**2

        def slope(x):                                   # central difference; one-sided at a bound, over the actual step
            low, high = max(BOUNDS[0], x[0]-SLOPE_STEP), min(BOUNDS[1], x[0]+SLOPE_STEP)
            return np.array([(misfit(high, "train")**2-misfit(low, "train")**2)/(high-low)])

        try:
            found = minimize(objective, [saved_core], jac=slope, method="L-BFGS-B", bounds=[BOUNDS], options=dict(maxiter=MAX_ITERATIONS))
            core, failure = float(found.x[0]), None
            if not np.isfinite(core):                   # a non-finite estimate is never forwarded as a scene
                core, failure = saved_core, "the search returned a non-finite core"
            elif not found.success:
                failure = f"the search did not converge: {found.message}"
            elif not np.isfinite(found.jac).all():
                failure = "the search returned a non-finite slope"
            core = float(np.clip(core, *BOUNDS))
        except Exception as error:                      # a failed search is kept; the saved core stands in and is flagged
            found, core, failure = None, saved_core, f"{type(error).__name__}: {error}"
        seconds, search_forwards = perf_counter()-started, counter["forwards"]-before
        fitted = dict(train=misfit(core, "train"))
        at_low, at_high = core <= BOUNDS[0]+SAME_MODEL, core >= BOUNDS[1]-SAME_MODEL
        inward = None                                   # one-sided slope of the training loss into the interval, at a bound
        if at_low or at_high:
            inside = core+SLOPE_STEP if at_low else core-SLOPE_STEP
            inward = (misfit(inside, "train")**2-fitted["train"]**2)/SLOPE_STEP
        # The training-only result is fixed above. Only now are the eight held-back receivers read.
        saved["held"], air["held"], fitted["held"] = misfit(saved_core, "held"), misfit(1., "held"), misfit(core, "held")
        difference = fitted["held"]-air["held"]
        reproduced = bool(abs(saved["train"]-reference["train"]) <= 1e-9 and abs(saved["held"]-reference["held"]) <= 1e-9)
        finite = bool(np.isfinite([core, *saved.values(), *air.values(), *fitted.values()]).all())
        resolved = bool(failure is None and finite and reproduced and fitted["train"] <= min(saved["train"], air["train"])+1e-9)
        rows.append(dict(case=case, scene=observation["scene"], object=observation["object"], noise_level=observation["noise_level"],
                         host=host, saved_core=saved_core, fitted_core=core, fitted_core_at_or_below_ceiling=bool(core <= CEILING),
                         saved_train=saved["train"], saved_held=saved["held"], saved_train_reference=reference["train"], saved_held_reference=reference["held"],
                         saved_reproduced=reproduced, all_values_finite=finite, resolved=resolved,
                         air_train=air["train"], air_held=air["held"], fitted_train=fitted["train"], fitted_held=fitted["held"],
                         held_difference_fitted_minus_air=difference, label=label(core, difference, resolved),
                         train_difference_fitted_minus_air=fitted["train"]-air["train"],
                         fitted_core_exactly_air=bool(core == 1.), search_failure=failure,
                         fitted_train_worse_than_saved_start=bool(fitted["train"] > saved["train"]+1e-9),
                         fitted_train_worse_than_air=bool(fitted["train"] > air["train"]+1e-9),
                         optimiser_message=None if found is None else str(found.message), optimiser_success=None if found is None else bool(found.success),
                         iterations=None if found is None else int(found.nit), final_slope=None if found is None else float(found.jac[0]),
                         on_lower_bound=bool(at_low), on_upper_bound=bool(at_high), inward_slope_of_training_loss_at_bound=inward,
                         search_forwards=search_forwards, search_seconds=seconds, total_forwards=counter["forwards"]))
        print(f"{case} s{observation['scene']} {observation['object']:4s} n{observation['noise_level']:<4} host {host:.3f} saved {saved_core:.3f} fitted {core:.3f} "
              f"held: saved {saved['held']:.3f} air {air['held']:.3f} fitted {fitted['held']:.3f} diff {difference:+.3f} {rows[-1]['label']} "
              f"| reproduced {rows[-1]['saved_reproduced']} | {rows[-1]['iterations']} it, {search_forwards} forwards, {seconds:.1f}s")
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN/"per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(schema="core-estimate-check/1", method_sha256=hashlib.sha256((RUN/"method.json").read_bytes()).hexdigest(),
                   all_saved_endpoints_reproduced=all(r["saved_reproduced"] for r in rows), follow_up=follow_up_supported(rows),
                   labels={f"{kind}/{level}": {name: sum(r["label"] == name for r in rows if r["object"] == kind and r["noise_level"] == level)
                                              for name in ("air helps", "tie", "air hurts", "unresolved")} for kind in ("ring", "copy") for level in (0., .05)},
                   forwards=sum(r["total_forwards"] for r in rows), search_seconds=sum(r["search_seconds"] for r in rows), observations=rows)
    (RUN/"results.json").write_text(json.dumps(summary, indent=1)+"\n")
    print(json.dumps({k: summary[k] for k in ("all_saved_endpoints_reproduced", "follow_up", "labels", "forwards")}, indent=1))


def method():
    """The frozen method and reading, written before any forward solve."""
    record = dict(schema="core-estimate-method/1", scenes=SCENES, observations=sorted(observations()), nodes_per_curve=NODES, core_bounds=BOUNDS,
                  optimiser="scipy L-BFGS-B on the squared relative misfit of the 24 training receivers; one start at the saved core; "
                            f"central-difference slope with step {SLOPE_STEP}, one-sided over the actual step at a bound; at most {MAX_ITERATIONS} iterations; "
                            "a one-start estimate, with the inward slope checked when it stops on a bound and flags if it ends worse on training than its start or than air",
                  fixed="outer curve, inner curve and host of each observation's saved activity 19 original nested endpoint",
                  training_receivers=TRAIN.tolist(), held_back_receivers=HELD.tolist(),
                  reading=f"difference = fitted minus air held-back misfit; tie if the fitted core is within {SAME_MODEL} of 1 or |difference| <= {TIE}; "
                          "air helps if above, air hurts if below; a follow-up is supported only if, on the clean rows, air ties or helps on at least "
                          "two of three rings and hurts on all three filled copies. The held-back receivers are read only after the training-only search "
                          "is fixed. A row with a failed or unconverged search, a non-finite value or slope, a saved endpoint that is not reproduced, or a fitted training misfit above "
                          "the saved start's or air's gets no sign; if a clean row is unresolved the aggregate reading is withheld",
                  code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"method.json").write_text(json.dumps(record, indent=1)+"\n")
    print("method sha256", hashlib.sha256((RUN/"method.json").read_bytes()).hexdigest())


def figure(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    surface, ink, muted, spine, blue, orange, green = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2", "#2a78d6", "#eb6834", "#1baf7a"
    rows = json.loads((RUN/"results.json").read_text())["observations"]
    order = sorted(rows, key=lambda r: (r["object"] != "ring", r["scene"], r["noise_level"]))
    fig, ax = plt.subplots(figsize=(9.4, 6.2), facecolor=surface)
    fig.subplots_adjust(left=.3, right=.82, top=.8, bottom=.12)
    ax.set_facecolor(surface)
    for i, r in enumerate(order[::-1]):
        ax.plot([r["air_held"], r["fitted_held"]], [i, i], color=spine, lw=2, zorder=1)
        ax.plot(r["air_held"], i, "o", color=blue, ms=9, markeredgecolor=surface, markeredgewidth=1.3, zorder=3, label="core fixed at air, 1.00" if i == 0 else None)
        ax.plot(r["fitted_held"], i, "s", color=orange, ms=9, markeredgecolor=surface, markeredgewidth=1.3, zorder=2, label="core fitted to the training receivers" if i == 0 else None)
        ax.plot(r["saved_held"], i, "|", color=green, ms=13, mew=2, zorder=4, label="saved endpoint" if i == 0 else None)
        ax.text(1.02, i, f"fitted core {r['fitted_core']:.2f} · {r['label']}", transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=ink)
    names = [f"scene {r['scene']} {'ring' if r['object'] == 'ring' else 'filled copy'}, {'clean' if r['noise_level'] == 0 else '5% noise'}" for r in order[::-1]]
    ax.set_yticks(range(len(order)), names)
    ax.tick_params(axis="y", labelcolor=ink, labelsize=9, length=0)
    ax.tick_params(axis="x", colors=muted, labelsize=8.5, color=spine)
    ax.axhline(5.5, color=spine, lw=1)
    ax.grid(True, axis="x", color=spine, linewidth=.5, alpha=.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(spine)
    ax.set_xlim(left=0)
    ax.set_xlabel("Misfit on the eight held-back receivers", color=muted, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=ink, loc="lower left", bbox_to_anchor=(-.44, 1.01), ncol=3)
    fig.text(.03, .94, "Air against a fitted core at the accepted boundary", fontsize=12.5, fontweight="bold", color=ink)
    fig.text(.03, .025, "Activity 19 original nested endpoints; outer curve, inner curve and host kept. Open scenes and receivers: a conditional diagnostic.",
             fontsize=8, color=muted)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=surface)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("method", "run", "figure"))
    parser.add_argument("--figure", type=Path, default=ROOT/"docs/iterations/recover_multiple_interfaces/20_check_the_core_estimate/figures/core_check.png")
    args = parser.parse_args()
    if args.command == "method":
        method()
    elif args.command == "run":
        run()
    else:
        figure(args.figure)
