"""Cross-check predictor costs, base pins and the returned local map without opening truth."""
from collections import Counter

import numpy as np

from scoring_activity09_freezes import require


def prior_cost(receipt):
    cost = receipt.get("costs", {})
    keys = ("wall_seconds","work","work_is_lower_bound","device","cpu_threads","peak_memory_gib","setup_seconds",
            "observation_to_image_seconds","model_and_conversion_seconds","process_start_to_image_seconds",
            "method_commit","checkpoint_sha256","operator_asset_sha256","prediction_sha256")
    components = {n:{k:v[k] for k in keys if k in v} for n,v in receipt.get("constituents",{}).items()}
    return dict(wall_seconds=cost.get("total_seconds",receipt.get("elapsed_seconds")),
                correction_seconds=cost.get("correction_seconds"), costs=cost,
                constituent_costs=components, work=cost.get("work",{}))


def check_trials(trials, base_errors):
    require([t["fraction"] for t in trials] == [1., .5, .25][:len(trials)], "Unexpected trial fractions")
    retained = base_errors
    for i, trial in enumerate(trials):
        if "errors" not in trial:
            require(bool(trial.get("error")) and not trial["accepted"] and i+1 == len(trials),
                    "Failed trial lacks its error")
            continue
        new = trial["errors"]
        def decreases(a, b):
            return b-a > 1.e-8 * max(1., b)
        fit = decreases(new["fit"], base_errors["fit"])
        accept = fit and all(decreases(a,b) for a,b in zip(new["confirmation"],base_errors["confirmation"]))
        require(trial["accepted"] == accept and (not fit or i+1 == len(trials)),
                "Recorded 24/4/4 confirm or backtrack decision differs")
        if accept:
            retained = new
    return retained


def verify_map(image, base, correction, obs):
    v = correction["verification"]
    trials = correction["trials"]
    require(check_trials(trials,v["initial_errors"]) == v["row_errors"] == correction["row_errors"],
            "Returned row residuals differ from the last confirmed move")
    accepted = [t for t in trials if t["accepted"]]
    amplitude = accepted[0]["amplitude"] if accepted else 0.
    require(v["accepted_amplitude"] == amplitude and 0. <= amplitude <= 1.
            and correction["accepted"] == bool(accepted), "Wrong retained amplitude")
    expected = base
    if amplitude:
        chosen = correction["selected"]
        x, y = obs["grid_x_m"], obs["grid_y_m"]
        row, col, sign = chosen["row"], chosen["column"], chosen["sign"]
        require(0 <= row < len(y) and 0 <= col < len(x) and sign in (1, -1), "Invalid local centre or sign")
        require(np.allclose(chosen["centre_m"],[x[col], y[row]],rtol=0,atol=1e-14), "Local centre differs")
        dist = np.hypot(x[None,:]-x[col], y[:,None]-y[row])
        direction = np.maximum(0., 1.-dist/.12) * ((1.5 if sign == 1 else 1.)-base)
        expected = np.clip(base+amplitude*direction,1.,1.5)
    gap = float(np.max(np.abs(expected-image)))
    require(gap < 1.e-12, f"Returned local map differs from prescribed update by {gap}")
    return gap


