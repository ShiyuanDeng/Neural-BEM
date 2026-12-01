"""Compare cold runs of the cavity decision command with the frozen activity 19 evidence. No solve.

    python -B -m experiments.decide_cavity.check_parity --runs RUNS_DIR --evidence results/multiple_interfaces/2026-12-01_test_the_fine_mesh

RUNS_DIR holds one output folder of decide.py per input, named after the input file. The evidence folder needs its
`maps.tar.gz` extracted, so that the frozen maps are at cases/original/<file>/<hypothesis>/prediction.npz.
"""
import argparse
import json
from pathlib import Path

import numpy as np

TOLERANCE = 1e-9
HYPOTHESES = ("outer_only", "outer_plus_nested")


def close(a, b):
    return a == b if (a is None or b is None) else abs(float(a)-float(b)) <= TOLERANCE


def compare(run, evidence, case):
    record = json.loads((run/"decision.json").read_text())
    frozen = json.loads((evidence/"calls_original.json").read_text())["calls"][case]["primary"]
    checks = dict(decision=record["decision"] == ("cavity" if frozen["cavity"] else "cavity_not_supported"),
                  reasons=record["rule_reason"] == frozen["reason"], selected_topology=record["selected_topology"] == frozen["selected_topology"],
                  held_back_outer=close(record["misfit"]["outer_only"]["held_back_8"], frozen["outer_held"]),
                  held_back_nested=close(record["misfit"]["outer_plus_nested"]["held_back_8"], frozen["nested_held"]),
                  gain=close(record["held_back_gain"], frozen["gain"]), core=close(record["fitted"]["core"], frozen["core"]),
                  host=close(record["fitted"]["host"], frozen["host"]),
                  inner_radius=close(record["fitted"]["inner_equal_area_radius_m"], frozen["inner_equal_area_radius_m"]),
                  margins=all(close(record["rule_margins"][k], v) for k, v in frozen["margins"].items()))
    largest = max([abs(float(record["rule_margins"][k])-float(v)) for k, v in frozen["margins"].items() if v is not None and record["rule_margins"][k] is not None]
                  + [abs(record["misfit"]["outer_only"]["held_back_8"]-frozen["outer_held"]), abs(record["misfit"]["outer_plus_nested"]["held_back_8"]-frozen["nested_held"])])
    for hypothesis in HYPOTHESES:
        saved = json.loads((evidence/"cases/original"/case/hypothesis/"result.json").read_text())
        checks[f"training_misfit_{hypothesis}"] = close(record["misfit"][hypothesis]["training_24"], saved["training_replay"]["relative_residual"])
        checks[f"settings_{hypothesis}"] = record["fits"][hypothesis]["settings_sha256"] == saved["settings_sha256"]
        checks[f"work_units_{hypothesis}"] = record["fits"][hypothesis]["work_units"] == saved["fit_work"]["work_units"]
        with np.load(run/hypothesis/"prediction.npz", allow_pickle=False) as new, np.load(evidence/"cases/original"/case/hypothesis/"prediction.npz", allow_pickle=False) as old:
            checks[f"map_{hypothesis}_exact"] = bool(np.array_equal(new["relative_permittivity"], old["relative_permittivity"]))
    with np.load(run/"selected_map.npz", allow_pickle=False) as new, np.load(evidence/"cases/original"/case/record["selected_topology"]/"prediction.npz", allow_pickle=False) as old:
        checks["selected_map_exact"] = bool(np.array_equal(new["relative_permittivity"], old["relative_permittivity"]))
    return dict(case=case, decision=record["decision"], frozen_call="YES" if frozen["cavity"] else "NO", failed_tests=record["failed_tests"],
                all_match=all(checks.values()), largest_numeric_difference=largest, checks=checks, cost=record["cost"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = [compare(folder, args.evidence, folder.name) for folder in sorted(p for p in args.runs.iterdir() if (p/"decision.json").is_file())]
    summary = dict(schema="cavity-decision-parity/1", tolerance=TOLERANCE, runs=len(results), all_match=all(r["all_match"] for r in results), results=results)
    if args.output:
        args.output.write_text(json.dumps(summary, indent=1)+"\n")
    for r in results:
        print(r["case"], r["decision"], "| frozen", r["frozen_call"], "| all match", r["all_match"], "| largest difference", r["largest_numeric_difference"],
              "| mismatches", [k for k, v in r["checks"].items() if not v])
    raise SystemExit(0 if summary["all_match"] and results else 1)
