"""Part B: the rule, its baselines and their cost, at 10, 20 and 40 starts (plan 02).

The situation: the default fit (start 0) of a case has ended. The rule spends its budget B, which is start 0
and B-1 starts of its own stream, then refits the finite changes of one state, and names what the default fit
needs: "compute more", "measure more" or "stop". It never reads the 199 label starts.

``run`` does the fits, for every case that Part A searched, in one pool; it needs the case names in
``labels.json`` and nothing else of it. ``answers`` applies the decision tables, which are pure functions of
records, compares them with the labels and writes ``answers.json`` and ``rule_fits.csv.gz``. The changed state is
chosen at each budget; a state chosen at two budgets is refitted once.

Cost is counted in factorisations, the fine check of every fit included. Start 0 has ended before any policy
acts, so no policy pays for it, and "compute more" costs the case's continued search, starts 1 to 199. A fit
whose work is unknown because it raised is counted beside every cost that would include it. The totals are also given with every failed call at one
factorisation, the most it can cost: ``cost_test_changes`` compares the two totals, and ``cost_test_decided`` says of
each comparison whether any mixture of the two could turn it.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.rule run --out <run> --workers 14
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.rule answers --out <run>
"""
import argparse
import json
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from . import many_starts as MS  # noqa: E402
from .finite_changes import finite_changes  # noqa: E402
from .line_scene import State  # noqa: E402
from .pool import finish, run_part, write_json  # noqa: E402

BUDGETS = (10, 20, 40)
LINE_BUDGET, LINE_CORRECT = 20, 16           # the user's pass line: 16 of 20 in both groups, at 20 starts
PRICES = dict(cheap=.1, equal=1., dear=10.)  # price of 8 traces over the mean continued search of the pass-line cases
MIDDLE_FEWEST = 8                            # the middle group is read when both sides have this many cases
MIDDLE_FIRST = 40                            # seeds of the middle group as first planned; 80 since the labels were seen
UNSEEN = 0.5                                 # the unseen-minima baseline computes more from this many missing classes


# --- the decision tables: pure functions of records -------------------------------------------------

def rule_answer(records):
    """The plan's table. ``records[0]`` is start 0; the rest are the rule's other ends."""
    return C.right_answer(C.outcome_of(records), C.passes(records[0]))


def area_classes(areas):
    """Number of area classes: in rising order, a class ends where the next area is 1.3 times its smallest."""
    count, smallest = 0, None
    for area in sorted(areas):
        if smallest is None or C.differs(smallest, area):
            count, smallest = count+1, area
    return count


def unseen_answer(records):
    """Unseen minima, a heuristic on area classes: w (n-1)/(n-w-2) classes of valid ends are expected in all.

    Stopped ends need not be minima, so this is no estimate of the number of local minima.
    """
    ends = [r['area'] for r in records if C.has_valid_end(r)]
    n, w = len(ends), area_classes(ends)
    if n <= w+2 or w*(n-1)/(n-w-2)-w >= UNSEEN:
        return C.COMPUTE
    return C.MEASURE if C.outcome_of(records) == 'ambiguous' else C.STOP


def trace_count_answer(layout, default):
    return C.MEASURE if layout == 'few' else C.STOP if C.passes(default) else C.COMPUTE


def state_to_change(records):
    """Position of the passing end with the lowest M, or of the valid end with the lowest M; None if none is valid."""
    usable = [i for i, r in enumerate(records) if C.has_valid_end(r) and np.isfinite(r['misfit'])]
    good = [i for i in usable if C.passes(records[i])]
    return min(good or usable, key=lambda i: records[i]['misfit'], default=None)


def differs_from_start_0(records):
    """Whether a passing state of the budget differs in area from start 0's end; None if start 0 has no valid end."""
    if not C.has_valid_end(records[0]):
        return None
    return any(C.passes(r) and C.differs(r['area'], records[0]['area']) for r in records)


def price(answer, right, own, search, traces):
    """Factorisations of a policy on one case: its own fits, its answer, and the right one if it was wrong."""
    of = {C.COMPUTE: search, C.MEASURE: traces, C.STOP: 0.}
    return own+of[answer]+(of[right] if answer != right else 0.)


