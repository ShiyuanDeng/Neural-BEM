"""Activity 38: the committed single-view boundary fit on the observation files, one fit per row.

It calls experiments/reconstruct_single_view/run.py unchanged: arm bounded_raw, endpoint last_accepted,
the box of the file, and the material bound of the file's range field. That field is the one wide bound
in every group; only the control_locked rows carry the release's range, for the control diagnostics.
A row that has an output folder is never run again. Each finished row adds a line to fit_state.jsonl,
so a detached run can be followed; the script has no time stop.

    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/run_fit.py [--throwaway] [--groups ...] [--workers N]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

METHOD = "fit"
ARM, ENDPOINT = "bounded_raw", "last_accepted"


def run(job):
    """One row. The committed runner writes prediction.npz, result.json and its trajectory into the folder."""
    from experiments.reconstruct_single_view.run import run as fit
    path, output = Path(job[0]), Path(job[1])
    started = perf_counter()
    try:
        fit(path, output, ARM, budget_endpoint=ENDPOINT)
        record = SC.read_json(output/"result.json")
        status, detail = "ok", f"{record['status']} work {record['work_units']}"
    except FileExistsError:
        return job[2], path.stem, "kept", "an output folder exists", 0.0
    except Exception as error:                                   # the runner has written result.json with the trace
        status, detail = "failed", f"{type(error).__name__}: {error}"
    return job[2], path.stem, status, detail, round(perf_counter()-started, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*", default=list(SC.FIT_GROUPS), choices=SC.FIT_GROUPS)
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    jobs = [(str(p), str(SC.map_folder(run_root, METHOD, group, p.stem)), group)
            for group in args.groups for p in SC.input_files(run_root, group, args.only)]
    for _, folder, _ in jobs:
        Path(folder).parent.mkdir(parents=True, exist_ok=True)
    state = run_root/"fit_state.jsonl"                         # one line per event, for a detached run
    with state.open("a") as log:
        def note(**event):
            log.write(json.dumps(event)+"\n")
            log.flush()
        note(event="start", pid=os.getpid(), workers=args.workers, rows=len(jobs), groups=args.groups)
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for count, done in enumerate(pool.map(run, jobs), 1):
                print(*done, flush=True)
                note(event="row", done=count, of=len(jobs), group=done[0], scene=done[1], status=done[2], detail=done[3], seconds=done[4])
        note(event="end", rows=len(jobs))


if __name__ == "__main__":
    main()
