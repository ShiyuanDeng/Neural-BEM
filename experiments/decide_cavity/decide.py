"""Decide whether one SingleTX observation supports an enclosed air cavity: one input file, one output folder.

    PYTHONPATH=solvers:. python -B -m experiments.decide_cavity.decide --input OBS.npz --output OUT_DIR

The input is one `singletx-observation/1` file on the native SingleTX-EISP acquisition (transmitter 0, 32
receivers, the 64 x 64 grid on -1..1 m, background 1) with the MNIST material range 1 to 2.5. No scene name,
cohort, truth or earlier result is needed.

The method is the original 64-node Fourier-boundary schedule and the cavity rule of activity 16, exactly as
run in activity 19. This entry point adds no setting: it calls the pinned fit caller once per hypothesis,
replays each endpoint on the eight held-back receivers, and applies the pinned rule.

decision.json holds one of:
  cavity                every test of the rule passed; the nested map is selected
  cavity_not_supported  both fits are valid and a test failed; the outer-only map is selected.
                        This is NOT evidence that the object is solid.
  invalid_fit           a fit failed or is unusable; no decision is made
  unsupported_input     the file is not a supported observation; nothing is fitted
Exit code 0 for the first two, 3 for invalid_fit, 2 for unsupported_input.
Rules and record: docs/iterations/recover_multiple_interfaces/21_deliver_the_cavity_decision/.
"""
import argparse
import hashlib
import json
import os
import shutil
from io import BytesIO
from pathlib import Path
from time import perf_counter

if __name__ == "__main__":
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"

import numpy as np

NODES = 64
HYPOTHESES = dict(outer_only="outer_only", outer_plus_nested="nested")
SETTINGS = dict(outer_only="78c2d66e7f21a8a65e801ca783c2d71c18e0fd7eb8e16e47f2674c5bdf6843a9",      # the original schedule, as locked
                outer_plus_nested="fb1033aeca96dffb3f8989f017f5c31fbe11a372913414ecaa89b153a7b84e2e")
EXIT = dict(cavity=0, cavity_not_supported=0, unsupported_input=2, invalid_fit=3)
MEANING = dict(
    cavity="Every test of the cavity rule passed. The nested map is selected.",
    cavity_not_supported="Both fits are valid and at least one test of the rule failed. The outer-only map is selected. This is not evidence "
                         "that the object is solid: in three blind cohorts the rule missed 8 of 20 rings on clean rows.",
    invalid_fit="A fit failed or is unusable, so no decision is made. This is not a negative decision.",
    unsupported_input="The file is not a supported observation. Nothing was fitted.")


