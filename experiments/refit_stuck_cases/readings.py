"""The counts and the readings of plan 02, fixed before the run: tolerances, bins, lines and how they are counted.

Pure functions of the committed tables and, where a function says so, of the errors beside the truth that ``truth.py`` made.
Nothing here reads the truth. ``numbers.py`` applies them to a run and ``report.py`` words the result.

``index`` turns ``pools.json.gz`` into {method: {case: {budget: reading}}}; a case is (seed, layout).
"""
from collections import Counter

from . import outcomes as O                       # first: limits the threads

from experiments.quantify_shape_uncertainty import refit as R
from experiments.tell_missed_from_ambiguous import checks as C

from . import cases as K

# The working tolerances (Codex's, taken by the coordinator before any labelled refit; the user has not set them).
SHAPE, IMAGE = 0.10, 0.35                         # area error for "shape recovered"; image error for "recovered"
SHOWN = (0.05, 0.10, 0.23)                        # counts of area errors below these are shown
DIFFERENT = C.DIFFERENT                           # area ratio from which a return is "at a differing area"
BINS = (0.03, 0.07)                               # gap to the family over the true radius
# The lines of the readings, in cases of the plan's 87 MANY, 103 stuck and 93 whose truth passes.
PLANNED = dict(many=87, stuck=103, truth_passes=93)
MOST_MANY, HELPS, LOW_YIELD, DISCUSS = 44, 52, 10, 10

FAMILY_NAMES = {K.MAIN: 'A', K.SMALLER: 'smaller'}
METHOD_NAMES = {K.MAIN: "A from E2's end", K.COLD: 'A from the circle', K.DEFAULT: 'default again', K.SMALLER: "smaller family from E2's end"}
ERRORS = ('area_error', 'image_error', 'area_ratio', 'permittivity_ratio')

RECOVERED, WRONG = 'recovered', 'wrong return'
SHAPE_ONLY, AT_DIFFERING_AREA, OTHER_WRONG = WRONG_PARTS = ('shape recovered only', 'at a differing area', 'neither')
STANDINGS = (RECOVERED, WRONG, *(o for o in O.OUTCOMES if o != O.RETURNED))
REACHED, MISSED, OPEN = VERDICTS = ('reached', 'search miss', 'open')
BOTH, FIRST, SECOND, NEITHER = FOUR = ('both', 'only main', 'only the other', 'neither')


def shown_with_the_numbers():
    """The tolerances and lines that the report prints."""
    return dict(shape=SHAPE, image=IMAGE, shown=list(SHOWN), planned=PLANNED, helps=HELPS, low_yield=LOW_YIELD)


# --- the cases ---------------------------------------------------------------------------------------------------

def index(pools):
    found = {method: {} for method in (*pools['methods'], 'policy')}
    for method, entries in (*pools['methods'].items(), ('policy', pools['policy'])):
        for entry in entries:
            found[method].setdefault((entry['seed'], entry['layout']), {})[entry['budget']] = entry
    return found


def kinds_of_cases(cases, truth_fails=None):
    """{name: cases}: the layouts, all, and the marked ones."""
    seeds = Counter(seed for seed, _ in cases)
    kinds = {'MANY': [c for c in cases if c[1] == 'many'], 'MIDDLE': [c for c in cases if c[1] == 'middle'], 'all': list(cases), 'seeds stuck on both layouts': [c for c in cases if seeds[c[0]] > 1]}
    return kinds if truth_fails is None else dict(kinds, **{'truth fails the check': [c for c in cases if c in truth_fails]})


# --- counts without the truth --------------------------------------------------------------------------------------

def count_outcomes(of, budget, cases):
    some = [of[c][budget] for c in cases]
    return dict(cases=len(some), outcomes={o: sum(r['outcome'] == o for r in some) for o in O.OUTCOMES}, flags={f: sum(r['flags'][f] for r in some) for f in O.FLAGS},
                more_than_one_group=sum(len(r['groups']) > 1 for r in some), distrusted=sum(bool(r['groups'] and r['groups'][0]['distrust']) for r in some))


def count_attempts(readings):
    total = sum((Counter(r['attempts']) for r in readings), Counter())
    return dict({k: total[k] for k in O.ATTEMPTS}, **{R.NO_START: sum(r['no_allowed_start'] for r in readings), O.NO_STATE: sum(r['without_state'] for r in readings),
                                                    'starts': sum(r['starts'] for r in readings)})


