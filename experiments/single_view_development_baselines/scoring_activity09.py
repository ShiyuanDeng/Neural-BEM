"""Independently check and score the two released activity 09 development cohorts."""
import argparse
from collections import Counter
from io import BytesIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
from scipy import ndimage

from classical_geometry import NativeOperator
from classical_io import NEW, OLD, ROOT, file_sha, sha, write_json
from scoring import METRICS as RELEASE_CODE, relative_error, release, support
from scoring_activity09_freezes import BASE, COHORTS, DRAW_COMMIT, DRAW_SHA, EXPORT_COMMIT, FRESH_INPUTS, load_condition, require
from scoring_activity09_pairs import CONDITIONS, compare, stats
from scoring_pairs import table
from scoring_freezes import published

PRIOR_SCORE = NEW/"scores/activity08/v3.json"
SCORES = BASE/"scores"


def truth_manifest(cohort, inputs, ref):
    """This function and scoring_truth are called only after verifying both prediction sets."""
    if cohort == "original16":
        source = json.loads(published(PRIOR_SCORE,ref))["truth_forward"]
        pins = {r["case"]:r["truth_npz_sha256"] for r in source}
        directory = OLD/"truth_scoring_only/development"
    else:
        path = FRESH_INPUTS/"truth_scoring_only/fresh_development_manifest.json"
        raw = published(path,ref)
        require(sha(raw)=="c42e001381eee5c2d0feb9aa18a209d72f752f62f291e83f6ec9b49773f7613c"
                and raw==published(path,EXPORT_COMMIT), "Truth manifest differs from custodian export")
        source = json.loads(raw)
        require(source["schema"]=="singletx-scoring-truth/1" and source["draw_sha256"]==DRAW_SHA
                and source["draw_commit"]==DRAW_COMMIT and tuple(source["ordered_case_ids"])==inputs,
                "Fresh scoring truth does not match the custodian's locked order")
        pins = {k:v["sha256"] for k,v in source["cases"].items()}
        directory = path.parent/"fresh_development"
    require(set(pins)==set(inputs), "Truth manifest differs from the authorized draw")
    return directory, pins


def scoring_truth(directory, case, pins, clean):
    require(case in pins, "Scoring truth case not in the verified cohort")
    data = (directory/f"{case}.npz").read_bytes()
    require(sha(data)==pins[case], f"Wrong truth digest for {case}")
    with np.load(BytesIO(data),allow_pickle=False) as z:
        require(str(z["case_id"])==case and str(z["release_sha256"])==str(clean["release_sha256"]),
                f"Wrong truth identity at {case}")
        truth, fields, tx = z["relative_permittivity"], z["scattered_all_transmitters"], z["sources_m"]
    require(truth.shape==(64,64) and fields.shape==(32,16) and tx.shape==(16,2)
            and np.isfinite(truth).all() and np.isfinite(fields).all() and np.array_equal(tx[:1],clean["sources_m"])
            and np.array_equal(fields[:,0],clean["scattered"]), f"Truth geometry or TX0 mismatch at {case}")
    return truth, fields, tx


def map_scores(image, truth, predicted, measured, field):
    ts, ps = support(truth), support(image)
    union = np.count_nonzero(ts|ps)
    return dict(contrast_error=relative_error(image-1.,truth-1.),
                field_measured=relative_error(predicted[:,0],measured),
                field_tx0_clean=relative_error(predicted[:,0],field[:,0]),
                field_unseen15=relative_error(predicted[:,1:],field[:,1:]),
                true_components=int(ndimage.label(ts)[1]), predicted_components=int(ndimage.label(ps)[1]),
                support_iou=np.count_nonzero(ts&ps)/union if union else 1.,
                background_only=bool(np.all(image==1.)), map_min=float(image.min()),map_max=float(image.max()),
                **{"release_"+k:v for k,v in release.single_tx_metrics(image,truth).items()})


def decision_record(condition, case, arm, correction):
    history = correction.get("iterations",[])
    accepted = sum(t.get("accepted",False) for step in history for t in step.get("trials",[]))
    return dict(condition=condition,case=case,arm=arm,chosen=correction.get("chosen"),
                stop=correction.get("stop_reason"),fallback=correction.get("fallback"),weights=correction.get("weights"),
                regions=correction.get("regions"),region_pixels=correction.get("region_pixels"),
                april_thresholds=correction.get("april_thresholds"),attempted_linearizations=len(history),
                accepted_updates=accepted,initial_errors=correction.get("initial_errors"),
                row_errors=correction.get("row_errors"),endpoint_residuals=correction.get("endpoints"),
                iterations=history)


