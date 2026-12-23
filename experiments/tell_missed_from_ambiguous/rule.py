"""Part B: the rule, its baselines and their cost, at 10, 20 and 40 starts (plan 02).

The situation: the default fit (start 0) of a case has ended. The rule spends its budget B, which is start 0
and B-1 starts of its own stream, then refits the finite changes of one state, and names what the default fit
needs: "compute more", "measure more" or "stop". It never reads the 199 label starts.

``run`` does the fits, for every case that Part A searched, in one pool; it needs the case names in
``labels.json`` and nothing else of it. ``answers`` applies the decision tables, which are pure functions of
records, compares them with the labels and writes ``answers.json`` and ``rule_fits.csv.gz``. The changed state is chosen at each budget; a state chosen at
two budgets is refitted once.

Cost is counted in factorisations. Start 0 has ended before any policy acts, so no policy pays for it.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.rule run --out <run> --workers 14
    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.rule answers --out <run>
"""
import argparse
import json
import sys
from pathlib import Path

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from . import checks as C  # noqa: E402
from . import label as L  # noqa: E402
from . import many_starts as MS  # noqa: E402
from .finite_changes import finite_changes  # noqa: E402
from .line_scene import State  # noqa: E402
from .pool import run_part, write_json  # noqa: E402

BUDGETS = (10, 20, 40)
LINE_BUDGET, LINE_CORRECT = 20, 16           # the user's pass line: 16 of 20 in both groups, at 20 starts
PRICES = dict(cheap=.1, equal=1., dear=10.)  # price of 8 traces over the mean continued search of the pass-line cases
MIDDLE_SHARE, MIDDLE_FEWEST = 0.8, 8         # the middle group: the share that holds, and the fewest cases a side is read on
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
    """Stop searching when few area classes of valid ends are expected to be unseen: w (n-1)/(n-w-2)."""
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


def price(answer, right, own, search, traces):
    """Factorisations of a policy on one case: its own fits, its answer, and the right one if it was wrong."""
    of = {C.COMPUTE: search, C.MEASURE: traces, C.STOP: 0.}
    return own+of[answer]+(of[right] if answer != right else 0.)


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
    both, work = starts+changed, lambda records: L.cost(records)['all_factorisations']
    policies = {
        'rule': (rule_answer(both), work(starts[1:])+work(changed)),
        'rule without finite changes': (rule_answer(starts), work(starts[1:])),
        'unseen minima': (unseen_answer(starts), work(starts[1:])),
        'trace count': (trace_count_answer(case[1], starts[0]), 0),
        'always compute': (C.COMPUTE, 0),
        'always measure': (C.MEASURE, 0),
    }
    good = [r for r in both if C.passes(r)]
    new = [r['area'] for r in good]+(entry['area_range'] or [])
    found = 'starts' if C.outcome_of(starts) == 'ambiguous' else 'finite change' if C.outcome_of(both) == 'ambiguous' else None
    return dict(
        seed=case[0], layout=case[1], label=entry['label'], budget=budget, right_answer=entry['right_answer'],
        policies={name: dict(answer=answer, own=own, correct=answer == entry['right_answer'])
                  for name, (answer, own) in policies.items()},
        passing_starts=sum(map(C.passes, starts)), passing_changes=sum(map(C.passes, changed)), differing_states_from=found,
        label_doubt=entry['outcome'] == 'unique' and C.differs(min(new), max(new)), changed_state=base,
        changes=[dict(change=change_name(base, c), skipped=c.skipped, moved=c.moved, area_ratio=c.area_ratio) for c in changes],
        failed_fits=sum(C.end_kind(r) == C.NO_END for r in both), work=L.cost(starts[1:]+changed))


def total_costs(rows, search, mean_search):
    """Total cost of each policy over these cases, at each price of 8 traces."""
    return {name: {policy: sum(price(r['policies'][policy]['answer'], r['right_answer'], r['policies'][policy]['own'],
                                     search[r['seed'], r['layout']], ratio*mean_search) for r in rows)
                   for policy in rows[0]['policies']} for name, ratio in PRICES.items()}


def shares(rows):
    """Cases and correct answers of each policy, by label."""
    names = sorted({r['label'] for r in rows})
    return {name: dict(cases=sum(r['label'] == name for r in rows),
                       correct={policy: sum(r['policies'][policy]['correct'] for r in rows if r['label'] == name)
                                for policy in rows[0]['policies']}) for name in names}


def middle_reading(rows):
    """The middle group: correct answers by right answer, and each policy's reading on the two sides.

    The sides are the cases whose right answer is "measure more" and all the others. None without a middle case.
    """
    rows = [r for r in rows if r['layout'] == 'middle']
    if not rows:
        return None
    policies = list(rows[0]['policies'])
    correct = lambda some, policy: sum(r['policies'][policy]['correct'] for r in some)

    def read(some, policy):
        if len(some) < MIDDLE_FEWEST:
            return 'too few to read'
        return 'holds' if correct(some, policy)/len(some) >= MIDDLE_SHARE else 'fails'

    group = lambda keep: [r for r in rows if keep(r['right_answer'])]
    sides = {C.MEASURE: group(lambda a: a == C.MEASURE), 'all others': group(lambda a: a != C.MEASURE)}
    return dict(
        by_right_answer={answer: dict(cases=len(some), correct={p: correct(some, p) for p in policies})
                         for answer in (C.MEASURE, C.STOP, C.COMPUTE) for some in [group(lambda a: a == answer)]},
        sides={side: dict(cases=len(some), reading={p: read(some, p) for p in policies}) for side, some in sides.items()})


def verdict(missed, ambiguous, costs, complete):
    """The user's pass line at 20 starts, from the correct answers of the two groups and the costs at the equal price."""
    parts = dict(groups_complete=bool(complete), missed=missed >= LINE_CORRECT, ambiguous=ambiguous >= LINE_CORRECT,
                 cheaper_than_always_compute=costs['rule'] < costs['always compute'],
                 cheaper_than_always_measure=costs['rule'] < costs['always measure'])
    return dict(parts, passed=all(parts.values()))


def answers(out):
    labels = json.loads((out/'labels.json').read_text())
    budgets = json.loads((out/'part_b.json').read_text())['budgets']
    entries = [c for c in labels['cases'] if 'label' in c]
    rule = Rule(out, searched_cases(labels), budgets)
    if rule.react(None, None):
        raise ValueError('The fits of the rule are not complete.')
    line = {tuple(c) for group in labels['pass_line'].values() for c in group}
    search = {(e['seed'], e['layout']): e['continued_search']['all_factorisations'] for e in entries}
    rows, summary = [case_answers(rule, e, b) for b in budgets for e in entries], {}
    for budget in budgets:
        here = [r for r in rows if r['budget'] == budget]
        on_line = [r for r in here if (r['seed'], r['layout']) in line]
        correct = lambda group: sum(r['policies']['rule']['correct'] for r in on_line if r['label'] == group)
        costs = total_costs(on_line, search, labels['mean_continued_search_factorisations']) if on_line else None
        summary[budget] = dict(all_cases=shares(here), pass_line=shares(on_line) if on_line else None, costs=costs,
                               middle=middle_reading(here))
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
        sys.exit(0 if run(a.out, a.workers, tuple(a.budgets)) else 3)
    print(json.dumps(answers(a.out)['summary'], indent=1))


if __name__ == '__main__':
    main()
