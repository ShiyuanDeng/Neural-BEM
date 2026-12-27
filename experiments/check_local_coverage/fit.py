"""One A fit with no restart. The search never sees truth or the local solution."""
import signal
import time

import numpy as np

from experiments.quantify_shape_uncertainty import family as F, local, pools, refit as R
from experiments.tell_missed_from_ambiguous import checks, label, line_fit, many_starts
from experiments.tell_missed_from_ambiguous.failures import numerical_traceback
from . import design as D


class CpuLimit(BaseException):
    """Stop a long arm without the inverse solver swallowing the stop as a solver error."""


def timeout(signum, frame):
    raise CpuLimit()


def search(case, record):
    """Return the closest A projection of a valid default end. There is no fallback."""
    traces, data, eta = case.traces, case.data, case.eta
    record["stage"] = "start"
    start = many_starts.default_start(traces, data, label.SETTINGS)
    record["costs"]["start"] = D.work(1, len(traces))
    record["start"] = start.record()
    record["stage"] = "default"
    result = line_fit.fit_line(traces, data, eta, start, settings=label.SETTINGS)
    default = record["default"] = result.record()
    record["costs"]["default"] = {k: result.work[k] for k in R.WORK}
    if result.problem is None:
        record["stage"] = "default fine"
        solved = []
        try:
            default["misfit_fine"] = line_fit.misfit(result.state, traces, data, eta,
                                                     label.SETTINGS, fine=True, solved=solved)
        except Exception:
            default["fine_traceback"] = numerical_traceback()
        finally:
            record["costs"]["default_fine"] = D.work(len(solved), len(traces),
                                                     int("fine_traceback" in default))
    default["check"] = checks.end_kind(default)
    if result.problem is not None:
        record["status"] = "invalid default"
        return None
    record["stage"] = "projection"
    q, record["projection_gap"] = F.nearest(result.state, F.A)
    return q


def refit(case, q, record):
    """Check all stationary points, including ones that fail the data test."""
    record["start_A"] = q.tolist()
    problem = F.problem(q, F.A)
    if problem:
        record.update(status="invalid projection", problem=problem)
        return
    record["stage"] = "A fit"
    end = record["end"] = R.minimise(q, F.A, case)
    record["costs"]["A"] = end["work"]
    record["stage"] = "A fine"
    fine = R.evaluate(end["q"], F.A, case, fine=True, jacobian=False)
    record["costs"]["A_fine"] = fine.work
    end["S_fine"], end["fine_traceback"] = fine.S, fine.traceback
    number = lambda v: np.nan if v is None else v
    end["check"] = checks.end_kind(dict(valid=True, problem=None, count=case.count,
                                        misfit=number(end["S"]), misfit_fine=number(fine.S)))
    end["outcome"] = R.outcome(end)
    if end["outcome"] not in (R.CANDIDATE, R.FAILS_CHECK):
        record["status"] = end["outcome"]
        return
    record["stage"] = "local check"
    check = record["local"] = local.local_check(end["q"], F.A, case)
    record["costs"].update(local=check["work"], local_fine=check["work_fine"])
    if not check["minimum"]:
        record["status"] = "local check failed"
        return
    record["minimum"] = True
    record["candidate"] = end["outcome"] == R.CANDIDATE
    record["distrust"] = pools.distrust(check)
    record["trusted"] = record["candidate"] and not record["distrust"]
    record["status"] = "candidate" if record["candidate"] else "minimum above limit"


def attempt(task):
    """The task has a truth-free case, and either an oracle start or None."""
    name, arm, case, q = task
    if arm not in D.ARMS or (q is None) != (arm == "search"):
        raise ValueError("Unexpected start")
    record = dict(cell=name, arm=arm, draw=case.seed, minimum=False, candidate=False,
                  trusted=False, costs={}, work_complete=True)
    old = signal.signal(signal.SIGPROF, timeout)
    cpu, wall = time.process_time(), time.perf_counter()
    signal.setitimer(signal.ITIMER_PROF, D.CPU_SECONDS)
    try:
        if arm == "search":
            q = search(case, record)
        if q is not None:
            refit(case, q, record)
    except CpuLimit:
        record.update(status="timeout", work_complete=False, minimum=False, candidate=False, trusted=False)
    except Exception:
        record.update(status="numerical failure", traceback=numerical_traceback(),
                      work_complete=False, minimum=False, candidate=False, trusted=False)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0.)
        signal.signal(signal.SIGPROF, old)
    record.update(cpu=time.process_time()-cpu, wall=time.perf_counter()-wall)
    record["work"] = R.add(R.NO_WORK, *record["costs"].values())
    return record
