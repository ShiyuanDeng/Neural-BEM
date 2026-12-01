"""Check the local, scalar, selector and standalone prediction freezes before truth access."""
import json

import numpy as np

from classical_io import ROOT, RUNS, sha
from scoring_activity09_freezes import (
    BASE as PRIOR_ROOT, NEUTRAL_SHA, checked_published, dataset, decode_endpoint, locked_cases,
    observation, require, tree_digest,
)
from scoring_activity10_pairs import CONDITIONS, LOCAL, PRIOR
from scoring_freezes import revision
from scoring_activity10_work import local_receipts

BASE = RUNS / "2026-12-01_test_local_contrast_updates"
PRIOR_SCORE_COMMIT = "bf1f165e5"
PRIOR_FREEZES = {
    ("original16", "clean"): ("a71527aae8fc90f8ec5d769bb442848091ec41b1", "11f4c2fc67a5b9916394df20432ca18a570193d652a536c84e396bd7cda51beb"),
    ("original16", "noise05"): ("031a8f9eb757b79d1cd35de7ea16b04b40aa39b6", "ce6e70da94a4d6246800e9d5957f0dce5815e5a5e280a5c5740654b45d501043"),
    ("fresh24", "clean"): ("f41e7f46571261d240533c7de12bdb63f7044fc4", "4e2ad8fb76666ef211625ce92389cbb0adf1a33365f71a184bd6db2c642533c9"),
    ("fresh24", "noise05"): ("34c702f548fa6810fdad46f32d3241e5e7b745bd", "cd21d595e6987fcbf1f4773840b21e773af4a6da7c78d33031ef4f75c82d6a45"),
}


def members(records, cases, arms):
    rows = {(r["case_id"], r["arm"]): r for r in records}
    require(len(rows) == len(records) and set(rows) == {(c,a) for c in cases for a in arms},
            "Duplicate or missing frozen endpoints")
    return rows


