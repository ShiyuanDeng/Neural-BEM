"""What a pool of label starts says, without the truth (plan 02, "Definitions"). Pure functions of records.

- An attempt is one refit from one start of an end, or a retry that this pool asked for. A pool looks through all of them.
- ``read_pool`` settles a pool of one family by activity 01's ``pools.settle`` and names the outcome of the case, its four
  flags and the returned candidate. ``read_default`` reads a pool of the default method, which has no candidates.
- ``carried`` is the policy "stop at the first step with a candidate, else go on".
- Work: ``added`` is a method's own attempts, retries and checks; ``scratch`` adds what the method stands on.
"""
from collections import Counter

from experiments.quantify_shape_uncertainty import pools as P          # first: limits the threads

from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import refit as R
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous.rule import failed_calls

DIFFERING, RETURNED, PASSING_ONLY, ABOVE, UNCHECKED, NOTHING = OUTCOMES = (
    'a differing pair', 'a candidate, no differing pair', 'a passing state, no candidate', 'a stationary point above the limit', 'not checked', 'nothing')
WITH_CANDIDATE = (DIFFERING, RETURNED)
DATA_PASS, CANDIDATE, PAIR, FAILED_CHECK = FLAGS = ('any data pass', 'a candidate', 'a differing pair', 'a failed local check')
POINT_ABOVE, POINT_UNCHECKED = 'stationary point above the limit', 'not checked'
NO_STATE = 'no stored state'                       # E2's fit raised: nothing to start from
ATTEMPTS = (R.CANDIDATE, POINT_ABOVE, POINT_UNCHECKED, R.EDGE, R.NO_MINIMUM)
STATE = ('S', 'S_fine', 'area', 'permittivity', 'q')


# --- the work ------------------------------------------------------------------------------------------------

COST = ('factorisations', 'forward_right_hand_sides', 'reciprocal_right_hand_sides', 'failed_calls', 'fits_with_unknown_work', 'fits_with_lost_counts', 'seconds')
NO_COST = dict.fromkeys(COST, 0)


def total(costs):
    costs = list(costs)
    return {name: sum(c[name] for c in costs) for name in COST}


def cost(record):
    """The work of one record of activity 01's code, at both resolutions: a line, a retry or a local check."""
    parts = record['work'], record['work_fine']
    of = lambda name: sum(p[name] for p in parts)
    return dict(factorisations=of('factorisations'), forward_right_hand_sides=of('forward_right_hand_sides'), reciprocal_right_hand_sides=of('reciprocal_right_hand_sides'),
                failed_calls=of('failed_solves')+of('failed_reciprocal_solves'), fits_with_unknown_work=0, fits_with_lost_counts=0, seconds=record['seconds'])


def failures_of_fit(record):
    """The failed calls of a fit of the default method by E2's rule: inside it, its final misfit, its fine check. None if the
    fit raised and returned no state: its counts are lost."""
    calls = failed_calls(record)
    if calls is None:
        return None
    inside, final = record['work'].get('failed_solves', 0)+record['work'].get('failed_reciprocal_solves', 0), int('final_traceback' in record)
    return dict(inside=inside, final=final, fine=calls-inside-final)


def cost_of_fit(record):
    """The work of one fit of the default method, E2's or ours: the fit, its fine check and start 0's one solve. A fit with a
    failed call is counted in ``fits_with_unknown_work``; one whose counts are lost also in ``fits_with_lost_counts``, and its
    failed calls are not known."""
    if record.get('no_state'):
        return dict(NO_COST)
    work, calls = L.work_of(record), failed_calls(record)
    known = lambda *names: sum(work[n] or 0 for n in names)
    return dict(factorisations=known('factorisations', 'fine_factorisations', 'start_factorisations'),
                forward_right_hand_sides=known('forward_right_hand_sides', 'fine_right_hand_sides', 'start_right_hand_sides'),
                reciprocal_right_hand_sides=known('reciprocal_right_hand_sides'), failed_calls=calls or 0,
                fits_with_unknown_work=work['unknown_work'], fits_with_lost_counts=int(calls is None), seconds=record.get('task_seconds', sum(record.get(k, 0.) for k in ('seconds', 'fine_seconds', 'start_seconds'))))


def cost_of_start(record):
    """The one solve that gives start 0 its permittivity. Nothing for any other start."""
    solves = L.work_of(record)
    return dict(NO_COST, factorisations=solves['start_factorisations'], forward_right_hand_sides=solves['start_right_hand_sides'],
                seconds=record.get('start_seconds', 0.) if solves['start_factorisations'] else 0.)


# --- the attempts --------------------------------------------------------------------------------------------

def attempt_outcome(end):
    """Activity 01's outcome of one attempt, with a point above the limit and a missing fine solve kept apart."""
    if end['outcome'] == R.FAILS_CHECK:
        return POINT_UNCHECKED if end['check_reason'] == R.FINE_MISSING else POINT_ABOVE
    return end['outcome']