def failed_calls(record):
    """Calls of a fit that raised, each at most one factorisation: the solves and reciprocal solves inside it, its final
    misfit and its fine check. None if the fit raised and returned no state: its counts are lost and have no such bound."""
    if C.end_kind(record) == C.NO_END:
        return None
    inside = record['work'].get('failed_solves', 0)+record['work'].get('failed_reciprocal_solves', 0)
    return inside+('final_traceback' in record)+('exception' in (record.get('fine_problem'), record['problem']))


def add_failed(records):
    """(failed calls of these fits, fits whose counts are lost)."""
    calls = [failed_calls(r) for r in records]
    return sum(n for n in calls if n is not None), calls.count(None)


# --- the fits ---------------------------------------------------------------------------------------

def change_name(base, change):
    return f"change_{base:04d}_{change.kind}{'_'+change.direction if change.direction else ''}"


def fit_task(task):
    folder, case, name, given = task
    kept = L.prepare(L.case_folder(folder, case), case)
    target = rule_folder(folder, case)
    target.mkdir(parents=True, exist_ok=True)
    return MS.fit_start(dict(given, folder=str(target), name=name, seed=kept['seed'], traces=kept['traces'], data=kept['data'],
                             eta=kept['eta'], settings=kept['settings']))


def rule_folder(out, case):
    return Path(out)/'rule'/L.case_folder(out, case).name


class Rule:
    """The fits of all cases: the starts at once, and the finite changes of a budget when its starts have ended."""

    def __init__(self, out, cases, budgets=BUDGETS):
        self.out, self.budgets, self.records, self.changes = Path(out), budgets, {}, {}
        for case in cases:
            records = {'start_0000': json.loads((L.case_folder(out, case)/'start_0000.json').read_text())}
            for path in sorted(rule_folder(out, case).glob('*.json')):
                records[path.stem] = json.loads(path.read_text())
            self.records[case] = records

    def starts(self, case, budget):
        """The ends of the budget's starts, start 0 first; None while one is missing."""
        found = [self.records[case].get(name) for name in ['start_0000']+[f'rule_{i:04d}' for i in range(1, budget)]]
        return None if None in found else found

    def changed(self, case, budget):
        """The state that the budget changes and its nine changes: (position, changes)."""
        records = self.starts(case, budget)
        base = state_to_change(records)
        if base is None:
            return None, []
        if (case, base) not in self.changes:
            self.changes[case, base] = finite_changes(State.from_record(records[base]['state']))
        return base, self.changes[case, base]

    def wanted(self, case):
        """Every fit of a case that can be named now, in order."""
        tasks = {f'rule_{i:04d}': dict(index=i, stream=MS.RULE_STREAM) for i in range(1, max(self.budgets))}
        for budget in self.budgets:
            if self.starts(case, budget) is not None:
                base, changes = self.changed(case, budget)
                tasks.update({change_name(base, c): dict(index=base, begin=c.state.record()) for c in changes if not c.skipped})
        return tasks

    def react(self, name, record):
        if name is None:
            self.issued = {(case, key) for case, records in self.records.items() for key in records}
            cases = list(self.records)
        else:
            self.records[name[0]][name[1]] = record
            cases = [name[0]]
        new = {(case, key): (str(self.out), case, key, given) for case in cases for key, given in self.wanted(case).items()
               if (case, key) not in self.issued}
        self.issued.update(new)
        return new

    def ends(self, case, budget):
        """(ends of the starts, ends of the finite changes, position of the changed state, the changes)."""
        base, changes = self.changed(case, budget)
        return (self.starts(case, budget), [self.records[case][change_name(base, c)] for c in changes if not c.skipped],
                base, changes)


def searched_cases(labels):
    return [(c['seed'], c['layout']) for c in labels['cases'] if 'label' in c]


