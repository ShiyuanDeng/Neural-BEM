"""E2, setting A: the readings of the noise levels that ran under the user's time limit. No solve, no fit.

A cut level ran only the judged rows (``run_judged.judged_names``), and may hold fewer than six draws. The
driver's ``summarise`` withholds such a level, because task files are missing. This reader takes the rows
the driver's summary still forms (it never writes that summary) and applies plan 03's rules 3 and 4 to them:

- "each frame alone fails": its mean at the fixed setting is above 0.1;
- mean gain: the Legendre table's mean against the lowest mean among rows 2 to 4 at their fixed settings.

Rule 5 (against the tuned rows) and the flag of rule 6 need rows that were cut; they are not formed here.
A reading from fewer than six draws is labelled with its draws. Rules 7 to 12 (the whole sweep) need five
complete levels and are not applied.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.cut_readings --run-date 2026-12-21 \
        --levels 0.3:0-5 0.6:0-5 1:0-5
"""
import argparse
import json

import numpy as np

from . import methods as M
from . import placeholders
from . import run_judged as J
from . import run_setting as R

SETTING = 'A'
ROW_NAMES = dict(static='Normal processing', alone='Each frame alone, fixed', sweep='Frame after frame, fixed',
                 penalty='Change penalty, fixed', table_leg='Legendre table')


def level(run_date, noise, draws):
    placeholders.refuse(run_date)
    summary = R.summarise(run_date, SETTING, noise, draws, write=False)
    verdict = summary['verdict']
    judged = set(J.judged_names(SETTING, noise)[0])
    spared = set()                      # a higher term count not run because a lower one reached the misfit limit
    for draw, row in zip(draws, summary['draws']):
        tried = row['table_leg']['tried']
        met = [t['time_terms'] for t in tried if t['misfit'] is not None and t['misfit'] <= M.MISFIT_LIMIT]
        spared |= {f"draw {draw}: no record of table_leg_nt{t['time_terms']}" for t in tried
                   if met and t['status'] == 'missing' and t['time_terms'] > met[0]}
    cut, faults = [], []
    for fault in verdict['faults']:
        name = fault.split('no record of ')[-1]
        if fault in spared:
            continue
        (cut if 'no record of ' in fault and name not in judged else faults).append(fault)
    faults = [fault for fault in faults if fault != 'the draws are not 0 to 5, each once']
    rows = dict(static=verdict['static'], table_leg=verdict['table_leg'], **verdict['fixed'])
    floorless, cost = {}, {}
    for key in rows:
        picks = [(d['static'] if key == 'static' else d['table_leg']['result'] if key == 'table_leg' else d[key]['fixed'])
                 for d in summary['draws']]
        whole = bool(picks) and all(p is not None for p in picks)
        floorless[key] = float(np.mean([p['mean_error_without_floor'] for p in picks])) if whole else None
        # task wall seconds and solves, means over the draws; the table's own fit, with its start and its other counts beside
        cost[key] = dict(seconds=float(np.mean([p['seconds'] for p in picks])) if whole else None,
                         solves=float(np.mean([p['solves'] for p in picks])) if whole else None)
    times = [d['table_leg']['seconds'] for d in summary['draws']]
    if times and all(t['fixed_penalty_start'] is not None for t in times):
        cost['table_leg'].update(start_seconds=float(np.mean([t['fixed_penalty_start'] for t in times])),
                                 all_counts_run_seconds=float(np.mean([t['all_term_counts'] for t in times])),
                                 counts_run=[sum(t['seconds'] is not None for t in d['table_leg']['tried']) for d in summary['draws']])
    table = rows['table_leg']
    out = dict(setting=SETTING, noise=noise, draws=list(draws), six_draws=sorted(draws) == R.SIX_DRAWS,
               every_row_ran=not cut, tasks_not_run=sorted({fault.split('no record of ')[-1] for fault in cut}),
               tables_not_run_by_the_rule=sorted(fault.replace(': no record of', '') for fault in spared),
               faults=faults, fixed_settings=summary['fixed_settings'], rows=rows, without_floor=floorless, cost=cost,
               chosen_terms=[d['table_leg']['chosen'] for d in summary['draws']],
               fallback=[d['table_leg']['fallback'] for d in summary['draws']],
               tried=[d['table_leg']['tried'] for d in summary['draws']],
               table_ended_worse_than_its_start=verdict['table_ended_worse_than_its_start'], flags=verdict['flags'],
               driver_outcome=verdict['outcome'], fail_line=R.FAIL_LINE)
    short = {key: rows[key]['usable_draws'] for key in (*R.SWEEP_ROWS, 'table_leg') if not rows[key]['complete']}
    if faults:
        out.update(reading=None, withheld=faults[0], alone_fails=None)
    elif short:
        out.update(reading=dict(outcome='unclear', usable_draws_of_incomplete_rows=short, of=len(draws)), withheld=None,
                   alone_fails=None if 'alone' in short else bool(rows['alone']['mean'] > R.FAIL_LINE))
    else:
        best = min(R.SWEEP_ROWS, key=lambda m: rows[m]['mean'])                # the first of equal means, as the driver
        other = rows[best]['mean']
        out.update(withheld=None, alone_fails=bool(rows['alone']['mean'] > R.FAIL_LINE),
                   reading=dict(outcome='mean gain' if table['mean'] < other else 'no mean gain', best_row=best,
                                best_row_mean=other, table_mean=table['mean'], difference=table['mean']-other,
                                ratio=table['mean']/other,
                                difference_without_floor=floorless['table_leg']-floorless[best],
                                table_lower_in={m: int(sum(t < o for t, o in zip(table['by_draw'], rows[m]['by_draw'])))
                                                for m in R.SWEEP_ROWS}))
    return out