def attempts_of(lines, retries, used):
    """[(name, start, end)] of a pool: every end of each line, then the retries that the pool asked for."""
    found = [(name, start, end) for name, line in lines.items() for start, end in line['ends'].items()]
    return found+[(name, retries[name]['start'], retries[name]['end']) for name in used]


def named(name, start, end, **more):
    return dict(name=name, start=start, **more, **{k: end[k] for k in STATE})


# --- one pool --------------------------------------------------------------------------------------------------

def outcome_of(flags, above, unchecked):
    """The first that applies, in the plan's order."""
    return (DIFFERING if flags[PAIR] else RETURNED if flags[CANDIDATE] else PASSING_ONLY if flags[DATA_PASS]
            else ABOVE if above else UNCHECKED if unchecked else NOTHING)


def read_pool(lines, checks, retries, family):
    """Everything that is read of one pool {name: line} of a family. A pool that is not settled is refused.

    ``returned`` is the first member of the group of lowest S, then of the lowest start; None unless the outcome is
    "a candidate, no differing pair". ``passing`` lists the attempts that pass the check and are no member of a group.
    ``lowest_above`` is the lowest stationary point above the limit among all attempts.
    """
    settled = P.settle(lines, checks, retries)
    if settled['needs']:
        raise ValueError(f"The pool is not settled: it needs {'; '.join(' '.join(need) for need in settled['needs'])}.")
    ends, groups, members = settled['ends'], [], set()
    for one in settled['groups']:
        check = checks[one['first'], ends[one['first']]['counts']]
        in_A = tuple(family) == F.A
        groups.append(named(one['first'], ends[one['first']]['counts'], check, members=one['members'], widest=one['widest'], distrust=P.distrust(check) if in_A else None,
                            half_width_log_area=P.HALF_WIDTH*check['sd_log_area'] if in_A else None))
        members |= {(name, ends[name]['counts']) for name in one['members']}
    attempts = attempts_of(lines, retries, settled['retries'])
    kinds = [attempt_outcome(end) for _, _, end in attempts]
    passing = [named(name, start, end, outcome=kind) for (name, start, end), kind in zip(attempts, kinds) if end['check'] == C.PASSES and (name, start) not in members]
    above = [(name, start, end) for (name, start, end), kind in zip(attempts, kinds) if kind == POINT_ABOVE]
    lowest = min(above, key=lambda a: (a[2]['S'], a[0]), default=None)
    failed = [[name, start, checks[name, start]['reason']] for name, start in settled['checks'] if not checks[name, start]['minimum']]
    pairs = [[groups[j]['name'], groups[i]['name']] for i, j in P.pairs([g['area'] for g in groups])]
    flags = {DATA_PASS: any(end['check'] == C.PASSES for _, _, end in attempts), CANDIDATE: bool(groups), PAIR: bool(pairs), FAILED_CHECK: bool(failed)}
    outcome = outcome_of(flags, above, POINT_UNCHECKED in kinds)
    return dict(starts=len(lines), outcome=outcome, flags=flags, groups=groups, pairs=pairs, returned=groups[0]['name'] if outcome == RETURNED else None,
                passing=passing, lowest_above=named(*lowest) if lowest else None, failed_checks=failed, multiple_matches=settled['multiple'],
                attempts=dict(Counter(kinds)), no_allowed_start=sum(not line['ends'] and not line.get('no_state') for line in lines.values()), without_state=sum(bool(line.get('no_state')) for line in lines.values()),
                checks=settled['checks'], retries=settled['retries'],
                added=total([*map(cost, lines.values()), *(cost(retries[name]) for name in settled['retries']), *(cost(checks[key]) for key in settled['checks'])]))


def read_default(records):
    """A pool {name: record} of the default method again: the kinds of its ends and those that pass."""
    kinds = {name: NO_STATE if r.get('no_state') else C.end_kind(r) for name, r in records.items()}
    passing = [dict(name=name, state=r['state'], S=r['misfit'], S_fine=r['misfit_fine'], area=r['area'], permittivity=r['state']['permittivity'])
               for name, r in records.items() if kinds[name] == C.PASSES]
    return dict(starts=len(records), flags={DATA_PASS: bool(passing)}, kinds=dict(Counter(kinds.values())), passing=passing, added=total(map(cost_of_fit, records.values())))


def with_scratch(reading, stored, stands_on_fits):
    """The reading with its work from scratch: E2's fits of the same starts, or for the cold loop start 0's one solve alone."""
    under = [cost_of_fit(r) if stands_on_fits else cost_of_start(r) for r in stored]
    return dict(reading, scratch=total([reading['added'], *under]))


def goes_on(reading):
    """No settled candidate group at the first step: the case goes on. A differing pair stops, as unresolved."""
    return not reading['groups']


def carried(first, later):
    """The readings of one case under the policy, {budget: reading}: a stopped case carries its first step on."""
    return {budget: dict(first if reading is None else reading, stopped=reading is None) for budget, reading in later.items()}


def first_budget(readings):
    """The first tested budget with a candidate, or None. ``readings`` is {budget: reading}."""
    return next((k for k in sorted(readings) if readings[k]['outcome'] in WITH_CANDIDATE), None)
