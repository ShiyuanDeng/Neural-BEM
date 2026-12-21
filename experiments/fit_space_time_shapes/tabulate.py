"""Markdown tables of one sensing setting for its results.md, from summary.json and the saved records. No solve.

Every number of a results.md table comes from here, so it can be redone:

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.tabulate --setting B --noise 0.05 --run-date 2026-12-21
"""
import argparse
import json
from collections import Counter

import numpy as np

from . import methods as M
from . import run_setting as R
from . import placeholders

ROWS = (('Normal processing', lambda d: d['static'], None),
        ('Each frame alone, best against the truth', lambda d: d['alone']['tuned'], ('lam', 'nit')),
        ('Each frame alone, fixed', lambda d: d['alone']['fixed'], ('lam', 'nit')),
        ('Frame after frame, best against the truth', lambda d: d['sweep']['tuned'], ('lam', 'nit')),
        ('Frame after frame, fixed', lambda d: d['sweep']['fixed'], ('lam', 'nit')),
        ('Change penalty, best against the truth', lambda d: d['penalty']['tuned'], ('mu',)),
        ('Change penalty, fixed', lambda d: d['penalty']['fixed'], ('mu',)),
        ('Joint table, Legendre', lambda d: d['table_leg']['result'], ('time_terms',)),
        ('Joint table, cosines', lambda d: d['table_cos']['result'], ('time_terms',)))


CONTROL_ROWS = dict(static='Normal processing', alone='Each frame alone, fixed', sweep='Frame after frame, fixed',
                    penalty='Change penalty, fixed', table_leg='Joint table, Legendre',
                    alone_tuned='Each frame alone, best against the truth', sweep_tuned='Frame after frame, best against the truth',
                    penalty_tuned='Change penalty, best against the truth', table_cos='Joint table, cosines',
                    table_cos_toy_terms="Joint table, cosines, within the toy's term counts")


def spread(values, digits=3):
    values = [v for v in values if v is not None]
    if not values:
        return 'none'
    return f'{np.mean(values):.{digits}f} ({min(values):.{digits}f} to {max(values):.{digits}f})'