def run(out, workers, budgets=BUDGETS):
    labels = json.loads((out/'labels.json').read_text())
    manifest, described = out/'part_b.json', dict(budgets=list(budgets), cases=[list(c) for c in searched_cases(labels)])
    if not manifest.exists():
        write_json(manifest, described)
    elif json.loads(manifest.read_text()) != described:
        raise ValueError(f'{out} holds a Part B with other cases or budgets.')
    rule = Rule(out, searched_cases(labels), budgets)
    return run_part(fit_task, rule.react, workers, out, 'part_b', lambda name: f'seed {name[0][0]} {name[0][1]} {name[1]}')


# --- the answers ------------------------------------------------------------------------------------

def case_answers(rule, entry, budget):
    """Every policy's answer and own work on one case, and the read-outs of the plan."""
    case = (entry['seed'], entry['layout'])
    starts, changed, base, changes = rule.ends(case, budget)
    both = starts+changed
    ruled, unruled = L.cost(starts[1:]+changed), L.cost(starts[1:])
    nothing = dict(all_factorisations=0, fits_with_unknown_work=0)
    policies = {
        'rule': (rule_answer(both), ruled, starts[1:]+changed),
        'rule without finite changes': (rule_answer(starts), unruled, starts[1:]),
        'unseen minima': (unseen_answer(starts), unruled, starts[1:]),
        'trace count': (trace_count_answer(case[1], starts[0]), nothing, []),
        'always compute': (C.COMPUTE, nothing, []),
        'always measure': (C.MEASURE, nothing, []),
    }
    good = [r for r in both if C.passes(r)]
    new = [r['area'] for r in good]+(entry['area_range'] or [])
    found = 'starts' if C.outcome_of(starts) == 'ambiguous' else 'finite change' if C.outcome_of(both) == 'ambiguous' else None
    return dict(
        seed=case[0], layout=case[1], label=entry['label'], outcome=entry['outcome'], budget=budget, right_answer=entry['right_answer'],
        policies={name: dict(answer=answer, own=own['all_factorisations'], own_unknown=own['fits_with_unknown_work'],
                             own_failed=add_failed(fits), correct=answer == entry['right_answer'])
                  for name, (answer, own, fits) in policies.items()},
        differs_from_start_0=differs_from_start_0(both), changes_alter_the_answer=policies['rule'][0] != policies['rule without finite changes'][0],
        passing_starts=sum(map(C.passes, starts)), passing_changes=sum(map(C.passes, changed)), differing_states_from=found,
        label_doubt=entry['outcome'] == 'unique' and C.differs(min(new), max(new)), changed_state=base,
        changes=[dict(change=change_name(base, c), skipped=c.skipped, moved=c.moved, area_ratio=c.area_ratio) for c in changes],
        ends={kind: sum(C.end_kind(r) == kind for r in starts[1:]+changed) for kind in C.KINDS}, work=ruled)


def total_costs(rows, search, mean_search):
    """Total cost of each policy over these cases, at each price of 8 traces."""
    return {name: {policy: sum(price(r['policies'][policy]['answer'], r['right_answer'], r['policies'][policy]['own'],
                                     search[r['seed'], r['layout']], ratio*mean_search) for r in rows)
                   for policy in rows[0]['policies']} for name, ratio in PRICES.items()}


def failed_at_one(rows, search, mean_search, search_failed):
    """The total costs with every failed call at one factorisation, and what that does to the cost test.

    The price of a trace stays as Part A set it. ``fits_without_counts`` are behind each policy's cost and have no
    bound: they returned no state. ``search_failed`` is ``add_failed`` of each case's continued search.
    ``cost_test_decided`` is the mixed case, see ``decided``.
    """
    case = lambda r: (r['seed'], r['layout'])
    dearer = [dict(r, policies={p: dict(v, own=v['own']+v['own_failed'][0]) for p, v in r['policies'].items()}) for r in rows]
    behind = lambda i: {p: sum(r['policies'][p]['own_failed'][i]+(search_failed[case(r)][i] if pays_for_the_search(r, p) else 0)
                               for r in rows) for p in rows[0]['policies']}
    costs = total_costs(dearer, {c: n+search_failed[c][0] for c, n in search.items() if c in search_failed}, mean_search)
    at_zero = total_costs(rows, search, mean_search)['equal']
    tests = dict(at_zero=cost_test(at_zero), at_one=cost_test(costs['equal']))
    return dict(costs=costs, failed_calls=behind(0), fits_without_counts=behind(1), cost_test=tests,
                cost_test_changes=tests['at_zero'] != tests['at_one'], cost_test_decided=decided(at_zero, costs['equal']))


