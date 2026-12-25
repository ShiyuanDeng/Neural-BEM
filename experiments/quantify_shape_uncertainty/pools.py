"""Pools of refitted ends: outcomes, groups, weights and rows (plan 01, "Definitions" and "Part B").

Pure functions of records. Nothing here runs a solve, reads a file or knows the truth.

- An end's record is a line of ``refit.refit_end``; a check is a record of ``local.local_check`` at a group's first member, known by
  the end's name and the start it was refitted from; a retry is a record of ``refit.retry_end``.
- A pool is {end's name: line} of the passing ends that one reading uses. Each pool, budget and family is read alone.
- ``read_pool`` settles the outcomes, groups the candidates, weighs the groups and names the row.

In a partial pool the weights are conditional on the candidates found.
"""
from collections import Counter

import numpy as np
from scipy.stats import chi2

from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import line_scene as S

from . import family as F
from .local import covariance
from .refit import CANDIDATE, NO_MINIMUM

ONE, EIGHT = (float(chi2.ppf(.95, k)) for k in (1, 8))
SAME = 0.1                                        # standard deviations
HEAVY, NEGLIGIBLE = 0.05, 0.01
WIDE = float(np.log(C.DIFFERENT))                 # full 95% width of log area, before rounding
HALF_WIDTH = 1.96
NEAR_EDGE = 2.                                    # standard deviations from an edge of the simulation's support
RISE = (0.5, 2.)                                  # trusted: a probe's rise over the predicted one
MOVE_LIMIT = 0.3                                  # trusted: 1.96 standard deviations of the normal move over the radius
COMPLETE, PARTIAL, EMPTY = 'complete', 'partial', 'empty'
FLAT, SIZE, SIMULATION = DENSITIES = ('flat', 'size-sensitive', 'simulation')
INFINITE = 'infinite'
CLASSES = ABOVE_HEAVY, ABOVE_NEGLIGIBLE, AT_NEGLIGIBLE, BELOW, NO_PAIR, NONE_FOUND, NO_SUPPORT, NO_END = (
    'pair, above 0.05', 'pair, above 0.01 up to 0.05', 'pair, equal to 0.01', 'pair, below 0.01', 'no pair, pool complete',
    'no pair found, pool partial', 'no supported answer', 'empty')
WITH_A_PAIR = CLASSES[:4]
RESOLUTIONS = dict(fit=('S', 'H'), fine=('S_fine', 'H_fine'))
ROWS = {1: 'a differing pair, both with weight', 2: 'a differing pair, one side weak', 3: 'no differing pair, wide',
        4: 'no differing pair, narrower', 5: 'no pair found, pool partial', EMPTY: 'no passing end'}


# --- the relative densities of q ---------------------------------------------------------------------

def equal_area_radius(q, family):
    return float(np.sqrt(F.state(q, family).area/np.pi))


def support_edges(q):
    """The edges of the simulation's support as (name, room, gradient): inside, every room is 0 or more.

    Each room is linear in q but those of the two discs, whose gradient is taken at q. Permittivity is read as its log.
    """
    q, unit = np.asarray(q, float), np.eye(8)
    edges = []
    for name, value, k, (low, high) in (
            ('x', q[0], 0, S.CENTRE_X), ('y', q[1], 1, S.CENTRE_Y), ('radius', q[2], 2, S.RADIUS),
            ('permittivity', q[7], 7, np.log(S.PERMITTIVITY))):
        edges += [(f'{name} low', value-low, unit[k]), (f'{name} high', high-value, -unit[k])]
    for name, at, fraction in (('ellipse part', 3, S.ELLIPSE_FRACTION), ('three-lobed part', 5, S.SECOND_FRACTION)):
        length, gradient = np.hypot(*q[at:at+2]), fraction*unit[2]
        if length > 0:
            gradient = gradient-(q[at]*unit[at]+q[at+1]*unit[at+1])/length
        edges.append((name, fraction*q[2]-length, gradient))
    return edges


