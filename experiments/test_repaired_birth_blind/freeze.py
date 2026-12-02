"""Activity 44: the freeze. It records every setting, seed, rule, pin and file hash before any test scene exists.

It is activity 38's freeze record, made by activity 38's code on this activity's folder, with these added:
the proof that the pipeline is the frozen one (every file and every setting block of activity 38's freeze
is unchanged; only the seed differs); the repaired arm, with each of its files checked against its commit;
the four points and their wording; the ellipse set, with the grid the validation chose and its measured
differences; and the results of the tests before the freeze. It refuses to run if any main input exists,
and it writes freeze.json once, with a byte-identical copy in ellipses/, where activity 38's
require_freeze reads it for that set. --check prints the record and writes nothing.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/freeze.py [--check]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import argparse
import json
import subprocess
import sys

from experiments.test_repaired_birth_blind import pipeline as P
from experiments.test_repaired_birth_blind import points as PT

SC = P.configure("discs")
from experiments.test_off_distribution_cylinders import freeze as F38  # noqa: E402
from experiments.test_off_distribution_cylinders import report as RP  # noqa: E402
from experiments.test_repaired_birth_blind import fine_solver as FS  # noqa: E402
from experiments.test_repaired_birth_blind import read as RD  # noqa: E402

RP.SEED = P.RESAMPLING_SEED                      # as read.py sets it: the rules' seed, not the scene seed
# the repaired change's code outside this folder, and the one commit each file has
CODE_AT = {"experiments/start_bodies_inside_dense_discs/driver.py": "ad4808f80", "experiments/start_bodies_inside_dense_discs/births.py": "ad4808f80",
           "experiments/start_bodies_inside_dense_discs/rows.py": "ad4808f80", "experiments/repair_the_weak_disc_birth/repair.py": "d9502d13f"}
OUTSIDE = ("plot_results.py",)                   # the figure script decides nothing and stays outside the freeze
SAME = ("pixel_solver", "bounds", "methods", "format_check", "reading", "outside_code", "saved_maps_reproduced")
DATA_SET_LABEL = dict(dataset=P.DATASET, release_sha256=P.NO_RELEASE, note="one label for both sets, true of both; no input file names its set")
COMMANDS = ["pipeline.py make_scenes", "make_ellipses.py", "pipeline.py hash_truth",
            "pipeline.py run_networks --release april --groups control control_twin", "pipeline.py run_networks --release october --groups control control_twin",
            "pipeline.py check_format", "fine_solver.py --refine",
            "for each set S: pipeline.py --set S run_networks --release april; ... --release october; pipeline.py --set S run_bim; "
            "pipeline.py --set S run_fit --workers N; run_repaired.py --set S --workers N; run_selectors.py --set S; pipeline.py --set S lock_outputs",
            "for each set S: pipeline.py --set S score; read.py --set S", "plot_results.py (outside the freeze)"]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=SC.ROOT, text=True).strip()


def own_sources():
    """This activity's scripts, but for the figure script."""
    return {str(p.relative_to(SC.ROOT)): SC.file_sha(p) for p in sorted((SC.ROOT/P.HERE).glob("*.py")) if p.name not in OUTSIDE}


def at_its_commit(name, commit):
    """The file's hash, if it equals the file at its one commit."""
    digest = SC.file_sha(SC.ROOT/name)
    if SC.sha(subprocess.check_output(["git", "show", f"{commit}:{name}"], cwd=SC.ROOT)) != digest:
        raise SystemExit(f"{name} is not the file at {commit}.")
    return digest