def pays_for_the_search(row, policy):
    return C.COMPUTE in (row['policies'][policy]['answer'], row['right_answer'])


def unknown_work(rows, search_unknown):
    """Fits with unknown work behind each policy's cost over these cases: its own, and those of the searches it pays for."""
    return {policy: sum(r['policies'][policy]['own_unknown'] + (search_unknown[r['seed'], r['layout']]
                        if pays_for_the_search(r, policy) else 0) for r in rows)
            for policy in rows[0]['policies']}


def readings(rows):
    """Per label: how often the budget holds a passing state, how often one that differs from start 0's end, and how
    often the finite changes alter the answer. ``start_0_has_a_valid_end`` is the denominator of the second."""
    result = {}
    for name in sorted({r['label'] for r in rows}):
        some = [r for r in rows if r['label'] == name]
        result[name] = dict(
            cases=len(some), holds_a_passing_state=sum(r['passing_starts']+r['passing_changes'] > 0 for r in some),
            a_passing_state_differs_from_start_0=sum(r['differs_from_start_0'] is True for r in some),
            start_0_has_a_valid_end=sum(r['differs_from_start_0'] is not None for r in some),
            finite_changes_alter_the_answer=sum(r['changes_alter_the_answer'] for r in some))
    return result


def shares(rows, group=lambda row: row['label']):
    """Cases and correct answers of each policy, by label or by another grouping of the cases."""
    result = {}
    for name in sorted({group(r) for r in rows}):
        some = [r for r in rows if group(r) == name]
        result[name] = dict(cases=len(some), correct={policy: sum(r['policies'][policy]['correct'] for r in some)
                                                      for policy in some[0]['policies']})
    return result


