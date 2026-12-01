"""Compare frozen v1 and v2 endpoints for the activity 07 development set."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import label


RESULTS = Path(__file__).resolve().parents[2] / "results/multiple_interfaces"
V1 = RESULTS / "2026-12-01_reconstruct_single_view"
V2 = RESULTS / "2026-12-01_compare_budgeted_endpoints"
CONDITIONS = ("development", "development_noise05")
ARMS = ("one", "raw", "projected")


def read_json(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def support_count(image):
    contrast = image - 1
    return int(label(contrast > max(0., contrast.max() / 2))[1])


def paired_difference(deltas):
    values = np.asarray(deltas)
    rng = np.random.default_rng(20261201)
    draws = rng.integers(0, len(values), size=(10000, len(values)))
    return dict(mean=float(values.mean()), descriptive_95pct=np.percentile(
        values[draws].mean(axis=1), [2.5, 97.5]).tolist())


def score_endpoints(condition, root, version, manifest, truth_hashes, arms=ARMS):
    path = root / f"{condition}_{version}"
    frozen = read_json(path / "frozen.json")
    expected = {(case, arm) for case in manifest["cases"] for arm in arms}
    if len(expected) != 48 or len(frozen["endpoints"]) != len(expected):
        raise ValueError("Expected the complete 16-case development cohort.")
    rows = {}
    for endpoint in frozen["endpoints"]:
        case, arm = key = (endpoint["case_id"], endpoint["arm"])
        if key not in expected or key in rows:
            raise ValueError(f"Unexpected or duplicate development endpoint {key}.")
        if endpoint["input_sha256"] != manifest["cases"][case]["sha256"]:
            raise ValueError(f"Input hash differs for {key}.")
        for name, expected_hash in endpoint["files"].items():
            if digest(path / name) != expected_hash:
                raise ValueError(f"Frozen file differs at {name}.")
        truth_file = V1 / "truth_scoring_only" / "development" / f"{case}.npz"
        truth_hashes[case] = digest(truth_file)
        with np.load(truth_file, allow_pickle=False) as data:
            truth = data["relative_permittivity"].astype(float)
        run = path / case / arm
        receipt = read_json(run / "result.json")
        image = np.ones_like(truth)
        if endpoint["prediction_available"]:
            with np.load(run / "prediction.npz", allow_pickle=False) as data:
                image = data["relative_permittivity"]
        proposals = []
        for update in receipt.get("attempts", []):
            fit = update.get("fit", {})
            proposals.append(dict(
                update=update["update"], accepted=update["accepted"], center_m=update["proposal"].get("center_m"),
                parent=update["proposal"].get("parent"), identifiable_fraction=update["proposal"].get("identifiable_fraction"),
                stop=fit.get("stop_reason", update["proposal"].get("reason")), bounds=fit.get("bounds"),
                capped_offered=fit.get("capped_endpoint_offered", False), gains=update.get("gains"),
                required_gains=update.get("required_gains")))
        refit = receipt.get("refit") or {}
        rows[key] = dict(contrast_error=float(np.linalg.norm(image - truth) / np.linalg.norm(truth - 1)),
                         true_support=support_count(truth), predicted_support=support_count(image),
                         interfaces=endpoint.get("interface_count", 0), stop=endpoint["status"],
                         proposals=proposals, refit_stop=refit.get("stop_reason"), refit_ok=refit.get("ok"),
                         accepted_capped_refit=refit.get("capped_endpoint_accepted", False),
                         work=receipt.get("work_units"),
                         seconds=receipt.get("wall_seconds", receipt["elapsed_seconds"]))
    return rows


def summarize(rows):
    scores = [r["contrast_error"] for r in rows]
    proposals = [p for r in rows for p in r["proposals"]]
    return dict(
        mean=float(np.mean(scores)), median=float(np.median(scores)), stops=dict(Counter(r["stop"] for r in rows)),
        background_returns=sum(r["interfaces"] == 0 for r in rows),
        single_support_extras=sum(r["true_support"] == 1 and r["predicted_support"] > 1 for r in rows),
        overcount_cases=sum(r["predicted_support"] > r["true_support"] for r in rows),
        undercount_cases=sum(r["predicted_support"] < r["true_support"] for r in rows),
        multi_support_undercount=sum(1 < r["true_support"] and r["predicted_support"] < r["true_support"] for r in rows),
        geometry_rejections=sum(p["bounds"] is not None and not p["bounds"]["ok"] for p in proposals),
        capped_proposals=sum(p["stop"] == "TRIAL_SOLVE_CAP" for p in proposals),
        offered_capped_proposals=sum(p["capped_offered"] for p in proposals),
        accepted_capped_proposals=sum(p["capped_offered"] and p["accepted"] for p in proposals),
        capped_refits=sum(r["refit_stop"] == "TRIAL_SOLVE_CAP" for r in rows),
        accepted_capped_refits=sum(r["accepted_capped_refit"] for r in rows),
        fallback_refits=sum(r["refit_ok"] is False for r in rows),
        work=sum(r["work"] or 0 for r in rows), median_seconds=float(np.median([r["seconds"] for r in rows])))


def compare():
    report = dict(description="Paired development ablations, 16 fixed cases per condition.",
                  truth_sha256={}, freezes={}, summaries={}, differences={}, rows=[])
    prior = read_json(V1 / "scores/development_v1_codex_ablations.json")
    old_scores = {(r["condition"], r["case"], r["arm"]): r["contrast_error"] for r in prior["rows"]}
    for condition in CONDITIONS:
        manifest = read_json(V1 / "inputs" / f"{condition}_manifest.json")
        v1, v2 = (score_endpoints(condition, root, version, manifest, report["truth_sha256"])
                  for root, version in ((V1, "v1"), (V2, "v2")))
        report["freezes"][condition] = {version: digest(root / f"{condition}_{version}/frozen.json")
                                        for version, root in (("v1", V1), ("v2", V2))}
        cases = list(manifest["cases"])
        stats = report["summaries"][condition] = {}
        differences = report["differences"][condition] = {}
        for arm in ARMS:
            stats[arm] = summarize([v2[c, arm] for c in cases])
            deltas = []
            for case in cases:
                old, new = v1[case, arm], v2[case, arm]
                if abs(old["contrast_error"] - old_scores[condition, case, arm]) > 1e-12:
                    raise ValueError(f"Published v1 score differs for {condition}/{case}/{arm}.")
                delta = old["contrast_error"] - new["contrast_error"]
                deltas.append(delta)
                report["rows"].append(dict(condition=condition, case=case, arm=arm,
                                           v1_error=old["contrast_error"], v1_minus_v2=delta, **new))
            differences[f"{arm}_v1_minus_v2"] = paired_difference(deltas)
        for arm in ("raw", "one"):
            differences[f"v2_{arm}_minus_projected"] = paired_difference(
                [v2[c, arm]["contrast_error"] - v2[c, "projected"]["contrast_error"] for c in cases])
    return report


if __name__ == "__main__":
    output = V2 / "scores/development_v2_ablations.json"
    result = compare()
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