def log_density(q, family, density):
    """Log of a relative density over the outline numbers in metres times log permittivity; -inf outside its support.

    ``simulation`` is that of ``line_scene.draw_truth`` in family A: uniform centre, radius and permittivity, and the two
    parts uniform in discs that grow with r. It leaves out the drawn c_2 and the redraw of outlines that cross.
    """
    if density == FLAT:
        return 0.
    if tuple(family) != F.A:
        raise ValueError('Only the flat density is defined outside family A.')
    if density == SIZE:
        return -7*float(np.log(equal_area_radius(q, family)))
    if density == SIMULATION:
        inside = all(room >= 0 for _, room, _ in support_edges(q))
        return float(q[7]-4*np.log(q[2])) if inside else -np.inf
    raise ValueError(f'No density {density!r}.')


def near_support_edges(q, H):
    """The edges of the simulation's support within 2 standard deviations of q, on either side."""
    C_q = covariance(np.array(H))
    return [name for name, room, gradient in support_edges(q) if abs(room) < NEAR_EDGE*np.sqrt(gradient@C_q@gradient)]


# --- outcomes and groups ------------------------------------------------------------------------------

def end_of(line):
    """The end that counts for a refitted line; None when no start was allowed."""
    return line['ends'][line['counts']] if line['counts'] else None


def group(lines):
    """Groups of the candidates among ``lines``, and the multiple matches.

    In order of rising S, then of the name, a candidate joins the first group whose first member lies within 0.1 standard
    deviations in that member's H; else it opens a group. A group is a dict: first (name), members, widest distance.
    ``multiple`` lists (name, first members) of the candidates that match more than one group.
    """
    candidates = sorted((name for name, line in lines.items() if line['outcome'] == CANDIDATE),
                        key=lambda name: (end_of(lines[name])['S'], name))
    groups, multiple = [], []
    for name in candidates:
        q, near = np.array(end_of(lines[name])['q']), []
        for one in groups:
            step = q-one['q']
            distance = float(np.sqrt(max(step@one['H']@step, 0.)))
            if distance <= SAME:
                near.append((one, distance))
        if near:
            near[0][0]['members'].append(name)
            near[0][0]['widest'] = max(near[0][0]['widest'], near[0][1])
        else:
            groups.append(dict(first=name, members=[name], widest=0., q=q, H=np.array(end_of(lines[name])['H'])))
        if len(near) > 1:
            multiple.append((name, [one['first'] for one, _ in near]))
    return [{k: one[k] for k in ('first', 'members', 'widest')} for one in groups], multiple


def untried(line):
    """The allowed start that has no refit yet; None without one."""
    return next((start for start, problem in line['start_problems'].items() if problem is None and start not in line['ends']), None)


def with_retry(line, retry):
    """The line of an end that goes on with its retry's end."""
    return dict(line, outcome=retry['outcome'], counts=retry['start'], ends={**line['ends'], retry['start']: retry['end']})


def settle(lines, checks, retries):
    """Settle one pool in rounds. Says what it still needs, so that whoever runs tasks can call it again.

    A round groups the candidates. Every first member needs its local check, ``checks[name, start]``. Where it is no
    minimum, every member of the group is affected: one with an untried allowed start needs the refit from there,
    ``retries[name]``, and goes on with that end if it is a candidate; any other member is "no minimum" with the check's
    reason. After a failure the candidates are grouped again; without one the pool is settled.

    ``needs`` lists (what, name, start) with what = 'check' or 'retry'; while it is not empty there is nothing else.
    ``lines`` are the pool's own: each end with the start that counts here. ``ends[name]`` has the outcome, its reason, the
    start that counts, the retry's outcome (None: this pool asked for none) and ``rejected``, [start, why] of the others.
    ``checks`` and ``retries`` are those that this pool's rounds used: what it reads and pays for, each once.
    """
    own = dict(lines)
    ends = {name: dict(outcome=line['outcome'], reason=(end_of(line) or {}).get('check_reason'), counts=line['counts'], retry=None,
                       rejected=[[start, end['outcome']] for start, end in line['ends'].items() if start != line['counts']])
            for name, line in lines.items()}
    used_checks, used_retries = [], []
    while True:
        groups, multiple = group(own)
        keys = [(one['first'], own[one['first']]['counts']) for one in groups]
        missing = [('check', *key) for key in keys if key not in checks]
        if missing:
            return dict(needs=missing)
        used_checks += [key for key in keys if key not in used_checks]
        affected = [(name, checks[key]['reason']) for one, key in zip(groups, keys) if not checks[key]['minimum'] for name in one['members']]
        if not affected:
            return dict(needs=[], lines=own, groups=groups, multiple=multiple, ends=ends, checks=used_checks, retries=used_retries)
        wanted = {name: untried(own[name]) for name, _ in affected}
        missing = [('retry', name, start) for name, start in wanted.items() if start is not None and name not in retries]
        if missing:
            return dict(needs=missing)
        for name, reason in affected:
            end = ends[name]
            end['rejected'].append([own[name]['counts'], reason])
            if wanted[name] is not None:
                retry = retries[name]
                if retry['start'] != wanted[name]:
                    raise ValueError(f"The retry of {name} is from {retry['start']}, not from {wanted[name]}.")
                used_retries.append(name)
                end['retry'] = retry['outcome']
                if retry['outcome'] == CANDIDATE:
                    own[name] = with_retry(lines[name], retry)
                    end['counts'] = retry['start']
                    continue
                end['rejected'].append([retry['start'], retry['outcome']])
            own[name] = dict(own[name], outcome=NO_MINIMUM)
            end.update(outcome=NO_MINIMUM, reason=reason)


