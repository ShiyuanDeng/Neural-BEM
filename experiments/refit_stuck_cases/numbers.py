"""The numbers of the report (plan 02): everything that selects, scores or counts beside the truth. Pinned like the rest of the
run, and the only module that imports ``truth.py``. It runs by hand when the tables are committed, before ``report.py``.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.numbers --out <run> --workers 8

It takes the permission for labelled seeds from ``run.json``. Before the truth is read it refuses tables that are not committed
and any pinned code that changed since the launch; ``report.py`` alone may differ. First it runs the reference refits from the
truth (local files under ``references/``, so a relaunch goes on). Then it writes, in the run folder:

- ``report.json``: every number that ``report.py`` words and draws. Its provenance is the digest of the pinned code and the
  last commit that changed it, so a change of the report's wording leaves this file as it is.
- ``references.json.gz`` and ``beside_truth.json.gz``: the references, and every state beside the simulated object.
"""
import argparse
import gzip
import json
import subprocess
from pathlib import Path

from . import tables as Tb                        # first: limits the threads

from experiments.quantify_shape_uncertainty.parts import write_packed
from experiments.tell_missed_from_ambiguous.pool import Parked, run_part, write_json

from . import cases as K
from . import inputs as I
from . import outcomes as O
from . import readings as Rd
from . import truth as Tr

EVERY_METHOD = 'any valid pass'                   # the one question of part B that all four methods answer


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
    return run_part(Tr.reference_task, lambda name, result: Tr.references_wanted(run) if name is None else {}, workers, run.out, 'references',
                    lambda name: f'seed {name[0][0]} {name[0][1]} {name[1]}')


# --- everything beside the truth --------------------------------------------------------------------------------------------

def packed(path):
    with gzip.open(path, 'rt') as handle:
        return json.load(handle)


def last_pool(method):
    return f'{Rd.METHOD_NAMES[method]}, last pool'


def gather(run):
    """All numbers of the report, from the committed tables and the references. Writes the two packed files."""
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
            at = {f'{Rd.METHOD_NAMES[method]}, {sizes.first} starts': (method, sizes.first)}
            if method == K.MAIN:
                at.update({last_pool(method): (method, max(found[method][case])), f'{Rd.METHOD_NAMES[K.COLD]}, {sizes.first} starts': (K.COLD, sizes.first)})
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


def work_by_layout(lines, costs_of):
    """{layout: the work of these lines, each a case or a reference}."""
    return {layout: dict(records=sum(one['layout'] == layout for one in lines), **O.total(cost for one in lines if one['layout'] == layout for cost in costs_of(one))) for layout in Tb.LAYOUTS}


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
                                           for place, label in enumerate(Rd.BIN_NAMES) for here in [[c for c in some if Rd.bin_of(facts[c]['gaps'][method]) == place]]]) for method in Rd.FAMILY_NAMES}
    pairs = tables['pairs']+Rd.pairs_of_methods(found, sizes, kinds, 'recovered', lambda r: r['standing'] == Rd.RECOVERED, (K.COLD, K.SMALLER))
    table = [case_line(c, facts[c], found, sizes, by_reference[c], wider, c in kinds['seeds stuck on both layouts']) for c in cases]
    in_main = lambda: {str(k): of_kinds(lambda some: standings(K.MAIN, k, some)) for k in sizes.budgets}
    return dict(
        written_by=dict(code_but_the_report=I.code_digest((I.REPORT,)), commit=I.pinned_commit()), pinned=Rd.shown_with_the_numbers(),
        development=bool(run.development) or not run.test_seeds, first_step=sizes.first, last=last, budgets=list(sizes.budgets), after=list(sizes.after), cases={kind: len(some) for kind, some in kinds.items()},
        readings=readings, main=in_main(), other={m: {str(k): of_kinds(lambda some: standings(m, k, some)) for k in sizes.budgets} for m in (K.COLD, K.SMALLER)},
        went_on={str(k): of_kinds(lambda some: standings(K.MAIN, k, [c for c in some if c in went_on])) for k in sizes.after},
        policy={str(k): of_kinds(lambda some: standings('policy', k, some)) for k in sizes.after},
        pairs=pairs, work_of_pairs=[{k: p[k] for k in ('other', 'budget', 'cases', 'of', 'cost')} for p in pairs if p['question'] == EVERY_METHOD], reach=reach_against_work(pairs),
        bins=bins, references=referred, verdicts=count_verdicts(referred), search_misses=search_misses(referred), default=default, wider=wider,
        wider_recovered={str(k): sum(r['recovered'] for r in wider if k in r['named_by']) for k in sizes.wider},
        control=control, control_differing=both_sides(control), control_passing=[dict(p, seed=row['seed'], layout=row['layout']) for row in control for p in row['passing']], tables=tables, work=kept['work'], times=kept['times'],
        reference_work=work_by_layout(referred, lambda r: [r['added']]), truth_check_work=work_by_layout(list(facts.values()), lambda one: [Tr.cost_of_facts(one)]),
        flagged=[i for i in items if i['role'] != 'returned' and i['role'] in ('other group', 'side of a differing pair') and not Rd.recovered(i)],
        shown=[i for i in items if (i['role'] == 'passing state' and i['outcome'] == O.PASSING_ONLY) or (i['role'] == 'lowest point above the limit' and i['outcome'] == O.ABOVE)],
        table=table, returned_errors=[dict({k: c[k] for k in ('seed', 'layout', 'truth_passes')}, **{k: c['errors'][k] for k in Rd.ERRORS}) for c in table if c['errors']])


