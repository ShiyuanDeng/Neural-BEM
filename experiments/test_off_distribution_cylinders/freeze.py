"""Activity 38: the freeze. It records every setting, seed, range, pin and file hash before any test scene exists.

It refuses to run if the main inputs exist, and it writes freeze.json once. Every later script of the
main run checks that this file is committed and that no hashed file has changed. --check prints the
record and writes nothing; it is how the script is tested before the coordinator's go for the freeze.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_off_distribution_cylinders/freeze.py [--check]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone

from experiments.test_off_distribution_cylinders import check_format as CF
from experiments.test_off_distribution_cylinders import report as RP
from experiments.test_off_distribution_cylinders import scenes as SC

HERE = "experiments/test_off_distribution_cylinders"
SHARED = ("experiments/predict_separated_rods/cylinder_series.py",
          "experiments/reconstruct_single_view/run.py", "experiments/reconstruct_single_view/prior_correction.py",
          "experiments/single_view_development_baselines/classical_geometry.py", "experiments/single_view_development_baselines/classical.py",
          "experiments/single_view_development_baselines/classical_io.py", "experiments/single_view_development_baselines/neutral_comparators.py",
          "experiments/single_view_development_baselines/april_prior.py", "experiments/single_view_development_baselines/april_run.py",
          "experiments/single_view_development_baselines/april_settings.json", "experiments/single_view_development_baselines/portable_april.py",
          "experiments/single_view_development_baselines/october.py",
          "experiments/rescore_blind_tests/rescore.py", "experiments/reconstruct_a_released_ring/released_ring.py",
          "2D-MOM-ESI/src/mom_esi/solver.py")
REPRODUCE = (["run_networks.py", "--release", "april"], ["run_networks.py", "--release", "october"], ["run_bim.py"], ["run_selector.py"])
COMMANDS = ["check_worst_cases.py (before the freeze)", "make_scenes.py", "run_networks.py --release april --groups control control_twin", "run_networks.py --release october --groups control control_twin",
            "check_format.py", "run_networks.py --release april", "run_networks.py --release october", "run_bim.py", "run_fit.py --workers N",
            "run_selector.py", "lock_outputs.py", "score.py", "report.py", "plot_results.py"]


def sources():
    """Every file whose change would change a result: this activity's scripts, the frozen cores, the solver."""
    names = sorted(str(p.relative_to(SC.ROOT)) for p in (SC.ROOT/HERE).glob("*.py"))
    names += list(SHARED)
    names += sorted(str(p.relative_to(SC.ROOT)) for p in (SC.ROOT/"solvers/bem_inverse").rglob("*.py"))
    return {name: SC.file_sha(SC.ROOT/name) for name in names}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=SC.ROOT, text=True).strip()