def status_of(ends):
    if not ends:
        return EMPTY
    return COMPLETE if all(end['outcome'] == CANDIDATE for end in ends.values()) else PARTIAL


# --- trust --------------------------------------------------------------------------------------------

def distrust(check):
    """Why the local formula is not trusted at a candidate: an empty list when it is."""
    reasons = []
    for name, points in (('probe', check['probes']), ('end point', check['end_points'])):
        if any(not p['allowed'] for p in points):
            reasons.append(f'{name} not allowed')
        rises = [p['rise_over_predicted'] for p in points if p['allowed']]
        if None in rises:
            reasons.append(f'{name} not solved')
        if any(r is not None and r < 0 for r in rises):
            reasons.append(f'{name} below the candidate')
        if any(r is not None and not RISE[0] <= r <= RISE[1] for r in rises):
            reasons.append(f'{name} rise outside 0.5 to 2')
    if HALF_WIDTH*check['largest_sd_move_over_radius'] > MOVE_LIMIT:
        reasons.append('normal move beyond 30% of the radius')
    ends = check['permittivity']*np.exp(HALF_WIDTH*check['sd_log_permittivity']*np.array([-1, 1]))
    if ends[0] < S.FIT_PERMITTIVITY[0] or ends[1] > S.FIT_PERMITTIVITY[1]:
        reasons.append('permittivity range beyond 4.2 to 60')
    return reasons


# --- weights ------------------------------------------------------------------------------------------

def log_likelihood(S_, H):
    """-S/2 - log det H / 2. A value that is no number is a numerical failure that settling should have removed: refused."""
    sign, log_determinant = np.linalg.slogdet(np.array(H, float))
    if not (np.isfinite(S_) and sign > 0 and np.isfinite(log_determinant)):
        raise ValueError(f'No weight for a state with S = {S_} and a determinant of H with sign {sign} and log {log_determinant}.')
    return -S_/2-0.5*log_determinant


def weigh(checks, family, density, resolution='fit'):
    """Weights of the groups, from the local checks of their first members. None: no supported answer.

    Only the density gives a weight 0: a group outside its support. ``w2`` is the largest smaller weight over the pairs
    whose areas differ and ``pair`` that pair by position, the heavier first; None without such a pair. ``second`` is the
    ordinary second weight and ``log_odds`` that of the best against it: 'infinite' when the second group is outside the
    support, None only when there is no second group.
    """
    S_key, H_key = RESOLUTIONS[resolution]
    logs = np.array([log_likelihood(c[S_key], c[H_key])+log_density(np.array(c['q']), family, density) for c in checks])
    if not np.isfinite(logs).any():
        return None
    weights = np.exp(logs-logs.max())
    weights /= weights.sum()
    ranked, several = np.sort(logs)[::-1], len(logs) > 1
    w2, pair = second_side(weights, [c['area'] for c in checks])
    return dict(weights=weights.tolist(), supported=int(np.isfinite(logs).sum()), w2=w2, pair=pair,
                second=float(np.sort(weights)[-2]) if several else None,
                log_odds=None if not several else float(ranked[0]-ranked[1]) if np.isfinite(ranked[1]) else INFINITE)


