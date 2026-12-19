"""Reviewer recount of the results of plan 02 from the raw records. No fit, no solver.

Independent of ``check_truth_band_starts.summarize``: re-reads every record, rescores the start
and end curves against the truth with ``area_score``, re-derives each ending from the outcome and
the entered stages, and applies the reading rules of plan.md at b74d6f893 as written there.

    PYTHONPATH=solvers:. python docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/review_results_recount_reviewer_claude.py
"""
import json
from datetime import datetime
from pathlib import Path

from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign
from experiments.comparison.check_stage_stops import curve_region
from experiments.comparison.compare_clean_schedules import area_score

RUN = Path('results/bem/truth_band_starts/2026-12-19')
THROW = Path('results/bem/truth_band_starts/2026-12-19_throwaway')
SAVED = Path('results/bem/stage_scheduling/2026-11-19/clean_tg002')
SCENES = ('kite', 'peanut', 'star', 'asymmetric', 'c_shape', 'hook', 'cross', 'cog', 'aphex_twin')
ARMS = ('disc', 'band1', 'band3', 'band4', 'band8', 'truth')
LAST = 'full_6_M37'
LINE = .05


def ending(r):
    """plan.md:116-118 as written."""
    entered = LAST in r['entered_stages'] or any(s['stage'] == LAST for s in r['stages'])
    if r['outcome'] in ('COMPLETED_SCHEDULE', 'NOISE_DISCREPANCY_REACHED') or entered:
        return 'finished'
    if r['outcome'] in ('TRIAL_WALL_LIMIT', 'TRIAL_SOLVE_CAP', 'WORK_LIMIT'):
        return 'not finished'
    if r['outcome'] == 'NUMERICAL_FAILURE':
        return 'failed'
    return 'unclassified:'+r['outcome']


def reading(start, how, end):
    """plan.md:123-125."""
    if how == 'not finished':
        return 'not finished'
    if how == 'failed':
        return 'misses'
    if end > LINE:
        return 'misses'
    return 'recovers' if start > LINE else 'holds'


