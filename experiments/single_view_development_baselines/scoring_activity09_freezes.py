"""Check the activity 09 input, constituent, method and prediction freezes without truth."""
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import subprocess

import numpy as np

from classical_io import CASES, OLD, ROOT, RUNS, sha
from scoring_activity09_pairs import ARMS, CONDITIONS
from scoring_freezes import published, revision

BASE = RUNS / "2026-12-01_correct_learned_images_with_boundary_fits"
FRESH_INPUTS = BASE / "inputs"
DRAW = FRESH_INPUTS / "draw.json"
DRAW_COMMIT = "94033088012cf0c1a788ed14c181a77485795d48"
DRAW_SHA = "07150f72de144765f29ce383154b492aed1d55312b0f8903de0ab50738e4c14d"
EXPORT_COMMIT = "13de7b270641ea7d93fb9699fcc9636fd05f192c"
NEUTRAL_SHA = {
    ("original16","clean"): "6dcc5ddb3f07c911dbe910ab2e137174b82683fa951ca177d031060215414bfb",
    ("original16","noise05"): "1ac69c516859f0038fe04b4214b01b973805892fc22a8b122500d93f8c2cfa54",
    ("fresh24","clean"): "27959552e519eb36cc468a5895bdf59429ba9686962d5db68e7745b226e03eb6",
    ("fresh24","noise05"): "dc4feca3aebbca7f4e918fb18cd38d512733cf59d1681c8734245f9aff016a0f",
}
SOURCE_TREE = ("experiments/reconstruct_single_view/correct_prior.py",
               "experiments/reconstruct_single_view/prior_correction.py",
               "experiments/reconstruct_single_view/prior_constituents.py")
COHORTS = ("original16", "fresh24")


def require(test, message):
    if not test:
        raise ValueError(message)


def safe_run_path(path):
    path = Path(path).resolve()
    require(RUNS in path.parents, f"Expected repository result: {path}")
    require(not any(part.startswith(("truth", "evaluation", "reserve")) for part in path.relative_to(RUNS).parts),
            f"Not a permitted development inference path: {path}")
    return path


def checked_file(path, digest):
    content = safe_run_path(path).read_bytes()
    require(sha(content) == digest, f"SHA-256 mismatch for {path}")
    return content


def checked_published(path, digest, ref):
    data = published(safe_run_path(path), ref)
    require(sha(data) == digest, f"Published digest mismatch: {path}")
    return data


@lru_cache(maxsize=None)
def tree_digest(commit, paths):
    return sha(subprocess.check_output(["git", "ls-tree", "-r", "-z", commit, "--", *paths], cwd=ROOT))


def dataset(cohort, condition):
    require(cohort in COHORTS and condition in CONDITIONS, "Unknown development cohort or condition")
    label = ("fresh_" if cohort == "fresh24" else "") + "development" + ("_noise05" if condition == "noise05" else "")
    inputs = FRESH_INPUTS if cohort == "fresh24" else OLD/"inputs"
    return inputs/label, inputs/f"{label}_manifest.json"


def locked_cases(cohort, ref):
    if cohort == "original16":
        return CASES
    original = checked_published(DRAW, DRAW_SHA, revision(DRAW_COMMIT))
    require(published(DRAW, ref) == original, "Fresh draw differs from the pre-export lock")
    lock = json.loads(original)
    cases = tuple(lock["ordered_case_ids"])
    require(lock["schema"] == "singletx-fresh-development-draw/1" and len(cases) == len(set(cases)) == 24
            and not set(cases).intersection(CASES) and cases == tuple(f"c{i:04d}" for i in lock["ordered_indices"])
            and all(c[1:].isdigit() and len(c) == 5 for c in cases), "Invalid fresh development draw")
    return cases


