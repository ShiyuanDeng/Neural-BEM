"""Score the development-only bounded material and inclusion comparisons."""
import json
from itertools import combinations

import numpy as np
from scipy.stats import spearmanr

from experiments.reconstruct_single_view.compare_budgeted_development import (
    CONDITIONS, RESULTS, V1, V2, digest, paired_difference, read_json, score_endpoints, summarize,
)


V3 = RESULTS / "2026-12-01_bound_material_and_inclusion_updates"
ARMS = ("bounded_raw", "feasible_point", "feasible_disk")


def observation_features(condition, case, input_hash):
    path = V1 / "inputs" / condition / f"{case}.npz"
    if digest(path) != input_hash:
        raise ValueError(f"Observation hash differs for {path}.")
    with np.load(path, allow_pickle=False) as observation:
        values = observation["scattered"]
        source = observation["sources_m"][0]
        receivers = observation["receivers_m"]
    # Acquisition origin and sampling-box centre both lie at (0, 0) m.
    cosines = (receivers @ source) / (np.linalg.norm(receivers, axis=1)*np.linalg.norm(source))
    near_tx = cosines >= np.cos(np.pi/4) - 1e-12
    if near_tx.sum() != 9:
        raise ValueError("Expected the nine native receivers within 45 degrees of TX0.")
    energy = np.abs(values)**2
    return dict(field_rms=float(np.sqrt(energy.mean())), near_tx_fraction=float(energy[near_tx].sum()/energy.sum()))


def compare():
    previous_report = V2 / "scores/development_v2_ablations.json"
    prior = {(r["condition"], r["case"]): r for r in read_json(previous_report)["rows"] if r["arm"] == "raw"}
    result = dict(v2_report_sha256=digest(previous_report), truth_sha256={}, freezes={}, summaries={},
                  paired_reductions={}, feature_error_spearman={}, rows=[])
    for condition in CONDITIONS:
        manifest = read_json(V1 / "inputs" / f"{condition}_manifest.json")
        rows = score_endpoints(condition, V3, "v3", manifest, result["truth_sha256"], ARMS)
        result["freezes"][condition] = digest(V3 / f"{condition}_v3/frozen.json")
        cases = list(manifest["cases"])
        features = {c: observation_features(condition, c, manifest["cases"][c]["sha256"]) for c in cases}
        summaries = result["summaries"][condition] = {}
        scores = {"v2_raw": np.array([prior[condition, c]["contrast_error"] for c in cases])}
        for arm in ARMS:
            cohort = [rows[c, arm] for c in cases]
            summaries[arm] = summarize(cohort)
            scores[arm] = np.array([r["contrast_error"] for r in cohort])
            for c in cases:
                result["rows"].append(dict(condition=condition, case=c, arm=arm, **features[c], **rows[c, arm]))
        result["paired_reductions"][condition] = {
            f"{old}_minus_{new}": paired_difference(scores[old]-scores[new])
            for old, new in combinations(scores, 2)}
        result["feature_error_spearman"][condition] = {
            arm: {key: float(spearmanr(errors, [features[c][key] for c in cases]).statistic)
                  for key in features[cases[0]]} for arm, errors in scores.items()}
    return result


if __name__ == "__main__":
    output = V3 / "scores/development_v3_ablations.json"
    report = compare()
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
