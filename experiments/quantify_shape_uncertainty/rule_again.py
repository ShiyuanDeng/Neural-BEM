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
OF_LABELS, OF_WEIGHTS = REFERENCES = ("E2's labels", 'the weighted reference')
ALL, TRUSTED, WITH, WITHOUT = 'all pools', 'trusted pools', 'with the fallback rows', 'without the fallback rows'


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


def searches_failed(rule, labels):
    """E2's ``add_failed`` of the continued search of each pass-line case."""
    return {case: E.add_failed(E.L.read_records(E.L.case_folder(rule.out, case), labels['sizes']['starts'])[1:]) for case in on_line(labels)}


def pricing(rows, labels, search_failed):
    """E2's two read-outs of what the costs leave out, over the pass-line cases among these rows: the fits with unknown
    work, and the totals with every failed call at one factorisation. None without such a case."""
    line, unknown = on_line(labels), {case_of(c): c['continued_search']['fits_with_unknown_work'] for c in labels['cases'] if 'label' in c}
    some = [r for r in rows if case_of(r) in line]
    return dict(fits_with_unknown_work=E.unknown_work(some, unknown),
                failed_calls_at_one=E.failed_at_one(some, searches(labels), labels['mean_continued_search_factorisations'], search_failed)) if some else None


def on_line(labels):
    return {tuple(c): group for group, some in labels['pass_line'].items() for c in some}


def searches(labels):
    return {case_of(c): c['continued_search']['all_factorisations'] for c in labels['cases'] if 'label' in c}


def case_of(row):
    return row['seed'], row['layout']


def e2_rows(labels, answers, rule):
    """E2's rows, made again by its own code. Refuses when a row or a total cost is not exactly the committed one."""
    entries = [c for c in labels['cases'] if 'label' in c]
    search_failed = searches_failed(rule, labels)
    rows = json.loads(json.dumps([E.case_answers(rule, e, b) for b in answers['budgets'] for e in entries]))
    if rows != answers['cases']:
        wrong = [f"{r['seed']} {r['layout']} at {r['budget']}" for r, kept in zip(rows, answers['cases']) if r != kept]
        raise ValueError(f"E2's answers are not reproduced: {len(wrong)} of {len(rows)} rows differ, first {wrong[:3]}.")
    for budget in answers['budgets']:
        here, kept = [r for r in rows if r['budget'] == budget], answers['summary'][str(budget)]
        priced = pricing(here, labels, search_failed) or dict(fits_with_unknown_work=None, failed_calls_at_one=None)
        made = json.loads(json.dumps(dict(priced, costs=costs_of(here, labels), all_cases=E.shares(here))))
        if any(kept[name] != value for name, value in made.items()):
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
    """The new work of one pool: its refits, retries and local checks, each charged once: all factorisations, failed calls apart."""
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

def tables(rows, labels, search_failed):
    """E2's tables over these rows of one budget, by E2's own functions."""
    if not rows:
        return None
    line = on_line(labels)
    some, costs = [r for r in rows if case_of(r) in line], costs_of(rows, labels)
    priced = pricing(rows, labels, search_failed)
    if priced:                                    # E2's cost tests speak of the policy named 'rule': the same for ours
        ours = pricing([dict(r, policies={**r['policies'], E2S: r['policies'][WEIGHTED]}) for r in rows], labels, search_failed)['failed_calls_at_one']
        priced['failed_calls_at_one'][WEIGHTED] = {k: ours[k] for k in ('cost_test', 'cost_test_changes', 'cost_test_decided')}
    return dict(cases=len(rows), all_cases=E.shares(rows), by_right_answer=E.shares(rows, lambda r: r['right_answer']),
                pass_line=E.shares(some, lambda r: line[case_of(r)]) or None, costs=costs,
                cost_test=costs and {name: E.cost_test(dict(costs['equal'], rule=costs['equal'][name])) for name in (E2S, WEIGHTED)},
                **(priced or dict(fits_with_unknown_work=None, failed_calls_at_one=None)),
                readings=E.readings(rows), middle=E.middle_reading(rows), middle_first_40=E.middle_first_reading(rows, labels['sizes']))