def pairs(areas):
    """The differing pairs of areas, by position."""
    return [(i, j) for i in range(len(areas)) for j in range(i) if C.differs(areas[i], areas[j])]


def second_side(weights, areas):
    """(w2, the pair behind it by position, the heavier first), or (None, None). The first of equal ones counts."""
    apart = [(j, i) for i, j in pairs(areas)]
    if not apart:
        return None, None
    i, j = max(apart, key=lambda pair: min(weights[pair[0]], weights[pair[1]]))
    return float(min(weights[i], weights[j])), (i, j) if weights[i] >= weights[j] else (j, i)


def class_of(status, candidates, supported, w2):
    """The class of step 4, one of ``CLASSES``. Absence is claimed by a complete pool alone."""
    if status == EMPTY:
        return NO_END
    if candidates and not supported:
        return NO_SUPPORT
    if w2 is None:
        return NO_PAIR if status == COMPLETE else NONE_FOUND
    return ABOVE_HEAVY if w2 > HEAVY else ABOVE_NEGLIGIBLE if w2 > NEGLIGIBLE else AT_NEGLIGIBLE if w2 == NEGLIGIBLE else BELOW


# --- widths and rows ----------------------------------------------------------------------------------

def full_width(check, family, resolution='fit'):
    """The full 95% width of log area at a candidate."""
    gradient = F.log_area_gradient(np.array(check['q']), family)
    return float(2*HALF_WIDTH*np.sqrt(gradient@covariance(np.array(check[RESOLUTIONS[resolution][1]]))@gradient))


def passing_span(check, width, resolution='fit'):
    """A diagnostic: the ratio of areas that the linear model holds below c95(N). It is no measured end point."""
    room = C.LIMITS['p95'](check['count'])-check[RESOLUTIONS[resolution][0]]
    return float(np.exp(2*np.sqrt(max(room, 0.))*width/(2*HALF_WIDTH)))


def row_of(status, differing, weighed, width):
    """The plan's row, in its order. None: no supported answer, so no row under that density."""
    if status == EMPTY:
        return EMPTY
    if weighed is None and width is not None:                           # candidates, but none in the density's support
        return None
    if differing:
        return 1 if weighed['w2'] > HEAVY else 2
    if status == PARTIAL:
        return 5
    return 3 if width >= WIDE else 4


# --- one pool -----------------------------------------------------------------------------------------

def read_pool(lines, checks, family, densities=DENSITIES, retries={}):
    """Everything the plan reads from one pool. ``checks[name, start]`` is the local check of an end from one start and
    ``retries[name]`` a refit that a failed check asked for. A pool that is not settled is refused.

    Every class, row and flag is decided here, at full precision, and saved. Whoever counts them decides nothing again.
    """
    settled = settle(lines, checks, retries)
    if settled['needs']:
        raise ValueError(f"The pool is not settled: it needs {'; '.join(' '.join(need) for need in settled['needs'])}.")
    groups, ends = settled['groups'], settled['ends']
    starts = [ends[one['first']]['counts'] for one in groups]
    status, first = status_of(ends), [checks[one['first'], start] for one, start in zip(groups, starts)]
    areas = [c['area'] for c in first]
    distrusted = [distrust(c) for c in first]
    result = dict(status=status, passing_ends=len(ends), ends=ends, outcomes=dict(Counter(end['outcome'] for end in ends.values())),
                  reasons=dict(Counter(f"{end['outcome']}: {end['reason']}" if end['reason'] else end['outcome']
                                       for end in ends.values() if end['outcome'] != CANDIDATE)),
                  checks=settled['checks'], retries=settled['retries'],
                  pairs=[[groups[j]['first'], groups[i]['first']] for i, j in pairs(areas)], multiple_matches=settled['multiple'],
                  area_span=max(areas)/min(areas) if areas else None,
                  ends_moved_apart=sum(moved_apart(line) for line in settled['lines'].values() if line['outcome'] == CANDIDATE),
                  trusted=not any(distrusted) if first else None, readings={}, groups=[])
    for resolution, (S_key, _) in RESOLUTIONS.items():
        best = min(range(len(first)), key=lambda i: first[i][S_key], default=None)
        width = None if best is None else full_width(first[best], family, resolution)
        result['readings'][resolution] = reading = dict(
            best=None if best is None else groups[best]['first'], width=width, wide=None if best is None else width >= WIDE,
            passing_span=None if best is None else passing_span(first[best], width, resolution), densities={})
        for density in densities:
            weighed = weigh(first, family, density, resolution) if first else None
            one = weighed or dict(weights=None, supported=0, w2=None, pair=None, second=None, log_odds=None)
            pair = one['pair'] and dict(heavier=groups[one['pair'][0]]['first'], lighter=groups[one['pair'][1]]['first'],
                                        equal=one['weights'][one['pair'][0]] == one['weights'][one['pair'][1]])
            reading['densities'][density] = dict(
                one, pair=pair, supported_answer=weighed is not None if first else None,
                row=row_of(status, bool(result['pairs']), weighed, width),
                **{'class': class_of(status, bool(first), weighed is not None, one['w2'])})
    for one, start, check, reasons in zip(groups, starts, first, distrusted):
        result['groups'].append(dict(
            first=one['first'], start=start, members=one['members'], widest=one['widest'], distrust=reasons,
            near_support_edges=near_support_edges(check['q'], check['H']) if SIMULATION in densities else None,
            **{k: check[k] for k in ('q', 'S', 'S_fine', 'area', 'permittivity', 'H', 'H_fine')}))
    return result


