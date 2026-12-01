"""Independently score one explicitly released two-condition activity 10 development cohort."""
import argparse
import csv
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

from classical_geometry import NativeOperator
from classical_io import ROOT, file_sha, sha, write_json
from scoring import METRICS as RELEASE_CODE, relative_error
from scoring_activity09 import compare_replay, map_scores, scoring_truth, truth_manifest
from scoring_activity09_freezes import COHORTS, require
from scoring_activity10_freezes import BASE, PRIOR_ROOT, PRIOR_SCORE_COMMIT, preflight
from scoring_activity10_pairs import CONDITIONS, LOCAL, PRIOR, chord_metrics, decision, summarize
from scoring_pairs import METRICS, table
from scoring_freezes import published
from scoring_activity10_work import prior_cost


def old_scores(cohort, bundles):
    path = PRIOR_ROOT/"scores"/cohort/"per_case.csv"
    raw = published(path, PRIOR_SCORE_COMMIT)
    rows = []
    for r in csv.DictReader(StringIO(raw.decode())):
        arm, case, co = r["arm"], r["case"], r["condition"]
        if arm not in PRIOR:
            continue
        image, receipt, pin = bundles[co]["predictions"][case, arm]
        require(r["map_sha256"] == sha(image.astype("<f8").tobytes())
                and r["prediction_sha256"] == pin["files"].get(f"{case}/{arm}/prediction.npz", "")
                and r["input_sha256"] == pin["input_sha256"] and r["status"] == receipt["status"],
                "An activity 09 score is attached to a different image or input")
        row = dict(condition=co, case=case, arm=arm, status=r["status"], failed=r["failed"] == "True",
                   error=r["error"] or None, input_sha256=r["input_sha256"],
                   prediction_sha256=r["prediction_sha256"] or None, map_sha256=r["map_sha256"],
                   true_components=int(r["true_components"]), predicted_components=int(r["predicted_components"]),
                   background_only=r["background_only"] == "True", map_min=float(r["map_min"]), map_max=float(r["map_max"]),
                   max_abs_recorded_row_error_difference=float(r["max_abs_recorded_row_error_difference"])
                   if r["max_abs_recorded_row_error_difference"] else None)
        row.update({k:float(r[k]) if r[k] else None for k in METRICS})
        rows.append(row)
    return rows, sha(raw)