def scores(rows, labels, search_failed, reference):
    """{right answers: {pools: {rows: tables}}}: both references, all pools and trusted ones, with and without the fallback.

    A pool is trusted when it has candidates and all of them are; an empty pool is in no trusted table.
    """
    references = {OF_LABELS: rows, OF_WEIGHTS: against(rows, {case: answer for case, (answer, _) in reference.items()})}
    return {name: {pools: {kind: tables([r for r in some if keep(r) and stays(r)], labels, search_failed)
                           for kind, stays in ((WITH, lambda r: True), (WITHOUT, lambda r: r['basis'] != FROM_PARTIAL))}
                   for pools, keep in ((ALL, lambda r: True), (TRUSTED, lambda r: r['trusted'] is True))}
            for name, some in references.items()}


def changed_answers(rows):
    """What the weights change, and what another density or twice the resolution would change on top.

    The second is counted on one common set: the rows that rest on weights and have a supported answer under all three
    densities. The other rows are counted beside it, by why they are not in it.
    """
    listed = lambda some: [[r['seed'], r['layout'], r['label']] for r in some]
    moved = [r for r in rows if r['policies'][WEIGHTED]['answer'] != r['policies'][E2S]['answer']]
    result = dict(against_E2=dict(cases=len(moved), listed=[case+[r['policies'][E2S]['answer'], r['policies'][WEIGHTED]['answer']] for case, r in zip(listed(moved), moved)]))
    on_weights = [r for r in rows if r['basis'] == FROM_WEIGHTS]
    common = [r for r in on_weights if None not in (r['policies'][WEIGHTED]['answer'], *r['other_answers'].values())]
    result.update(common=len(common), left_out=dict(fallback=sum(r['basis'] == FROM_PARTIAL for r in rows), empty=sum(r['basis'] == FROM_EMPTY for r in rows),
                                                    unsupported=len(on_weights)-len(common)))
    for name in OTHERS:
        other = [r for r in common if r['other_answers'][name] != r['policies'][WEIGHTED]['answer']]
        result[name] = dict(cases=len(other), listed=listed(other))
    return result


def summary(rows, labels, reference, search_failed):
    """Everything at one budget. ``rows`` hold both policies; ``reference`` is {case: (weighted reference, basis)}."""
    total = {k: sum(r['new_work'][k] for r in rows) for k in rows[0]['new_work']} if rows else None
    return dict(bases={basis: sum(r['basis'] == basis for r in rows) for basis in BASES},
                pools=dict(trusted=sum(r['trusted'] is True for r in rows), not_trusted=sum(r['trusted'] is False for r in rows),
                           without_candidate=sum(r['trusted'] is None and r['basis'] != FROM_EMPTY for r in rows), empty=sum(r['basis'] == FROM_EMPTY for r in rows)),
                reference=dict(left_out_partial=sum(reference[case_of(r)][0] is None for r in rows), empty_keep_e2s=sum(basis == FROM_EMPTY for _, basis in reference.values()),
                               differs_from_e2s=[[r['seed'], r['layout'], r['label'], r['right_answer'], reference[case_of(r)][0]] for r in rows
                                                 if reference[case_of(r)][0] not in (None, r['right_answer'])]),
                scores=scores(rows, labels, search_failed, reference), changed=changed_answers(rows), new_work=total)


def read_rule(labels, answers, rule, lines, checks, retries, label_readings):
    """(rows, {budget: summary}, {budget: {case: reading}}, {case: weighted reference and its basis}), from ``load``.

    ``lines[case]``, ``checks[case]`` and ``retries[case]`` hold the refit, the local checks and the retry of an end as
    ``pools.read_pool`` takes them; ``label_readings[case]`` is the reading of the label pool.
    """
    entries, search_failed = {case_of(c): c for c in labels['cases'] if 'label' in c}, searches_failed(rule, labels)
    rows, readings, result = e2_rows(labels, answers, rule), {}, {}
    reference = {case: weighted_reference(entry, label_readings[case]) for case, entry in entries.items()}
    done = []
    for row in rows:
        case, budget = case_of(row), row['budget']
        pool = {name: lines[case][name] for name in passing_names(pool_records(rule, case, budget))}
        reading = P.read_pool(pool, checks[case], F.A, retries=retries[case])
        readings.setdefault(budget, {})[case] = reading
        work = new_work([*pool.values(), *(retries[case][name] for name in reading['retries']), *(checks[case][key] for key in reading['checks'])])
        done.append(with_weights(row, reading, work, entries[case]['default_passes']))
    for budget in answers['budgets']:
        result[budget] = summary([r for r in done if r['budget'] == budget], labels, reference, search_failed)
    return done, result, readings, reference
