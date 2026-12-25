"""E2's rule read again with weights (plan 01, "Part B", 4): pure functions of E2's stored records and of the refits.

E2's three actions and their order stay. Only the first question changes: "measure more" when the budget's own pool holds a
differing pair of candidates, both with weight above 0.05 (flat density, the fit's resolution). An empty pool and a partial
pool keep E2's answer. Each budget's pool is read alone: start 0, that budget's other starts and its finite changes.

E2's own code gives the pools, E2's answers, the labels' tables and the prices. ``e2_rows`` first makes E2's answers and
costs again from the stored records and refuses to go on unless they are exactly the committed ones.
"""
import json
from pathlib import Path

from experiments.tell_missed_from_ambiguous import rule as E          # first: limits the threads

from experiments.tell_missed_from_ambiguous import checks as C

from . import family as F
from . import pools as P

WEIGHTED, E2S = 'rule with weights', 'rule'
FROM_WEIGHTS, FROM_EMPTY, FROM_PARTIAL = BASES = ('weights', "empty pool: E2's answer", "partial pool: E2's answer")
OTHERS = {f'{density} density': (density, 'fit') for density in P.DENSITIES if density != P.FLAT}
OTHERS['twice the resolution'] = (P.FLAT, 'fine')


# --- E2's own answers ----------------------------------------------------------------------------------

def load(run):
    """(labels, committed answers, E2's ``Rule`` with every stored fit) of a run of E2."""
    run = Path(run)
    labels, answers = (json.loads((run/name).read_text()) for name in ('labels.json', 'answers.json'))
    return labels, answers, E.Rule(run, E.searched_cases(labels), answers['budgets'])


def costs_of(rows, labels):
    """E2's total costs over the pass-line cases among these rows."""
    line = on_line(labels)
    some = [r for r in rows if case_of(r) in line]
    return E.total_costs(some, searches(labels), labels['mean_continued_search_factorisations']) if some else None


def on_line(labels):
    return {tuple(c): group for group, some in labels['pass_line'].items() for c in some}


def searches(labels):
    return {case_of(c): c['continued_search']['all_factorisations'] for c in labels['cases'] if 'label' in c}


def case_of(row):
    return row['seed'], row['layout']


def e2_rows(labels, answers, rule):
    """E2's rows, made again by its own code. Refuses when a row or a total cost is not exactly the committed one."""
    entries = [c for c in labels['cases'] if 'label' in c]
    rows = json.loads(json.dumps([E.case_answers(rule, e, b) for b in answers['budgets'] for e in entries]))
    if rows != answers['cases']:
        wrong = [f"{r['seed']} {r['layout']} at {r['budget']}" for r, kept in zip(rows, answers['cases']) if r != kept]
        raise ValueError(f"E2's answers are not reproduced: {len(wrong)} of {len(rows)} rows differ, first {wrong[:3]}.")
    for budget in answers['budgets']:
        here, kept = [r for r in rows if r['budget'] == budget], answers['summary'][str(budget)]
        if json.loads(json.dumps(costs_of(here, labels))) != kept['costs'] or E.shares(here) != kept['all_cases']:
            raise ValueError(f"E2's tables at {budget} starts are not reproduced.")
    return rows


# --- the pools and the new answer ------------------------------------------------------------------------

def pool_records(rule, case, budget):
    """{name: E2's record} of every end of a budget, start 0 first."""
    starts, changed, base, changes = rule.ends(case, budget)
    names = ['start_0000']+[f'rule_{i:04d}' for i in range(1, budget)]+[E.change_name(base, c) for c in changes if not c.skipped]
    records = dict(zip(names, starts+changed))
    if len(records) != len(starts)+len(changed):
        raise ValueError('Two ends of one pool share a name.')
    return records


def passing_names(records):
    return [name for name, record in records.items() if C.passes(record)]


def weighted_answer(e2_answer, default_passes, reading, density=P.FLAT, resolution='fit'):
    """(answer, what it rests on). None: the density supports no candidate of a complete pool, so there is no reading."""
    if reading['status'] == P.EMPTY:
        return e2_answer, FROM_EMPTY
    if reading['status'] == P.PARTIAL:
        return e2_answer, FROM_PARTIAL
    if not reading['readings'][resolution]['densities'][density]['supported_answer']:
        return None, FROM_WEIGHTS
    return (C.MEASURE if P.heavy_pair(reading, density, resolution) else C.STOP if default_passes else C.COMPUTE), FROM_WEIGHTS


def new_work(records):
    """The new work of one pool: its refits and local checks, each charged once: all factorisations, failed calls apart."""
    total = {name: sum(r[kind][name] for r in records for kind in ('work', 'work_fine')) for name in (
        'factorisations', 'forward_right_hand_sides', 'reciprocal_right_hand_sides', 'failed_solves', 'failed_reciprocal_solves')}
    with_failures = sum(any(r[kind][name] for kind in ('work', 'work_fine') for name in ('failed_solves', 'failed_reciprocal_solves')) for r in records)
    return dict(total, records=len(records), records_with_failed_calls=with_failures, seconds=sum(r['seconds'] for r in records))


