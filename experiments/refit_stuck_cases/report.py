"""The report of a finished run (plan 02). It reads, tabulates, words and draws; every number that sets a reading is in the
pinned ``readings.py`` and ``truth.py``. It is the only step that reads the truth, and it runs when the tables are committed.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.report --out <run> --figures <folder> --workers 8

It takes the permission for labelled seeds from ``run.json`` and refuses if any pinned code but this file changed since the
launch. First it runs the reference refits from the truth (local files under ``references/``, so a relaunch goes on). Then it writes
``report.md``, ``report.json``, ``references.json.gz`` and ``beside_truth.json.gz`` in the run folder, and three figures.
"""
import argparse
import gzip
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from . import tables as Tb                        # first: limits the threads

import numpy as np

from experiments.quantify_shape_uncertainty.parts import write_packed
from experiments.tell_missed_from_ambiguous.pool import Parked, run_part, write_json

from . import cases as K
from . import inputs as I
from . import outcomes as O
from . import readings as Rd

FAMILY_NAMES = {K.MAIN: 'A', K.SMALLER: 'smaller'}
METHOD_NAMES = {K.MAIN: "A from E2's end", K.COLD: 'A from the circle', K.DEFAULT: 'default again', K.SMALLER: "smaller family from E2's end"}
ERRORS = ('area_error', 'image_error', 'area_ratio', 'permittivity_ratio')


# --- the guards --------------------------------------------------------------------------------------------------------

def uncommitted_tables(out):
    """The tables of a run that are missing, not tracked, or not as committed."""
    missing = [name for name in Tb.TABLES if not (out/name).exists()]
    if missing:
        return missing
    git = lambda *a: subprocess.run(['git', '-C', str(out), *a, '--', *Tb.TABLES], capture_output=True, text=True)
    tracked, changed = git('ls-files'), git('status', '--porcelain')
    if tracked.returncode or changed.returncode:
        return list(Tb.TABLES)
    return sorted(set(Tb.TABLES)-set(tracked.stdout.split()) | {line[3:].split('/')[-1] for line in changed.stdout.splitlines()})


def open_run(out):
    """The run as ``run.json`` describes it. Everything is refused here, before the truth is read."""
    manifest = out/'run.json'
    if not manifest.exists():
        raise ValueError(f'{manifest} is missing.')
    kept = json.loads(manifest.read_text())
    run = K.Run(out, kept['e2'], kept['test_seeds'], kept['development'])
    if not K.is_throwaway(out) and I.uncommitted():
        raise ValueError(f'uncommitted code: commit it first\n{I.uncommitted()}')
    wrong = uncommitted_tables(out)
    if wrong:
        raise ValueError(f"the truth is read after the tables are committed; not committed: {', '.join(wrong)}")
    I.check(run, report=True)
    return run


def run_references(run, workers):
    from . import truth as Tr
    return run_part(Tr.reference_task, lambda name, result: Tr.references_wanted(run) if name is None else {}, workers, run.out, 'references',
                    lambda name: f'seed {name[0][0]} {name[0][1]} {name[1]}')


# --- everything beside the truth --------------------------------------------------------------------------------------------

def packed(path):
    with gzip.open(path, 'rt') as handle:
        return json.load(handle)


