"""E3, setting C: the case that turns against the case that does not, from the saved records. No solve, no fit.

Plan 04, rules 1 to 8, for the rows that ran under the user's time limit of 21 December 2026: row 1
(normal processing), the fixed change penalty (the table's start) and row 5 (the two-cycle table, its
term count chosen by the misfit rule). Rows 2 and 3, the tuning grids and the cosine table were cut.

Three ways to split the boundary (rule 5), all with ``scoring.two_sided_sides``:

- matched (judged): at each time, the direction from the body to the middle of the antennas in the case
  that does not turn, in the body's own frame; the same direction for both cases;
- now: each case's own direction to the middle of the antennas at that time, in the body's own frame;
- halves: straight up in the body's own frame, as the records hold them (``facing`` and ``far`` there).

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.compare_turns --run-date 2026-12-21
"""
import argparse
import json

import numpy as np

from . import methods as M
from . import placeholders
from . import run_judged as J
from . import run_setting as R
from . import scene as S
from . import scoring

CASES = (('C_turns0', 'does not turn'), ('C_turns1', 'turns once'))
NOISE = 0.05
SIX_DRAWS = [0, 1, 2, 3, 4, 5]
RIGID_BAND = (0.07, 0.11)                      # rule 2: "about 0.09"
TABLE_TOY, TABLE_EXPECTED = 0.016, 0.03        # rule 3
BENEFIT, HARM, SMALL = 1.5, 2/3, (0.8, 1.25)   # rule 6
ROWS = (('static', 'Row 1, normal processing'), ('penalty', 'Fixed change penalty (the start)'),
        ('table', 'Row 5, two-cycle table'))


def directions(case):
    """Per frame, in the body's own frame: the matched direction and this case's own direction to the antennas."""
    still, own = S.SETTINGS['C_turns0']().frames, S.SETTINGS[case]().frames
    def middle(frame):
        points = np.concatenate((frame.sources, frame.receivers))@np.array([1, 1j])
        return points.mean()
    matched = [middle(frame) - frame.offset for frame in still]                 # the still case has angle 0
    now = [(middle(frame) - frame.offset)*np.exp(-1j*frame.angle) for frame in own]
    return matched, now


def read_case(run_date, case, draws):
    """Records of the judged tasks, the chosen table and the faults of one case."""
    placeholders.refuse(run_date)
    names, after = J.judged_names(case, NOISE)
    start = f'penalty_mu{M.MU_START:g}'
    out = dict(draws={}, missing=[], errors=[], stale_no_start=[], not_usable=[], not_run_by_the_rule=[])
    for draw in draws:
        base = R.folder(run_date, case, NOISE)/f'draw_{draw}'
        records = {name: json.loads((base/f'{name}.json').read_text()) if (base/f'{name}.json').exists() else None
                   for name in names}
        fits = [n for n in J.TWO_CYCLE_TERMS if R.usable(records[f'table_four_nt{n}'])
                and records[f'table_four_nt{n}']['misfit'] <= M.MISFIT_LIMIT]
        spared = [f'table_four_nt{n}' for n in J.TWO_CYCLE_TERMS if fits and n > fits[0] and records[f'table_four_nt{n}'] is None]
        out['not_run_by_the_rule'] += [f'draw {draw} {name}' for name in spared]
        out['missing'] += [f'draw {draw} {name}' for name, record in records.items() if record is None and name not in spared]
        out['errors'] += [f'draw {draw} {name}' for name, record in records.items()
                          if record is not None and record['status'] == 'error']
        out['stale_no_start'] += [f'draw {draw} {name}' for name in after if records[name] is not None
                                  and records[name]['status'] == 'no_start' and R.usable(records[start])]
        choice = R.table_choice(records, 'four', J.TWO_CYCLE_TERMS)
        chosen = None if choice['chosen'] is None else records[f"table_four_nt{choice['chosen']}"]
        rows = dict(static=records['static'], penalty=records[start], table=chosen)
        out['not_usable'] += [f'draw {draw} {key}' for key, record in rows.items() if not R.usable(record)]
        for tried in choice['tried']:
            if f"table_four_nt{tried['time_terms']}" in spared:
                tried['status'] = 'not run, a lower count reached the limit'
        out['draws'][draw] = dict(records=records, choice=choice,
                                  rows={key: record if R.usable(record) else None for key, record in rows.items()})
    return out