def accounting(receipt, suite):
    costs = receipt.get("costs",{})
    constituents = receipt["constituents"]
    def original(kind):
        return constituents.get(kind,{}).get("wall_seconds",0. if receipt["status"]!="failed" else None)
    return dict(wall_seconds=costs.get("total_seconds",receipt.get("wall_seconds")),
                april_seconds=costs.get("april_seconds",original("april")),
                bem_seconds=costs.get("bem_seconds",original("bem")),
                correction_seconds=costs.get("correction_seconds"),peak_memory_gib=costs.get("peak_memory_gib"),
                correction_peak_gib=costs.get("correction_process_peak_memory_gib"),gpu=costs.get("gpu"),
                device=costs.get("device"),cpu_threads=costs.get("cpu_threads"),
                suite_elapsed_seconds=suite["elapsed_seconds"],suite_peak_gib=suite["process_peak_memory_gib"],
                work=costs.get("work"),correction_phase_seconds=receipt.get("correction",{}).get("phase_seconds"),
                constituent_costs={name:{k:value[k] for k in ("wall_seconds","peak_memory_gib","work","device",
                    "cpu_threads","origin","work_is_lower_bound","prediction_sha256","settings_sha256","method_commit",
                    "checkpoint_sha256","operator_asset_sha256","setup_seconds","observation_to_image_seconds",
                    "model_and_conversion_seconds","process_start_to_image_seconds") if k in value}
                    for name,value in constituents.items()})


def compare_replay(predicted, obs, info):
    if not info:
        return None
    measured = obs["scattered"]
    delta = predicted[:,0]-measured
    fit = np.flatnonzero(np.arange(32)%4 != 3)
    groups = [fit,np.arange(3,32,8),np.arange(7,32,8),np.arange(32)]
    reference = np.r_[info["fit"],info["confirmation"],info["all"]]
    floor = 1e-12*max(1., np.linalg.norm(measured))
    actual = [np.linalg.norm(delta[g])/max(floor,np.linalg.norm(measured[g])) for g in groups]
    return float(np.max(np.abs(actual-reference)))


def summarize_decisions(arms, rows):
    summary = {}
    for condition in CONDITIONS:
        summary[condition] = {}
        for arm in arms:
            group = [r for r in rows if r["condition"]==condition and r["arm"]==arm]
            exterior = [r["weights"][0] for r in group if arm=="regional" and r["weights"]]
            summary[condition][arm] = dict(
                stop_counts=dict(Counter(r["stop"] or "no_decision" for r in group)),
                fallback_counts=dict(Counter(r["fallback"] or "none" for r in group)),
                selected_counts=dict(Counter(r["chosen"] for r in group if r["chosen"] is not None)),
                accepted_update_cases=sum(r["accepted_updates"]>0 for r in group),
                accepted_updates=sum(r["accepted_updates"] for r in group),
                empty_partition_cases=sum(0 in (r["region_pixels"] or []) for r in group),
                exterior_weight=stats(exterior) if exterior else None,
                exterior_zero_cases=sum(w==0 for w in exterior))
    return summary