def record():
    from experiments.reconstruct_single_view import prior_correction as PC
    from experiments.single_view_development_baselines import april_prior, neutral_comparators as frozen
    from experiments.test_off_distribution_cylinders import run_bim, run_fit, run_networks
    reproduced = {}
    for command in REPRODUCE:
        done = subprocess.run([sys.executable, f"{HERE}/{command[0]}", *command[1:], "--reproduce"], cwd=SC.ROOT, capture_output=True, text=True)
        if done.returncode or "reproduced exactly" not in done.stdout:
            raise SystemExit(f"{' '.join(command)}: the saved activity 12 maps are not reproduced.\n{done.stdout[-400:]}{done.stderr[-400:]}")
        reproduced[" ".join(command)] = done.stdout.strip().splitlines()[-1]
    april = april_prior.settings()
    wide = list(SC.WIDE)
    return dict(
        schema="off-distribution-freeze/1", utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        plan=SC.PLAN, plan_sha256=SC.file_sha(SC.ROOT/SC.PLAN), commit_before_freeze=git("rev-parse", "HEAD"),
        scenes=dict(seed=SC.SEED, draw="numpy default_rng([seed, 38, geometry]); per disc: radius, centre x, centre y, permittivity",
                    noise_draw="numpy default_rng([seed, 38, geometry, 1]).standard_normal((2, 32, 16)), shared by every group",
                    geometries=SC.PER_COUNT*len(SC.COUNTS), per_disc_count=SC.PER_COUNT, disc_counts=list(SC.COUNTS),
                    permittivity=list(SC.PERMITTIVITY), smallest_gap_pixels=SC.MIN_GAP_PIXELS, tries=SC.TRIES,
                    groups={g: dict(permittivity_shift=s, noise_level=n) for g, (s, n) in SC.GROUPS.items()},
                    input_variants=SC.VARIANTS, control_ranges=SC.read_json(SC.RUN/"control_ranges.json"),
                    control_ranges_sha256=SC.file_sha(SC.RUN/"control_ranges.json"), acquisition_sha256=SC.file_sha(SC.RUN/"acquisition.json"),
                    series=dict(order_step=SC.ORDER_STEP, field_change=SC.FIELD_CHANGE, interface_jump=SC.INTERFACE_JUMP,
                                order_limit="scenes.finite_order: the largest order the double range allows for the scene, at most "+str(SC.ORDER_CAP)),
                    failure="a draw with no separated scene in the tries, or a series that does not converge, stops make_scenes with no "
                            "input written; a new rule is frozen before any method sees a row"),
        pixel_solver=dict(forward_limit=SC.GMRES, used_by=["BIM, 10 updates", "the selector's replay", "the field check", "the twin rows"],
                          failed_rows_rule=f"a lead over a comparator that failed numerically on more than {SC.FAILED_ROWS} rows of a group "
                                           "reads 'the comparator failed numerically', not an advantage",
                          worst_cases_sha256=SC.file_sha(SC.RUN/"worst_cases/worst_cases.json")),
        bounds=dict(wide=wide, control_locked=list(SC.LOCKED)),
        methods=dict(
            fit=dict(runner="experiments/reconstruct_single_view/run.py", arm=run_fit.ARM, budget_endpoint=run_fit.ENDPOINT,
                     material_bounds=wide, box="the file's sampling box, -1 to 1 m"),
            selector=dict(rule="prior_correction._select: lower relative residual of the pixel-solver replay on all 32 receivers",
                          tie=PC.SETTINGS["selector_tie"], released_april_interval=PC.SETTINGS["released_april_interval"], range=wide,
                          no_fit_map="the network's map"),
            april=dict(method=april_prior.METHOD, **april_prior.core_pins(april), clamp=[april["advanced"]["output_lower_limit"], april["advanced"]["output_upper_limit"]]),
            october=dict(settings_sha256=frozen.OCTOBER_SETTINGS, adapter_sha256=frozen.OCTOBER_ADAPTER, provenance_sha256=frozen.OCTOBER_PROVENANCE,
                         runtime=run_networks.RUNTIME["october"], clip=None),
            bim=dict(name="BIM, 10 updates", settings_sha256=frozen.BIM_SETTINGS, contrast_limit=wide[1]-wide[0], python=run_bim.PYTHON)),
        format_check=dict(field_median_limit=CF.FIELD_LIMIT, network_mean_difference_limit=CF.NETWORK_LIMIT, reference=CF.reference()),
        reading=dict(ours=list(RP.OURS), comparators=list(RP.COMPARATORS), recovery_line=RP.RECOVERY, keeps_margin=RP.KEEPS,
                     resamples=RP.RESAMPLES, seed=RP.SEED, labels=RP.LABEL),
        saved_maps_reproduced=reproduced,
        outside_code=dict(
            note="hashes of the outside code the runners import; each runner checks them at every start, and the four reproductions above did",
            eispy2d=SC.read_json(frozen.BASELINES/"classical/settings.json")["settings"]["external_source_sha256"],
            april_release=dict(directory=april["release_directory"], files=april["source_sha256"]),
            october_release=(lambda r: dict(cache=r["cache_root"], commit=r["source_commit"], files=r["source_files_sha256"],
                                            checkpoint_sha256=r["checkpoint"]["sha256"]))(SC.read_json(frozen.BASELINES/"october/retrieval.json")),
            release_archive=dict(note="read in step 0 only, through neutral_inputs.load_archive, which checks this hash",
                                 sha256=SC.read_json(SC.RUN/"acquisition.json")["archive_sha256"])),
        throwaway=dict(seed=SC.THROWAWAY_SEED, outputs_manifest_sha256=SC.file_sha(SC.RUN/"throwaway/outputs_manifest.json"),
                       note="three geometries that test the code; their scores are never results"),
        commands=[f"{HERE}/{c}" for c in COMMANDS], source_sha256=sources())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="print the record; write nothing")
    args = parser.parse_args()
    if (SC.RUN/"inputs").exists():
        raise SystemExit("The main inputs exist: a freeze must come before any test scene.")
    if not args.check and (SC.RUN/"freeze.json").exists():
        raise SystemExit("freeze.json exists: the freeze is made once.")
    frozen = record()
    if args.check:
        shown = dict(frozen, source_sha256=f"{len(frozen['source_sha256'])} files")
        shown["scenes"] = dict(shown["scenes"], control_ranges="...")
        shown["format_check"] = dict(shown["format_check"], reference={k: {a: b for a, b in v.items() if a != "cases"} if isinstance(v, dict) else f"{len(v)} cases"
                                                                       for k, v in frozen["format_check"]["reference"].items()})
        print(json.dumps(shown, indent=1))
        return
    dirty = git("status", "--porcelain", "--", HERE, SC.PLAN, *SHARED, "solvers/bem_inverse")
    if dirty:
        raise SystemExit(f"Commit these before the freeze:\n{dirty}")
    SC.write_json(SC.RUN/"freeze.json", frozen)
    print("freeze.json written: commit and push it before any test scene is made.")


if __name__ == "__main__":
    main()
