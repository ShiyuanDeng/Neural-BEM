"""Activity 38: the data-format check on the control group, before any fit.

Field check: each control scene's clean series row of transmitter 0 against the release's kind of
forward solve (the pixel solver) on the scene's truth map. It passes if the median relative difference
is at most 0.10 and is lower than with the series row conjugated and with the receivers in the opposite
order. Network check: each network's mean image error on the one-disc control rows against its mean on
the open one-cylinder release rows at 5% noise, from saved scores. It passes if the two means differ by
at most 0.15, for the April and for the October network.

Reported with it, deciding nothing: the twin rows, the rows of two and three discs, and the field
check's numbers for the shifted groups. It reads truth, so no method may import it.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_off_distribution_cylinders/check_format.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import csv
import os
import sys

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

RESULTS = SC.ROOT/"results/multiple_interfaces"
OPEN_ROWS = RESULTS/"2026-12-02_diagnose_the_cylinder_misses/per_row.csv"
TOUCHING = RESULTS/"2026-12-02_diagnose_the_cylinder_misses/by_touching_cylinders.json"
FINAL_SCORES = RESULTS/"2026-12-01_run_final_single_view_comparison/scores/per_case.csv"
DEVELOPMENT_OCTOBER = RESULTS/"2026-12-01_single_view_development_baselines/scores/october.json"
FIELD_LIMIT, NETWORK_LIMIT = 0.10, 0.15
NETWORKS = ("april", "october")
RESAMPLES = 10000


def read_csv(path):
    with open(path) as handle:
        return list(csv.DictReader(handle))


def reference():
    """Saved image errors of each network on the open one-cylinder release rows at 5% noise."""
    opened = read_csv(OPEN_ROWS)
    one = sorted({r["case"] for r in opened if r["true_cylinders"] == "1"})
    april = {r["case"]: float(r["april_image_error"]) for r in opened if r["condition"] == "noisy" and r["case"] in one}
    october = {r["case"]: float(r["contrast_error"]) for r in read_csv(FINAL_SCORES)
               if r["condition"] == "evaluation_noise05" and r["arm"] == "october" and r["case"] in one}
    october.update({r["case"]: float(r["contrast_error"]) for r in SC.read_json(DEVELOPMENT_OCTOBER)["rows"]
                    if r["condition"] == "development_noise05" and r["method"] == "october" and r["case"] in one})
    apart = SC.read_json(TOUCHING)["groups"]["noisy"]["several, none touching"]

    def block(values, source):
        v = np.array(list(values.values()))
        return dict(rows=len(v), mean=float(v.mean()), standard_deviation=float(v.std(ddof=1)), cases=sorted(values), source=source)

    return dict(
        one_cylinder_cases=one,
        april=block(april, "activity 34 per_row.csv: noisy rows of the open one-cylinder scenes, april_image_error"),
        october=block(october, "activity 12 per_case.csv (evaluation_noise05) and development october.json (development_noise05): one-cylinder scenes, contrast_error"),
        april_several_none_touching=dict(rows=apart["rows"], mean=apart["april_mean"], source="activity 34 by_touching_cylinders.json, noisy"))


def interval(values, rng):
    """Mean and the 95% percentile interval of paired resamples."""
    v = np.asarray(values, float)
    if len(v) < 2:
        return dict(mean=float(v.mean()) if len(v) else None, low=None, high=None, rows=len(v))
    means = v[rng.integers(0, len(v), (RESAMPLES, len(v)))].mean(axis=1)
    return dict(mean=float(v.mean()), low=float(np.percentile(means, 2.5)), high=float(np.percentile(means, 97.5)), rows=len(v))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    from experiments.rescore_blind_tests.rescore import image_error
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    acq = SC.acquisition()
    scenes = {SC.scene_id(s["geometry"]): s for s in SC.read_json(run_root/"truth_scoring_only/scenes.json")["scenes"]}
    pixel_solver = SC.pixel_solver(acq)                          # this activity's step limit
    opposite = (-np.arange(32)) % 32

    def relative(a, b):
        return float(np.linalg.norm(a-b)/np.linalg.norm(b))

    field = {}
    for group in SC.GROUPS:
        rows = {}
        for sid in scenes:
            with np.load(run_root/"truth_scoring_only"/group/f"{sid}.npz", allow_pickle=False) as z:
                series, truth = z["clean_block"][:, 0], z["relative_permittivity"]
            try:
                pixel = pixel_solver.predict(truth-1.)[1][:, 0]
            except RuntimeError:                                 # the pixel solver did not converge within the limit
                rows[sid] = None
                continue
            rows[sid] = dict(as_stated=relative(series, pixel), conjugated=relative(series.conj(), pixel),
                             opposite_receiver_order=relative(series[opposite], pixel), forward_steps=pixel_solver.iterations[-1])
        solved = [r for r in rows.values() if r is not None]
        field[group] = dict(median={k: float(np.median([r[k] for r in solved])) for k in ("as_stated", "conjugated", "opposite_receiver_order")},
                            largest_as_stated=max(r["as_stated"] for r in solved), numerical_failures=len(rows)-len(solved),
                            largest_forward_steps=max(r["forward_steps"] for r in solved), rows=rows)
    median = field["control"]["median"]
    field_passes = bool(median["as_stated"] <= FIELD_LIMIT and median["as_stated"] < median["conjugated"]
                        and median["as_stated"] < median["opposite_receiver_order"] and not field["control"]["numerical_failures"])

    saved, rng = reference(), np.random.default_rng(SC.SEED)
    networks, network_passes = {}, True
    for name in NETWORKS:
        errors = {group: {} for group in ("control", "control_twin")}
        missing = []
        for group in errors:
            for sid in scenes:
                with np.load(run_root/"truth_scoring_only/control"/f"{sid}.npz", allow_pickle=False) as z:
                    truth = z["relative_permittivity"]
                path = SC.map_file(run_root, name, group, sid)
                if not path.exists():
                    missing.append(f"{group}/{sid}")
                errors[group][sid] = image_error(SC.load_map(path) if path.exists() else np.ones_like(truth), truth)
        by_count = {str(count): [errors["control"][sid] for sid, s in scenes.items() if s["discs"] == count] for count in SC.COUNTS}
        one_disc = float(np.mean(by_count["1"]))
        difference = one_disc-saved[name]["mean"]
        passes = bool(abs(difference) <= NETWORK_LIMIT and not missing)
        network_passes &= passes
        networks[name] = dict(
            one_disc_rows=len(by_count["1"]), one_disc_mean=one_disc, release_one_cylinder_mean=saved[name]["mean"],
            difference=difference, passes=passes, maps_missing=missing,
            mean_by_discs={count: float(np.mean(v)) for count, v in by_count.items()},
            twin=dict(note="series row minus pixel-solver row, same scene and noise; decides nothing",
                      series_mean=float(np.mean(list(errors["control"].values()))), pixel_mean=float(np.mean(list(errors["control_twin"].values()))),
                      paired_difference=interval([errors["control"][sid]-errors["control_twin"][sid] for sid in scenes], rng)),
            image_error=errors)
    record = dict(schema="format-check/1", plan=SC.PLAN, throwaway=bool(args.throwaway),
                  limits=dict(field_median=FIELD_LIMIT, network_mean_difference=NETWORK_LIMIT),
                  field=dict(passes=field_passes, control_median=median, forward_limit=SC.GMRES,
                             by_group={g: {k: f[k] for k in ("median", "largest_as_stated", "numerical_failures", "largest_forward_steps")} for g, f in field.items()},
                             rows={g: f["rows"] for g, f in field.items()}),
                  networks=networks, reference=saved, passed=bool(field_passes and network_passes),
                  decides=not args.throwaway, note="three throwaway geometries test the code and decide nothing" if args.throwaway else None)
    SC.write_json(run_root/"format_check.json", record)
    print("field, control median:", {k: round(v, 4) for k, v in median.items()}, "passes" if field_passes else "FAILS")
    for group, f in field.items():
        print(f"   {group:14s} median {f['median']['as_stated']:.4f} largest {f['largest_as_stated']:.4f} | pixel solver: most steps {f['largest_forward_steps']}, failures {f['numerical_failures']}")
    for name, n in networks.items():
        print(f"{name}: one-disc mean {n['one_disc_mean']:.3f} on {n['one_disc_rows']} rows; release {n['release_one_cylinder_mean']:.3f} on {saved[name]['rows']}; "
              f"difference {n['difference']:+.3f}", "passes" if n["passes"] else "FAILS", "| by discs", {c: round(v, 3) for c, v in n["mean_by_discs"].items()},
              "| twin: series", round(n["twin"]["series_mean"], 3), "pixel", round(n["twin"]["pixel_mean"], 3))
    print("format check:", "passed" if record["passed"] else "FAILED", "" if record["decides"] else "(throwaway: decides nothing)")
    return 0 if record["passed"] or args.throwaway else 1


if __name__ == "__main__":
    sys.exit(main())