def record():
    base, old = F38.record(), SC.read_json(P.RUN_38/"freeze.json")
    # the pipeline is the frozen one: the same files, the same setting blocks, the same scene rule but for the seed
    if base["source_sha256"] != old["source_sha256"]:
        changed = sorted(n for n in set(base["source_sha256"]) | set(old["source_sha256"]) if base["source_sha256"].get(n) != old["source_sha256"].get(n))
        raise SystemExit(f"Changed since activity 38's freeze: {changed}")
    different = [key for key in SAME if base[key] != old[key]]
    different += [f"scenes.{k}" for k in base["scenes"] if k != "seed" and base["scenes"][k] != old["scenes"][k]]   # the data set label is not a setting of the record
    if different:
        raise SystemExit(f"Settings differ from activity 38's freeze: {different}")
    code = {name: at_its_commit(name, commit) for name, commit in CODE_AT.items()}
    tests = {name: SC.read_json(P.RUN/"tests"/name) for name in ("repaired_runner.json", "selector_runner.json", "fine_solver_validation.json", "fine_solver_worst_cases.json")}
    runner, selector, validation, worst = tests.values()
    if (not runner["passed"] or runner["rows"] != 56 or not selector["passed"] or validation["chosen_factor"] is None or not worst["passes"]
            or worst["factor"] != validation["chosen_factor"] or not validation["open_ellipses"]["passes"]):
        raise SystemExit("A test before the freeze has not passed: the runner, the selector, or the finer solver's two checks.")
    done = subprocess.run([sys.executable, "-m", "pytest", f"{P.HERE}/test_blind.py", "-q"], cwd=SC.ROOT, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"test_blind.py fails:\n{done.stdout[-1500:]}")
    chosen = next(s for s in validation["sizes_tried"] if s["factor"] == validation["chosen_factor"])
    from experiments.repair_the_weak_disc_birth import repair as REPAIR
    base.update(
        schema="blind-freeze/1",
        activity_38=dict(freeze_sha256=SC.file_sha(P.RUN_38/"freeze.json"), unchanged_files=len(old["source_sha256"]),
                         unchanged_blocks=[*SAME, "scenes, but for the seed"],
                         fixed_files_copied={name: SC.file_sha(P.RUN/name) for name in P.FIXED},
                         left_out="the locked-range control rows: the generator writes them and no method runs on them"),
        seeds=dict(scenes=P.SEED, throwaway=P.THROWAWAY_SEED, fallback_if_a_draw_or_a_solve_fails=P.FALLBACK_SEED, resampling=P.RESAMPLING_SEED,
                   ellipse_stream=P.ELLIPSE_STREAM),
        arms=dict(fit="activity 38's run_fit.py through pipeline.py: bounded_raw, last_accepted, the file's range",
                  repaired=dict(runner=f"{P.HERE}/run_repaired.py", birth=REPAIR.RULE, accept=REPAIR.ACCEPT, code_sha256=code, code_as_at_commit=CODE_AT,
                                never_called="driver.one and driver.main: after repair.install() they write into activity 43's run folder"),
                  selectors=dict(rule="activity 38's run_selector.select, once per fit with the same April map", methods=P.FITS),
                  comparators=list(RP.COMPARATORS), every_method=list(P.METHODS), on="every row of both sets"),
        ellipses=dict(
            folder=P.ELLIPSES, groups={g: dict(permittivity_shift=s, noise_level=n) for g, (s, n) in P.ELLIPSE_GROUPS.items()},
            geometries=SC.PER_COUNT*len(SC.COUNTS), body_counts=list(SC.COUNTS),
            draw="numpy default_rng([seed, 44, geometry]); per body: equivalent radius, axis ratio, angle of the long axis, centre x, centre y, permittivity",
            noise_draw="numpy default_rng([seed, 44, geometry, 1]).standard_normal((2, 32, 16)), shared by both groups",
            axis_ratio=[1.5, 2.0], smallest_gap_pixels=SC.MIN_GAP_PIXELS, edge_points=720, tries=SC.TRIES,
            truth_map="a node of the 64 x 64 grid takes the permittivity of the ellipse it lies in",
            forward=dict(solver="fine_solver.block: NativeOperator on a finer grid, with activity 38's step limit", factor=validation["chosen_factor"],
                         cells=validation["chosen_cells"], sub_points_per_cell=FS.SUB, sizes_in_order=[64*f for f in FS.FACTORS],
                         limits_against_the_exact_series=validation["limits"],
                         validation_on_open_circles={g: {k: b[k] for k in ("rows", "median", "largest", "most_steps", "passes")} for g, b in chosen["by_group"].items()},
                         doubling_on_open_circles={k: v for k, v in chosen["doubling_on_open_circles"].items()},
                         ellipse_limits=validation["ellipse_limits"],
                         hand_made_ellipses={k: worst[k] for k in ("median", "largest", "most_steps", "passes", "against_cells")},
                         open_ellipses_from_the_throwaway_seed={g: {k: b[k] for k in ("rows", "median", "largest", "most_steps", "passes")}
                                                                for g, b in validation["open_ellipses"]["by_group"].items()},
                         validation_sha256=SC.file_sha(FS.VALIDATION), worst_cases_sha256=SC.file_sha(FS.WORST_CASES),
                         refinement_check="after the freeze, before any fit: the rows as made against twice the grid, within the ellipse limits per group; "
                                          "if it fails no method runs on the ellipse set"),
            reading_sentences=dict(note="the verdicts are activity 38's code's; these sentences are the plan's",
                                   words=RD.ELLIPSE_WORDS, ending=RD.ELLIPSE_NOTE),
            throwaway_outputs_manifest_sha256=SC.file_sha(P.run_root_of("ellipses", True)/"outputs_manifest.json")),
        primary=dict(rule="points.rule: activity 42's four points, the committed fit against the repaired fit", resamples=PT.RESAMPLES, seed=PT.SEED,
                     guard_all=PT.GUARD_ALL, guard_group=PT.GUARD_GROUP, guard_control=PT.GUARD_CONTROL, dense_groups={k: list(v) for k, v in PT.DENSE.items()},
                     wording=PT.WORDS, a_failed_guard="wins over whatever the intervals say",
                     secondary=dict(line="the selector on the committed fit minus the selector on the repaired fit, over the disc rows",
                                    wording=list(PT.UNDER_SELECTOR.values()))),
        data_set_label=DATA_SET_LABEL,
        truth=dict(manifest=P.TRUTH_MANIFEST, rule="written by pipeline.py hash_truth for both sets and committed with the input manifests, before any method runs; "
                                                   "the score step refuses a set whose truth differs from it"),
        tests=dict(test_blind=done.stdout.strip().splitlines()[-1],
                   repaired_runner={k: runner[k] for k in ("rows", "identical", "by_part", "rows_with_a_kept_pair", "rows_whose_first_body_is_first_born", "passed")},
                   selector_runner={k: selector[k] for k in ("rows", "identical", "passed")},
                   development_reading_sha256=SC.file_sha(P.RUN/"tests/development_reading.json")),
        commands=[f"{P.HERE}/{c}" for c in COMMANDS], outside_the_freeze=[f"{P.HERE}/{n}" for n in OUTSIDE],
        source_sha256={**base["source_sha256"], **code, **own_sources()})
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="print the record; write nothing")
    args = parser.parse_args()
    roots = [P.run_root_of(which) for which in P.SETS]
    if any((root/"inputs").exists() for root in roots):
        raise SystemExit("Main inputs exist: a freeze must come before any test scene.")
    if not args.check and any((root/"freeze.json").exists() for root in roots):
        raise SystemExit("freeze.json exists: the freeze is made once.")
    frozen = record()
    if args.check:
        shown = dict(frozen, source_sha256=f"{len(frozen['source_sha256'])} files")
        shown["scenes"] = dict(shown["scenes"], control_ranges="...")
        shown["format_check"] = dict(shown["format_check"], reference="...")
        shown["outside_code"] = "..."
        print(json.dumps(shown, indent=1))
        return
    dirty = git("status", "--porcelain", "--", P.HERE, F38.HERE, P.PLAN, *CODE_AT, *F38.SHARED, "solvers/bem_inverse",
                *[f":(exclude){P.HERE}/{n}" for n in OUTSIDE])
    if dirty:
        raise SystemExit(f"Commit these before the freeze:\n{dirty}")
    for root in roots:                                             # one record, written twice: activity 38's require_freeze reads it from the run root
        SC.write_json(root/"freeze.json", frozen)
    print("freeze.json written, with its copy in ellipses/: commit and push both before any test scene is made.")


if __name__ == "__main__":
    main()