def needed(cases):
    """The ceiling of 80% of these cases, in whole numbers."""
    return -(-4*cases//5)


def two_sides(rows):
    """The cases whose right answer is "measure more" against all the others, and each policy's overall reading.

    A side holds when at least the ceiling of 80% of its cases are answered exactly right. Both sides must hold.
    With fewer than 8 cases on either side there are counts only.
    """
    policies = list(rows[0]['policies']) if rows else []
    groups = {C.MEASURE: [r for r in rows if r['right_answer'] == C.MEASURE], 'all others': [r for r in rows if r['right_answer'] != C.MEASURE]}
    sides = {name: dict(cases=len(some), needed=needed(len(some)),
                        correct={p: sum(r['policies'][p]['correct'] for r in some) for p in policies}) for name, some in groups.items()}
    few = min(side['cases'] for side in sides.values()) < MIDDLE_FEWEST
    return dict(sides=sides, reading={p: 'too few to read' if few else 'holds' if all(
        side['correct'][p] >= side['needed'] for side in sides.values()) else 'fails' for p in policies})


def middle_reading(rows):
    """The middle group: the reading, the same without its stuck cases, and the answers given for each right answer."""
    rows, answers_ = [r for r in rows if r['layout'] == 'middle'], (C.MEASURE, C.STOP, C.COMPUTE)
    if not rows:
        return None
    return dict(
        two_sides(rows), cases=len(rows), stuck=sum(r['outcome'] == 'stuck' for r in rows),
        without_stuck=two_sides([r for r in rows if r['outcome'] != 'stuck']),
        table={p: {right: {given: sum((r['right_answer'], r['policies'][p]['answer']) == (right, given) for r in rows)
                           for given in answers_} for right in answers_} for p in rows[0]['policies']})


def middle_first_reading(rows, sizes):
    """The same reading on the first 40 test seeds alone, the size first planned. It is shown beside the whole group's
    and never replaces it. None when the group has no more seeds than that."""
    if sizes['middle'] <= MIDDLE_FIRST:
        return None
    return middle_reading([r for r in rows if r['seed'] < sizes['first_seed']+MIDDLE_FIRST])


def cost_test(costs):
    """The cost half of the pass line, from the total costs at the equal price."""
    return dict(cheaper_than_always_compute=costs['rule'] < costs['always compute'],
                cheaper_than_always_measure=costs['rule'] < costs['always measure'])


def decided(at_zero, at_one):
    """Whether each comparison of the cost test is the same with the rule's failed calls at one factorisation and the
    other policy's at zero, and the other way round. If so, no mixture of the two can turn it.

    A failed call that both policies pay for, in a search, then counts against both in turn, although it cannot differ
    between them. That is on the safe side: a comparison can be called undecided that is not, never the reverse.
    Fits without counts have no bound and are not in this.
    """
    dear_rule, cheap_rule = cost_test(dict(at_zero, rule=at_one['rule'])), cost_test(dict(at_one, rule=at_zero['rule']))
    return {name: dear_rule[name] == cheap_rule[name] for name in dear_rule}


def verdict(missed, ambiguous, costs, complete):
    """The user's pass line at 20 starts, from the correct answers of the two groups and the costs at the equal price."""
    parts = dict(groups_complete=bool(complete), missed=missed >= LINE_CORRECT, ambiguous=ambiguous >= LINE_CORRECT, **cost_test(costs))
    return dict(parts, passed=all(parts.values()))


def answers(out):
    labels = json.loads((out/'labels.json').read_text())
    budgets = json.loads((out/'part_b.json').read_text())['budgets']
    entries = [c for c in labels['cases'] if 'label' in c]
    rule = Rule(out, searched_cases(labels), budgets)
    if rule.react(None, None):
        raise ValueError('The fits of the rule are not complete.')
    line = {tuple(c): group for group, some in labels['pass_line'].items() for c in some}     # case -> its group of the line
    search = {(e['seed'], e['layout']): e['continued_search']['all_factorisations'] for e in entries}
    search_unknown = {(e['seed'], e['layout']): e['continued_search']['fits_with_unknown_work'] for e in entries}
    search_failed = {case: add_failed(L.read_records(L.case_folder(out, case), labels['sizes']['starts'])[1:]) for case in line}
    rows, summary = [case_answers(rule, e, b) for b in budgets for e in entries], {}
    for budget in budgets:
        here = [r for r in rows if r['budget'] == budget]
        on_line = [r for r in here if (r['seed'], r['layout']) in line]
        groups = shares(on_line, lambda r: line[r['seed'], r['layout']])
        correct = lambda group: groups[group]['correct']['rule'] if group in groups else 0
        costs = total_costs(on_line, search, labels['mean_continued_search_factorisations']) if on_line else None
        summary[budget] = dict(all_cases=shares(here), pass_line=groups or None, costs=costs,
                               fits_with_unknown_work=unknown_work(on_line, search_unknown) if on_line else None,
                               failed_calls_at_one=failed_at_one(on_line, search, labels['mean_continued_search_factorisations'],
                                                                 search_failed) if on_line else None,
                               readings=readings(here), middle=middle_reading(here),
                               middle_first_40=middle_first_reading(here, labels['sizes']))
        if budget == LINE_BUDGET and on_line:
            summary[budget]['verdict'] = verdict(correct('missed'), correct('ambiguous'), costs['equal'], labels['complete'])
    result = dict(budgets=budgets, prices=PRICES, mean_continued_search_factorisations=labels['mean_continued_search_factorisations'],
                  summary=summary, cases=rows)
    write_json(out/'answers.json', result, indent=1)
    L.write_table(out/'rule_fits.csv.gz', ('name',)+L.FIELDS, [
        dict(L.row(case[1], r), name=name) for case, records in rule.records.items() for name, r in sorted(records.items())
        if name != 'start_0000'])
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'answers'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--budgets', type=int, nargs='+', default=BUDGETS, help='development runs only')
    a = parser.parse_args()
    if a.action == 'run':
        finish(lambda: run(a.out, a.workers, tuple(a.budgets)))
    print(json.dumps(answers(a.out)['summary'], indent=1))


if __name__ == '__main__':
    main()