def observation(directory, case, digest):
    path = directory/f"{case}.npz"
    with np.load(BytesIO(checked_file(path, digest)), allow_pickle=False) as archive:
        keys = ("schema", "case_id", "scattered", "grid_x_m", "grid_y_m", "sources_m", "receivers_m",
                "frequency_hz", "wavenumber_per_m", "incident_strength", "release_sha256", "transmitter_index",
                "background_relative_permittivity", "dataset_relative_permittivity_range")
        obs = {k:archive[k] for k in keys}
    require(str(obs["schema"]) == "singletx-observation/1" and str(obs["case_id"]) == case
            and obs["transmitter_index"] == 0 and obs["scattered"].shape == (32,)
            and obs["sources_m"].shape == (1,2) and obs["receivers_m"].shape == (32,2)
            and obs["grid_x_m"].shape == obs["grid_y_m"].shape == (64,)
            and obs["background_relative_permittivity"] == 1
            and np.array_equal(obs["dataset_relative_permittivity_range"], [1,1.5]), f"Invalid input: {path}")
    return obs


def constituents(manifest, ref, cases, inputs):
    """Read the two pinned indices. Keep case-bound NPZ digests and native map evidence."""
    by_kind = {}
    for name, digest in manifest["constituent_manifests"].items():
        path = safe_run_path(ROOT/name)
        obj = json.loads(checked_published(path, digest, ref))
        if "endpoints" in obj:
            kind = "bem"
            entries = {r["case_id"]:r for r in obj["endpoints"] if r["arm"] == "bounded_raw"}
            require(set(entries) == set(cases), "Incomplete bounded_raw constituent freeze")
            mapped = {}
            for case in cases:
                item = entries[case]
                require(item["input_sha256"] == inputs[case]["sha256"], "BEM observation mismatch")
                rel = f"{case}/bounded_raw/prediction.npz"
                mapped[case] = (safe_run_path(path.parent/obj["run_root"]/rel), item["files"].get(rel), item.get("settings_sha256"))
        else:
            kind = "april"
            require(set(obj["cases"]) == set(cases), "Incomplete April constituent freeze")
            mapped = {}
            for case in cases:
                item = obj["cases"][case]
                require(item["input_sha256"] == inputs[case]["sha256"] and item.get("file", f"{case}.npz")==f"{case}.npz",
                        "April observation/filename mismatch")
                mapped[case] = (path.parent/f"{case}.npz", item.get("sha256"), obj["settings_sha256"])
        require(kind not in by_kind, "Duplicate constituent manifest")
        by_kind[kind] = mapped
    require(set(by_kind) == {"april","bem"}, "Freeze needs both constituent manifests")
    return by_kind


def decode_endpoint(root, freeze_record, source_tree, paths, input_sha, ref):
    row = freeze_record
    case, arm = row["case_id"], row["arm"]
    require(row["input_sha256"] == input_sha and tree_digest(row["source_commit"], paths) == source_tree,
            f"Wrong input or method for {case}/{arm}")
    stem = f"{case}/{arm}/"
    result_path, image_path = stem+"result.json", stem+"prediction.npz"
    receipt = json.loads(checked_published(root/result_path, row["files"][result_path], ref))
    for key in ("case_id","arm","input_sha256","source_commit","status"):
        require(row[key] == receipt[key], f"Frozen {key} differs at {case}/{arm}")
    if not row["prediction_available"]:
        require(row["status"] == "failed" and receipt.get("error") and set(row["files"]) == {result_path}
                and not (root/image_path).exists(), f"Invalid failure record at {case}/{arm}")
        return np.ones((64,64)), receipt
    require(row["status"] != "failed" and set(row["files"]) == {result_path,image_path}, "Invalid success record")
    data = checked_published(root/image_path, row["files"][image_path], ref)
    with np.load(BytesIO(data), allow_pickle=False) as z:
        require(str(z["schema"]) == "singletx-reconstruction/1" and str(z["case_id"]) == case
                and str(z["method"]) == receipt["method"] and str(z["method_commit"]) == row["source_commit"]
                and float(z["wall_seconds"]) == receipt["wall_seconds"], f"NPZ metadata mismatch at {case}/{arm}")
        image = z["relative_permittivity"]
        require(image.shape == (64,64) and image.dtype.kind == "f" and np.isfinite(image).all(), "Invalid native map")
        require(receipt["prediction_sha256"]==sha(data) and receipt["map_sha256"]==sha(image.tobytes(order="C")),
                f"Receipt digests differ at {case}/{arm}")
        embedded = json.loads(str(z["receipts_json"]))
    settings = receipt["settings"]
    settings_hashes = {sha(json.dumps(settings,sort_keys=True,separators=sep).encode()) for sep in
                       ((", ",": "),(",",":"))}
    require(row["settings_sha256"] == receipt["settings_sha256"] == embedded["settings_sha256"]
            and row["settings_sha256"] in settings_hashes and embedded["input_sha256"] == input_sha
            and embedded == receipt["reconstruction_receipts"], f"Embedded receipt mismatch at {case}/{arm}")
    return image.astype(float), receipt


