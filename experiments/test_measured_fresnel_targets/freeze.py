"""Activity 37: the freeze. It fixes the method, every comparator's setting and the code, from the synthetic rows.

It reads the synthetic scores and records, applies the plan's rules, and writes ``freeze.json``. It parses no
measured scattered value: the measured tables and the release files are only hashed as bytes.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from experiments.compare_measured_circular_models.measured_rows import write_json
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import run_fit as F
from experiments.test_measured_fresnel_targets.export_rows import RELEASE, RELEASE_ROWS

ROOT = Path(__file__).resolve().parents[2]
HERE = "experiments/test_measured_fresnel_targets"
BIM_GRID = [(u, c) for u in (10, 30) for c in (0.02, 0.05, 0.1)]       # the plan's lists, first listed first
MRCSI_GRID = [512, 2048]
FRAME_ERROR, FRAME_PIXELS = .5, 2                                       # go rule 2
EXTERNAL = dict(
    cc_csi=Path.home()/"neural_bem_external/CC-CSI", gaugal=Path.home()/"Gau-Gal",
    october_checkpoint=Path.home()/"neural_bem_external/SingleTX-EISP-release-2026-10/runs/if8_noise00_N1/last.pt",
    april=Path("/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def commit_of(folder):
    return subprocess.check_output(["git", "-C", str(folder), "rev-parse", "HEAD"], text=True).strip()


def local_edits(folder):
    """Files a third-party checkout has changed against its commit, and the hash of that diff."""
    changed = subprocess.check_output(["git", "-C", str(folder), "status", "--short"], text=True).split("\n")
    diff = subprocess.check_output(["git", "-C", str(folder), "diff"])
    return dict(changed_files=[line.strip() for line in changed if line.strip()], diff_sha256=hashlib.sha256(diff).hexdigest())


def pick(summary, names):
    """The first listed setting with the lowest mean image error over the six rows, among those that ran."""
    ran = [name for name in names if name in summary]
    means = {name: summary[name]["all"]["image_error"]["mean"] for name in ran}
    return (min(ran, key=lambda name: (means[name], ran.index(name))) if ran else None), means


def frame_check(rows, method):
    """Go rule 2 on the one-disk rows: image error under 0.5 and the centre of mass within two pixels."""
    import numpy as np
    from experiments.test_measured_fresnel_targets import synthetic as S, truth as T
    pixel = float(np.diff(R.grid_axes()[0])[0])
    out = {}
    for case, entry in rows.items():
        if entry["scene"] != "one_disk":
            continue
        with np.load(ROOT/entry["maps"]/method/case/"map.npz", allow_pickle=False) as archive:
            score = T.score(archive["relative_permittivity"].astype(float), S.SCENES["one_disk"]["bodies"])
        offset = None if score["centre_of_mass_m"] is None else float(np.hypot(
            *np.subtract(score["centre_of_mass_m"], score["truth_centre_of_mass_m"])))
        out[case] = dict(image_error=score["image_error"], centre_offset_pixels=None if offset is None else offset/pixel,
                         passes=bool(score["image_error"] < FRAME_ERROR and offset is not None and offset <= FRAME_PIXELS*pixel))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    scores = json.loads((args.synthetic/"scores/summary.json").read_text())
    summary, nested = scores["summary"], scores["nested_check"]
    manifest = json.loads((args.synthetic/"manifest.json").read_text())
    rows = {case: dict(entry, maps=str((args.synthetic/"maps").resolve().relative_to(ROOT))) for case, entry in manifest["rows"].items()}

    bim, bim_means = pick(summary, [f"bim_u{u}_c{c}" for u, c in BIM_GRID])
    mrcsi, mrcsi_means = pick(summary, [f"mrcsi_i{i}" for i in MRCSI_GRID])
    required = [name for name in (bim, mrcsi) if name]
    comparators = {name: summary[name]["all"]["image_error"]["mean"] for name in required}
    better = min(comparators.values()) if comparators else None

    def go(method):
        """Go rules 1 to 3 and the nested check with ``method`` as the fit."""
        frame = frame_check(rows, method)
        ran = all(summary[name]["all"]["failed"] == 0 for name in (method, *required)) and bim is not None
        mean = summary[method]["all"]["image_error"]["mean"]
        checks = nested.get(method, {})
        return dict(method=method, mean_image_error=mean,
                    rule_1_pipelines_ran=bool(ran), rule_2_frame=frame, rule_2_passes=all(f["passes"] for f in frame.values()),
                    rule_3_better_comparator=better, rule_3_not_behind=bool(better is not None and mean <= better),
                    nested_rows={case: c["placed_a_body_inside_another"] for case, c in checks.items()},
                    nested_on_both_rows=bool(checks) and all(c["placed_a_body_inside_another"] for c in checks.values()),
                    nested_detail=checks)

    def commands(variant):
        """The measured step, one line per run, with the frozen settings. RUN is the run folder."""
        py, haibing = "/home/drdeng/miniconda3/envs/EMNerf/bin/python", "/home/Haibing/miniconda3/envs/Neural_SDF_BEM_AD/bin/python"
        updates, cutoff = (bim or "bim_u10_c0.02")[5:].split("_c")
        lines = [f"{py} {HERE}/export_rows.py --freeze RUN/freeze.json --go '<the coordinator's words>' --output RUN/inputs",
                 f"{py} {HERE}/run_fit.py --inputs RUN/inputs --output RUN/maps --variant {variant} --workers 5",
                 f"{haibing} {HERE}/run_bim.py --inputs RUN/inputs --output RUN/maps/bim --updates {updates} --cutoff {cutoff}"]
        if mrcsi:
            lines.append(f"{py} {HERE}/run_mrcsi.py --inputs RUN/inputs --output RUN/maps/mrcsi --iterations {mrcsi[7:]} --workers 6")
        lines += [f"PYTHONPATH=solvers:.:/home/drdeng/Gau-Gal/src {py} {HERE}/run_gaugal.py --inputs RUN/inputs --output RUN/maps/gaugal "
                  f"--config {config} --amplitude authors --only <the {target} rows>"
                  for config, target in (("int", "FoamDielInt"), ("ext", "FoamDielExt"), ("twin", "FoamTwinDiel"))]
        lines += [f"{py} {HERE}/run_networks.py --release {release} --output RUN/maps --release-rows --freeze RUN/freeze.json"
                  for release in ("april", "october")]
        return lines+[f"{py} {HERE}/score.py --maps RUN/maps --manifest RUN/inputs/manifest.json --kind measured --output RUN/scores"]

    plain, candidate = go("boundary_fit"), go("boundary_fit_PB")
    candidate_passes = all(candidate[key] for key in ("rule_1_pipelines_ran", "rule_2_passes", "rule_3_not_behind", "nested_on_both_rows"))
    variant = "PB" if candidate_passes else "plain"
    code = sorted(str(p.relative_to(ROOT)) for p in (ROOT/HERE).iterdir() if p.suffix in (".py", ".m"))
    code += [name for name in F.MODULES if name not in code]+[F.SEARCH]
    if not candidate_passes:
        note = ("the fit did not place a body inside another on the nested synthetic rows; P+B fails the plan's rule, "
                "so the plain committed fit is frozen")
    else:
        note = "P+B passes the plan's rule and is frozen"
    freeze = dict(
        frozen=True, activity="recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets",
        utc=datetime.now(timezone.utc).isoformat(), commit=commit_of(ROOT), note=note,
        method=dict(name=F.method_name(variant), variant=variant, switches=list(F.VARIANTS[variant]), settings=F.SETTINGS),
        comparators=dict(
            bim=dict(chosen=bim, means=bim_means, grid=[list(g) for g in BIM_GRID], status="required"),
            mrcsi=dict(chosen=mrcsi, means=mrcsi_means, grid=MRCSI_GRID, status="required" if mrcsi else "not run"),
            gaugal=dict(means={k: v["all"]["image_error"]["mean"] for k, v in summary.items() if k.startswith("gaugal")},
                        setting="its authors' 5 GHz config for each target", commit=commit_of(EXTERNAL["gaugal"])),
            networks=dict(april="one network per transmitter, as released", october="if8_noise00_N1, transmitter 0, as released")),
        go_rule=dict(plain_fit=plain, candidate_PB=candidate, candidate_passes=bool(candidate_passes),
                     diagnostics={name: summary[name]["all"]["image_error"]["mean"] for name in ("boundary_fit_P", "boundary_fit_B") if name in summary}),
        synthetic_scores={name: {scene: group["image_error"]["mean"] for scene, group in groups.items()} for name, groups in summary.items()},
        code_sha256={name: sha(ROOT/name) for name in code},
        tables_sha256={target: sha(R.FOLDER/spec["file"]) for target, spec in R.TARGETS.items()},
        release_rows_sha256={target: sha(RELEASE/name) for target, (name, _) in RELEASE_ROWS.items()},
        external=dict(cc_csi_commit=commit_of(EXTERNAL["cc_csi"]), cc_csi_local_edits=local_edits(EXTERNAL["cc_csi"]),
                      gaugal_commit=commit_of(EXTERNAL["gaugal"]), gaugal_local_edits=local_edits(EXTERNAL["gaugal"]),
                      october_checkpoint_sha256=sha(EXTERNAL["october_checkpoint"]),
                      april_checkpoints_sha256={str(p.relative_to(EXTERNAL["april"])): sha(p)
                                                for p in sorted((EXTERNAL["april"]/"model").glob("F*/F*_*.pth"))}),
        measured_commands=commands(variant),
        measured_commands_note=("each runner is launched directly, from the repository root with PYTHONPATH=solvers:. and "
                                "OMP_NUM_THREADS=1; the plan's single run_methods.py launcher was not written"),
        measured_scattered_values_parsed=0)
    for target, (_, digest) in RELEASE_ROWS.items():
        if freeze["release_rows_sha256"][target] != digest or freeze["tables_sha256"][target] != R.TARGETS[target]["sha256"]:
            raise SystemExit(f"{target}: an input file is not the pinned one.")
    write_json(args.output, freeze)
    print(json.dumps(dict(method=freeze["method"]["name"], bim=bim, mrcsi=mrcsi, fit_mean=plain["mean_image_error"],
                          better_comparator=better, candidate_passes=bool(candidate_passes))))


if __name__ == "__main__":
    main()