def with_weights(row, reading, work, default_passes):
    """E2's row with the new policy beside E2's own."""
    old = row['policies'][E2S]
    answer, basis = weighted_answer(old['answer'], default_passes, reading)
    others = {name: weighted_answer(old['answer'], default_passes, reading, *how)[0] for name, how in OTHERS.items()}
    failed = work['failed_solves']+work['failed_reciprocal_solves']
    new = dict(answer=answer, own=old['own']+work['factorisations'], own_unknown=old['own_unknown']+work['records_with_failed_calls'],
               own_failed=[old['own_failed'][0]+failed, old['own_failed'][1]], correct=answer == row['right_answer'])
    return dict(row, policies={**row['policies'], WEIGHTED: new}, basis=basis, pool_status=reading['status'], trusted=reading['trusted'],
                new_work=work, other_answers=others)


def weighted_reference(entry, reading):
    """The same three-way decision on the label pool alone: (reference, basis). None for a partial pool: it is left out."""
    if reading['status'] == P.PARTIAL:
        return None, FROM_PARTIAL
    return weighted_answer(entry['right_answer'], entry['default_passes'], reading)


def against(rows, reference):
    """These rows scored against other right answers; the cases without one are left out."""
    kept = [dict(r, right_answer=reference[case_of(r)]) for r in rows if reference[case_of(r)] is not None]
    return [dict(r, policies={p: dict(v, correct=v['answer'] == r['right_answer']) for p, v in r['policies'].items()}) for r in kept]


# --- the tables ------------------------------------------------------------------------------------------

def tables(rows, labels):
    """E2's tables over these rows of one budget, by E2's own functions."""
    if not rows:
        return None
    line = on_line(labels)
    some, costs = [r for r in rows if case_of(r) in line], costs_of(rows, labels)
    return dict(cases=len(rows), all_cases=E.shares(rows), pass_line=E.shares(some, lambda r: line[case_of(r)]) or None, costs=costs,
                cost_test=costs and {name: E.cost_test(dict(costs['equal'], rule=costs['equal'][name])) for name in (E2S, WEIGHTED)},
                fits_with_unknown_work={p: sum(r['policies'][p]['own_unknown'] for r in some) for p in (E2S, WEIGHTED)},
                failed_calls={p: sum(r['policies'][p]['own_failed'][0] for r in some) for p in (E2S, WEIGHTED)},
                readings=E.readings(rows), middle=E.middle_reading(rows), middle_first_40=E.middle_first_reading(rows, labels['sizes']))


def changed_answers(rows):
    """What the weights change, and what another density or twice the resolution would change on top."""
    listed = lambda some: [[r['seed'], r['layout'], r['label']] for r in some]
    moved = [r for r in rows if r['policies'][WEIGHTED]['answer'] != r['policies'][E2S]['answer']]
    result = dict(against_E2=dict(cases=len(moved), listed=[case+[r['policies'][E2S]['answer'], r['policies'][WEIGHTED]['answer']] for case, r in zip(listed(moved), moved)]))
    for name in OTHERS:
        read = [r for r in rows if r['other_answers'][name] is not None]
        other = [r for r in read if r['other_answers'][name] != r['policies'][WEIGHTED]['answer']]
        result[name] = dict(cases=len(other), listed=listed(other), no_supported_answer=len(rows)-len(read))
    return result


def summary(rows, labels, reference):
    """Everything at one budget. ``rows`` hold both policies; ``reference`` is {case: (weighted reference, basis)}."""
    bases = {basis: [r for r in rows if r['basis'] == basis] for basis in BASES}
    scored = against(rows, {case: answer for case, (answer, _) in reference.items()})
    total = {k: sum(r['new_work'][k] for r in rows) for k in rows[0]['new_work']} if rows else None
    return dict(bases={basis: len(some) for basis, some in bases.items()}, against_e2_labels=tables(rows, labels),
                without_fallback=tables([r for r in rows if r['basis'] != FROM_PARTIAL], labels),
                against_weighted_reference=dict(
                    left_out_partial=len(rows)-len(scored), empty_keep_e2s=sum(basis == FROM_EMPTY for _, basis in reference.values()),
                    reference_differs_from_e2s=[[r['seed'], r['layout'], r['label'], r['right_answer'], reference[case_of(r)][0]] for r in rows
                                                if reference[case_of(r)][0] not in (None, r['right_answer'])],
                    all_cases=E.shares(scored), by_right_answer=E.shares(scored, lambda r: r['right_answer']), middle=E.middle_reading(scored)),
                changed=changed_answers(rows), new_work=total)


def read_rule(labels, answers, rule, lines, checks, label_readings):
    """(rows, {budget: summary}, {budget: {case: reading}}, {case: weighted reference and its basis}), from ``load``.

    ``lines[case]`` and ``checks[case]`` hold the refit and the local check of an end by its name; ``label_readings[case]`` is
    the reading of the label pool.
    """
    entries = {case_of(c): c for c in labels['cases'] if 'label' in c}
    rows, readings, result = e2_rows(labels, answers, rule), {}, {}
    reference = {case: weighted_reference(entry, label_readings[case]) for case, entry in entries.items()}
    done = []
    for row in rows:
        case, budget = case_of(row), row['budget']
        pool = {name: lines[case][name] for name in passing_names(pool_records(rule, case, budget))}
        reading = P.read_pool(pool, checks[case], F.A)
        first = [one['first'] for one in P.group(pool)[0]]
        readings.setdefault(budget, {})[case] = reading
        done.append(with_weights(row, reading, new_work([*pool.values(), *(checks[case][name] for name in first)]), entries[case]['default_passes']))
    for budget in answers['budgets']:
        result[budget] = summary([r for r in done if r['budget'] == budget], labels, reference)
    return done, result, readings, reference