def gather(run):
    """All numbers of the report, from the committed tables and the references."""
    from . import truth as Tr
    read = lambda name: json.loads((run.out/name).read_text())
    pools, control, wider, sizes = packed(run.out/'pools.json.gz'), read('control.json'), read('wider.json'), run.sizes
    found, errors_of = Rd.index(pools), {}
    references = {case: {name: run.read('references', case, name) for name in (Tr.FACTS, *Tr.REFERENCES)} for case in run.stuck}
    facts = {case: one[Tr.FACTS] for case, one in references.items()}

    def errors(case, state, family=K.FAMILY_OF[K.MAIN]):
        key = case[0], tuple(state['q'])
        if key not in errors_of:
            errors_of[key] = Tr.errors_of(case[0], state['q'], family)
        return errors_of[key]

    # Every state beside the truth, one line a pool and role.
    items = []
    for method in (*K.FAMILY_METHODS, 'policy'):
        family = K.FAMILY_OF[K.MAIN if method == 'policy' else method]
        for case, readings in found[method].items():
            for budget, r in readings.items():
                r['errors'] = errors(case, r['groups'][0], family) if r['returned'] else None
                r['standing'] = Rd.standing(r, r['errors'])
                if method == 'policy':
                    continue
                role = lambda group: 'returned' if group['name'] == r['returned'] else 'side of a differing pair' if r['pairs'] and any(group['name'] in pair for pair in r['pairs']) else 'other group'
                states = [(role(g), g) for g in r['groups']]+[('passing state', p) for p in r['passing']]
                if r['lowest_above'] and (budget in sizes.wider if method == K.MAIN else budget == sizes.first):
                    states.append(('lowest point above the limit', r['lowest_above']))
                items += [dict(method=method, seed=case[0], layout=case[1], budget=budget, role=what, name=state['name'], start=state['start'], S=state['S'], S_fine=state['S_fine'],
                               outcome=r['outcome'], **errors(case, state, family)) for what, state in states]
    default = []
    for case, readings in found[K.DEFAULT].items():
        passing = sorted(readings[sizes.first]['passing'], key=lambda p: (p['S'], p['name']))
        for place, p in enumerate(passing):
            one = Tr.errors_of(case[0], state=p['state'])
            default.append(dict(seed=case[0], layout=case[1], name=p['name'], S=p['S'], lowest=place == 0, clears=[one['area_error'] < Rd.SHAPE, one['image_error'] < Rd.IMAGE], **one))

    # The references and what they say of the tested starts.
    referred = []
    for case in run.stuck:
        for method, family in Tr.REFERENCES.items():
            line, good = references[case][method], None
            if Tr.is_candidate(references[case][method]):
                good = Tr.errors_of(case[0], line['end']['q'], family)
            right = bool(good and Rd.recovered(good))
            at = {f'{METHOD_NAMES[method]}, {sizes.first} starts': (method, sizes.first)}
            if method == K.MAIN:
                at.update({f'{METHOD_NAMES[method]}, last pool': (method, max(found[method][case])), f'{METHOD_NAMES[K.COLD]}, {sizes.first} starts': (K.COLD, sizes.first)})
            says = {name: Rd.verdict(right, right and Tr.reached(found[of][case][budget]['groups'], line)) for name, (of, budget) in at.items()}
            referred.append(dict(seed=case[0], layout=case[1], family=method, gap=facts[case]['gaps'][method], start_problem=line['start_problem'],
                                 outcome=line['end'] and O.attempt_outcome(line['end']), S=line['end'] and line['end']['S'], checked=bool(line['check']), minimum=Tr.is_candidate(line),
                                 recovered=right, errors=good, says=says, added=O.total(Tr.costs_of(line))))
    for row in wider:
        case = row['seed'], row['layout']
        row['errors'] = Tr.errors_of(case[0], row['end']['q'], Tr.F.C)
        row['point_errors'] = errors(case, row['point'])
        row['recovered'] = row['candidate'] and Rd.recovered(row['errors'])
    for row in control:
        for state in (*row['candidates'], *row['passing']):
            state.update(Tr.errors_of(row['seed'], state['q']))
        row['reference'].update(Tr.errors_of(row['seed'], row['reference']['q']))
    write_packed(run.out/'references.json.gz', dict(facts=list(facts.values()), references=[dict(references[case][m], method=m, seed=case[0], layout=case[1]) for case in run.stuck for m in Tr.REFERENCES]))
    write_packed(run.out/'beside_truth.json.gz', items)
    return summarise(run, found, facts, items, default, referred, wider, control, dict(work=read('work.json'), times=read('times.json'), tables=lambda fails: Rd.without_truth(sizes, pools, control, wider, fails)))


