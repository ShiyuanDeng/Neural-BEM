"""Timed fits with either a common default projection or a common oracle start."""
import signal
import time

from experiments.check_local_coverage import fit as prior_fit
from experiments.quantify_shape_uncertainty import family as F, local, pools, refit as R
from experiments.tell_missed_from_ambiguous.failures import numerical_traceback

from . import design as D


def empty(status):
    return dict(status=status, minimum=False, candidate=False, trusted=False, costs={},
                work_complete=True, work=R.NO_WORK, cpu=0.)


def default(case, record):
    q = prior_fit.search(case, record)
    if q is not None:
        record.update(projected_A=q.tolist(), status="projected")


def refit(case, record, name, start):
    family = F.FAMILIES[name]
    q = D.initial(start, family)
    record["start_q"] = q.tolist()
    problem = F.problem(q, family)
    if problem:
        record.update(status="invalid projection", problem=problem)
        return
    record["stage"] = "refit"
    end = record["end"] = R.refit(q, family, case)
    record["costs"].update(fit=end["work"], fine=end["work_fine"])
    if end["outcome"] not in (R.CANDIDATE, R.FAILS_CHECK):
        record["status"] = end["outcome"]
        return
    record["stage"] = "check"
    check = record["local"] = local.local_check(end["q"], family, case)
    record["costs"].update(local=check["work"], local_fine=check["work_fine"])
    if not check["minimum"]:
        record["status"] = "local check failed"
        return
    candidate = end["outcome"] == R.CANDIDATE
    warnings = pools.distrust(check)
    record.update(minimum=True, candidate=candidate, distrust=warnings,
                  trusted=candidate and not warnings,
                  status="candidate" if candidate else "minimum above limit")


def timed(function, case, budget, *args):
    """Charge process CPU, including final checks. Timed-out records are terminal."""
    if budget <= 0:
        return empty("budget exhausted")
    record = empty("started")
    old = signal.signal(signal.SIGPROF, prior_fit.timeout)
    cpu, wall = time.process_time(), time.perf_counter()
    signal.setitimer(signal.ITIMER_PROF, budget)
    try:
        function(case, record, *args)
    except prior_fit.CpuLimit:
        record.update(status="timeout", work_complete=False)
    except Exception:
        record.update(status="numerical failure", traceback=numerical_traceback(), work_complete=False)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0.)
        signal.signal(signal.SIGPROF, old)
    used = time.process_time()-cpu
    if used > budget or record["status"] == "timeout":
        record["status"] = "timeout"
    if record["status"] in ("timeout", "numerical failure"):
        record.update(minimum=False, candidate=False, trusted=False)
    if record["status"] == "started":
        raise RuntimeError("Phase did not set an outcome")
    record.update(cpu=used, wall=time.perf_counter()-wall, budget=budget,
                  work=R.add(R.NO_WORK, *record["costs"].values()))
    return record


def phase(name, case, start, common):
    if name == "default":
        if start is not None or common is not None:
            raise ValueError("A default search cannot have an oracle start")
        return timed(default, case, D.CPU_LIMIT)
    if name not in ("A", "C"):
        raise ValueError(name)
    if common is not None:
        if start is not None:
            raise ValueError("Search takes no truth input")
        if common["status"] != "projected":
            return empty("default "+common["status"])
        return timed(refit, case, D.CPU_LIMIT-common["cpu"], name, common["projected_A"])
    if start is None:
        raise ValueError("Missing local start")
    return timed(refit, case, D.CPU_LIMIT, name, start)
