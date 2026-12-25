"""Pools of refitted ends: outcomes, groups, weights and rows (plan 01, "Definitions" and "Part B").

Pure functions of records. Nothing here runs a solve, reads a file or knows the truth.

- An end's record is a line of ``refit.refit_end``; a check is a record of ``local.local_check`` at a group's first member.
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
from .refit import CANDIDATE, FAILS_CHECK, NO_MINIMUM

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


def settle(lines, groups, checks):
    """({name: (outcome, reason)}, the groups that stand): the local check at a first member decides for its whole group.

    ``checks`` holds the local check of every first member, by its name.
    """
    ends = {name: (line['outcome'], (end_of(line) or {}).get('check_reason')) for name, line in lines.items()}
    standing = []
    for one in groups:
        check = checks[one['first']]
        if check['minimum']:
            standing.append(one)
        else:
            ends.update({name: (NO_MINIMUM, check['reason']) for name in one['members']})
    return ends, standing


def status_of(ends):
    if not ends:
        return EMPTY
    return COMPLETE if all(outcome == CANDIDATE for outcome, _ in ends.values()) else PARTIAL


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

def log_weight(S_, H, log_prior):
    return -S_/2-0.5*np.linalg.slogdet(np.array(H))[1]+log_prior


def weigh(checks, family, density, resolution='fit'):
    """Weights of the groups, from the local checks of their first members. None: no supported answer.

    A group outside the density's support has weight 0. ``w2`` is the largest smaller weight over the pairs whose areas
    differ, None without such a pair. ``second`` is the ordinary second weight and ``log_odds`` that of the best against it.
    """
    S_key, H_key = RESOLUTIONS[resolution]
    logs = np.array([log_weight(c[S_key], c[H_key], log_density(np.array(c['q']), family, density)) for c in checks])
    if not np.isfinite(logs).any():
        return None
    weights = np.exp(logs-logs.max())
    weights /= weights.sum()
    ranked = np.sort(logs)[::-1]
    several = len(logs) > 1
    return dict(weights=weights.tolist(), supported=int(np.isfinite(logs).sum()), w2=second_side(weights, [c['area'] for c in checks]),
                second=float(np.sort(weights)[-2]) if several else None,
                log_odds=float(ranked[0]-ranked[1]) if several and np.isfinite(ranked[1]) else None)


def pairs(areas):
    """The differing pairs of areas, by position."""
    return [(i, j) for i in range(len(areas)) for j in range(i) if C.differs(areas[i], areas[j])]


def second_side(weights, areas):
    return max((float(min(weights[i], weights[j])) for i, j in pairs(areas)), default=None)


def w2_class(w2):
    """The classes of step 4."""
    if w2 is None:
        return 'no pair'
    return ('above 0.05' if w2 > HEAVY else 'above 0.01' if w2 > NEGLIGIBLE else 'equal to 0.01' if w2 == NEGLIGIBLE else 'below 0.01')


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

def read_pool(lines, checks, family, densities=DENSITIES):
    """Everything the plan reads from one pool. ``checks[name]`` is the local check of a group's first member."""
    groups, multiple = group(lines)
    ends, groups = settle(lines, groups, checks)
    status, first = status_of(ends), [checks[one['first']] for one in groups]
    areas = [c['area'] for c in first]
    result = dict(status=status, passing_ends=len(ends), ends={name: list(end) for name, end in ends.items()}, outcomes=dict(Counter(outcome for outcome, _ in ends.values())),
                  reasons=dict(Counter(f'{outcome}: {reason}' if reason else outcome for outcome, reason in ends.values() if outcome != CANDIDATE)),
                  pairs=[[groups[j]['first'], groups[i]['first']] for i, j in pairs(areas)], multiple_matches=multiple,
                  area_span=max(areas)/min(areas) if areas else None,
                  ends_moved_apart=sum(moved_apart(line) for name, line in lines.items() if ends[name][0] == CANDIDATE),
                  readings={}, groups=[])
    distrusted = [distrust(c) for c in first]
    result['trusted'] = not any(distrusted) if first else None
    for resolution, (S_key, _) in RESOLUTIONS.items():
        best = min(range(len(first)), key=lambda i: first[i][S_key], default=None)
        width = None if best is None else full_width(first[best], family, resolution)
        result['readings'][resolution] = reading = dict(
            best=None if best is None else groups[best]['first'], width=width,
            passing_span=None if best is None else passing_span(first[best], width, resolution), densities={})
        for density in densities:
            weighed = weigh(first, family, density, resolution) if first else None
            reading['densities'][density] = dict(weighed or dict(weights=None, supported=0, w2=None, second=None, log_odds=None),
                                                 supported_answer=weighed is not None if first else None,
                                                 row=row_of(status, bool(result['pairs']), weighed, width))
    for one, check, reasons in zip(groups, first, distrusted):
        result['groups'].append(dict(
            first=one['first'], members=one['members'], widest=one['widest'], distrust=reasons,
            near_support_edges=near_support_edges(check['q'], check['H']) if SIMULATION in densities else None,
            **{k: check[k] for k in ('q', 'S', 'S_fine', 'area', 'permittivity', 'H', 'H_fine')}))
    return result


def moved_apart(line):
    """Whether the refit's area ends 1.3 away from its stored end."""
    return C.differs(line['stored_area'], end_of(line)['area'])


def gaps(lines, reading):
    """Step 6: gaps in S at both resolutions, in counts against 3.84 and c95(8).

    ``stored`` is against the lowest stored S of the pool; ``candidates`` against the lowest S among the
    candidates at that resolution, so neither is ever negative; ``across`` is a stored end against the best candidate: two
    spaces, so a negative value is no contradiction. None without a candidate.
    """
    result = {}
    for resolution, (S_key, _) in RESOLUTIONS.items():
        stored = np.array([line['stored_'+S_key] for line in lines.values()], float)
        own = np.array([end_of(lines[name])[S_key] for one in reading['groups'] for name in one['members']], float)
        lowest = min((one[S_key] for one in reading['groups']), default=None)
        result[resolution] = dict(stored=against_limits(stored-stored.min()) if len(stored) else None,
                                  candidates=against_limits(own-own.min()) if len(own) else None,
                                  across=against_limits(stored-lowest) if lowest is not None and len(stored) else None)
    return result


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