def summarise(run, found, facts, items, default, referred, wider, control, kept):
    sizes, cases = run.sizes, list(run.stuck)
    fails = [c for c in cases if not facts[c]['passes']]
    kinds, last, tables = Rd.kinds_of_cases(cases, fails), sizes.last, kept['tables'](fails)
    went_on = [c for c in cases if last in found[K.MAIN][c]]
    of_kinds = lambda count: {kind: count(some) for kind, some in kinds.items()}
    standings = lambda method, k, some: Rd.count_standings([found[method][c][k]['standing'] for c in some], [found[method][c][k]['errors'] for c in some])
    at_first, at_last = {c: found[K.MAIN][c][sizes.first] for c in cases}, {c: found['policy'][c][last] for c in cases}
    count = lambda method, k, some, name: sum(found[method][c][k]['standing'] == name for c in some)
    truth_passes = [c for c in cases if facts[c]['passes']]
    no_candidate = [c for c in truth_passes if not Rd.with_candidate(at_last[c])]
    misses = [c for c in truth_passes if at_last[c]['standing'] != Rd.RECOVERED]
    by_reference = {(r['seed'], r['layout']): r for r in referred if r['family'] == K.MAIN}
    name = lambda some: [list(c) for c in some]
    readings = {
        '1': dict(Rd.first_reading(sum(Rd.data_pass(at_first[c]) for c in kinds['MANY'])), of=len(kinds['MANY']),
                  beside={kind: dict(cases=len(some), data_pass=sum(Rd.data_pass(at_first[c]) for c in some), candidate=sum(Rd.with_candidate(at_first[c]) for c in some),
                                     recovered=count(K.MAIN, sizes.first, some, Rd.RECOVERED)) for kind, some in kinds.items()}),
        '2': dict(first_step=named_returns(at_first, facts), policy=named_returns(at_last, facts)),
        '3': dict(Rd.third_reading(count(K.MAIN, sizes.first, cases, Rd.RECOVERED)), of=len(cases)),
        '3b': Rd.warning(count(K.MAIN, sizes.first, cases, Rd.WRONG), count(K.MAIN, sizes.first, cases, Rd.RECOVERED)),
        '6': tables['control'],
        '7': dict(Rd.seventh_reading(len(no_candidate)), of=len(truth_passes), cases=name(no_candidate), not_recovered=len(misses),
                  split=Rd.split_of_misses([(at_last[c]['stopped'], at_last[c]['standing']) for c in truth_passes], sizes.first),
                  recovered_by_cold=name(c for c in misses if found[K.COLD][c][sizes.first]['standing'] == Rd.RECOVERED), recovered_by_the_reference=name(c for c in misses if by_reference[c]['recovered']),
                  recovered_by_the_wider_family=name(c for c in misses if any(r['recovered'] for r in wider if (r['seed'], r['layout']) == c)))}
    bins = {method: of_kinds(lambda some: [dict(bin=label, cases=len(here), candidate=sum(Rd.with_candidate(found[method][c][sizes.first]) for c in here), recovered=count(method, sizes.first, here, Rd.RECOVERED))
                                           for place, label in enumerate(Rd.BIN_NAMES) for here in [[c for c in some if Rd.bin_of(facts[c]['gaps'][method]) == place]]]) for method in FAMILY_NAMES}
    in_main = lambda: {str(k): of_kinds(lambda some: standings(K.MAIN, k, some)) for k in sizes.budgets}
    return dict(
        written_by=dict(report_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), commit=subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(),
                        report_changed_since_the_launch=I.code_digest() != json.loads((run.out/'run.json').read_text())['code']),
        development=bool(run.development) or not run.test_seeds, first_step=sizes.first, last=last, budgets=list(sizes.budgets), after=list(sizes.after), cases={kind: len(some) for kind, some in kinds.items()},
        readings=readings, main=in_main(), other={m: {str(k): of_kinds(lambda some: standings(m, k, some)) for k in sizes.budgets} for m in (K.COLD, K.SMALLER)},
        went_on={str(k): of_kinds(lambda some: standings(K.MAIN, k, [c for c in some if c in went_on])) for k in sizes.after},
        policy={str(k): of_kinds(lambda some: standings('policy', k, some)) for k in sizes.after},
        pairs=tables['pairs']+Rd.pairs_of_methods(found, sizes, kinds, 'recovered', lambda r: r['standing'] == Rd.RECOVERED, (K.COLD, K.SMALLER)),
        bins=bins, references=referred, default=default, wider=wider,
        wider_recovered={str(k): sum(r['recovered'] for r in wider if k in r['named_by']) for k in sizes.wider},
        control=control, tables=tables, work=kept['work'], times=kept['times'],
        reference_work={layout: dict(records=sum(r['layout'] == layout for r in referred), **O.total(r['added'] for r in referred if r['layout'] == layout)) for layout in Tb.LAYOUTS},
        flagged=[i for i in items if i['role'] != 'returned' and i['role'] in ('other group', 'side of a differing pair') and not Rd.recovered(i)],
        shown=[i for i in items if (i['role'] == 'passing state' and i['outcome'] == O.PASSING_ONLY) or (i['role'] == 'lowest point above the limit' and i['outcome'] == O.ABOVE)],
        table=[case_line(c, facts[c], found, sizes, by_reference[c], wider, len(kinds['seeds stuck on both layouts']) and c in kinds['seeds stuck on both layouts']) for c in cases])


def named_returns(readings, facts):
    """Each wrong return with its named part, and each differing pair, by case."""
    wrong = [dict(seed=c[0], layout=c[1], name=r['returned'], part=Rd.part_of_wrong(r['errors']), truth_passes=facts[c]['passes'], **{k: r['errors'][k] for k in ERRORS})
             for c, r in readings.items() if r['standing'] == Rd.WRONG]
    return dict(wrong=wrong, differing=[[*c, r['pairs']] for c, r in readings.items() if r['standing'] == O.DIFFERING])