def load(cohort, condition, freeze_ref, expected_sha):
    ref = revision(freeze_ref)
    cases = locked_cases(cohort, ref)
    run = BASE / cohort / condition
    raw = checked_published(run/"frozen.json", expected_sha, ref)
    f = json.loads(raw)
    require(f["schema"] == "singletx-local-correction-freeze/1" and f["cohort"] == cohort
            and f["condition"] == condition and f["run_root"] == "." and tuple(f["cases"]) == cases,
            "Unexpected freeze identity or case order")
    require(len(f["arms"]) == len(LOCAL) and set(f["arms"]) == set(LOCAL), "Wrong four local arms")
    folder, neutral_path = dataset(cohort, condition)
    require(ROOT/f["neutral_manifest"] == neutral_path and f["neutral_manifest_sha256"] == NEUTRAL_SHA[cohort,condition],
            "Unexpected neutral observation pin")
    neutral = json.loads(checked_published(neutral_path, f["neutral_manifest_sha256"], ref))
    inputs = neutral["cases"]
    require(set(inputs) == set(cases), "Neutral inputs differ from ordered case list")
    prior_ref, prior_sha = PRIOR_FREEZES[cohort, condition]
    prior_dir = PRIOR_ROOT / cohort / condition
    prior_path = prior_dir/"frozen.json"
    require((ROOT/f["prior_freeze"], f["prior_freeze_sha256"]) == (prior_path, prior_sha),
            "Different activity 09 freeze")
    prior_bytes = checked_published(prior_path, prior_sha, prior_ref)
    require(checked_published(prior_path,prior_sha,revision(f["prior_freeze_commit"])) == prior_bytes,
            "Activity 09 commit does not contain the original frozen bytes")
    prior = json.loads(prior_bytes)
    require(tuple(prior["cases"]) == cases and prior["neutral_manifest_sha256"] == f["neutral_manifest_sha256"],
            "Prior and local observations differ")
    method_path = BASE/"method.json"
    require(ROOT/f["method_manifest"] == method_path and
            f["method_manifest_sha256"] == "71f8ffa05bae7ff5b1668de4c70e5cfbb15a345eb187a4a35b5b582c1eef84e7",
            "Method manifest differs from pre-run commit 3d0301175")
    method = json.loads(checked_published(method_path, f["method_manifest_sha256"], ref))
    require(method["prior_freezes"][f"{cohort}/{condition}"]["sha256"] == prior_sha,
            "Pre-run method differs from the prescribed base freeze")
    expected_sources = {
        "experiments/reconstruct_single_view/local_prior.py":"a74ecfa79fd2e56dd6497f0e65581d242e44caa2352a2c07d16172572ed8b3f4",
        "experiments/reconstruct_single_view/local_correction.py":"f875837cc2396d03a9db22554416187c1f53b14b0a76f43262e1c9a70c3065ac",
        "experiments/single_view_development_baselines/portable_april.py":"682cefe521fbc89035f542d39884e91f2952949513287dc4644b104bade0c88a",
    }
    paths = tuple(f["method_tree_paths"])
    required = {f"experiments/reconstruct_single_view/{n}.py" for n in ("local_prior", "local_correction")}
    require(required <= set(paths) and method["method_reference_commit"] == f["method_reference_commit"]
            and method["method_tree_sha256"] == f["method_tree_sha256"] == tree_digest(f["method_reference_commit"], paths),
            "Inconsistent method tree or reference commit")
    rows = members(f["endpoints"], cases, LOCAL)
    prior_rows = members(prior["endpoints"], cases, prior["arms"])
    require(f["failed_count"] == sum(not r["prediction_available"] for r in rows.values())
            and set(f["suite_receipts"]) == set(cases), "Failure count or suite coverage differs")
    observations, predictions, suites = {}, {}, {}
    for c in cases:
        obs_sha = inputs[c]["sha256"]
        observations[c] = observation(folder, c, obs_sha)
        suites[c] = json.loads(checked_published(run/c/"suite.json", f["suite_receipts"][c], ref))
        suite = suites[c]
        require(suite["case_id"] == c and set(suite["arms"]) == set(LOCAL)
                and set(suite["failed_arms"]) == {a for a in LOCAL if not rows[c,a]["prediction_available"]},
                f"Incorrect suite receipt for {c}")
        for arm in PRIOR:
            row = prior_rows[c, arm]
            image, receipt = decode_endpoint(prior_dir, row, prior["method_tree_sha256"],
                                             tuple(prior["method_tree_paths"]), obs_sha, prior_ref)
            predictions[c, arm] = image, receipt, row
        for arm in LOCAL:
            row = rows[c, arm]
            image, receipt = decode_endpoint(run, row, f["method_tree_sha256"], paths, obs_sha, ref)
            if row["prediction_available"] or row["settings_sha256"]:
                require(row["settings_sha256"] == method["settings_by_arm_sha256"][arm],
                        f"Settings differ for {c}/{arm}")
            if row["prediction_available"]:
                settings = receipt["settings"]
                cfg = settings["numerical_settings"]
                require(settings["source_sha256"] == expected_sources and settings["arm"] == arm and settings["material_bounds"] == [1.,1.5]
                        and settings["prior_method_manifest_sha256"] == prior["method_manifest_sha256"]
                        and all(cfg[k] == v for k,v in {
                            "gain_bounds":[.5,1.5],"gain_start":1.,"gain_rounds":3,"gain_tangents":3,
                            "gain_damping":1e-3,"gain_step_tol":1e-6,"fractions":[1.,.5,.25],"radius_m":.12,
                            "max_local_updates":1,"fit_rows":[i for i in range(32) if i%4 != 3],
                            "confirmation_rows":[list(range(3,32,8)),list(range(7,32,8))]}.items()),
                        f"Unexpected numerical settings for {c}/{arm}")
                require(np.all((image >= 1.) & (image <= 1.5)), f"Unbounded returned map {c}/{arm}")
            predictions[c, arm] = image, receipt, row
    provenance = {k:f[k] for k in ("method_reference_commit", "method_tree_sha256", "method_manifest",
        "method_manifest_sha256","prior_freeze", "prior_freeze_sha256", "prior_freeze_commit",
        "neutral_manifest","neutral_manifest_sha256","failed_count")}
    provenance.update(freeze=str((run/"frozen.json").relative_to(ROOT)), freeze_commit=ref, freeze_sha256=sha(raw))
    bundle = dict(cases=cases, predictions=predictions, observations=observations, suites=suites, provenance=provenance)
    bundle["details"] = {(c,a):local_receipts(c,a,predictions,bundle) for c in cases for a in LOCAL}
    return bundle


def preflight(cohort, refs, digests):
    bundles = {co:load(cohort, co, ref, digest) for co, ref, digest in zip(CONDITIONS, refs, digests)}
    clean, noisy = (bundles[c] for c in CONDITIONS)
    require(clean["cases"] == noisy["cases"], "Cohort membership differs by condition")
    for k in ("method_reference_commit", "method_tree_sha256", "method_manifest_sha256"):
        require(clean["provenance"][k] == noisy["provenance"][k], f"Condition method changed on {k}")
    for case in clean["cases"]:
        a,b = clean["observations"][case], noisy["observations"][case]
        require(all(np.array_equal(a[k],b[k]) for k in a if k != "scattered"), "Acquisition differs by condition")
    return bundles