def named_returns(readings, facts):
    """Each wrong return with its named part, and each differing pair, by case."""
    wrong = [dict(seed=c[0], layout=c[1], name=r['returned'], part=Rd.part_of_wrong(r['errors']), truth_passes=facts[c]['passes'], **{k: r['errors'][k] for k in Rd.ERRORS})
             for c, r in readings.items() if r['standing'] == Rd.WRONG]
    differing = [[*c, r['pairs']] for c, r in readings.items() if r['standing'] == O.DIFFERING]
    return dict(wrong=wrong, differing=differing, count=dict(wrong=len(wrong), differing=len(differing)))


def count_verdicts(referred):
    """What the references say of the tested starts, by the family of the reference and the tested method."""
    says = {}
    for line in referred:
        for tested, verdict in line['says'].items():
            says.setdefault((line['family'], tested), []).append(verdict)
    return [dict(family=family, tested=tested, **{v: some.count(v) for v in Rd.VERDICTS}) for (family, tested), some in says.items()]


def search_misses(referred):
    """Each reference that some tested starts missed, with the starts that missed it."""
    return [dict({k: line[k] for k in ('family', 'seed', 'layout', 'S', 'errors')}, missed_by=[tested for tested, v in line['says'].items() if v == Rd.MISSED])
            for line in referred if Rd.MISSED in line['says'].values()]


def both_sides(control):
    """Of each control case with a differing candidate: a line for activity 01's group, then one for each such candidate."""
    line = lambda row, name, state, ratio, distance: dict(seed=row['seed'], layout=row['layout'], state=name, S=state['S'], area_ratio_to_reference=ratio, distance=distance, **{e: state[e] for e in Rd.ERRORS})
    return [one for row in control if row['differing'] for one in (line(row, 'reference', row['reference'], 1., 0.),
                                                                   *(line(row, g['name'], g, g['area_ratio_to_reference'], g['distance']) for g in row['candidates'] if g['differs']))]


def reach_against_work(pairs):
    """{cost: {method: [[budget, mean factorisations a case, cases with a passing state]]}} of all stuck cases."""
    of = [p for p in pairs if p['question'] == EVERY_METHOD and p['cases'] == 'all']

    def points(method, cost):
        who, alone = ('main', Rd.FIRST) if method == K.MAIN else ('other', Rd.SECOND)
        rows = sorted((p for p in of if p['other'] == (K.COLD if method == K.MAIN else method)), key=lambda p: p['budget'])
        return [[p['budget'], p['cost'][f'{who}, {cost}']['factorisations'], p[Rd.BOTH]+p[alone]] for p in rows]
    return {cost: {method: points(method, cost) for method in K.METHODS} for cost in ('added', 'scratch')}


def case_line(case, facts, found, sizes, reference, wider, both):
    main, last = found[K.MAIN][case], found['policy'][case][sizes.last]
    state = last['groups'][0] if last['returned'] else None
    return dict(seed=case[0], layout=case[1], truth_passes=facts['passes'], both_layouts=bool(both), c2=facts['c2_over_radius'], gap=facts['gaps'][K.MAIN], gap_small=facts['gaps'][K.SMALLER],
                standings={'1': main[sizes.budgets[0]]['standing'], 'first': main[sizes.first]['standing'], 'last': last['standing'], K.COLD: found[K.COLD][case][sizes.first]['standing'],
                           K.SMALLER: found[K.SMALLER][case][sizes.first]['standing']}, stopped=last['stopped'], first_budget=O.first_budget(main), errors=last['errors'], S=state and state['S'],
                distrust=state and state['distrust'], half_width=state and state['half_width_log_area'], says=reference['says'], says_of_the_last_pool=reference['says'][last_pool(K.MAIN)],
                wider=[dict(named_by=r['named_by'], candidate=r['candidate'], recovered=r['recovered']) for r in wider if (r['seed'], r['layout']) == case])


# --- the program -----------------------------------------------------------------------------------------------------------------

def numbers(out, workers=1):
    """Write the three files and return what ``report.json`` holds. None if the stop file ended the references."""
    run = open_run(out)
    if not run_references(run, workers):
        return None
    write_json(out/'report.json', gather(run), indent=1)
    return json.loads((out/'report.json').read_text())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1)
    a = parser.parse_args()
    try:
        s = numbers(a.out, a.workers)
    except (ValueError, Parked) as wrong:
        parser.error(str(wrong))
    print('stopped by the stop file' if s is None else f"written: {a.out/'report.json'}; next: report.py")


if __name__ == '__main__':
    main()