def case_line(case, facts, found, sizes, reference, wider, both):
    main, last = found[K.MAIN][case], found['policy'][case][sizes.last]
    state = last['groups'][0] if last['returned'] else None
    return dict(seed=case[0], layout=case[1], truth_passes=facts['passes'], both_layouts=bool(both), c2=facts['c2_over_radius'], gap=facts['gaps'][K.MAIN], gap_small=facts['gaps'][K.SMALLER],
                standings={'1': main[sizes.budgets[0]]['standing'], 'first': main[sizes.first]['standing'], 'last': last['standing'], K.COLD: found[K.COLD][case][sizes.first]['standing'],
                           K.SMALLER: found[K.SMALLER][case][sizes.first]['standing']}, stopped=last['stopped'], first_budget=O.first_budget(main), errors=last['errors'], S=state and state['S'],
                distrust=state and state['distrust'], half_width=state and state['half_width_log_area'], says=reference['says'],
                wider=[dict(named_by=r['named_by'], candidate=r['candidate'], recovered=r['recovered']) for r in wider if (r['seed'], r['layout']) == case])


# --- markdown ----------------------------------------------------------------------------------------------------------------

def show(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, float):
        return f'{value:,.0f}' if abs(value) >= 1000 else f'{value:.3g}'
    if isinstance(value, (list, tuple)):
        return ', '.join(map(show, value))
    return f'{value:,}' if isinstance(value, int) else str(value)


def merged(items):
    """One line a state and role, with every budget at which it stands there."""
    found = {}
    for i in items:
        found.setdefault(tuple(i[k] for k in ('method', 'seed', 'layout', 'role', 'name', 'start')), dict(i, budget=[]))['budget'].append(i['budget'])
    return list(found.values())


def places(cases):
    return ', '.join(f'{c[0]} {c[1].upper()}' for c in cases) or 'none'