def check_input(path):
    """SHA-256 of the file and None, or the reason it is not a supported observation."""
    from experiments.reconstruct_single_view.run import RANGE_FIELD, read_observation, validate_material_bounds
    try:
        data = Path(path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        with np.load(BytesIO(data), allow_pickle=False) as archive:
            _, _, _, background, _, _ = read_observation(archive)
            interval = validate_material_bounds(archive[RANGE_FIELD], background)
    except Exception as error:
        return None, f"{type(error).__name__}: {error}"
    if interval != (1., 2.5) or background != 1.:
        return digest, (f"material range {list(interval)} with background {background}: this path supports the native range [1.0, 2.5] "
                        "with background 1 only")
    return digest, None


def decide(ends):
    """The decision from two evaluated endpoints, by the pinned rule. An unusable fit is never a negative decision."""
    from experiments.replicate_ring_recovery.cavity_call import make_call
    call = make_call(ends["outer_only"], ends["outer_plus_nested"])
    unusable = {t: e.get("reason") for t, e in ends.items() if not e.get("usable")}
    if unusable:
        decision, selected = "invalid_fit", ("outer_only" if ends["outer_only"].get("usable") else None)
    elif call["cavity"]:
        decision, selected = "cavity", "outer_plus_nested"
    else:
        decision, selected = "cavity_not_supported", "outer_only"
    return dict(decision=decision, meaning=MEANING[decision], selected_topology=selected, unusable_fits=unusable,
                failed_tests=[] if call["cavity"] else call["reason"].split("; "), rule_call=call)


def plain(record):
    return json.loads(json.dumps({k: v for k, v in record.items() if k != "scene"}, default=float))


def run(input_path, output):
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    digest, problem = check_input(input_path)
    if problem:
        record = dict(decision="unsupported_input", meaning=MEANING["unsupported_input"], reason=problem, input_file=Path(input_path).name, input_sha256=digest)
        (output/"decision.json").write_text(json.dumps(record, indent=1)+"\n")
        print(f"unsupported_input: {problem}")
        return record
    from experiments.diagnose_ring_recovery import fit_hypothesis
    from experiments.reconstruct_single_view.run import read_observation
    from experiments.revise_ring_schedule.evaluate import endpoint
    fit_errors = {}
    for topology, hypothesis in HYPOTHESES.items():
        try:
            fit_hypothesis.run(Path(input_path), digest, hypothesis, output/topology)
        except Exception as error:                     # the caller has written its own failure receipt; keep going
            fit_errors[topology] = f"{type(error).__name__}: {error}"
    with np.load(input_path, allow_pickle=False) as archive:
        case, native, _, _, _, _ = read_observation(archive)
    replay_started, ends, training = perf_counter(), {}, {}
    for topology in HYPOTHESES:
        try:
            end = endpoint(output/topology, native, NODES)
            if end.get("usable") and end.get("settings_sha256") != SETTINGS[topology]:
                end.update(usable=False, reason="the fit does not carry the frozen settings of the original schedule")
            training[topology] = json.loads((output/topology/"result.json").read_text()).get("training_replay", {}).get("relative_residual")
        except Exception as error:
            end = dict(usable=False, reason=fit_errors.get(topology) or f"{type(error).__name__}: {error}")
        ends[topology] = end
    replay_seconds = perf_counter()-replay_started
    record = decide(ends)
    selected = record["selected_topology"]
    if selected:
        shutil.copyfile(output/selected/"prediction.npz", output/"selected_map.npz")
    call = record["rule_call"]
    record = dict(decision=record["decision"], meaning=record["meaning"], failed_tests=record["failed_tests"], unusable_fits=record["unusable_fits"],
                  selected_topology=selected, selected_map="selected_map.npz" if selected else None,
                  selected_map_sha256=hashlib.sha256((output/"selected_map.npz").read_bytes()).hexdigest() if selected else None,
                  case_id=case, input_file=Path(input_path).name, input_sha256=digest,
                  method="original 64-node schedule and the activity 16 cavity rule, as run in activity 19; clearance at 64 nodes; air ceiling 1.15",
                  receivers=dict(fit="the 24 receivers whose index is not 3 modulo 4", held_back=[3, 7, 11, 15, 19, 23, 27, 31]),
                  misfit={t: dict(training_24=training.get(t), held_back_8=ends[t].get("held_back_relative_residual")) for t in HYPOTHESES},
                  fitted=dict(core=call["core"], host=call["host"], core_to_host_contrast_ratio=call["core_to_host_contrast_ratio"],
                              inner_equal_area_radius_m=call["inner_equal_area_radius_m"], clearance_at_64_nodes=call["clearance"],
                              outer_only_host=(ends["outer_only"].get("materials") or {}).get("host")),
                  held_back_gain=call["gain"], rule_margins=call["margins"], rule_reason=call["reason"],
                  fits={t: {k: ends[t].get(k) for k in ("usable", "reason", "status", "stop_reason", "accepted_moves", "work_units", "fit_seconds",
                                                        "geometry_refusals", "stage_reasons", "settings_sha256", "map_sha256")} for t in HYPOTHESES},
                  cost=dict(work_units=sum(ends[t].get("work_units") or 0 for t in HYPOTHESES), fit_seconds=sum(ends[t].get("fit_seconds") or 0. for t in HYPOTHESES),
                            replay_and_checks_seconds=replay_seconds, wall_seconds=perf_counter()-started, cpu_threads=1))
    (output/"decision.json").write_text(json.dumps(plain(record), indent=1)+"\n")
    print(f"{record['decision']}: {MEANING[record['decision']]}")
    if record["failed_tests"]:
        print("  failed tests:", "; ".join(record["failed_tests"]))
    print(f"  held-back misfit: outer {record['misfit']['outer_only']['held_back_8']}, nested {record['misfit']['outer_plus_nested']['held_back_8']}; "
          f"selected map: {record['selected_map']}; {record['cost']['wall_seconds']:.1f} s")
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True, type=Path, help="one singletx-observation/1 file")
    parser.add_argument("--output", required=True, type=Path, help="a new folder for the fits, the decision and the selected map")
    args = parser.parse_args()
    raise SystemExit(EXIT[run(args.input, args.output)["decision"]])
