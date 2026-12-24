"""A look at the ambiguous cases that the rule missed. MADE AFTER THE RUN, outside the plan: it describes, it tests nothing.

It reads the committed tables of the run only (``labels.json``, ``answers.json``, ``fits.csv.gz``, ``rule_fits.csv.gz``)
and runs no fit. For every case whose label is ambiguous it prints:

- how many of the 200 label starts pass, and how many of those lie outside the fullest class: the fewest passing
  starts one must take away so that no two of the rest differ (a class is a window of areas narrower than 1.3);
- the chance that start 0 and B-1 other label starts, drawn without replacement, show two passing ends whose areas
  differ by 1.3 or more: what a B-start search of the label's own stream would see (20,000 draws, fixed seed);
- what the rule's 20 starts and its finite changes held: passing states, and the largest area over the smallest.

Below each table: the sum of those chances, which is the number of cases a search of B label starts would be expected
to call ambiguous, beside the number the rule found without and with its finite changes.

    python docs/iterations/choose_measurements_actively/02_tell_a_missed_fit_from_ambiguous_data/look_at_the_ambiguous_cases.py \
        results/active_sensing/2026-12-23_tell_missed_from_ambiguous
"""
import csv
import gzip
import json
import random
import sys
from pathlib import Path

run = Path(sys.argv[1])
BUDGET, BUDGETS, DRAWS, DIFFERENT = 20, (10, 20, 40), 20000, 1.3
labels = json.loads((run/'labels.json').read_text())
answers = json.loads((run/'answers.json').read_text())
entry = {(c['seed'], c['layout']): c for c in labels['cases'] if 'label' in c}
given = {(r['seed'], r['layout'], r['budget']): r for r in answers['cases']}


def table(path):
    with gzip.open(path, 'rt') as file:
        return list(csv.DictReader(file))


starts, own = {}, {}
for row in table(run/'fits.csv.gz'):
    starts.setdefault((int(row['seed']), row['layout']), {})[int(row['index'])] = row
for row in table(run/'rule_fits.csv.gz'):
    own.setdefault((int(row['seed']), row['layout']), {})[row['name']] = row


def passing(rows):
    return [float(r['area_cm2']) for r in rows if r['kind'] == 'passes']


def differ(areas):
    return len(areas) > 1 and max(areas) >= DIFFERENT*min(areas)


def outside(areas):
    """The fewest passing starts to take away so that no two of the rest differ."""
    return len(areas)-max(sum(low <= area < DIFFERENT*low for area in areas) for low in areas)


def chance(rows, budget, generator):
    """How often start 0 and budget-1 other label starts show two passing ends that differ."""
    others = [rows[i] for i in sorted(rows) if i]
    return sum(differ(passing([rows[0]]+generator.sample(others, budget-1))) for _ in range(DRAWS))/DRAWS


def look(case):
    rows, answer, generator = starts[case], given[case+(BUDGET,)], random.Random(case[0])
    areas = passing(rows.values())
    assert len(rows) == 200 and differ(areas) and len(areas) == entry[case]['passing'], case
    mine = [rows[0]]+[own[case][f'rule_{i:04d}'] for i in range(1, BUDGET)]
    changed = [r for name, r in own[case].items() if name.startswith(f"change_{answer['changed_state']:04d}_")]
    held, with_changes = passing(mine), passing(mine+changed)
    assert len(held) == answer['passing_starts'] and len(with_changes)-len(held) == answer['passing_changes'], case
    spread = lambda values: f'{max(values)/min(values):.2f}' if values else '-'
    return dict(seed=case[0], case=case, answer=answer['policies']['rule']['answer'], start_0=rows[0]['kind'], passing=len(areas),
                outside=outside(areas), range=spread(areas), chance={b: chance(rows, b, generator) for b in BUDGETS}, held=len(held),
                spread=spread(held), changes=len(with_changes)-len(held), spread_with_changes=spread(with_changes))


def show(title, cases):
    print(f'\n### {title}\n')
    print('| Seed | The rule at 20 starts | Start 0 | Label starts that pass, of 200 | Outside the fullest class | Their largest area over the smallest | '
          'Chance that 20 label starts show two that differ | Passing among the rule\'s 20 starts | Their largest area over the smallest | '
          'Passing finite changes | Largest over smallest with the changes |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    rows = [look(case) for case in cases]
    for r in sorted(rows, key=lambda r: (r['answer'] != 'measure more', r['seed'])):
        print(f"| {r['seed']} | {r['answer']} | {r['start_0']} | {r['passing']} | {r['outside']} | {r['range']} | {r['chance'][BUDGET]:.2f} | "
              f"{r['held']} | {r['spread']} | {r['changes']} | {r['spread_with_changes']} |")
    print()
    for name, some in (('found at 20 starts', [r for r in rows if r['answer'] == 'measure more']), ('missed at 20 starts', [r for r in rows if r['answer'] != 'measure more'])):
        if some:
            chances, thin = sorted(r['chance'][BUDGET] for r in some), sorted(r['outside'] for r in some)
            print(f"- {name}: {len(some)} cases; chance that 20 label starts show two that differ: {chances[0]:.2f} to {chances[-1]:.2f}, "
                  f"median {chances[len(chances)//2]:.2f}; passing label starts outside the fullest class: {thin[0]} to {thin[-1]}, "
                  f"median {thin[len(thin)//2]}; with a single one: {sum(n == 1 for n in thin)}")
    for budget in BUDGETS:
        found = lambda policy: sum(given[r['case']+(budget,)]['policies'][policy]['answer'] == 'measure more' for r in rows)
        print(f"- {budget} starts: {sum(r['chance'][budget] for r in rows):.1f} of {len(rows)} cases expected from the label's own starts; "
              f"the rule found {found('rule without finite changes')} without finite changes and {found('rule')} with them")
    return rows


for layout, title in (('middle', 'MIDDLE and ambiguous, 15 cases'), ('few', 'Ambiguous (FEW), the 20 cases of the pass line'), ('many', 'MANY and ambiguous, 3 cases')):
    show(title, [case for case, c in entry.items() if c['outcome'] == 'ambiguous' and case[1] == layout])
