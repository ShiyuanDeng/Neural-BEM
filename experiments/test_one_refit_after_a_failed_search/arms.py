"""One shared default fit, one cold fit and a conditional rescue."""
from experiments.quantify_shape_uncertainty import family, refit
from experiments.tell_missed_from_ambiguous import checks, label, line_fit, line_scene, many_starts
from experiments.tell_missed_from_ambiguous.failures import numerical_traceback

ARMS = ('default', 'cold', 'hybrid')
CAP = 120.0


def default_fit(case):
    start = many_starts.default_start(case.traces, case.data, label.SETTINGS)
    result = line_fit.fit_line(case.traces, case.data, case.eta, start, settings=label.SETTINGS)
    record = result.record()
    if record['valid']:
        try:
            record['misfit_fine'] = line_fit.misfit(
                result.state, case.traces, case.data, case.eta, label.SETTINGS, fine=True)
        except Exception:
            record['fine_problem'] = numerical_traceback()
    return dict(start=start.record(), end=record, decision=checks.end_kind(record))


def family_fit(case, q):
    problem = family.problem(q, family.A)
    if problem:
        return dict(decision='invalid A start', problem=problem)
    result = refit.refit(q, family.A, case)
    state = family.state(result['q'], family.A)
    problem = family.problem(result['q'], family.A)
    coarse, fine = (float('nan') if result[key] is None else result[key] for key in ('S', 'S_fine'))
    endpoint = dict(state=state.record(), valid=problem is None, problem=problem,
                    count=case.count, misfit=coarse, misfit_fine=fine)
    decision = checks.end_kind(endpoint)
    return dict(end=endpoint, decision=decision, detail=result)


def cold_fit(case):
    start = many_starts.default_start(case.traces, case.data, label.SETTINGS)
    return dict(family_fit(case, family.numbers(start, family.A)), start=start.record())


def rescue_fit(case, endpoint):
    state = line_scene.State.from_record(endpoint['state'])
    q, gap = family.nearest(state, family.A)
    return dict(family_fit(case, q), projection_gap_m=gap)


def rescue_allowed(default):
    return (default['status'] == 'done' and default['cpu_seconds'] < CAP
            and default['value']['decision'] != checks.PASSES
            and 'state' in default['value'].get('end', {}))
