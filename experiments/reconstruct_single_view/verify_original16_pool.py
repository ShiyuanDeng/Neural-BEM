"""Check activity 11 selection using only original16 saved endpoints and measured-row scores."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

import numpy as np

from experiments.single_view_development_baselines.classical_io import CASES, NEW, OLD, ROOT, RUNS


OUT = RUNS / "2026-12-01_prepare_final_replay_controls/original16"
REFERENCE = "f8e8e3fdd718fa51ee806851536580592e4604e7"
PLAN = "429813179d4aadafed67b6a4151175ec11954202"
MODULE = "experiments.reconstruct_single_view.candidate_selector"
CONDITIONS = {"clean": "development", "noise05": "development_noise05"}
METHODS = {"april_clipped": "april", "bim": "classical", "october_clipped": "october"}
POOLS = {"april_bim": ("april_clipped", "bim"), "april_bim_october": tuple(METHODS)}
FIELD_TOLERANCE = 1e-10


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def frozen(path, commit, pins):
    relative = str(path.relative_to(ROOT))
    original = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
    if path.read_bytes() != original:
        raise ValueError(f"Local bytes differ from {commit}: {relative}")
    pins[relative] = sha(original)
    return original


def sources(release):
    pins = {}
    subprocess.run(["git", "merge-base", "--is-ancestor", release, "origin/organised"], cwd=ROOT, check=True)
    frozen(ROOT / "experiments/reconstruct_single_view/candidate_selector.py", release, pins)
    frozen(ROOT / "docs/iterations/recover_multiple_interfaces/11_prepare_final_replay_controls/plan.md", PLAN, pins)
    endpoints = {}
    shared = {}
    for condition, folder in CONDITIONS.items():
        observations = OLD / "inputs" / f"{folder}_manifest.json"
        manifest = json.loads(frozen(observations, REFERENCE, pins))
        if set(manifest["cases"]) != set(CASES):
            raise ValueError("Original16 input membership differs")
        shared[condition] = {}
        for method, source in METHODS.items():
            base = NEW / source / folder
            m = json.loads(frozen(base / "manifest.json", REFERENCE, pins))
            if m["input_manifest_sha256"] != pins[str(observations.relative_to(ROOT))] or set(m["cases"]) != set(CASES):
                raise ValueError("Endpoint manifest and neutral inputs differ")
            if "shared_setup_seconds" in m:
                shared[condition][method] = m["shared_setup_seconds"]
            for case, row in m["cases"].items():
                obs = manifest["cases"][case]
                if row["input_sha256"] != obs["sha256"] or row["settings_sha256"] != m["settings_sha256"]:
                    raise ValueError(f"Frozen input/settings mismatch: {source}/{folder}/{case}")
                record = endpoints.setdefault((condition, case), dict(
                    input_path=str((observations.parent / folder / obs["file"]).relative_to(ROOT)),
                    input_sha256=obs["sha256"], candidates={}))
                record["candidates"][method] = dict(path=str((base / row["file"]).relative_to(ROOT)),
                    sha256=row["sha256"], wall_seconds=row["wall_seconds"], work=row["work"],
                    settings_sha256=row["settings_sha256"])
    return endpoints, dict(protocol_commit=PLAN, selector_commit=release, original_reference_commit=REFERENCE,
                           source_sha256=pins, separate_original_cohort_setup_seconds=shared)


def generate(endpoints, provenance):
    OUT.mkdir(parents=True, exist_ok=False)
    write_json(OUT / "provenance.json", provenance)
    started = perf_counter()
    calls = []
    for (condition, case), data in endpoints.items():
        for pool, methods in POOLS.items():
            output = OUT / condition / case / pool
            cmd = [sys.executable, "-B", "-m", MODULE, "--input", data["input_path"],
                   "--input-sha256", data["input_sha256"]]
            for method, flag in zip(methods, ["--april", "--bim", "--october"]):
                candidate = data["candidates"][method]
                cmd.extend([flag, candidate["path"], candidate["sha256"]])
            cmd.extend(["--output", str(output.relative_to(ROOT))])
            before = perf_counter()
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            calls.append(dict(condition=condition, case=case, pool=pool, returncode=proc.returncode,
                              cli_wall_seconds=perf_counter() - before, error=proc.stderr if proc.returncode else None))
            write_json(OUT / "calls.json", dict(calls=calls, elapsed_seconds=perf_counter()-started))
            if proc.returncode:
                print(condition, case, pool, proc.stderr[-500:], flush=True)
        print(condition, case, flush=True)


def score_references(pins):
    path = NEW / "scores/activity08/paired/per_case.csv"
    references = {}
    labels = {"classical": "bim", "april_clipped": "april_clipped", "october_clipped": "october_clipped"}
    for row in csv.DictReader(io.StringIO(frozen(path, REFERENCE, pins).decode())):
        if row["method"] in labels:
            key = (row["condition"], row["case"], labels[row["method"]])
            if key in references:
                raise ValueError("Duplicate saved field score")
            references[key] = dict(input_sha256=row["input_sha256"], prediction_sha256=row["prediction_sha256"],
                                   all32_relative_residual=float(row["field_measured"]))
    clipping = NEW / "scores/activity08/clipping_per_case.csv"
    for row in csv.DictReader(io.StringIO(frozen(clipping, REFERENCE, pins).decode())):
        key = (row["condition"], row["case"], row["method"] + "_clipped")
        ref = references[key]
        if ref["prediction_sha256"] != row["original_npz_sha256"]:
            raise ValueError("Saved clipping receipt is for a different map")
        ref["clipped_map_sha256"] = row["clipped_f64le_sha256"]
    return references


def prepared_image(candidate, method):
    raw = (ROOT / candidate["path"]).read_bytes()
    if sha(raw) != candidate["sha256"]:
        raise ValueError("Saved endpoint bytes differ from manifest")
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        if float(z["wall_seconds"]) != candidate["wall_seconds"]:
            raise ValueError("Saved candidate cost differs from manifest")
        image = z["relative_permittivity"].astype(np.float64)
    return image if method == "bim" else np.clip(image, 1.0, 1.5)


def require(value, message):
    if not value:
        raise ValueError(message)


def check_selection(call, data, methods, references, release):
    condition, case, pool = (call[k] for k in ("condition", "case", "pool"))
    directory = OUT / condition / case / pool
    rec = json.loads((directory / "result.json").read_text())
    require(call["returncode"] == 0 and rec["status"] == "complete", f"Selector failed: {rec.get('error')}")
    require(rec["case_id"] == case and rec["input_sha256"] == data["input_sha256"] and rec["source_commit"] == release,
            "Unexpected case, observation hash or selector version")
    require(rec["settings"]["order"] == list(methods) and set(rec["candidates"]) == set(methods),
            "Wrong candidates or tie order")
    errors, cost, prior, maps, replays, failures = {}, {}, {}, {}, {}, []
    details = {}
    work = Counter()
    for method in methods:
        record = data["candidates"][method]
        candidate = rec["candidates"][method]
        ref = references[CONDITIONS[condition], case, method]
        require(candidate["prediction_sha256"] == ref["prediction_sha256"] == record["sha256"]
                and candidate["input_sha256"] == ref["input_sha256"] == data["input_sha256"],
                "Historical score or candidate was generated from different bytes")
        image = prepared_image(record, method)
        map_sha = sha(image.tobytes(order="C"))
        require(candidate["map_sha256"] == map_sha == ref.get("clipped_map_sha256", map_sha),
                "Prepared-map digest differs")
        maps[method] = image
        prior[method] = ref["all32_relative_residual"]
        if candidate["errors"] is None:
            failures.append(method)
        else:
            errors[method] = candidate["errors"]["all"]
        cost[method] = record["wall_seconds"]
        require(candidate["endpoint_seconds"] == cost[method] and candidate["endpoint_work"] == record["work"],
                "Endpoint time or work differs from the saved prediction")
        replays[method] = candidate["replay_seconds"]
        work.update(candidate["replay_work"])
        require(candidate["replay_work"]["forward_solves"] == 1 and replays[method] >= 0, "Replay charge missing")
        require(candidate["preparation_seconds"] >= 0 and
                candidate["standalone_seconds"] == cost[method] + candidate["preparation_seconds"],
                "Standalone accounting differs from original time plus preparation")
        details[method] = dict(prepared_map_sha256=map_sha, input_npz=data["input_path"], raw_npz=record["path"],
                               raw_npz_sha256=record["sha256"], saved_all32_residual=prior[method],
                               selector_all32_residual=errors.get(method), source_seconds=cost[method],
                               map_preparation_seconds=candidate["preparation_seconds"],
                               replay_seconds=replays[method], replay_work=candidate["replay_work"],
                               absolute_residual_difference=abs(errors[method]-prior[method]) if method in errors else None)
    winner = min((n for n in methods if n in errors), key=lambda n: (errors[n], methods.index(n)), default=methods[0])
    ties = [n for n in methods if n in errors and errors[n] == errors[winner]]
    require(rec["chosen"] == winner, "Returned winner differs from ordered minimum")
    require(rec["fallback"] == (winner if failures else None), "Unexpected fallback")
    path = directory / "prediction.npz"
    raw = path.read_bytes()
    require(sha(raw) == rec["prediction_sha256"], "Returned file hash differs")
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        returned = z["relative_permittivity"]
        require(returned.shape == (64, 64) and returned.dtype == np.float64 and
                returned.tobytes(order="C") == maps[winner].tobytes(order="C"), "Returned winner bytes differ")
        require(z["case_id"].item() == case and json.loads(z["receipts_json"].item())["chosen"] == winner
                and float(z["wall_seconds"]) == rec["wall_seconds"], "Returned identity or charges differ")
    october = None
    if "october_clipped" in methods:
        raw = (directory / "october_clipped.npz").read_bytes()
        with np.load(io.BytesIO(raw), allow_pickle=False) as z:
            clipped = z["relative_permittivity"]
            require(clipped.shape == (64, 64) and clipped.dtype == np.float64 and
                    clipped.tobytes(order="C") == maps["october_clipped"].tobytes(order="C"),
                    "Standalone clipped October bytes differ")
            october = dict(file_sha256=sha(raw), map_sha256=sha(clipped.tobytes(order="C")),
                           standalone_seconds=float(z["wall_seconds"]), receipt=json.loads(z["receipts_json"].item()))
            oc = rec["candidates"]["october_clipped"]
            standalone = october["receipt"]
            require(rec["clipped_october_file"]["sha256"] == october["file_sha256"] and
                    standalone["raw_prediction_sha256"] == oc["prediction_sha256"] and
                    standalone["raw_map_sha256"] == oc["raw_map_sha256"] and
                    standalone["map_sha256"] == october["map_sha256"] and
                    standalone["input_sha256"] == data["input_sha256"] and
                    standalone["work"] == {"endpoint": oc["endpoint_work"], "clip_pixels": 4096} and
                    standalone["wall_seconds"] == october["standalone_seconds"] == oc["standalone_seconds"],
                    "Standalone October receipt or original-plus-clipping charge differs")
    costs = rec["costs"]
    require(costs["endpoint_seconds"] == cost and costs["total_seconds"] == rec["wall_seconds"]
            and abs(rec["wall_seconds"] - (sum(cost.values()) + costs["selector_seconds"])) < 1e-12,
            "Charged time differs from all original endpoints plus selector")
    require(abs(costs["replay_seconds"]-sum(replays.values())) < 1e-12 and rec["work"]["replay"] == dict(work)
            and rec["work"]["endpoints"] == {n:data["candidates"][n]["work"] for n in methods},
            "Replay timing or work differs from candidate receipts")
    residual_max = max((d["absolute_residual_difference"] for d in details.values()
                        if d["absolute_residual_difference"] is not None), default=None)
    return dict(condition=condition, case=case, pool=pool, input_sha256=data["input_sha256"], chosen=winner,
                file=str(path.relative_to(OUT)), prediction_sha256=rec["prediction_sha256"],
                selected_map_sha256=sha(maps[winner].tobytes(order="C")), winner_bytes_equal=True,
                independent_saved_score_winner=min(methods, key=prior.get),
                exact_minimum_ties=ties if len(ties)>1 else [], replay_failures=failures, candidates=details,
                max_absolute_residual_difference=residual_max, source_seconds=cost,
                operator_setup_seconds=rec["operator_setup_seconds"], replay_seconds=sum(replays.values()),
                selector_seconds=costs["selector_seconds"], charged_seconds=rec["wall_seconds"],
                peak_memory_gib=rec["peak_memory_gib"],
                cli_wall_seconds=call["cli_wall_seconds"], replay_work=dict(work), standalone_october=october)


def check(endpoints, provenance):
    start = perf_counter()
    pins = {}
    references = score_references(pins)
    calls = json.loads((OUT / "calls.json").read_text())
    require(json.loads((OUT / "provenance.json").read_text()) == provenance, "Verification source differs from run")
    expected = {(co, case, p) for co in CONDITIONS for case in CASES for p in POOLS}
    seen = [(c["condition"], c["case"], c["pool"]) for c in calls["calls"]]
    require(len(seen) == len(expected) and set(seen) == expected, "Run lacks complete original16 coverage")
    checks, failures = [], []
    for call in calls["calls"]:
        c, i, p = (call[k] for k in ("condition","case","pool"))
        try:
            checks.append(check_selection(call, endpoints[c,i], POOLS[p], references, provenance["selector_commit"]))
        except (OSError, KeyError, ValueError, TypeError) as exc:
            failures.append(dict(condition=c, case=i, pool=p, error=str(exc), returncode=call["returncode"]))
    summaries = []
    for condition in CONDITIONS:
        for pool, methods in POOLS.items():
            rows = [r for r in checks if (r["condition"],r["pool"]) == (condition,pool)]
            differences = [d["absolute_residual_difference"] for r in rows for d in r["candidates"].values()
                           if d["absolute_residual_difference"] is not None]
            summaries.append(dict(condition=condition, pool=pool, cases_verified=len(rows),
                chosen_counts={n:sum(r["chosen"]==n for r in rows) for n in methods},
                matching_winner_bytes=sum(r["winner_bytes_equal"] for r in rows),
                saved_score_winner_differences=sum(r["independent_saved_score_winner"]!=r["chosen"] for r in rows),
                tied_minima=sum(bool(r["exact_minimum_ties"]) for r in rows),
                replay_failures=sum(len(r["replay_failures"]) for r in rows), residuals_verified=len(differences),
                max_absolute_residual_difference=max(differences, default=None),
                source_seconds={n:sum(r["source_seconds"][n] for r in rows) for n in methods},
                peak_memory_gib=max((r["peak_memory_gib"] for r in rows), default=None),
                standalone_october_seconds=sum(r["standalone_october"]["standalone_seconds"] for r in rows
                                               if r["standalone_october"] is not None),
                **{k:sum(r[k] for r in rows) for k in ("operator_setup_seconds","replay_seconds","selector_seconds",
                                                        "charged_seconds","cli_wall_seconds")},
                replay_forward_solves=sum(r["replay_work"]["forward_solves"] for r in rows),
                replay_gmres_iterations=sum(r["replay_work"]["forward_gmres_iterations"] for r in rows)))
    case_checks = dict(selections=checks, failures=failures)
    shared_differences = []
    for condition in CONDITIONS:
        for case in CASES:
            both = {r["pool"]: r for r in checks if (r["condition"],r["case"]) == (condition,case)}
            if set(both) != set(POOLS):
                continue
            for candidate in POOLS["april_bim"]:
                pair = both["april_bim"]["candidates"][candidate]
                triple = both["april_bim_october"]["candidates"][candidate]
                if pair["selector_all32_residual"] is not None and triple["selector_all32_residual"] is not None:
                    shared_differences.append(abs(pair["selector_all32_residual"]-triple["selector_all32_residual"]))
    pooled = [r for r in checks if r["pool"] == "april_bim_october"]
    unique_errors = {}
    for method in METHODS:
        verified = [r["candidates"][method]["absolute_residual_difference"] for r in pooled
                    if r["candidates"][method]["absolute_residual_difference"] is not None]
        unique_errors[method] = dict(verified=len(verified), worst=max(verified, default=None))
    passed = not failures and len(shared_differences) == 64 and max(shared_differences) <= FIELD_TOLERANCE and all(
        s["cases_verified"] == 16 and s["replay_failures"] == 0 and s["saved_score_winner_differences"] == 0
        and s["max_absolute_residual_difference"] <= FIELD_TOLERANCE for s in summaries)
    summary = dict(passed=passed, groups=summaries, selector_calls=len(seen),
        source_predictor_calls=0, field_absolute_tolerance=FIELD_TOLERANCE, references_sha256=pins,
        unique_candidate_residual_comparisons=unique_errors,
        pair_vs_triple_common_residual_checks=len(shared_differences),
        pair_vs_triple_max_absolute_difference=max(shared_differences,default=None),
        failed_checks=failures, total_run_wall_seconds=calls["elapsed_seconds"],
        independent_check_seconds=perf_counter()-start)
    summary_path = OUT / "summary.json"
    checks_path = OUT / "checks.json"
    if summary_path.exists():
        saved = json.loads(summary_path.read_text())
        timing = "independent_check_seconds"
        require({k:v for k,v in saved.items() if k != timing} == {k:v for k,v in summary.items() if k != timing}
                and json.loads(checks_path.read_text()) == case_checks, "Saved report differs from the new check")
    else:
        write_json(checks_path, case_checks)
        write_json(summary_path, summary)
    print(f"{len(checks)} selected maps checked; passed={passed}")
    return passed


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("generate","check"))
    cli.add_argument("--selector-commit", required=True)
    args = cli.parse_args()
    data, provenance = sources(args.selector_commit)
    if args.stage == "generate":
        generate(data, provenance)
    else:
        sys.exit(0 if check(data, provenance) else 1)
