"""E2 across its noise levels (setting A): each level's state, then the instructions' expectation, level by level.

Plan: docs/iterations/assess_space_time_fourier_shapes/03_sweep_the_noise_on_the_fixed_antenna_array/plan.md,
rules 7 to 12. It reads the ``summary.json`` of every level (written by ``run_setting --summarise``), runs no
solve and decides nothing a fit uses. The expectation of the instructions has two parts:

  (a) no gain for the table at 5, 10 and 30%;
  (b) a gain appears only where "each frame alone" fails.

Each part is read on the fixed comparison of the level (the table's six-draw mean against the lowest
six-draw mean of the fixed rows), and again on the truth-tuned comparison, shown beside:

  contradicted  a level shows the opposite: (a) a mean gain at 5, 10 or 30%; (b) a mean gain where
                "each frame alone" still succeeds. It stays, whatever the other levels say.
  open          no contradiction, and a level that could hold one is unclear.
  not tested    (b) only: no level has a mean gain, so nothing was tested. The expectation is then
                not called confirmed as a whole.
  holds         every level was checked and none contradicts.

No statement is made while a level is missing or withheld: a complete sweep needs the five levels, each once.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.noise_sweep --setting A \
        --run-date 2026-12-21 --noise 0.05 0.1 0.3 0.6 1
"""
import argparse
import json

import numpy as np

LEVELS = (0.05, 0.1, 0.3, 0.6, 1.0)          # the instructions' sweep
NO_GAIN_UP_TO = 0.3                          # part (a): "no gain for the table up to 30%"


def part_a(noises, gain):
    low = [n for n in noises if n <= NO_GAIN_UP_TO*(1+1e-9)]
    against = [n for n in low if gain[n] == 'mean gain']
    return dict(outcome='contradicted' if against else 'open' if any(gain[n] == 'unclear' for n in low) else 'holds',
                gain_at=against, unclear_at=[n for n in low if gain[n] == 'unclear'])


def part_b(noises, gain, fails):
    gains = [n for n in noises if gain[n] == 'mean gain']
    against = [n for n in gains if fails[n] is False]
    unsure = [n for n in noises if gain[n] == 'unclear'] + [n for n in gains if fails[n] is None]
    return dict(outcome='contradicted' if against else 'open' if unsure else 'holds' if gains else 'not tested',
                gain_where_alone_succeeds=against, unclear_at=sorted(unsure), levels_with_a_gain=gains)


def expectation(noises, levels, comparison):
    gain = {n: levels[n][comparison]['outcome'] for n in noises}
    fails = {n: levels[n]['alone_fails'] for n in noises}
    a, b = part_a(noises, gain), part_b(noises, gain, fails)
    if 'contradicted' in (a['outcome'], b['outcome']):
        whole = 'contradicted'
    elif a['outcome'] == 'holds' and b['outcome'] == 'holds':
        whole = 'holds'
    elif a['outcome'] == 'holds' and b['outcome'] == 'not tested':
        whole = 'not confirmed as a whole: part (a) holds and part (b) is not tested'
    else:
        whole = 'open'
    return dict(part_a=a, part_b=b, whole=whole, first_level_with_a_mean_gain=next((n for n in noises if gain[n] == 'mean gain'), None))


def sweep_statement(levels):
    """Rules 7 to 12. ``levels`` maps a noise level to the verdict of its summary, or to None if it has none."""
    noises = sorted(levels)
    faults = []
    if len(noises) != len(LEVELS) or not np.allclose(noises, LEVELS, rtol=1e-9, atol=0.0):
        faults.append(f'the levels are not {", ".join(f"{n:g}" for n in LEVELS)}, each once')
    for n in noises:
        if levels[n] is None:
            faults.append(f'noise {n:g}: no summary')
        elif levels[n]['outcome'] is None:
            faults.append(f"noise {n:g}: withheld ({levels[n]['withheld']})")
    out = dict(levels=noises, faults=faults, complete=not faults)
    if faults:
        return dict(out, statement='withheld: ' + faults[0], on_fixed_settings=None, on_tuned_settings=None,
                    first_level_where_alone_fails=None)
    fixed, tuned = expectation(noises, levels, 'against_fixed'), expectation(noises, levels, 'against_tuned')
    return dict(out, statement=fixed['whole'], on_fixed_settings=fixed, on_tuned_settings=tuned,
                first_level_where_alone_fails=next((n for n in noises if levels[n]['alone_fails']), None),
                tuned_comparison_changes=dict(part_a=tuned['part_a']['outcome'] != fixed['part_a']['outcome'],
                                              part_b=tuned['part_b']['outcome'] != fixed['part_b']['outcome']))