def markdown(s):
    lines, first, last, r, t = [], s['first_step'], s['last'], s['readings'], s['tables']
    add = lambda *text: lines.extend([*text, ''])

    def table(title, head, rows, note=None):
        rows = list(rows)
        add(f'### {title}')
        if note:
            add(note)
        if not rows:
            return add('None.')
        add('| '+' | '.join(map(str, head))+' |', '|'+'---|'*len(head), *('| '+' | '.join(show(v) for v in row)+' |' for row in rows))

    add("# The refit of E2's stuck cases in the fixed family")
    add(f"Written by `experiments/refit_stuck_cases/report.py` (SHA-256 {s['written_by']['report_sha256'][:12]}, commit {s['written_by']['commit'][:9]}"
        + (', changed since the launch' if s['written_by']['report_changed_since_the_launch'] else '')+'). All of it is descriptive. '
        f'The tolerances are working ones (area error below {Rd.SHAPE}, image error below {Rd.IMAGE}); the user has not set them.')
    if s['development']:
        add(f"**A development run.** The lines of the readings are for the plan's {Rd.PLANNED['stuck']} cases ({Rd.PLANNED['many']} MANY) and are printed only to test the report.")

    add('## The readings')
    one, two, seven, control = r['1'], r['2'], r['7'], r['6']
    wrongs, pairs = two['first_step']['wrong'], two['first_step']['differing']
    say_wrong = lambda some: '; '.join(f"{w['seed']} {w['layout'].upper()} ({w['part']}: area error {w['area_error']:.3f}, image error {w['image_error']:.3f}, area ratio {w['area_ratio']:.2f})" for w in some) or 'none'
    say_pairs = lambda some: places(some)
    add(f"- **2. Wrong returns at {first} starts:** {len(wrongs)}. {say_wrong(wrongs)}. **Under the policy to {last}:** {len(two['policy']['wrong'])}. {say_wrong(two['policy']['wrong'])}.",
        f"- **2. Differing pairs at {first} starts:** {len(pairs)}. {say_pairs(pairs)}. **Under the policy to {last}:** {len(two['policy']['differing'])}. {say_pairs(two['policy']['differing'])}.",
        f"- **1. A passing state in most cases:** any data pass at {first} starts in {one['count']} of {one['of']} MANY cases (the line is {one['line']} of {Rd.PLANNED['many']}: {'met' if one['holds'] else 'not met'}).",
        f"- **3. Recovered at {first} starts:** {r['3']['count']} of {r['3']['of']} cases: {r['3']['says']} (a majority of {Rd.PLANNED['stuck']} is {Rd.HELPS}; {Rd.LOW_YIELD} or fewer is low yield).",
        f"- **3b. Wrong returns against recovered cases at {first} starts:** {r['3b']['wrong']} against {r['3b']['recovered']}."+(' **A return cannot be trusted without the truth.**' if r['3b']['outnumber'] else ''),
        f"- **6. Control:** of {control['all']['cases']} cases, {control['all']['with_an_end']} had an end that does not pass, {control['all']['with_a_candidate']} a candidate from such an end, "
        f"{control['all']['with_a_differing_candidate']} a differing candidate"+(f": {places(control['named'])}." if control['named'] else '.'),
        f"- **7. No candidate of A through the extension:** {seven['count']} of the {seven['of']} cases whose truth passes (from {seven['line']} of {Rd.PLANNED['truth_passes']} on, the source's directed search is to be discussed): "
        f"{places(seven['cases'])}. Not recovered under the policy: {seven['not_recovered']} ({', '.join(f'{k}: {v}' for k, v in seven['split'].items()) or 'none'}). "
        f"Of these, the cold loop recovered {places(seven['recovered_by_cold'])}; the reference {places(seven['recovered_by_the_reference'])}; apart, the 9-number family {places(seven['recovered_by_the_wider_family'])}.",
        '- **4 and 5** are the paired counts and the bins below. No line says what does the work, and no threshold is read.')
    table(f'Beside reading 1, at {first} starts', ('Cases', 'Of', 'Any data pass', 'A candidate', 'Recovered'), [(k, v['cases'], v['data_pass'], v['candidate'], v['recovered']) for k, v in one['beside'].items() if v['cases']])

    add('## Part A: the refits of the stored ends')
    head = ('Starts', 'Cases', 'Of', *O.OUTCOMES, *(f'flag: {f}' for f in O.FLAGS), 'More than one group', 'Returned but not trusted')
    counted = lambda k, by: [(k, kind, v['cases'], *(v['outcomes'][o] for o in O.OUTCOMES), *(v['flags'][f] for f in O.FLAGS), v['more_than_one_group'], v['distrusted']) for kind, v in by.items() if v['cases']]
    table('Outcomes without the truth', head, [row for k in s['budgets'] for row in counted(k, t['main'][str(k)])], 'Each pool settled on its own.')
    table('Cases by the first tested budget with a candidate (0: none)', ('Cases', 'Budgets'), [(kind, ', '.join(f'{k}: {n}' for k, n in v.items())) for kind, v in t['first_budget'].items() if v])
    head = ('Starts', 'Cases', 'Of', *Rd.STANDINGS, *(f'wrong: {p}' for p in Rd.WRONG_PARTS), 'Returned', 'Shape recovered', *(f'area error below {x}' for x in Rd.SHOWN))
    stood = lambda k, by: [(k, kind, v['cases'], *(v['standings'][x] for x in Rd.STANDINGS), *(v['wrong_parts'][p] for p in Rd.WRONG_PARTS), v['returned'], v['shape_recovered'],
                            *(v['area_error_below'][str(x)] for x in Rd.SHOWN)) for kind, v in by.items() if v['cases']]
    table('Recovery', head, [row for k in s['budgets'] for row in stood(k, s['main'][str(k)])])
    table(f"The cases that went on past {first}, with their own denominator", head, [row for k in s['after'] for row in stood(k, s['went_on'][str(k)])])
    table(f'All cases under the policy "stop at {first} with a candidate, else go on"', head, [row for k in s['after'] for row in stood(k, s['policy'][str(k)])], 'These are not full pools for every case.')
    table('The work of the policy, the mean of a case', ('Starts', 'Cases', 'Added factorisations', 'Added seconds', 'From scratch, factorisations', 'From scratch, seconds'),
          [(k, kind, v['added']['factorisations'], v['added']['seconds'], v['scratch']['factorisations'], v['scratch']['seconds']) for k in s['after'] for kind, v in t['policy'][str(k)].items() if v['cases']])
    kinds = list(t['attempts'][K.MAIN])
    table(f'Single attempts of the first {first} starts', ('Method', *kinds), [(METHOD_NAMES[m], *(v[k] for k in kinds)) for m, v in t['attempts'].items()]
          + [(f"{METHOD_NAMES[K.MAIN]}, all {last} starts of the cases that went on", *(t['attempts_of_extension'][k] for k in kinds))])

    add('## Part B: the methods, pair by pair')
    add('Main is family A from E2\'s end. The methods differ in many things at once, so no cause is named.')
    for other in (K.COLD, K.DEFAULT, K.SMALLER):
        rows = sorted((p for p in s['pairs'] if p['other'] == other and p['of']), key=lambda p: (list(s['cases']).index(p['cases']), p['question'], p['budget']))
        table(f'Main against {METHOD_NAMES[other]}', ('Cases', 'Question', 'Starts', 'Of', *Rd.FOUR), [(p['cases'], p['question'], p['budget'], p['of'], *(p[x] for x in Rd.FOUR)) for p in rows])
        table(f'The work of the two, the mean of a case: main | {METHOD_NAMES[other]}', ('Cases', 'Starts', *(f'{w}, {c}, {u}' for c in ('added', 'scratch') for u in ('factorisations', 'seconds') for w in ('main', 'other')), 'Fits with unknown work, other'),
              [(p['cases'], p['budget'], *(p['cost'][f'{w}, {c}'][u] for c in ('added', 'scratch') for u in ('factorisations', 'seconds') for w in ('main', 'other')), p['cost']['other, added']['fits_with_unknown_work'])
               for p in rows if p['question'] == 'any valid pass'])
    table('Passing ends of the default method again', ('Seed', 'Data', 'End', 'S', 'Lowest of its case', f'Below {Rd.SHAPE} in area', f'Below {Rd.IMAGE} in image', *ERRORS),
          [(d['seed'], d['layout'].upper(), d['name'], d['S'], d['lowest'], *d['clears'], *(d[e] for e in ERRORS)) for d in s['default']])

    add('## Part C: the family')
    table(f'Reach and recovery against the gap, within each family, at {first} starts', ('Family', 'Cases', 'Gap over the radius', 'Of', 'A candidate', 'Recovered'),
          [(FAMILY_NAMES[m], kind, b['bin'], b['cases'], b['candidate'], b['recovered']) for m, by in s['bins'].items() for kind, some in by.items() for b in some if b['cases']], 'Counts only: no distance threshold is read from them.')
    says = {}
    for ref in s['references']:
        for who, verdict in ref['says'].items():
            says.setdefault((ref['family'], who), Counter())[verdict] += 1
    table('What the references from the truth say of the tested starts', ('Family of the reference', 'Tested', *Rd.VERDICTS), [(FAMILY_NAMES[f], who, *(v[x] for x in Rd.VERDICTS)) for (f, who), v in says.items()],
          'Reached: a settled candidate group within 0.1 standard deviations of the checked, recovered reference. Open: the reference is no such point, so nothing is said of the family.')
    missed = [(FAMILY_NAMES[ref['family']], ref['seed'], ref['layout'].upper(), ', '.join(w for w, v in ref['says'].items() if v == Rd.MISSED), ref['S'], ref['errors']['area_error'], ref['errors']['image_error'])
              for ref in s['references'] if Rd.MISSED in ref['says'].values()]
    table('Search misses', ('Family', 'Seed', 'Data', 'Missed by', 'S of the reference', 'area_error', 'image_error'), missed)
    table('A, then the 9-number family, from the lowest point above the limit', ('Pool that asks', 'Asked', 'The point is a minimum', 'A data pass', 'A checked candidate', 'Recovered'),
          [(k, v['asked'], v['point_is_a_minimum'], v['data_pass'], v['candidate'], s['wider_recovered'][k]) for k, v in t['wider'].items()], 'The truth lies in this family. Its successes are in no count of A.')
    table('Its cases', ('Seed', 'Data', 'Asked by the pools of', 'S in A', 'The point', 'area_error of the point', 'S in the wider family', 'Outcome', 'A checked candidate', *ERRORS),
          [(w['seed'], w['layout'].upper(), w['named_by'], w['point']['S'], 'a minimum above the limit' if w['point']['minimum'] else f"a stationary point: {w['point']['reason']}", w['point_errors']['area_error'], w['end']['S'],
            w['outcome'], w['candidate'], *(w['errors'][e] for e in ERRORS)) for w in s['wider']])

    add('## Part D: the control')
    keys = ('cases', 'with_an_end', 'with_a_candidate', 'with_a_differing_candidate', 'with_a_passing_state_alone', 'ends')
    table('Ends that do not pass, of the control cases', ('Data', *(k.replace('_', ' ') for k in keys)), [(k, *(control[k][x] for x in keys)) for k in ('many', 'middle', 'all')])
    table('Both sides of every differing candidate', ('Seed', 'Data', 'State', 'S', 'Area over the reference', 'Distance in standard deviations', *ERRORS),
          [row for c in s['control'] if c['differing'] for row in ((c['seed'], c['layout'].upper(), 'reference', c['reference']['S'], 1., 0., *(c['reference'][e] for e in ERRORS)),
                                                                   *((c['seed'], c['layout'].upper(), g['name'], g['S'], g['area_ratio_to_reference'], g['distance'], *(g[e] for e in ERRORS)) for g in c['candidates'] if g['differs']))])
    table('Passing states that are no candidate', ('Seed', 'Data', 'End', 'Outcome', 'S', 'Area over the reference'), [(c['seed'], c['layout'].upper(), p['name'], p['outcome'], p['S'], p['area_ratio_to_reference']) for c in s['control'] for p in c['passing']])

    add('## Every case')
    short = {Rd.RECOVERED: 'recovered', Rd.WRONG: '**wrong return**', O.DIFFERING: '**differing pair**', O.PASSING_ONLY: 'passing state only', O.ABOVE: 'above the limit', O.UNCHECKED: 'not checked', O.NOTHING: 'nothing'}
    table(f'One line a case; the errors are those of the return under the policy to {last}', ('Seed', 'Data', 'Truth passes', 'Both layouts', 'c2 over radius', 'Gap A', 'Gap smaller', '1 start', f'{first} starts', 'Policy', 'First budget', 'S', *ERRORS,
                                                                                             'Half-width of log area', 'Not trusted', f'Cold, {first}', f'Smaller, {first}', 'Reference says of main', 'Wider'),
          [(c['seed'], c['layout'].upper(), c['truth_passes'], c['both_layouts'], c['c2'], c['gap'], c['gap_small'], *(short[c['standings'][x]] for x in ('1', 'first', 'last')), c['first_budget'], c['S'],
            *((c['errors'] or {}).get(e) for e in ERRORS), c['half_width'], '; '.join(c['distrust'] or []), short[c['standings'][K.COLD]], short[c['standings'][K.SMALLER]],
            next(v for k, v in c['says'].items() if k.endswith('last pool')), '; '.join(f"{'recovered' if w['recovered'] else 'a candidate' if w['candidate'] else 'none'} from {show(w['named_by'])}" for w in c['wider'])) for c in s['table']])
    row = lambda i: (METHOD_NAMES[i['method']], i['seed'], i['layout'].upper(), i['budget'], i['role'], i['name'], i['start'], i['S'], *(i[e] for e in ERRORS))
    head = ('Method', 'Seed', 'Data', 'Starts', 'What', 'End', 'Start', 'S', *ERRORS)
    table('Candidate groups that miss the tolerances, beside the returned ones', head, map(row, merged(s['flagged'])))
    note = 'In the cold loop and the smaller family a point above the limit is provisional: it had no local check and is not called a minimum.'
    table('Passing states of cases without a candidate, and the lowest points above the limit', head, map(row, merged(s['shown'])), note)

    add('## Work and times')
    table('Work done, each task once', ('Part', 'Data', 'Records', 'Factorisations', 'Right-hand sides', 'Reciprocal', 'Failed calls', 'Unknown work', 'Core hours', 'Slowest, seconds'),
          [(part, layout.upper(), w['records'], w['factorisations'], w['forward_right_hand_sides'], w['reciprocal_right_hand_sides'], w['failed_calls'], w['fits_with_unknown_work'], w['seconds']/3600, w.get('slowest')) for part, by in
           [*s['work'].items(), ('references from the truth, charged apart', s['reference_work'])] for layout, w in by.items() if w['records']])
    table('Wall time of the parts', ('Part', 'Began', 'Seconds', 'Workers', 'Ended'), [(p['part'], p['began'], p['seconds'], p['workers'], p['ended']) for p in s['times']])
    return '\n'.join(lines)