def show(value, digits=4, sign=''):
    return 'none' if value is None else f'{value:{sign}.{digits}f}'


def print_tables(levels):
    print('### Each level: the judged rows (mean over its draws, lowest to highest draw)\n')
    print('| Noise | Draws | Every row ran | ' + ' | '.join(ROW_NAMES.values()) + ' | Terms chosen |')
    print('|---|---|---|' + '---|'*(len(ROW_NAMES)+1))
    for got in levels:
        cells = []
        for key in ROW_NAMES:
            row = got['rows'][key]
            cells.append(f"{show(row['mean'])} ({show(row['lowest'])} to {show(row['highest'])})" if row['complete'] else
                         f"not complete: {row['usable_draws']} of {len(got['draws'])} draws")
        print(f"| {got['noise']:.0%} | {got['draws']} | {'yes' if got['every_row_ran'] else 'no, judged rows only'} | "
              + ' | '.join(cells) + f" | {got['chosen_terms']} |")
    print('\n### Each level: task wall seconds and solves of the judged rows (means over the draws)\n')
    print('| Noise | ' + ' | '.join(ROW_NAMES.values()) + ' | The table\'s start beside | Every table count run |')
    print('|---|' + '---|'*(len(ROW_NAMES)+2))
    for got in levels:
        cells = ['none' if got['cost'][key]['seconds'] is None else
                 f"{got['cost'][key]['seconds']:.0f} s, {got['cost'][key]['solves']:.0f} solves" for key in ROW_NAMES]
        table = got['cost']['table_leg']
        beside = 'none' if 'start_seconds' not in table else f"{table['start_seconds']:.0f} s"
        every = 'none' if 'start_seconds' not in table else f"{table['all_counts_run_seconds']:.0f} s ({table['counts_run']} counts by draw)"
        print(f"| {got['noise']:.0%} | " + ' | '.join(cells) + f' | {beside} | {every} |')
    print('\n### Each level: the table against the best fixed row (rule 4), and "each frame alone fails" (rule 3)\n')
    print('| Noise | Draws | Reading | Best fixed row | Its mean | Table mean | Difference | Ratio | Difference without the floor | '
          'Table lower than alone, sweep, penalty in | Each frame alone fails |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for got in levels:
        reading = got['reading']
        fails = {True: 'yes', False: 'no', None: 'not known'}[got['alone_fails']]
        if reading is None:
            print(f"| {got['noise']:.0%} | {got['draws']} | withheld: {got['withheld']} |" + ' |'*7 + f' {fails} |')
        elif reading['outcome'] == 'unclear':
            print(f"| {got['noise']:.0%} | {got['draws']} | unclear: usable draws {reading['usable_draws_of_incomplete_rows']} |"
                  + ' |'*7 + f' {fails} |')
        else:
            lower = ', '.join(f"{reading['table_lower_in'][m]} of {len(got['draws'])}" for m in R.SWEEP_ROWS)
            print(f"| {got['noise']:.0%} | {got['draws']} | {reading['outcome']} | {ROW_NAMES[reading['best_row']]} | "
                  f"{reading['best_row_mean']:.4f} | {reading['table_mean']:.4f} | {reading['difference']:+.4f} | "
                  f"{reading['ratio']:.3f} | {reading['difference_without_floor']:+.4f} | {lower} | {fails} |")
    print()
    for got in levels:
        worse = got['table_ended_worse_than_its_start']
        print(f"{got['noise']:.0%}: tables not run because a lower term count reached the misfit limit: "
              f"{got['tables_not_run_by_the_rule'] or 'none'}")
        print(f"{got['noise']:.0%}: tasks not run {got['tasks_not_run'] or 'none'}; faults {got['faults'] or 'none'}; flags "
              f"{got['flags'] or 'none'}; table by the lowest misfit in draws "
              f"{[n for n, f in zip(got['draws'], got['fallback']) if f] or 'none'}; table worse than its start in draws "
              f"{worse['draws']} of {worse['of']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--levels', nargs='+', required=True, help='noise:first-last draw, for example 0.6:0-5')
    parser.add_argument('--no-write', action='store_true')
    arguments = parser.parse_args()
    levels = []
    for text in arguments.levels:
        noise, span = text.split(':')
        first, last = (int(v) for v in span.split('-'))
        levels.append(level(arguments.run_date, float(noise), list(range(first, last+1))))
    levels.sort(key=lambda got: got['noise'])
    if not arguments.no_write:
        target = R.T.OUT/arguments.run_date/f'setting_{SETTING}'/'cut_readings.json'
        target.write_text(json.dumps(dict(launcher=J.LAUNCHER, levels=levels), indent=1))
    print_tables(levels)


if __name__ == '__main__':
    main()