def moved_apart(line):
    """Whether the refit's area ends 1.3 away from its stored end."""
    return C.differs(line['stored_area'], end_of(line)['area'])


def settled_lines(lines, reading, retries={}):
    """The lines as the pool of this reading counts them: with the retry where it goes on with one."""
    return {name: line if reading['ends'][name]['counts'] == line['counts'] else with_retry(line, retries[name]) for name, line in lines.items()}


def gaps_of_ends(lines, reading, retries={}):
    """Step 6: {resolution: {gap: {end: value}}}, the gaps in S of each end.

    ``stored`` is a stored end against the lowest stored S of the pool; ``candidates`` a candidate against the lowest S among
    the candidates at that resolution, so neither is ever negative; ``across`` a stored end against the first member of the
    best group: two spaces, so a negative value is no contradiction. Empty without a candidate.
    """
    own, result = settled_lines(lines, reading, retries), {}
    for resolution, (S_key, _) in RESOLUTIONS.items():
        stored = {name: line['stored_'+S_key] for name, line in lines.items()}
        found = {name: end_of(own[name])[S_key] for one in reading['groups'] for name in one['members']}
        best = min((one[S_key] for one in reading['groups']), default=None)
        result[resolution] = dict(stored={name: value-min(stored.values()) for name, value in stored.items()},
                                  candidates={name: value-min(found.values()) for name, value in found.items()},
                                  across={} if best is None else {name: value-best for name, value in stored.items()})
    return result


def gaps(lines, reading, retries={}):
    """The gaps of a pool in counts against 3.84 and c95(8). None where no end has that gap."""
    return {resolution: {kind: against_limits(np.array(list(values.values()), float)) if values else None for kind, values in kinds.items()}
            for resolution, kinds in gaps_of_ends(lines, reading, retries).items()}


def against_limits(values):
    return dict(ends=len(values), above_c95_1=int((values > ONE).sum()), above_c95_p=int((values > EIGHT).sum()), negative=int((values < 0).sum()),
                lowest=float(values.min()), median=float(np.median(values)), highest=float(values.max()))


def rare_ends(lines):
    """The passing ends without which no two stored areas would differ. Empty when no two do, or when no single end decides."""
    areas = {name: line['stored_area'] for name, line in lines.items()}
    apart = lambda some: len(some) > 1 and C.differs(min(some), max(some))
    if not apart(areas.values()):
        return []
    return [name for name in areas if not apart([a for other, a in areas.items() if other != name])]


def heavy_pair(reading, density=FLAT, resolution='fit'):
    """The rule's new first question: does the pool hold a differing pair of candidates, both with weight above 0.05?"""
    w2 = reading['readings'][resolution]['densities'][density]['w2']
    return w2 is not None and w2 > HEAVY