def four_counts(main, other, cases, succeeded):
    """Both, only main, only the other, neither. ``succeeded(readings of a method, case)`` says yes or no."""
    pairs = Counter((bool(succeeded(main, c)), bool(succeeded(other, c))) for c in cases)
    return dict(zip(FOUR, (pairs[True, True], pairs[True, False], pairs[False, True], pairs[False, False])))


def mean_cost(readings, kind):
    """The mean work a case, in factorisations and seconds; the failed calls and the fits with unknown work or lost counts as sums."""
    costs = [r[kind] for r in readings]
    count = max(len(costs), 1)
    return dict(factorisations=sum(c['factorisations'] for c in costs)/count, seconds=sum(c['seconds'] for c in costs)/count,
                **{k: sum(c[k] for c in costs) for k in ('failed_calls', 'fits_with_unknown_work', 'fits_with_lost_counts')})


def pairs_of_methods(found, sizes, kinds, question, succeeded, others):
    """Part B: [row] of main against each other method, at each budget and for each kind of cases."""
    rows = []
    for other in others:
        for budget in sizes.budgets:
            at = {m: {c: of[budget] for c, of in found[m].items()} for m in (K.MAIN, other)}
            for kind, cases in kinds.items():
                rows.append(dict(question=question, other=other, budget=budget, cases=kind, of=len(cases),
                                 **four_counts(at[K.MAIN], at[other], cases, lambda readings, c: succeeded(readings[c])),
                                 cost={f'{who}, {cost}': mean_cost([at[m][c] for c in cases], cost) for who, m in (('main', K.MAIN), ('other', other)) for cost in ('added', 'scratch')}))
    return rows


def data_pass(reading):
    return reading['flags'][O.DATA_PASS]


def with_candidate(reading):
    return reading['outcome'] in O.WITH_CANDIDATE


def first_budgets(found, cases):
    """How many cases have their first candidate at each tested budget, over the pools that were settled."""
    return {str(k): n for k, n in sorted(Counter(O.first_budget(found[K.MAIN][c]) or 0 for c in cases).items())}


def headline_of_control(rows):
    """Reading 6: of all control cases and by layout. The last count is a frequency, with each case named."""
    count = lambda some: dict(cases=len(some), with_an_end=sum(r['ends'] > 0 for r in some), with_a_candidate=sum(bool(r['candidates']) for r in some),
                              with_a_differing_candidate=sum(bool(r['differing']) for r in some), ends=sum(r['ends'] for r in some),
                              with_a_passing_state_alone=sum(r['outcome'] == O.PASSING_ONLY for r in some), attempts=count_attempts([dict(r, starts=r['ends']) for r in some]))
    return dict(all=count(rows), **{layout: count([r for r in rows if r['layout'] == layout]) for layout in ('many', 'middle')},
                named=[[r['seed'], r['layout'], r['differing']] for r in rows if r['differing']])


def count_wider(rows, sizes):
    """The 9-number family at each pool that can ask for it: asked, a data pass, a checked candidate."""
    return {str(k): dict(asked=len(some), point_is_a_minimum=sum(r['point']['minimum'] for r in some), data_pass=sum(r['end']['check'] == C.PASSES for r in some),
                         candidate=sum(r['candidate'] for r in some)) for k in sizes.wider for some in [[r for r in rows if k in r['named_by']]]}