def state(summary):
    """What is missing or faulty in one level's records, from its summary."""
    if summary is None:
        return dict(draws=[], missing='no summary', errors=[], stale_no_start=[], unusable=[])
    rows = summary['draws']
    return dict(draws=[r['draw'] for r in rows],
                missing=[f"draw {r['draw']} {name}" for r in rows for name in r['missing']],
                errors=[f"draw {r['draw']} {name}" for r in rows for name in r['errors']],
                stale_no_start=[f"draw {r['draw']} {name}" for r in rows for name in r['stale_no_start']],
                unusable=summary['verdict']['flags'])


def show(value, digits=4):
    return 'none' if value is None else f'{value:.{digits}f}'


def print_tables(summaries, statement):
    noises = sorted(summaries)
    print('### State of each level\n')
    print('| Noise | Draws summarised | Missing records | Code errors | Tables never run after a repaired start | Rows without a usable result |')
    print('|---|---|---|---|---|---|')
    for n in noises:
        s = state(summaries[n])
        print(f"| {n:.0%} | {s['draws']} | {s['missing'] or 'none'} | {s['errors'] or 'none'} | {s['stale_no_start'] or 'none'} | "
              f"{s['unusable'] or 'none'} |")
    have = [n for n in noises if summaries[n] is not None]
    print('\n### Six-draw mean boundary error at each level (rows at settings chosen without the truth)\n')
    print('| Noise | Normal processing | Each frame alone | Frame after frame | Change penalty | Legendre table (terms by draw) | '
          'Cosine table | Legendre, best count with the truth |')
    print('|---|---|---|---|---|---|---|---|')
    for n in have:
        v, rows = summaries[n]['verdict'], summaries[n]['draws']
        def cell(read):
            return show(read['mean']) if read['complete'] else f"{show(read['partial_mean'])} ({read['usable_draws']} draws)"
        terms = [r['table_leg']['chosen'] for r in rows]
        print(f"| {n:.0%} | {cell(v['static'])} | " + ' | '.join(cell(v['fixed'][m]) for m in ('alone', 'sweep', 'penalty'))
              + f" | {cell(v['table_leg'])} {terms} | {cell(v['table_cos'])} | {cell(v['table_leg_best_count_with_the_truth'])} |")
    for key, title in (('against_fixed', 'the best fixed row (the E2 reading)'), ('against_tuned', 'the best truth-tuned row (beside)')):
        print(f'\n### The Legendre table against {title}\n')
        print('| Noise | Outcome | Best row | Its mean | Table mean | Difference | Ratio | Difference without the sampling floor | '
              'Table lower in (alone, sweep, penalty) | Each frame alone fails |')
        print('|---|---|---|---|---|---|---|---|---|---|')
        for n in have:
            v = summaries[n]['verdict']
            c = v[key]
            if c is None:
                print(f"| {n:.0%} | withheld: {v['withheld']} | | | | | | | | |")
            elif c['outcome'] == 'unclear':
                print(f"| {n:.0%} | unclear: usable draws {c['usable_draws_of_incomplete_rows']} of {c['of']} | | | | | | | | {v['alone_fails']} |")
            else:
                print(f"| {n:.0%} | {c['outcome']} | {c['best_row']} | {show(c['best_row_mean'])} | {show(c['table_mean'])} | "
                      f"{c['difference']:+.4f} | {c['ratio']:.2f} | {c['without_floor']['difference']:+.4f} | "
                      f"{', '.join(str(c['table_lower_in'][m]) for m in ('alone', 'sweep', 'penalty'))} of {len(v['draws'])} | {v['alone_fails']} |")
    print('\nahead of every fixed and tuned row in every draw: '
          + ', '.join(f"{n:.0%}: {summaries[n]['verdict']['ahead_in_every_draw']}" for n in have))
    print('\n### The expectation across the levels\n')
    print('```json\n' + json.dumps(statement, indent=1) + '\n```')


def main():
    from . import placeholders
    from . import run_setting as R
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', default='A')
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--noise', type=float, nargs='+', default=list(LEVELS))
    arguments = parser.parse_args()
    placeholders.refuse(arguments.run_date)
    summaries = {}
    for noise in arguments.noise:
        path = R.folder(arguments.run_date, arguments.setting, noise)/'summary.json'
        summaries[noise] = json.loads(path.read_text()) if path.exists() else None
    statement = sweep_statement({n: None if s is None else s['verdict'] for n, s in summaries.items()})
    target = R.folder(arguments.run_date, arguments.setting, 0.0).parent/'noise_sweep.json'
    target.write_text(json.dumps(dict(setting=arguments.setting, run_date=arguments.run_date,
                                      state={f'{n:g}': state(s) for n, s in summaries.items()}, statement=statement), indent=1))
    print_tables(summaries, statement)
    print(f'\nwrote {target.relative_to(R.ROOT)}')


if __name__ == '__main__':
    main()