def sides(case, record):
    """Per frame: facing and far error for the three splits, and the frames with an empty side."""
    setting = S.SETTINGS[case]()
    matched, now = directions(case)
    X, out = np.array(record['X']), {}
    for name, toward in (('matched', matched), ('now', now)):
        got = [scoring.two_sided_sides(X[f], setting.truth(frame).values(2048), toward[f])
               for f, frame in enumerate(setting.frames)]
        out[name] = dict(facing=[g[0] for g in got], far=[g[1] for g in got],
                         empty=[f'frame {f} ({", ".join(g[2])})' for f, g in enumerate(got) if g[2]])
    out['halves'] = dict(facing=record['facing'], far=record['far'],
                         empty=[f'frame {f} ({", ".join(e)})' for f, e in enumerate(record['empty_sides']) if e])
    return out


def six(values):
    """Mean, lowest and highest of one score per draw; no mean unless every draw has a finite score."""
    finite = [v for v in values if v is not None and np.isfinite(v)]
    complete = bool(values) and len(finite) == len(values)
    return dict(by_draw=values, usable_draws=len(finite), complete=complete,
                mean=float(np.mean(finite)) if complete else None,
                lowest=min(finite, default=None), highest=max(finite, default=None))


def case_summary(run_date, case, draws):
    got = read_case(run_date, case, draws)
    faults = ([f'no record of {name}' for name in got['missing']] + [f'code error in {name}' for name in got['errors']]
              + [f'{name} never ran after its start was repaired' for name in got['stale_no_start']])
    if sorted(draws) != SIX_DRAWS:
        faults.append('the draws are not 0 to 5, each once')
    rows = {}
    for key, _ in ROWS:
        records = [got['draws'][draw]['rows'][key] for draw in draws]
        split = [None if record is None else sides(case, record) for record in records]
        def per_draw(pick):
            return [None if record is None else float(pick(record)) for record in records]
        rows[key] = dict(
            error=six(per_draw(lambda r: r['mean_error'])),
            error_without_floor=six(per_draw(lambda r: np.mean(r['error_without_floor']))),
            misfit=six(per_draw(lambda r: r['misfit'])),
            by_frame=[None if record is None else record['error'] for record in records],
            solves=[None if record is None else record['counts']['solves'] for record in records],
            refused=[None if record is None else sum(record['counts']['refused'].values()) for record in records],
            seconds=[None if record is None else record['seconds'] for record in records],
            sides={name: {side: dict(six([None if s is None else float(np.mean(s[name][side])) for s in split]),
                                     frames_not_finite=[None if s is None else int(np.sum(~np.isfinite(s[name][side])))
                                                        for s in split],
                                     by_frame=[None if s is None else s[name][side] for s in split])
                          for side in ('facing', 'far')} for name in ('matched', 'now', 'halves')},
            empty_sides={name: [None if s is None else s[name]['empty'] for s in split] for name in ('matched', 'now', 'halves')})
    table = dict(chosen=[got['draws'][draw]['choice']['chosen'] for draw in draws],
                 fallback=[got['draws'][draw]['choice']['fallback'] for draw in draws],
                 tried=[got['draws'][draw]['choice']['tried'] for draw in draws],
                 start_error=six([None if got['draws'][draw]['rows']['table'] is None
                                  else float(np.mean(got['draws'][draw]['rows']['table']['start_error'])) for draw in draws]))
    rigid, joint = rows['static']['error'], rows['table']['error']
    summary = dict(case=case, noise=NOISE, draws=list(draws), faults=faults, not_usable=got['not_usable'],
                   tables_not_run_by_the_rule=got['not_run_by_the_rule'], rows=rows, table=table,
                   withheld=faults[0] if faults else None)
    if faults:
        summary.update(rule_2=None, rule_3=None, rule_4=None)
        return summary
    summary['rule_2'] = (dict(outcome='unclear', usable_draws=rigid['usable_draws']) if not rigid['complete'] else
                         dict(mean=rigid['mean'], about_0_09=bool(RIGID_BAND[0] <= rigid['mean'] <= RIGID_BAND[1]), band=RIGID_BAND))
    summary['rule_3'] = (dict(outcome='unclear', usable_draws=joint['usable_draws']) if not joint['complete'] else
                         dict(mean=joint['mean'],
                              outcome=("at or better than the toy's level" if joint['mean'] <= TABLE_TOY else
                                       'within the expectation' if joint['mean'] <= TABLE_EXPECTED else 'above the expectation')))
    def against(key):
        other = rows[key]['error']
        if not (other['complete'] and joint['complete']):
            return dict(outcome='unclear', usable_draws={key: other['usable_draws'], 'table': joint['usable_draws']})
        return dict(its_mean=other['mean'], table_mean=joint['mean'], difference=joint['mean']-other['mean'],
                    ratio=joint['mean']/other['mean'],
                    table_lower_in=int(sum(t < o for t, o in zip(joint['by_draw'], other['by_draw']))))
    summary['rule_4'] = dict(against_row_1=against('static'), against_the_fixed_change_penalty=against('penalty'),
                             note='rows 2 and 3 and the tuned rows were cut, so the comparison of plan 03 is not formed')
    return summary


