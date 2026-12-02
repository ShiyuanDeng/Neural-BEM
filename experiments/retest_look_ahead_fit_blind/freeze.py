"""Activity 40: the freeze. It records every setting, seed, rule, pin and file hash before any test scene exists.

It is activity 38's freeze record, made by activity 38's code on this activity's folder, with three things
added: the proof that the pipeline is the frozen one (every file and every setting block of activity 38's
freeze is unchanged; only the seed differs), the look-ahead arm and the primary rule, and the results of
the tests before the freeze. It refuses to run if the main inputs exist, and it writes freeze.json once.
Every later script of the main run checks that this file is committed and that no hashed file changed.
--check prints the record and writes nothing.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/retest_look_ahead_fit_blind/freeze.py [--check]
Rules: docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md.
"""
import argparse
import json
import subprocess
import sys

from experiments.retest_look_ahead_fit_blind import gain as G
from experiments.retest_look_ahead_fit_blind import pipeline as P

SC = P.configure()
from experiments.test_off_distribution_cylinders import freeze as F38  # noqa: E402
from experiments.test_off_distribution_cylinders import report as RP  # noqa: E402

RP.SEED = P.RESAMPLING_SEED                      # as read.py sets it: the rules' seed, not the scene seed
DRIVER, DRIVER_COMMIT = "experiments/find_why_the_fit_drops_discs/driver.py", "a88cf8022"
OUTSIDE = ("plot_results.py",)                   # the figure script decides nothing and stays outside the freeze
SAME = ("pixel_solver", "bounds", "methods", "format_check", "reading", "outside_code", "saved_maps_reproduced")
TESTS = ("look_ahead_runner.json", "selector_runner.json")
COMMANDS = ["pipeline.py make_scenes", "pipeline.py run_networks --release april --groups control control_twin",
            "pipeline.py run_networks --release october --groups control control_twin", "pipeline.py check_format",
            "pipeline.py run_networks --release april", "pipeline.py run_networks --release october", "pipeline.py run_bim",
            "pipeline.py run_fit --workers N", "run_look_ahead.py --workers N", "run_selectors.py", "pipeline.py lock_outputs",
            "pipeline.py score", "read.py", "plot_results.py (outside the freeze)"]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=SC.ROOT, text=True).strip()


def own_sources():
    """This activity's scripts, but for the figure script."""
    return {str(p.relative_to(SC.ROOT)): SC.file_sha(p) for p in sorted((SC.ROOT/P.HERE).glob("*.py")) if p.name not in OUTSIDE}


def record():
    base, old = F38.record(), SC.read_json(P.RUN_38/"freeze.json")
    # the pipeline is the frozen one: the same files, the same setting blocks, the same scene rule but for the seed
    if base["source_sha256"] != old["source_sha256"]:
        changed = sorted(n for n in set(base["source_sha256"]) | set(old["source_sha256"]) if base["source_sha256"].get(n) != old["source_sha256"].get(n))
        raise SystemExit(f"Changed since activity 38's freeze: {changed}")
    different = [key for key in SAME if base[key] != old[key]]
    different += [f"scenes.{k}" for k in base["scenes"] if k != "seed" and base["scenes"][k] != old["scenes"][k]]
    if different:
        raise SystemExit(f"Settings differ from activity 38's freeze: {different}")
    driver = SC.file_sha(SC.ROOT/DRIVER)
    if SC.sha(subprocess.check_output(["git", "show", f"{DRIVER_COMMIT}:{DRIVER}"], cwd=SC.ROOT)) != driver:
        raise SystemExit("The driver is not the file that ran activity 39's 360 look-ahead rows.")
    tests = {}
    for name in TESTS:
        tests[name] = SC.read_json(P.RUN/"tests"/name)
        if not tests[name]["passed"]:
            raise SystemExit(f"tests/{name}: not passed.")
    done = subprocess.run([sys.executable, "-m", "pytest", f"{P.HERE}/test_retest.py", "-q"], cwd=SC.ROOT, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"test_retest.py fails:\n{done.stdout[-1500:]}")
    base.update(
        schema="retest-freeze/1",
        activity_38=dict(freeze_sha256=SC.file_sha(P.RUN_38/"freeze.json"), unchanged_files=len(old["source_sha256"]),
                         unchanged_blocks=[*SAME, "scenes, but for the seed"],
                         fixed_files_copied={name: SC.file_sha(P.RUN/name) for name in P.FIXED},
                         left_out="the locked-range control rows: the generator writes them and no method runs on them"),
        seeds=dict(scenes=P.SEED, throwaway=P.THROWAWAY_SEED, fallback_if_the_draw_or_the_series_fails=P.FALLBACK_SEED, resampling=P.RESAMPLING_SEED),
        arms=dict(fit="activity 38's run_fit.py through pipeline.py: bounded_raw, last_accepted, the file's range",
                  look_ahead=dict(runner=f"{P.HERE}/run_look_ahead.py", driver=DRIVER, switch="look_ahead", driver_sha256=driver, driver_as_at_commit=DRIVER_COMMIT),
                  selectors=dict(rule="activity 38's run_selector.select, once per fit with the same April map", methods=P.FITS),
                  comparators=list(RP.COMPARATORS), every_method=list(P.METHODS)),
        primary=dict(rule="gain.rule: activity 39's rule", base="fit", change="look_ahead", resamples=G.RESAMPLES, seed=G.SEED,
                     guard_all=G.GUARD_ALL, guard_group=G.GUARD_GROUP, wording=[G.HOLDS, G.NOT_SHOWN, G.BEHIND, G.GUARD_FAILS],
                     secondary=dict(line="the selector on the committed fit minus the selector on the look-ahead fit", wording=list(G.UNDER_SELECTOR.values()))),
        tests=dict(test_retest=done.stdout.strip().splitlines()[-1],
                   look_ahead_runner={k: tests[TESTS[0]][k] for k in ("rows", "identical", "rows_with_a_kept_pair", "passed")},
                   selector_runner={k: tests[TESTS[1]][k] for k in ("rows", "identical", "passed")},
                   development_reading_sha256=SC.file_sha(P.RUN/"tests/development_reading.json")),
        commands=[f"{P.HERE}/{c}" for c in COMMANDS], outside_the_freeze=[f"{P.HERE}/{n}" for n in OUTSIDE],
        source_sha256={**base["source_sha256"], DRIVER: driver, **own_sources()})
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="print the record; write nothing")
    args = parser.parse_args()
    if (P.RUN/"inputs").exists():
        raise SystemExit("The main inputs exist: a freeze must come before any test scene.")
    if not args.check and (P.RUN/"freeze.json").exists():
        raise SystemExit("freeze.json exists: the freeze is made once.")
    frozen = record()
    if args.check:
        shown = dict(frozen, source_sha256=f"{len(frozen['source_sha256'])} files")
        shown["scenes"] = dict(shown["scenes"], control_ranges="...")
        shown["format_check"] = dict(shown["format_check"], reference="...")
        shown["outside_code"] = "..."
        print(json.dumps(shown, indent=1))
        return
    dirty = git("status", "--porcelain", "--", P.HERE, F38.HERE, P.PLAN, DRIVER, *F38.SHARED, "solvers/bem_inverse",
                *[f":(exclude){P.HERE}/{n}" for n in OUTSIDE])
    if dirty:
        raise SystemExit(f"Commit these before the freeze:\n{dirty}")
    SC.write_json(P.RUN/"freeze.json", frozen)
    print("freeze.json written: commit and push it before any test scene is made.")


if __name__ == "__main__":
    main()