def verify_constituent(case, arm, pin, image, input_sha, ref):
    path, digest, settings_sha = pin
    require(digest, f"No successful constituent for {case}/{arm}")
    content = checked_published(path,digest,ref)
    with np.load(BytesIO(content),allow_pickle=False) as z:
        receipt = json.loads(str(z["receipts_json"]))
        require(str(z["case_id"]) == case and receipt["input_sha256"] == input_sha
                and receipt["settings_sha256"] == settings_sha, "Constituent identity or source mismatch")
        require(np.array_equal(image,z["relative_permittivity"]), f"Standalone image differs from {arm} freeze")
    return digest


def load_condition(cohort, condition, ref):
    ref = revision(ref)
    cases = locked_cases(cohort, ref)
    folder, input_manifest = dataset(cohort,condition)
    run = BASE/cohort/condition
    path = run/"frozen.json"
    freeze_bytes = published(path,ref)
    f = json.loads(freeze_bytes)
    arms = tuple(f["arms"])
    require((f["schema"],f["cohort"],f["condition"],f["run_root"]) ==
            ("singletx-prior-correction-freeze/1",cohort,condition,"."), "Wrong freeze identity")
    require(tuple(f["cases"]) == cases and arms in (ARMS, ARMS[:-1]), "Case order or arms differ from the plan")
    require(ROOT/f["neutral_manifest"] == input_manifest, "Unexpected neutral manifest path")
    require(f["neutral_manifest_sha256"]==NEUTRAL_SHA[cohort,condition], "Freeze differs from custodian input digest")
    neutral = json.loads(checked_published(input_manifest,f["neutral_manifest_sha256"],ref))
    require(neutral["schema"]=="singletx-observation/1" and neutral["transmitter_index"]==0
            and neutral["noise_level"]==(0. if condition=="clean" else .05), "Unexpected neutral acquisition")
    if cohort=="fresh24":
        require(neutral["draw_sha256"]==DRAW_SHA and neutral["draw_commit"]==DRAW_COMMIT
                and tuple(neutral["ordered_case_ids"])==cases, "Observation manifest differs from original draw")
    inputs = neutral["cases"]
    require(set(inputs) == set(cases), "Wrong neutral observation cohort")
    paths = tuple(f["method_tree_paths"])
    require(set(SOURCE_TREE) <= set(paths) and tree_digest(f["method_reference_commit"],paths)==f["method_tree_sha256"],
            "Method tree does not match its freeze")
    require(ROOT/f["method_manifest"]==BASE/"method.json", "Unexpected pre-run method manifest path")
    require(f["method_manifest_sha256"]=="5cd5a4d4b6c233932d31e7da2b8a324c65bc69836cf37991ba5e946e7be13d77",
            "Freeze differs from the published pre-run method at cf150d01d")
    method = json.loads(checked_published(BASE/"method.json",f["method_manifest_sha256"],ref))
    require(method["method_reference_commit"]==f["method_reference_commit"]
            and method["method_tree_sha256"]==f["method_tree_sha256"], "Freeze differs from pre-run method")
    prior = constituents(f, ref, cases, inputs)
    records = {(r["case_id"],r["arm"]):r for r in f["endpoints"]}
    require(len(records) == len(f["endpoints"]) and set(records) == {(c,a) for c in cases for a in arms}
            and f["failed_count"] == sum(not r["prediction_available"] for r in records.values()), "Endpoint coverage mismatch")
    require(set(f["suite_receipts"]) == set(cases), "Incomplete suite cost receipts")
    observations, predictions, suites = {}, {}, {}
    shared_settings = set()
    for c in cases:
        digest = inputs[c]["sha256"]
        observations[c] = observation(folder,c,digest)
        suites[c] = json.loads(checked_published(run/c/"suite.json",f["suite_receipts"][c],ref))
        require(suites[c]["case_id"] == c and set(suites[c]["arms"]) == set(arms), "Wrong suite metadata")
        for arm in arms:
            row = records[c,arm]
            image, receipt = decode_endpoint(run,row,f["method_tree_sha256"],paths,digest,ref)
            if row["settings_sha256"] is not None or row["prediction_available"]:
                require(row["settings_sha256"]==method["settings_by_arm_sha256"][arm], f"Unfrozen settings: {c}/{arm}")
            predictions[c,arm] = (image,receipt,row)
            if row["prediction_available"]:
                cfg = receipt["settings"]
                require(cfg["arm"] == arm and cfg["material_bounds"] == [1.,1.5], "Unexpected arm settings")
                shared_settings.add(sha(json.dumps({k:v for k,v in cfg.items() if k!="arm"},sort_keys=True).encode()))
                dependencies = {"april"} if arm in ("april","april_clipped") else {"bem"} if arm=="bem" else {"april","bem"}
                require(set(receipt["constituents"]) == dependencies, f"Wrong dependencies for {arm}")
                for kind, detail in receipt["constituents"].items():
                    require(detail["prediction_sha256"] == prior[kind][c][1] and detail["input_sha256"] == digest
                            and detail["settings_sha256"] == prior[kind][c][2], f"{kind} freeze mismatch at {c}/{arm}")
                costs = receipt["costs"]
                charged = [costs[k] or 0. for k in ("april_seconds","bem_seconds","correction_seconds")]
                require(np.isfinite(charged).all() and min(charged)>=0
                        and np.isclose(sum(charged),receipt["wall_seconds"],rtol=1e-10,atol=1e-12)
                        and costs["total_seconds"]==receipt["wall_seconds"], f"Cost accounting mismatch at {c}/{arm}")
                for kind in dependencies:
                    require(costs[kind+"_seconds"]==receipt["constituents"][kind]["wall_seconds"],
                            f"Wrong original time charged for {kind} at {c}/{arm}")
            if arm in prior and row["prediction_available"]:
                verify_constituent(c,arm,prior[arm][c],image,digest,ref)
        april, bem, clipped, fixed = (predictions[c,a] for a in ("april","bem","april_clipped","fixed"))
        if all(r[2]["prediction_available"] for r in (april,clipped)):
            require(np.array_equal(clipped[0],np.clip(april[0],1.,1.5)), "Clipped standalone differs from original")
        if all(r[2]["prediction_available"] for r in (bem,clipped,fixed)):
            require(np.allclose(fixed[0],(bem[0]+clipped[0])/2,rtol=0,atol=5e-15), "Fixed blend differs from half")
        require(set(suites[c]["failed_arms"])=={a for a in arms if not records[c,a]["prediction_available"]},
                f"Suite failures differ from the freeze for {c}")
    require(len(shared_settings)<=1, "Cohort used multiple estimation settings")
    provenance = {k:f[k] for k in ("neutral_manifest","neutral_manifest_sha256","method_reference_commit",
        "method_manifest","method_manifest_sha256","method_tree_paths","method_tree_sha256","constituent_manifests","published_outputs_commit","failed_count")}
    provenance.update(settings_without_arm_sha256=next(iter(shared_settings), None),freeze=str(path.relative_to(ROOT)),freeze_commit=ref,freeze_sha256=sha(freeze_bytes))
    if cohort=="fresh24":
        provenance["draw_sha256"] = sha(published(DRAW,ref))
    return dict(cases=cases,arms=arms,observations=observations,predictions=predictions,suites=suites,provenance=provenance)