def far_side(still, turning, key, split='matched', side='far'):
    """Rule 6 for one row, split and side: the case that does not turn over the case that turns, paired by draw."""
    a, b = still['rows'][key]['sides'][split][side], turning['rows'][key]['sides'][split][side]
    finite = all(count == 0 for value in (a, b) for count in value['frames_not_finite'] if count is not None)
    ready = (not still['faults'] and not turning['faults'] and a['complete'] and b['complete'] and finite
             and still['draws'] == turning['draws'] == SIX_DRAWS)
    out = dict(still=a['by_draw'], turning=b['by_draw'], still_mean=a['mean'], turning_mean=b['mean'],
               frames_not_finite=dict(still=a['frames_not_finite'], turning=b['frames_not_finite']))
    if not ready:
        return dict(out, outcome='unclear', reason='a case is withheld, a draw has no score, or a frame is not finite on this side')
    differences = [s - t for s, t in zip(a['by_draw'], b['by_draw'])]
    better, ratio = int(sum(d > 0 for d in differences)), a['mean']/b['mean']
    outcome = ('a clear benefit of turning' if ratio >= BENEFIT and better == len(differences) else
               'clear harm' if ratio <= HARM and better == 0 else
               'a small mean change' if SMALL[0] <= ratio <= SMALL[1] else 'unclear')
    return dict(out, ratio=ratio, paired_differences=differences, turning_better_in=better, of=len(differences), outcome=outcome,
                lowest_still_above_highest_turning=bool(min(a['by_draw']) > max(b['by_draw'])))


def compare(run_date, draws=SIX_DRAWS):
    placeholders.refuse(run_date)
    cases = {case: case_summary(run_date, case, draws) for case, _ in CASES}
    still, turning = cases['C_turns0'], cases['C_turns1']
    rule_6 = {key: {split: {side: far_side(still, turning, key, split, side) for side in ('far', 'facing')}
                    for split in ('matched', 'now', 'halves')} for key, _ in ROWS}
    judged = rule_6['table']['matched']['far']
    holds = None
    if not still['faults'] and not turning['faults'] and judged['outcome'] != 'unclear':
        parts = [c['rule_2'].get('about_0_09') for c in (still, turning)] + [
            c['rule_3'].get('outcome') in ("at or better than the toy's level", 'within the expectation') for c in (still, turning)]
        holds = bool(all(parts) and judged['outcome'] == 'a clear benefit of turning')
    return dict(run_date=run_date, noise=NOISE, launcher=J.LAUNCHER, cases=cases, rule_6=rule_6,
                rule_7=dict(expectation_as_a_whole_holds=holds,
                            note='needs rule 2 in both cases, rule 3 at most 0.03 in both, and a clear benefit under rule 6'))


def show(value, digits=4, sign=''):
    return 'none' if value is None else f'{value:{sign}.{digits}f}'