def without_truth(sizes, pools, control, wider, truth_fails=None):
    """Everything that can be counted before the truth is read: ``summary.json``. ``numbers.py`` counts it once more with the
    cases whose truth fails the check as one more line of every table."""
    found = index(pools)
    cases = list(found[K.MAIN])
    kinds, went_on = kinds_of_cases(cases, truth_fails), [c for c in cases if sizes.last in found[K.MAIN][c]]
    of_kinds = lambda count: {kind: count(some) for kind, some in kinds.items()}
    return dict(
        cases={kind: len(some) for kind, some in kinds.items()}, first_step=sizes.first, budgets=sizes.budgets, after=sizes.after,
        main={str(k): of_kinds(lambda some: count_outcomes(found[K.MAIN], k, some)) for k in sizes.budgets},
        went_on=dict(cases=len(went_on), by_kind=of_kinds(lambda some: sum(c in went_on for c in some)),
                     **{str(k): of_kinds(lambda some: count_outcomes(found[K.MAIN], k, [c for c in some if c in went_on])) for k in sizes.after}),
        policy={str(k): of_kinds(lambda some: dict(count_outcomes(found['policy'], k, some), added=mean_cost([found['policy'][c][k] for c in some], 'added'),
                                                   scratch=mean_cost([found['policy'][c][k] for c in some], 'scratch'))) for k in sizes.after},
        first_budget=of_kinds(lambda some: first_budgets(found, some)),
        attempts={method: count_attempts([found[method][c][sizes.first] for c in cases]) for method in K.FAMILY_METHODS},
        attempts_of_extension=count_attempts([found[K.MAIN][c][sizes.last] for c in went_on]),
        other={method: {str(k): of_kinds(lambda some: count_outcomes(found[method], k, some)) for k in sizes.budgets} for method in (K.COLD, K.SMALLER)},
        default={str(k): of_kinds(lambda some: dict(cases=len(some), data_pass=sum(data_pass(found[K.DEFAULT][c][k]) for c in some),
                                                    ends=dict(sum((Counter(found[K.DEFAULT][c][k]['kinds']) for c in some), Counter())))) for k in sizes.budgets},
        pairs=pairs_of_methods(found, sizes, kinds, 'any valid pass', data_pass, (K.COLD, K.DEFAULT, K.SMALLER))
        + pairs_of_methods(found, sizes, kinds, 'a checked candidate', with_candidate, (K.COLD, K.SMALLER)),
        control=headline_of_control(control), wider=count_wider(wider, sizes))


# --- with the errors beside the truth --------------------------------------------------------------------------------

def shape_recovered(errors):
    return errors['area_error'] < SHAPE


def recovered(errors):
    return shape_recovered(errors) and errors['image_error'] < IMAGE


def at_differing_area(errors):
    return C.differs(errors['area_ratio'], 1.)


def part_of_wrong(errors):
    """Which named part of the wrong returns: shape recovered only, at a differing area, or neither."""
    return SHAPE_ONLY if shape_recovered(errors) else AT_DIFFERING_AREA if at_differing_area(errors) else OTHER_WRONG


def standing(reading, errors):
    """Where a case stands at a budget: recovered, a wrong return, or the outcome of a case that returns nothing.
    ``errors`` are those of the returned candidate, or None."""
    if reading['outcome'] != O.RETURNED:
        return reading['outcome']
    return RECOVERED if recovered(errors) else WRONG


def count_standings(standings, errors):
    """The standings of some cases and the counts of area errors, from [standing] and [errors or None]."""
    returned = [e for e in errors if e is not None]
    wrong = Counter(part_of_wrong(e) for e in returned if not recovered(e))
    return dict(cases=len(standings), standings={s: standings.count(s) for s in STANDINGS}, wrong_parts={p: wrong[p] for p in WRONG_PARTS}, returned=len(returned),
                shape_recovered=sum(map(shape_recovered, returned)), area_error_below={str(limit): sum(e['area_error'] < limit for e in returned) for limit in SHOWN})


def bin_of(gap):
    return sum(gap >= edge for edge in BINS)


BIN_NAMES = (f'below {BINS[0]:.0%}', f'{BINS[0]:.0%} to under {BINS[1]:.0%}', f'{BINS[1]:.0%} or more')


def verdict(reference_recovered, reached):
    """What a reference says of the tested starts: nothing ("open") unless it is a checked, recovered candidate."""
    return OPEN if not reference_recovered else REACHED if reached else MISSED


def first_reading(passes_of_many):
    return dict(count=passes_of_many, line=MOST_MANY, holds=passes_of_many >= MOST_MANY)


def third_reading(count):
    """Reading 3: 52 or more helps, 11 to 51 in part, 10 or fewer low yield."""
    return dict(count=count, says='the refit helps' if count >= HELPS else 'it helps in part' if count > LOW_YIELD else 'low yield')


def warning(wrong, right):
    """Reading 3b."""
    return dict(wrong=wrong, recovered=right, outnumber=wrong > right)


def seventh_reading(cases_without_candidate):
    return dict(count=cases_without_candidate, line=DISCUSS, discuss=cases_without_candidate >= DISCUSS)


def split_of_misses(entries, first):
    """Reading 7: the cases not recovered under the policy at its last budget, by how they ended. ``entries`` holds
    (stopped at the first step, standing) of each case."""
    name = lambda stopped, where: (f'{where}, stopped at {first}' if stopped else f'{where}, after the extension') if where in (WRONG, O.DIFFERING) else 'no candidate through the extension'
    return dict(Counter(name(stopped, where) for stopped, where in entries if where != RECOVERED))