def local_receipts(case, arm, predictions, bundle):
    image, rec, row = predictions[case,arm]
    co = rec.get("correction", {})
    cost = rec.get("costs", {})
    suite = bundle["suites"][case]
    paid = dict(wall_seconds=cost.get("total_seconds",rec.get("elapsed_seconds")),
                correction_seconds=cost.get("correction_seconds"), costs=cost, suite=suite,
                stage_seconds=co.get("phase_seconds"), stage_work=co.get("phase_work"),
                work=cost.get("work"), error=rec.get("error"))
    if not row["prediction_available"]:
        return paid, dict(**co, failure=rec["error"])

    base_arm = "scalar" if arm.startswith("local_") else "april_clipped"
    necessary = {"april_clipped","bem","scalar"} if base_arm == "scalar" else {"april_clipped"}
    require(set(rec["priors"]) == necessary and rec["base_arm"] == base_arm, "Wrong constituent dependencies")
    for name, entry in rec["priors"].items():
        _, previous, record = predictions[case,name]
        require(all(entry[k] == previous[k] for k in
                    ("input_sha256","settings_sha256","map_sha256","source_commit","costs","prediction_sha256"))
                and entry["result_sha256"] == record["files"][f"{case}/{name}/result.json"]
                and entry["freeze_sha256"] == bundle["provenance"]["prior_freeze_sha256"]
                and entry["origin"] == "cache", "Work or image differs from the charged activity 09 constituent")
    base, prior, _ = predictions[case,base_arm]
    p = prior["costs"]
    work, inc = cost["work"], co["work"]
    base_work = p["work"]["correction"]
    require(work["base_correction"] == base_work and work["local"] == inc and
            all(work[k] == p["work"][k] for k in ("april","bem")), "Mismatched inherited work")
    combined = Counter(base_work)
    combined.update(inc)
    require(dict(combined) == work["correction"], "Incorrect total correction work")
    stage = Counter()
    for w in co["phase_work"].values():
        require(all(type(v) is int and v >= 0 for v in w.values()), "Invalid stage work count")
        stage.update(w)
    require(all(stage[k] == inc.get(k,0) for k in stage.keys() | inc.keys()), "Stage counts do not add to incremental work")
    require(all(np.isfinite(t) and t >= 0 for t in co["phase_seconds"].values())
            and all(np.isclose(a,b,rtol=1e-12,atol=1e-12) for a,b in (
                (sum(co["phase_seconds"].values()),co["wall_seconds"]), (cost["local_seconds"],co["wall_seconds"]),
                (cost["base_correction_seconds"],p["correction_seconds"]), (cost["base_total_seconds"],p["total_seconds"]),
                (cost["correction_seconds"],p["correction_seconds"] + co["wall_seconds"]),
                (cost["total_seconds"],p["total_seconds"] + co["wall_seconds"]),
                (cost["april_seconds"] + cost["bem_seconds"] + cost["correction_seconds"],rec["wall_seconds"]))),
            "Counts of charged seconds disagree")
    require(inc["local_trial_replays"] == len(co["trials"]) <= 3 and 0 <= inc["adjoint_solves"] <= 24,
            "Local opportunity or trial budget exceeded")
    if co["opportunities"]:
        require(inc["adjoint_solves"] == 24, "Full ranking missing its 24 receiver adjoints")
        key = "projected" if arm == "local_projected" else "raw"
        winner = co["opportunities"][key]
        require(co["selected"] == (winner if winner["eligible_directions"] else None), "Chosen ranking changed")
    gain = co["gain"]
    if arm == "april_gain_local":
        require(gain["start_gain"] == 1. and .5 <= gain["gain"] <= 1.5 and len(gain["iterations"]) <= 3,
                "Gain start, return or number of rounds differs")
        steps = gain["iterations"]
        ntrial = sum(len(it["trials"]) for it in steps)
        require(inc["gain_trial_replays"] == ntrial <= 9 and
                inc["tangent_solves"] == sum(len(it["tangents"]) for it in steps) <= 3, "Gain work mismatch")
        last_gain = 1.
        retained = gain.get("initial_errors")
        for it in steps:
            require(it["base_gain"] == last_gain and all(.5<=t["gain"]<=1.5 for t in it["trials"]),
                    "Unbounded gain trial")
            retained = check_trials(it["trials"],retained)
            last_gain = next((t["gain"] for t in it["trials"] if t["accepted"]),last_gain)
        require(last_gain == gain["gain"] and retained == gain.get("row_errors"), "Last confirmed gain differs")
        base = 1. + np.minimum(.5, last_gain*(base-1.))
    else:
        require(gain is None and inc["gain_trial_replays"] == inc["tangent_solves"] == 0, "Unplanned gain work")
    require(inc["forward_solves"] == 1 + inc["gain_trial_replays"] + inc["local_trial_replays"],
            "Incremental native forward count differs from base and charged trials")
    gain_work = gain["work"] if gain else {}
    local_work = co["local_work"]
    require(all(inc[k] == local_work[k] + gain_work.get(k,0) for k in inc)
            and local_work["local_trial_replays"] == inc["local_trial_replays"]
            and local_work["adjoint_solves"] == inc["adjoint_solves"]
            and gain_work.get("forward_solves",0) == (1+inc["gain_trial_replays"] if gain else 0)
            and gain_work.get("tangent_solves",0) == inc["tangent_solves"],
            "Gain and local stage counts differ from actual attempts")
    require(co["local_base_replay_reused"] == (gain is not None and co["verification"]["initial_errors"] is not None),
            "Gain base reuse differs from retained replay")
    gap = verify_map(image, base, co, bundle["observations"][case])
    paid["stage_counts"] = dict(
        base_forward=1, gain_trial_forward=inc["gain_trial_replays"], gain_tangent=inc["tangent_solves"],
        gain_base_and_trial_forward=(1+inc["gain_trial_replays"]) if arm=="april_gain_local" else 0,
        gain_to_local_reused=co["local_base_replay_reused"],
        local_trial_forward=inc["local_trial_replays"], local_adjoint_rhs=inc["adjoint_solves"],
        inherited_forward=base_work["forward_solves"], inherited_tangent=base_work["tangent_solves"],
        total_correction_forward=combined["forward_solves"], total_correction_tangent=combined["tangent_solves"],
        total_correction_adjoint_rhs=combined["adjoint_solves"])
    return paid, dict(**co, scorer_retained_map_max_abs_difference=gap)