def main():
    records, hashes, commits, seconds, starts_utc = {}, set(), set(), [], []
    entry_gaps, first_stores = [], set()
    for scene in SCENES:
        truth = curve_region(curve_from(read(campaign.ROOT/campaign.row(f'{scene}__c13.3')['truth'])))
        for arm in ARMS:
            path = RUN/f'{scene}__c13.3__{arm}.json'
            if not path.exists():
                continue
            r = read(path)
            hashes.add(r['driver_sha256'])
            commits.add(r['commit'])
            starts_utc.append(r['started_utc'])
            if r.get('kind') in ('pointer', 'no_valid_start'):
                records[scene, arm] = dict(kind=r['kind'], target=r.get('target'), gap=r.get('largest_coefficient_difference'),
                                           tolerance=r.get('tolerance'), reason=r.get('reason'))
                continue
            start = area_score(r['start']['curve'], truth)
            end = area_score(r['final_curve'], truth)
            how = ending(r)
            e = r['entry_check']
            entry_gaps += [e['configuration_difference'], e['accepted_state_0_difference']]
            first_stores.add((r['entry'], e['first_stage'], e['stored_band'], e['accepted_state_0_stage']))
            seconds.append(r['seconds'])
            records[scene, arm] = dict(kind='fit', start=start, end=end, how=how, outcome=r['outcome'],
                                       last=r['stages'][-1]['stage'], contrast=r['contrast'], seconds=r['seconds'],
                                       entry=r['entry'], is_truth=r['start'].get('is_truth', False),
                                       is_disc=r['start'].get('is_disc', False), detail=(r['detail'] or '')[:60],
                                       record_end=r['area_error'], record_start=r['start']['area_error'],
                                       record_ending=r['ending'], stages=[(s['stage'], s['area_error'], s['contrast'])
                                                                         for s in r['stages']],
                                       reading=reading(start, how, end))
    for (scene, arm), v in records.items():                 # pointers take their target's reading
        if v['kind'] == 'pointer':
            t = records[scene, v['target']]
            v.update({k: t[k] for k in ('start', 'end', 'how', 'reading', 'entry', 'is_truth', 'is_disc', 'outcome')})

    fits = [v for v in records.values() if v['kind'] == 'fit']
    print(f'records: {len(records)} slots, {len(fits)} fits, '
          f'{sum(v["kind"] == "pointer" for v in records.values())} pointers, '
          f'{sum(v["kind"] == "no_valid_start" for v in records.values())} no valid start')
    print('driver hashes:', len(hashes), '| commit values:', len(commits), sorted(c[:9] for c in commits))
    print('first and last start:', min(starts_utc), max(starts_utc))
    print(f'seconds: total {sum(seconds):.0f}, min {min(seconds):.1f}, max {max(seconds):.1f}, mean {sum(seconds)/len(seconds):.1f}')
    print('largest entry difference:', max(entry_gaps), '| entry stages:', sorted(first_stores))
    print('largest |record - rescored| end error: %.1e, start error: %.1e' % (
        max(abs(v['end']-v['record_end']) for v in fits), max(abs(v['start']-v['record_start']) for v in fits)))
    print('record ending differs from rule:', [(s, a) for (s, a), v in records.items()
                                              if v['kind'] == 'fit' and v['how'].replace(' ', '_') != v['record_ending']])
    print('pointer gaps over tolerance:', [(s, a, v['gap'], v['tolerance']) for (s, a), v in records.items()
                                          if v['kind'] == 'pointer'])
    endings = {}
    for v in fits:
        key = v['how'] + (' / '+v['outcome'] if v['how'] == 'finished' else '')
        endings[key] = endings.get(key, 0)+1
    print('endings:', endings)

    print('\nevery arm: start, end, ending, outcome, last stage, contrast, seconds, reading')
    for (scene, arm), v in records.items():
        if v['kind'] == 'no_valid_start':
            print(f'  {scene:11s} {arm:6s} no valid start: {v["reason"]}')
            continue
        tag = f' -> {v["target"]}' if v['kind'] == 'pointer' else ''
        if v['kind'] == 'fit':
            print(f'  {scene:11s} {arm:6s} {v["start"]:8.4%} {v["end"]:9.4%} {v["how"]:13s} {v["outcome"]:19s} '
                  f'{v["last"]:12s} {v["contrast"]:7.3f} {v["seconds"]:6.1f}  {v["reading"]}')
        else:
            print(f'  {scene:11s} {arm:6s} pointer{tag}: {v["reading"]}')

    print('\nquestion 1 (truth starts):')
    q1 = [(s, a, records[s, a]['reading'], records[s, a]['end'], records[s, a]['contrast'])
          for (s, a), v in records.items() if v['kind'] == 'fit' and v['is_truth']]
    print(f'  {len(q1)} fits; readings {sorted({x[2] for x in q1})}; largest end {max(x[3] for x in q1):.2e}; '
          f'contrast {min(x[4] for x in q1):.4f} to {max(x[4] for x in q1):.4f}')

    print('\ncases:')
    opened = closed = disc_ok = 0
    for scene in SCENES:
        arms = {a: v for (s, a), v in records.items() if s == scene}
        above = {a: v for a, v in arms.items() if v['kind'] != 'no_valid_start' and v['start'] > LINE}
        outline = [a for a in ('band3', 'band4') if a in above and not above[a]['is_disc']]
        opens = any(above[a]['reading'] == 'recovers' for a in outline)
        closes = (scene != 'kite' and bool(above) and not any(v['reading'] == 'recovers' for v in above.values())
                  and not any(v['reading'] == 'not finished' for v in above.values()))
        disc_ok += arms['disc']['reading'] == 'recovers'
        opened += opens
        closed += closes
        # question 2: unchanged default, start above 5%, turned discs read with the disc, pointers once
        order = sorted((a for a, v in above.items() if v['entry'] == 'default' and v['kind'] == 'fit'
                        and not (a != 'disc' and v['is_disc'])), key=lambda a: above[a]['start'])
        used = [a for a in order if above[a]['reading'] in ('recovers', 'misses')]
        skipped = [a for a in order if a not in used]
        x, ok, ordered = None, True, True
        for a in used:
            good = above[a]['reading'] == 'recovers'
            if good and ok:
                x = above[a]['start']
            if good and not ok:
                ordered = False
            ok = ok and good
        misses = [above[a]['start'] for a in used if above[a]['reading'] == 'misses']
        y = min(misses) if misses else None
        q2 = 'not ordered' if not ordered else (
            f'recovers from {"none" if x is None else format(x, ".1%")}, ' + ('no miss' if y is None else f'misses from {y:.1%}'))
        print(f'  {scene:11s} outline {[(a, above[a]["reading"]) for a in outline]} opens={opens} closes={closes} '
              f'| Q2 {q2}; skipped {skipped}')
    print(f'\ndisc recovers on {disc_ok}; outline recovers on {opened} (open needs 5); '
          f'count towards closing {closed} (close needs 5)')
    print('verdict:', 'open' if opened >= 5 else 'closed' if closed >= 5 else 'mixed')

    print('\nwall or failure after entering full_6_M37: area error over the last stages')
    for (scene, arm), v in records.items():
        if v['kind'] == 'fit' and v['how'] == 'finished' and v['outcome'] != 'COMPLETED_SCHEDULE':
            tail = [(st.replace('full_', ''), round(100*e, 2)) for st, e, c in v['stages'] if st.startswith('full_')]
            print(f'  {scene} {arm} {v["outcome"]}: {tail}')

    print('\nstage paths quoted in results.md')
    for scene, arm in (('asymmetric', 'band4'), ('cog', 'band8'), ('peanut', 'disc'), ('c_shape', 'band3'),
                       ('cross', 'band3'), ('star', 'band4'), ('hook', 'band3'), ('asymmetric', 'band8')):
        v = records[scene, arm]
        print(f'  {scene} {arm}:', [(st.replace('_real', ''), round(100*e, 1), round(c, 1)) for st, e, c in v['stages']])

    print('\nexact discs against the disc starts of 19 November')
    for scene in ('kite', 'star', 'cross', 'cog'):
        old = read(SAVED/'localized_real_warmup'/f'{scene}__c13.3.json')
        new = records[scene, 'disc']
        print(f'  {scene}: now {new["end"]:.4%} ({new["outcome"]}), then {old["area_error"]:.4%} ({old["outcome"]}); '
              f'start radius then {old["start"]["radius_mm"]:.2f} mm, contrast {old["start"]["contrast"]:.3f}')

    print('\nbase check: cross from the centred start against the saved fit')
    new, old = read(THROW/'cross__c13.3__centred.json'), read(SAVED/'warmup'/'cross__c13.3.json')
    rows = list(zip(new['stages'], old['stages']))
    print('  stages', len(new['stages']), len(old['stages']), '| outcome', new['outcome'], old['outcome'],
          '| area %.6f %.6f' % (new['area_error'], old['area_error']))
    print('  same accepted steps:', all(a['accepted_steps'] == b['accepted_steps'] for a, b in rows),
          '| largest relative loss gap: %.1e' % max(abs(a['final_loss']-b['final_loss'])/abs(b['final_loss']) for a, b in rows))
    print('  base check as recorded:', json.dumps({k: new.get('base_check', {}).get(k) for k in ('passed', 'same_stages', 'same_outcome', 'area_error_difference')}))
    for name in sorted(p.name for p in THROW.glob('circle*.json')):
        t = read(THROW/name)
        print(f'  throwaway {name}: {t["outcome"]} {t["area_error"]:.4%}')


if __name__ == '__main__':
    main()