def print_tables(result):
    cases = result['cases']
    for case, words in CASES:
        c = cases[case]
        print(f"\n### Case {case}: the body {words}\n")
        print(f"faults: {c['faults'] or 'none'}; rows without a usable result: {c['not_usable'] or 'none'}")
        print(f"tables not run because a lower term count reached the misfit limit: {c['tables_not_run_by_the_rule'] or 'none'}\n")
        print('| Row | ' + ' | '.join(f'draw {n}' for n in c['draws']) + ' | Mean | Lowest | Highest | Without the floor | Misfit/noise '
              '| Wall seconds | Solves |')
        print('|---|' + '---|'*(len(c['draws'])+7))

        def mean(values):
            return 'none' if any(v is None for v in values) else f'{np.mean(values):.0f}'

        for key, label in ROWS:
            e = c['rows'][key]['error']
            beside = f" (its start beside: {mean(c['rows']['penalty']['seconds'])})" if key == 'table' else ''
            print(f'| {label} | ' + ' | '.join(show(v) for v in e['by_draw']) + f" | {show(e['mean'])} | {show(e['lowest'])} | "
                  f"{show(e['highest'])} | {show(c['rows'][key]['error_without_floor']['mean'])} | "
                  f"{show(c['rows'][key]['misfit']['mean'], 2)} | {mean(c['rows'][key]['seconds'])}{beside} | "
                  f"{mean(c['rows'][key]['solves'])} |")
        tried = c['table']['tried']
        print(f"\nwall seconds of every table count run, by draw: {[round(sum(t['seconds'] or 0 for t in one)) for one in tried]}; "
              f"counts run by draw: {[sum(t['seconds'] is not None for t in one) for one in tried]}")
        print(f"\ntwo-cycle table, terms chosen by draw: {c['table']['chosen']}; by the lowest misfit (flagged): {c['table']['fallback']}")
        print('every count tried (misfit/noise, error): ' + '; '.join(
            f"draw {n}: " + ', '.join(f"{t['time_terms']}: " + (t['status'] if t['misfit'] is None else f"{t['misfit']:.2f}, {t['mean_error']:.4f}")
                                      for t in tried) for n, tried in zip(c['draws'], c['table']['tried'])))
        print(f"projected start of the chosen table, mean error: {show(c['table']['start_error']['mean'])}")
        print(f"rule 2 (row 1 about 0.09, from {RIGID_BAND[0]} to {RIGID_BAND[1]}): {c['rule_2']}")
        print(f"rule 3 (row 5 at most {TABLE_TOY} the toy's level, at most {TABLE_EXPECTED} expected): {c['rule_3']}")
        print(f"rule 4 (reported, no rule): {json.dumps(c['rule_4'])}")
        for key, label in ROWS:
            row = c['rows'][key]
            print(f"{label}: solves {row['solves']}, refused evaluations {row['refused']}, seconds "
                  f"{[None if s is None else round(s) for s in row['seconds']]}")
    print('\n### Rule 6: the case that does not turn over the case that turns (six-draw means; paired by draw)\n')
    print('| Row | Split | Side | Does not turn | Turns | Ratio | Turning better in | Outcome |')
    print('|---|---|---|---|---|---|---|---|')
    for key, label in ROWS:
        for split in ('matched', 'now', 'halves'):
            for side in ('far', 'facing'):
                got = result['rule_6'][key][split][side]
                judged = ' **(judged)**' if (key, split, side) == ('table', 'matched', 'far') else ''
                count = 'none' if 'turning_better_in' not in got else f"{got['turning_better_in']} of {got['of']}"
                print(f"| {label} | {split} | {side}{judged} | {show(got['still_mean'])} | {show(got['turning_mean'])} | "
                      f"{show(got.get('ratio'), 2)} | {count} | {got['outcome']} |")
    judged = result['rule_6']['table']['matched']['far']
    print(f"\njudged (row 5, matched split, far side): {json.dumps({k: v for k, v in judged.items()})}")
    print(f"rule 7: {result['rule_7']}")
    for case, _ in CASES:
        for key, label in ROWS:
            empty = cases[case]['rows'][key]['empty_sides']
            print(f"empty sides, {case}, {label}: " + '; '.join(f"{name}: {[e for e in empty[name] if e] or 'none'}" for name in empty))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--draws', type=int, nargs='+', default=SIX_DRAWS)
    parser.add_argument('--no-write', action='store_true')
    arguments = parser.parse_args()
    result = compare(arguments.run_date, arguments.draws)
    if not arguments.no_write:
        (R.T.OUT/arguments.run_date/'compare_turns.json').write_text(json.dumps(result, indent=1))
    print_tables(result)


if __name__ == '__main__':
    main()