def score(cohort, bundles, output):
    first = bundles["clean"]
    cases, arms = first["cases"],first["arms"]
    directory,pins = truth_manifest(cohort,cases,first["provenance"]["freeze_commit"])
    rows, costs, decisions, checks = [], [], [], []
    for case in cases:
        clean = first["observations"][case]
        truth,field,tx = scoring_truth(directory,case,pins,clean)
        operator = NativeOperator(clean,tx)
        truth_pred = operator.predict(truth-1.)[1]
        check = dict(case=case,truth_npz_sha256=pins[case],tx0=relative_error(truth_pred[:,0],field[:,0]),
                     unseen15=relative_error(truth_pred[:,1:],field[:,1:]),
                     worst_tx=max(relative_error(p,t) for p,t in zip(truth_pred.T,field.T)))
        require(check["worst_tx"]<=1e-4, f"Truth-forward convention mismatch for {case}: {check}")
        checks.append(check)
        field_cache = {}
        for condition,bundle in bundles.items():
            obs = bundle["observations"][case]
            for arm in arms:
                image,receipt,entry = bundle["predictions"][case,arm]
                identity = dict(condition=condition,case=case,arm=arm)
                image_digest = sha(image.astype("<f8",copy=False).tobytes())
                if image_digest not in field_cache:
                    field_cache[image_digest] = operator.predict(image-1.)[1]
                predicted = field_cache[image_digest]
                paid = accounting(receipt,bundle["suites"][case])
                costs.append(dict(**identity, **paid))
                decision = decision_record(condition,case,arm,receipt.get("correction",{}))
                decisions.append(decision)
                data = map_scores(image,truth,predicted,obs["scattered"],field)
                rows.append(dict(**identity, input_sha256=entry["input_sha256"],
                    prediction_sha256=entry["files"].get(f"{case}/{arm}/prediction.npz"),
                    map_sha256=image_digest, failed=not entry["prediction_available"],status=entry["status"],
                    error=receipt.get("error"), wall_seconds=paid["wall_seconds"],
                    max_abs_recorded_row_error_difference=compare_replay(predicted,obs,decision["row_errors"]), **data))
    summaries,paired,diffs,choices,diagnostics = compare(cases,arms,rows)
    decision_summary = summarize_decisions(arms,decisions)
    for co in CONDITIONS:
        for arm in arms:
            group = [r for r in costs if r["condition"]==co and r["arm"]==arm]
            summaries[co][arm]["costs"] = {k:stats([r[k] for r in group]) for k in (
                "april_seconds","bem_seconds","correction_seconds","wall_seconds","peak_memory_gib",
                "correction_peak_gib","suite_elapsed_seconds","suite_peak_gib")}
    sources = [Path(__file__), *(Path(__file__).with_name(x) for x in ("scoring_activity09_freezes.py",
               "scoring_activity09_pairs.py","scoring.py","scoring_pairs.py","scoring_freezes.py","classical_io.py",
               "classical_geometry.py")), ROOT/"2D-MOM-ESI/src/mom_esi/solver.py", RELEASE_CODE]
    write_json(output/"summary.json",dict(cohort=cohort,cases=cases,arms=arms,
        freezes={c:b["provenance"] for c,b in bundles.items()},
        bootstrap=dict(case_count=len(cases),draws=10000,seed=20261201,percentiles=[2.5,97.5]),
        source_sha256={str(p):file_sha(p) for p in sources},positive_difference="Comparator error/time minus candidate.",
        summaries=summaries,paired=paired,selector=diagnostics,decisions=decision_summary,truth_forward=checks))
    table(output/"per_case.csv",rows)
    table(output/"paired_per_case.csv",diffs)
    table(output/"selector_per_case.csv",choices)
    write_json(output/"decisions.json",decisions)
    write_json(output/"costs.json",costs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("check","score"))
    parser.add_argument("--cohort",required=True,choices=COHORTS)
    parser.add_argument("--clean-freeze",required=True)
    parser.add_argument("--noisy-freeze",required=True)
    args = parser.parse_args()
    refs = (args.clean_freeze,args.noisy_freeze)
    bundles = {co:load_condition(args.cohort,co,ref) for co,ref in zip(CONDITIONS,refs)}
    clean,noisy = (bundles[co] for co in CONDITIONS)
    require(clean["cases"]==noisy["cases"] and clean["arms"]==noisy["arms"],"Condition freezes differ")
    for key in ("method_tree_sha256","method_manifest_sha256","settings_without_arm_sha256"):
        require(clean["provenance"][key]==noisy["provenance"][key], f"Condition freezes differ on {key}")
    for case in clean["cases"]:
        a,b = clean["observations"][case], noisy["observations"][case]
        require(all(np.array_equal(a[k],b[k]) for k in a if k!="scattered"), f"Acquisition differs for {case}")
    print(f"{args.cohort}: verified {sum(len(b['predictions']) for b in bundles.values())} outputs",flush=True)
    if args.action=="score":
        dest = SCORES/args.cohort
        require(not dest.exists(),"An independent score for this cohort already exists")
        SCORES.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory(dir=SCORES) as tmp:
            ready = Path(tmp)/"complete"
            ready.mkdir()
            score(args.cohort,bundles,ready)
            ready.rename(dest)
        print(dest,flush=True)


if __name__=="__main__":
    main()