def score(cohort, bundles, output):
    rows, old_sha = old_scores(cohort, bundles)
    clean = bundles["clean"]
    cases = clean["cases"]
    directory, pins = truth_manifest(cohort, cases, clean["provenance"]["freeze_commit"])
    costs, checks, diagnostics = [], [], []
    for case in cases:
        obs = clean["observations"][case]
        truth, field, tx = scoring_truth(directory, case, pins, obs)
        operator = NativeOperator(obs, tx)
        replay = operator.predict(truth - 1.)[1]
        check = dict(case=case, truth_npz_sha256=pins[case], tx0=relative_error(replay[:,0], field[:,0]),
                     unseen15=relative_error(replay[:,1:], field[:,1:]),
                     worst_tx=max(relative_error(a,b) for a,b in zip(replay.T, field.T)))
        require(check["worst_tx"] <= 1e-4, f"Truth-forward convention mismatch for {case}")
        checks.append(check)
        cache = {}
        for co, bundle in bundles.items():
            observation = bundle["observations"][case]
            predictions = bundle["predictions"]
            for arm in PRIOR:
                costs.append(dict(condition=co, case=case, arm=arm, **prior_cost(predictions[case,arm][1])))
            for arm in LOCAL:
                image, receipt, entry = predictions[case,arm]
                key = sha(image.astype("<f8").tobytes())
                if key not in cache:
                    cache[key] = operator.predict(image - 1.)[1]
                data = map_scores(image, truth, cache[key], observation["scattered"], field)
                identity = dict(condition=co, case=case, arm=arm)
                paid, detail = bundle["details"][case,arm]
                if arm in ("local_raw", "local_projected") and entry["prediction_available"]:
                    base, april, bem = (predictions[case,a][0] for a in ("scalar","april_clipped","bem"))
                    geom = chord_metrics(base, image, april, bem)
                    detail["scorer_map_diagnostics"] = geom
                    for metric, frozen in (("off_chord_fraction","physical_off_chord_fraction"),
                                           ("outside_pixel_interval_fraction","outside_pixel_interval_fraction")):
                        reported = detail["verification"][frozen]
                        calculated = geom[metric]
                        require((reported is None and calculated is None) or (reported is not None and
                                calculated is not None and np.isclose(reported, calculated, atol=1e-10)),
                                f"{metric} mismatch at {case}/{arm}")
                costs.append(dict(**identity, **paid))
                require(detail.get("arm",arm) == arm, "Correction arm differs from prediction")
                diagnostics.append({**detail, **identity})
                row_delta = compare_replay(cache[key], observation, detail.get("row_errors"))
                require(row_delta is None or row_delta < 1e-7, f"Independent TX0 score differs at {case}/{arm}")
                rows.append(dict(**identity, status=receipt["status"], failed=not entry["prediction_available"],
                                 error=receipt.get("error"), input_sha256=entry["input_sha256"],
                                 prediction_sha256=entry["files"].get(f"{case}/{arm}/prediction.npz"),
                                 map_sha256=key, wall_seconds=paid["wall_seconds"],
                                 max_abs_recorded_row_error_difference=row_delta, **data))
    summaries, paired, differences, support = summarize(cases, rows)
    sources = [*Path(__file__).parent.glob("scoring_activity10*.py"), *(Path(__file__).with_name(s) for s in
        ("scoring_activity09.py","scoring_activity09_freezes.py","scoring_activity09_pairs.py","scoring_pairs.py",
         "scoring.py","scoring_freezes.py","classical_io.py","classical_geometry.py")),
         ROOT/"2D-MOM-ESI/src/mom_esi/solver.py", RELEASE_CODE]
    write_json(output/"summary.json", dict(cohort=cohort, cases=cases,
        freezes={co:b["provenance"] for co,b in bundles.items()},
        source_sha256={str(p.relative_to(ROOT) if ROOT in p.parents else p):file_sha(p) for p in sorted(sources)},
        prior_scores=dict(commit=PRIOR_SCORE_COMMIT, per_case_sha256=old_sha),
        bootstrap=dict(draws=10000, seed=20261201, percentiles=[2.5,97.5]),
        summaries=summaries, paired=paired, decision=decision(paired) if cohort=="fresh24" else None,
        truth_forward=checks))
    table(output/"per_case.csv", rows)
    table(output/"paired_per_case.csv", differences)
    table(output/"support_per_case.csv", support)
    write_json(output/"costs.json", costs)
    write_json(output/"decisions.json", diagnostics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "score"))
    parser.add_argument("--cohort", required=True, choices=COHORTS)
    for condition in ("clean", "noisy"):
        parser.add_argument(f"--{condition}-freeze", required=True)
        parser.add_argument(f"--{condition}-sha256", required=True)
    args = parser.parse_args()
    bundles = preflight(args.cohort, (args.clean_freeze,args.noisy_freeze), (args.clean_sha256,args.noisy_sha256))
    n = len(bundles["clean"]["cases"]) * len(LOCAL) * 2
    print(f"Verified {n} local predictions on {args.cohort} and both sets of activity 09 controls.", flush=True)
    if args.action == "score":
        dest = BASE/"scores"/args.cohort
        require(not dest.exists(), "Scoring output already exists")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as stage:
            ready = Path(stage)/"complete"
            ready.mkdir()
            score(args.cohort,bundles,ready)
            ready.rename(dest)
        print(dest, flush=True)


if __name__ == "__main__":
    main()