# --- the figures ---------------------------------------------------------------------------------------------------------------

def figures(s, folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from experiments.join_measured_views import report as palette
    from experiments.quantify_shape_uncertainty.report import save, style
    shades = {Rd.RECOVERED: palette.BLUE, Rd.WRONG: palette.ORANGE, O.DIFFERING: '#f3b08f', O.PASSING_ONLY: palette.GREEN, O.ABOVE: palette.MUTED, O.UNCHECKED: '#d9c9a3', O.NOTHING: palette.SPINE}
    # 1. Where the cases stand at each budget.
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.6), facecolor=palette.SURFACE, squeeze=False)
    for kind, ax in zip(('MANY', 'MIDDLE'), axes[0]):
        bars = [(str(k), s['main'][str(k)][kind]) for k in s['budgets']]+[(f'to {k}', s['policy'][str(k)][kind]) for k in s['after']]
        for y, (_, v) in enumerate(bars):
            left = 0
            for name, colour in shades.items():
                n = v['standings'][name]
                if n:
                    ax.barh(y, n, left=left, color=colour, edgecolor=palette.SURFACE, height=.66, zorder=3)
                    ax.text(left+n/2, y, n, ha='center', va='center', fontsize=8.5, color=palette.INK if name in (O.DIFFERING, O.UNCHECKED, O.NOTHING) else palette.SURFACE, zorder=4)
                left += n
        style(ax, palette, f"{kind}, {s['cases'][kind]} cases")
        ax.set_yticks(range(len(bars)))
        ax.set_yticklabels([name for name, _ in bars])
        ax.invert_yaxis()
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_xlabel('stuck cases', fontsize=9.5, color=palette.MUTED)
        ax.set_ylabel('starts', fontsize=9.5, color=palette.MUTED)
    names = {O.PASSING_ONLY: 'a passing state only', O.ABOVE: 'above the limit'}
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=names.get(n, n)) for n, c in shades.items()], loc='lower center', ncol=7, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, "E2's stuck cases after the refit in family A", f"Pools up to {s['first_step']} starts; beyond, the policy \"stop at {s['first_step']} with a candidate, else go on\".", folder/'standings_by_starts.png', 1.05)
    # 2. The errors of the returned candidates.
    fig, ax = plt.subplots(1, 1, figsize=(8.2, 4.8), facecolor=palette.SURFACE)
    returned = [c for c in s['table'] if c['errors']]
    for c in returned:
        colour = palette.BLUE if c['layout'] == 'many' else palette.GREEN
        ax.plot(c['errors']['area_error'], c['errors']['image_error'], marker='o', ms=6.5, ls='', color=colour if c['truth_passes'] else 'none', mec=colour, mew=1.2, alpha=.85, zorder=4)
    ax.axvline(Rd.SHAPE, color=palette.INK, lw=1., ls=(0, (4, 3)), zorder=2)
    ax.axhline(Rd.IMAGE, color=palette.INK, lw=1., ls=(0, (4, 3)), zorder=2)
    style(ax, palette, '')
    ax.set_xlim(0, max([1.3*Rd.SHAPE, *(1.08*c['errors']['area_error'] for c in returned)]))
    ax.set_ylim(0, max([1.2*Rd.IMAGE, *(1.08*c['errors']['image_error'] for c in returned)]))
    ax.set_xlabel('area error', fontsize=9.5, color=palette.MUTED)
    ax.set_ylabel('image error of the material map', fontsize=9.5, color=palette.MUTED)
    ax.grid(color=palette.SPINE, lw=.6, alpha=.6, zorder=1)
    dot = lambda colour, full, label: Line2D([], [], marker='o', ls='', ms=7, color=colour if full else 'none', mec=colour, label=label)
    fig.legend(handles=[dot(palette.BLUE, True, 'MANY'), dot(palette.GREEN, True, 'MIDDLE'), dot(palette.MUTED, False, 'the simulated object fails the check')], loc='lower center', ncol=3, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, f"The {len(returned)} returned candidates beside the simulated object", 'Dashed: the working tolerances 0.10 and 0.35. Recovered is the lower left corner.', folder/'errors_of_the_returns.png', 1.05)
    # 3. Reach against the work from scratch.
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.4), facecolor=palette.SURFACE, squeeze=False)
    colours = {K.MAIN: palette.BLUE, K.COLD: palette.ORANGE, K.SMALLER: palette.GREEN, K.DEFAULT: palette.MUTED}
    for cost, ax in zip(('added', 'scratch'), axes[0]):
        of = [p for p in s['pairs'] if p['question'] == 'any valid pass' and p['cases'] == 'all']
        for method, colour in colours.items():
            rows = sorted((p for p in of if p['other'] == (K.COLD if method == K.MAIN else method)), key=lambda p: p['budget'])
            who, alone = ('main', Rd.FIRST) if method == K.MAIN else ('other', Rd.SECOND)
            points = [(p['cost'][f'{who}, {cost}']['factorisations'], p[Rd.BOTH]+p[alone]) for p in rows]
            ax.plot(*zip(*points), marker='o', ms=6, lw=1.6, color=colour, label=METHOD_NAMES[method], zorder=4, clip_on=False)
        style(ax, palette, 'Added work' if cost == 'added' else 'From scratch')
        ax.set_xscale('log')
        ax.set_ylim(0, max(s['cases']['all'], 1))
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_xlabel('factorisations a case, mean', fontsize=9.5, color=palette.MUTED)
        ax.grid(color=palette.SPINE, lw=.6, alpha=.6, zorder=1)
    axes[0][0].set_ylabel(f"cases with a passing state, of {s['cases']['all']}", fontsize=9.5, color=palette.MUTED)
    fig.legend(*axes[0][0].get_legend_handles_labels(), loc='lower center', ncol=4, frameon=False, fontsize=9, labelcolor=palette.INK)
    save(fig, palette, 'Cases reached against work', f"Each point is one budget: {', '.join(map(str, s['budgets']))} starts.", folder/'reach_against_work.png', 1.05)


# --- the program -----------------------------------------------------------------------------------------------------------------

def report(out, folder, workers=1):
    run = open_run(out)
    if not run_references(run, workers):
        return None
    s = json.loads(json.dumps(gather(run)))
    write_json(out/'report.json', s, indent=1)
    (out/'report.md').write_text(markdown(s)+'\n')
    figures(s, folder)
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--figures', type=Path)
    parser.add_argument('--workers', type=int, default=1)
    a = parser.parse_args()
    try:
        s = report(a.out, a.figures or a.out, a.workers)
    except (ValueError, Parked) as wrong:
        parser.error(str(wrong))
    print('stopped by the stop file' if s is None else f"written: {a.out/'report.md'}")


if __name__ == '__main__':
    main()