def settings_used(rows, keys):
    if not keys:
        return ''
    seen = Counter(tuple(row[k] for k in keys) for row in rows)
    return '; '.join(('/'.join(f'{v:g}' for v in combo)) + (f' ×{count}' if len(seen) > 1 else '')
                     for combo, count in seen.most_common())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', required=True)
    parser.add_argument('--noise', type=float, required=True)
    parser.add_argument('--run-date', required=True)
    arguments = parser.parse_args()
    placeholders.refuse(arguments.run_date)
    base = R.folder(arguments.run_date, arguments.setting, arguments.noise)
    summary = json.loads((base/'summary.json').read_text())
    draws = summary['draws']
    numbers = [d['draw'] for d in draws]
    records = {d['draw']: R.read_draw(arguments.run_date, arguments.setting, arguments.noise, d['draw']) for d in draws}
    rows = ROWS + ((('Joint table, cosines, within the toy\'s term counts', lambda d: d['table_cos_toy_terms']['result'],
                     ('time_terms',)),) if 'table_cos_toy_terms' in draws[0] else ())

    print(f"draws {numbers}; missing {[d['missing'] for d in draws]}; code errors {[d['errors'] for d in draws]}\n")
    print('### Boundary error (mean over frames; six-draw mean, lowest to highest draw)\n')
    print('| Method | Error (E1 score) | Without the sampling floor | Facing side | Far side | Misfit/noise | Setting (lam/nit, mu or terms) | Usable draws |')
    print('|---|---|---|---|---|---|---|---|')
    for label, pick, keys in rows:
        got = [pick(d) for d in draws if pick(d) is not None]
        print(f"| {label} | {spread([g['mean_error'] for g in got])} | {spread([g['mean_error_without_floor'] for g in got])} | "
              f"{spread([g['facing'] for g in got])} | {spread([g['far'] for g in got])} | "
              f"{spread([g['misfit'] for g in got], 2)} | {settings_used(got, keys)} | {len(got)} of {len(draws)} |")

    print('\n### Each draw (E1 score)\n')
    print('| Method | ' + ' | '.join(f'draw {n}' for n in numbers) + ' |')
    print('|---|' + '---|'*len(numbers))
    for label, pick, keys in rows:
        cells = []
        for d in draws:
            got = pick(d)
            cells.append('none' if got is None else f"{got['mean_error']:.4f}" + (' (' + '/'.join(f'{got[k]:g}' for k in keys) + ')' if keys else ''))
        print(f'| {label} | ' + ' | '.join(cells) + ' |')

    print('\n### The table: every term count tried (misfit/noise, error; the chosen count in bold)\n')
    for key, name in (('table_leg', 'Legendre'), ('table_cos', 'cosines')):
        counts = [t['time_terms'] for t in draws[0][key]['tried']]
        print(f'**{name}**\n')
        print('| Draw | ' + ' | '.join(f'{n} terms' for n in counts) + ' | Chosen | Start error | Rebuilt from its time fit |')
        print('|---|' + '---|'*(len(counts)+3))
        for d in draws:
            cells = []
            for t in d[key]['tried']:
                text = t['status'] if t['misfit'] is None else f"{t['misfit']:.2f}, {t['mean_error']:.4f}"
                cells.append(f'**{text}**' if t['time_terms'] == d[key]['chosen'] else text)
            chosen = d[key]['chosen']
            record = None if chosen is None else records[d['draw']][f"{key}_nt{chosen}"]
            start = 'none' if record is None else f"{np.mean(record['start_error']):.4f}"
            rebuilt = 'none' if record is None else f"{np.mean(record['compressed_error']):.4f}"
            print(f"| {d['draw']} | " + ' | '.join(cells) + f" | {chosen}{' (fallback)' if d[key]['fallback'] else ''} | {start} | {rebuilt} |")
        print()

    print('### Tuning grids (E1 score by draw; best against the truth in bold)\n')
    unfit = []                                        # fits that ran and have no finite misfit
    for method in ('alone', 'sweep', 'penalty'):
        names = list(draws[0][method]['grid'])
        print('| ' + method + ' | ' + ' | '.join(f'draw {n}' for n in numbers) + ' | mean |')
        print('|---|' + '---|'*(len(numbers)+1))
        for name in names:
            values = [d[method]['grid'][name] for d in draws]
            best = [min((v for v in d[method]['grid'].values() if v is not None), default=None) for d in draws]
            cells = ['none' if v is None else (f'**{v:.4f}**' if v == b else f'{v:.4f}') for v, b in zip(values, best)]
            for i, (n, v) in enumerate(zip(numbers, values)):
                record = records[n][name]
                if v is None and record is not None and record['status'] == 'ok':
                    cells[i] = f"{record['mean_error']:.4f} (misfit not finite)"
                    unfit.append(f'draw {n} {name}')
            usable = [v for v in values if v is not None]
            count = '' if len(usable) == len(values) else f' ({len(usable)} draws)'
            print(f"| {name.split('_', 1)[1]} | " + ' | '.join(cells) + f" | {np.mean(usable):.4f}{count} |" if usable else f'| {name} | none |')
        print()
    if unfit:
        print(f"misfit not finite (a final curve could not be evaluated): {', '.join(unfit)}. Such a fit is left out of its "
              "row's mean. The choice against the truth reads errors only, so it did consider it.\n")

    print('### Paired comparisons with the Legendre table (six-draw means; draws in which the table is lower)\n')
    table = [d['table_leg']['result'] for d in draws]
    print('| Against | Its mean | Table mean | Ratio | Table lower in |')
    print('|---|---|---|---|---|')
    for label, pick, _ in rows:
        if label.startswith('Joint table, Legendre'):
            continue
        pairs = [(pick(d)['mean_error'], t['mean_error']) for d, t in zip(draws, table) if pick(d) is not None and t is not None]
        if pairs:
            other, mine = np.mean([p[0] for p in pairs]), np.mean([p[1] for p in pairs])
            print(f'| {label} | {other:.4f} | {mine:.4f} | {mine/other:.2f} | {sum(m < o for o, m in pairs)} of {len(pairs)} |')

    print('\n### One-way sides (the toy\'s split: true points to the stored curve only)\n')
    print('| Method | Facing | Far |')
    print('|---|---|---|')
    for label, pick, _ in rows:
        got = [pick(d) for d in draws if pick(d) is not None]
        print(f"| {label} | {spread([g['facing_one_way'] for g in got])} | {spread([g['far_one_way'] for g in got])} |")
    empty = sum(pick(d)['frames_with_an_empty_side'] for d in draws for _, pick, _ in rows if pick(d) is not None)
    print(f'\nframes with an empty side, over the {len(rows)} rows above and all draws: {empty}')
    everywhere = [f"draw {n} {name} frame {f} ({', '.join(sides)})" for n in numbers for name, record in records[n].items()
                  if record is not None for f, sides in enumerate(record.get('empty_sides', [])) if sides]
    print(f"frames with an empty side, over every record (tuning grids and all term counts; frames count from 0): "
          f"{len(everywhere)}{': ' + '; '.join(everywhere) if everywhere else ''}")

    print('\n### Time and solves per task (wall seconds of the task, one thread each; six-draw mean, lowest to highest)\n')
    print('| Task | Seconds | Solves | Refused evaluations |')
    print('|---|---|---|---|')
    names, _ = R.task_names(arguments.setting)
    total_seconds, total_cpu, total_solves, refusals = 0.0, 0.0, 0, Counter()
    for name in names:
        got = [records[n][name] for n in numbers if records[n][name] is not None]
        seconds, solves = [g['seconds'] for g in got], [g['counts']['solves'] for g in got]
        refused = [sum(g['counts']['refused'].values()) for g in got]
        for g in got:
            refusals.update(g['counts']['refused'])
        total_seconds += sum(seconds); total_solves += sum(solves); total_cpu += sum(g['cpu_seconds'] for g in got)
        print(f'| {name} | {np.mean(seconds):.0f} ({min(seconds):.0f} to {max(seconds):.0f}) | '
              f'{np.mean(solves):.0f} ({min(solves)} to {max(solves)}) | {sum(refused)} |')
    print(f'\nall tasks: {total_seconds/3600:.2f} task wall hours (the sum of the tasks\' seconds), {total_cpu/3600:.2f} CPU hours, '
          f'{total_solves} solves; per solve {total_seconds/total_solves:.3f} s of task wall time, {total_cpu/total_solves:.3f} s of CPU time; '
          f'refusals by reason: {dict(refusals)}')
    statuses = Counter(records[n][name]['status'] if records[n][name] is not None else 'missing' for n in numbers for name in names)
    print(f'records by status: {dict(statuses)}')

    print('\n### Run time per method (task wall seconds; six-draw mean)\n')
    print('| Method | What is counted | Seconds |')
    print('|---|---|---|')
    def mean_seconds(tasks):
        return np.mean([sum(records[n][t]['seconds'] for t in tasks if records[n][t] is not None) for n in numbers])
    fixed = summary['fixed_settings']
    print(f"| Normal processing | the one task | {mean_seconds(['static']):.0f} |")
    for method, label in (('alone', 'Each frame alone'), ('sweep', 'Frame after frame')):
        grid = [name for name in names if name.startswith(method)]
        one = '{}_lam{:g}_nit{:g}'.format(method, *fixed[method])
        print(f'| {label} | the fixed setting alone | {mean_seconds([one]):.0f} |')
        print(f'| {label} | the grid of 8, to tune it | {mean_seconds(grid):.0f} |')
    grid = [name for name in names if name.startswith('penalty')]
    start = 'penalty_mu{:g}'.format(*fixed['penalty'])
    print(f'| Change penalty | the fixed weight alone | {mean_seconds([start]):.0f} |')
    print(f'| Change penalty | the grid of 4, to tune it | {mean_seconds(grid):.0f} |')
    for key, label in (('table_leg', 'Joint table, Legendre'), ('table_cos', 'Joint table, cosines')):
        parts = [d[key]['seconds'] for d in draws]
        print(f"| {label} | the selected fit alone | {np.mean([p['selected_fit'] for p in parts if p['selected_fit'] is not None]):.0f} |")
        print(f"| {label} | every term count tried | {np.mean([p['all_term_counts'] for p in parts]):.0f} |")
        print(f"| {label} | its start (the fixed-penalty solve, counted once) | {np.mean([p['fixed_penalty_start'] for p in parts]):.0f} |")

    verdict = summary['verdict']
    if 'judged' in verdict:                            # the control (setting D): every row against the line, in words
        line = verdict['line']
        print(f"\n### The rows against the line of {line:g} (score of each draw; unrounded means)\n")
        print('| Row | Judged | ' + ' | '.join(f'draw {n}' for n in numbers) + ' | Mean | Lowest | Highest | Mean minus the line | Draws below the line |')
        print('|---|---|' + '---|'*(len(numbers)+5))
        for group, judged in (('judged', 'yes'), ('beside', 'no')):
            for name, value in verdict[group].items():
                cells = ['none' if v is None else f'{v:.4f}' for v in value['by_draw']]
                def show(v, sign=''):
                    return 'none' if v is None else f'{v:{sign}.4f}'
                count = '' if value['complete'] else f" ({value['usable_draws']} draws)"
                print(f"| {CONTROL_ROWS[name]} | {judged} | " + ' | '.join(cells) + f" | {show(value['mean'])}{count} | {show(value['lowest'])} | "
                      f"{show(value['highest'])} | {show(value['mean_minus_line'], '+')} | {value['draws_below_line'] or 'none'} |")
        worse = verdict['table_ended_worse_than_its_start']
        print(f"\noutcome: {verdict.get('outcome')}" + (f" (withheld: {verdict['withheld']})" if verdict.get('withheld') else '')
              + f"; rows beside with a mean below the line: {verdict['beside_below_line'] or 'none'}")
        print(f"the Legendre table ended worse than its projected start in draws {worse['draws']}, of {worse['of']} draws with both")
        print(f"flags: {verdict['flags'] or 'none'}; faults: {verdict['faults'] or 'none'}")
        starts = [(d['draw'], d['table_leg']['result']) for d in draws if d['table_leg']['result'] is not None]
        if starts:
            print('\n| Draw | Fixed change penalty | Projected start of the chosen table | The table | Terms |')
            print('|---|---|---|---|---|')
            for d in draws:
                result, fixed_row = d['table_leg']['result'], d['penalty']['fixed']
                if result is not None:
                    print(f"| {d['draw']} | {'none' if fixed_row is None else format(fixed_row['mean_error'], '.4f')} | "
                          f"{result['start_error']:.4f} | {result['mean_error']:.4f} | {result['time_terms']} |")

    if 'against_fixed' in verdict:                     # the noise sweep (setting A): this level's readings, in words
        def show(v, sign=''):
            return 'none' if v is None else f'{v:{sign}.4f}'
        groups = [('Normal processing', verdict['static'], 'judged row 1')]
        groups += [(CONTROL_ROWS[m], verdict['fixed'][m], 'fixed, in the comparison') for m in R.SWEEP_ROWS]
        groups += [('Joint table, Legendre', verdict['table_leg'], 'the table judged')]
        groups += [(CONTROL_ROWS[f'{m}_tuned'], verdict['tuned'][m], 'tuned, beside') for m in R.SWEEP_ROWS]
        groups += [('Joint table, cosines', verdict['table_cos'], 'beside'),
                   ('Joint table, Legendre, at its best count against the truth',
                    verdict['table_leg_best_count_with_the_truth'], 'beside')]
        print(f"\n### This level's rows (score of each draw; unrounded means)\n")
        print('| Row | Role | ' + ' | '.join(f'draw {n}' for n in numbers) + ' | Mean | Lowest | Highest |')
        print('|---|---|' + '---|'*(len(numbers)+3))
        for label, value, role in groups:
            count = ''
            if not value['complete']:
                count = f" (not complete: {value['usable_draws']} of {len(numbers)} draws"
                count += f", their mean {show(value['partial_mean'])})" if value['partial_mean'] is not None else ')'
            print(f"| {label} | {role} | " + ' | '.join(show(v) for v in value['by_draw'])
                  + f" | {show(value['mean'])}{count} | {show(value['lowest'])} | {show(value['highest'])} |")

        print("\n### This level's two readings (the Legendre table against rows 2 to 4)\n")
        if verdict.get('withheld'):
            print(f"withheld: {verdict['withheld']}. No reading is formed.")
        else:
            print('| Against | Outcome | Best row | Its mean | Table mean | Difference | Ratio | Difference without the floor | '
                  + ' | '.join(f'Table lower than {CONTROL_ROWS[m].split(",")[0].lower()} in' for m in R.SWEEP_ROWS) + ' |')
            print('|---|---|---|---|---|---|---|---|' + '---|'*len(R.SWEEP_ROWS))
            for label, key, suffix in (('the fixed rows (the E2 reading)', 'against_fixed', ''),
                                       ('the rows tuned against the truth (beside)', 'against_tuned', '_tuned')):
                got = verdict[key]
                if got['outcome'] == 'unclear':
                    print(f"| {label} | unclear: usable draws {got['usable_draws_of_incomplete_rows']} of {got['of']} |" + ' |'*(6+len(R.SWEEP_ROWS)))
                    continue
                print(f"| {label} | {got['outcome']} | {CONTROL_ROWS[got['best_row']+suffix]} | {got['best_row_mean']:.4f} | "
                      f"{got['table_mean']:.4f} | {got['difference']:+.4f} | {got['ratio']:.3f} | "
                      f"{got['without_floor']['difference']:+.4f} | "
                      + ' | '.join(f"{got['table_lower_in'][m]} of {len(numbers)}" for m in R.SWEEP_ROWS) + ' |')
            words = {True: 'yes', False: 'no', None: 'not known (a draw has no score)'}
            print(f"\n\"each frame alone fails\" (its mean above {verdict['fail_line']:g}): at the fixed setting "
                  f"{words[verdict['alone_fails']]}; tuned against the truth {words[verdict['alone_fails_tuned']]}")
            print(f"the table is ahead of every fixed and tuned row in every draw: {words[verdict['ahead_in_every_draw']]}")
            best, table = verdict['table_leg_best_count_with_the_truth'], verdict['table_leg']
            if best['complete'] and table['complete']:
                print(f"what the misfit rule costs: the chosen count scores {table['mean']:.4f}, the best count against the truth "
                      f"{best['mean']:.4f} (difference {table['mean']-best['mean']:+.4f})")
        worse = verdict['table_ended_worse_than_its_start']
        print(f"the Legendre table ended worse than its projected start in draws {worse['draws']}, of {worse['of']} draws with both")
        print(f"flags: {verdict['flags'] or 'none'}; faults: {verdict['faults'] or 'none'}")

    print('\n### Verdict\n')
    print('```json\n' + json.dumps({k: v for k, v in summary['verdict'].items()}, indent=1) + '\n```')
    print(f"\ncode heads in the records: {sorted({records[n]['static']['code']['head'][:9] for n in numbers})}; "
          f"module hashes equal over all records: "
          f"{len({json.dumps(records[n][name]['code']['sha256'], sort_keys=True) for n in numbers for name in names if records[n][name] is not None}) == 1}; "
          f"solvers changed in any record: {any(records[n][name]['code']['solvers_changed'] for n in numbers for name in names if records[n][name] is not None)}")
    print(f'misfit limit {M.MISFIT_LIMIT}')


if __name__ == '__main__':
    main()
