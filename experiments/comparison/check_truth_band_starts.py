"""Truth-band starts at contrast 13.3: how close must a start be? A diagnostic, never a benchmark result.

Plan and reading rules: docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/plan.md.

Every start is read from the truth: the true area, the true centroid and the true contrast 13.3, with
more or less of the true outline. The benchmark keeps its one centred start. Nothing under ``solvers/``
changes; the three entry stages are three calls of ``RealOnlyPolicy``:

  default   RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS)                                   arms disc, band1, band3, band4
  ladder    RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, warmup=False)                     arm band8
  full      RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, frequency_schedule='simultaneous')  arm truth

The first fit stage of each stores the outline at band 4, 8 and 192, so every start enters whole.

  --list                      the 46 arm slots in run order (41 fit, four point to an equal start, one has none)
  <case> --arm <arm>          one slot: a fit, a pointer or a "no valid start" record
  <case> --arm centred --throwaway   the base check: the default from the centred start against its saved fit
  --summary                   read a finished run by the plan's fixed rules
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import traceback

import numpy as np
from shapely.geometry import Polygon

from bem_inverse.continuation.geometry import FourierCurve, resize, values
from bem_inverse.io import curve_from, curve_record, digest, read, write
from bem_inverse.material import MaterialUnknown
from bem_inverse.problem import Problem
from bem_inverse.real_only_policy import RealOnlyPolicy
from bem_inverse.runner import fit
from experiments.benchmark import campaign
from experiments.comparison import bem
from experiments.comparison.check_stage_stops import BASE, curve_region
from experiments.comparison.compare_clean_default_contrasts import stage_row
from experiments.comparison.compare_clean_schedules import OUT as SAVED, area_score, stage_settings
from experiments.comparison.runs import RESULTS

SCENES = ('kite', 'peanut', 'star', 'asymmetric', 'c_shape', 'hook', 'cross', 'cog', 'aphex_twin')
CONTRAST = 13.3
ARMS = ('disc', 'band1', 'band3', 'band4', 'band8', 'truth')       # run order: a pointer's target comes first
ENTRY = dict(disc='default', band1='default', band3='default', band4='default', band8='ladder', truth='full',
             centred='default')
STORED = dict(default=4, ladder=8, full=192)                        # stored band of each entry's first fit stage
FIRST_STAGE = dict(default='warmup_real', ladder='ladder_1_real', full='full_1_M11')
LAST_FIXED = 'full_6_M37'
TOLERANCE = 1e-6          # same-start rule: largest coefficient difference over the equal-area radius
RECOVERY = .05
REFUSALS = ('initial state is not solver-ready', 'initial state leaves the geometry domain')
OUT = RESULTS / 'bem/truth_band_starts'
# The runner's own records are read for the entry check. These three repeat, step by step, what the
# fit record already holds stage by stage, and are megabytes a fit; state 0 is kept as entry_state.json.
PRUNED = ('accepted.json', 'checkpoint.json', 'unscored.json')


def policy(entry):
    if entry == 'default':
        return RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS)
    if entry == 'ladder':
        return RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, warmup=False)
    if entry == 'full':
        return RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, frequency_schedule='simultaneous')
    raise ValueError(f'Unknown entry {entry!r}')


# ---------------------------------------------------------------- starts, as check_starts.py builds them
def polygon(curve, count=4096):
    z = values(curve.coefficients, count)
    return Polygon(np.c_[z.real, z.imag])


def true_size_and_place(cut, truth):
    """Scale the cut about its area centroid to the true area, then move it to the true centroid."""
    p = polygon(cut)
    coefficients = cut.coefficients.copy()
    coefficients[cut.band] -= complex(p.centroid.x, p.centroid.y)
    coefficients *= np.sqrt(truth.area/p.area)
    coefficients[cut.band] += complex(truth.centroid.x, truth.centroid.y)
    return FourierCurve(coefficients)


def truth_curve(scene):
    return curve_from(read(campaign.ROOT / campaign.row(f'{scene}__c13.3')['truth']))


def starts(scene):
    """Every start of one case: arm -> curve, or None where the cut crosses itself."""
    curve = truth_curve(scene)
    truth = polygon(curve)
    radius = float(np.sqrt(truth.area/np.pi))
    out = {'disc': FourierCurve.circle(radius, complex(truth.centroid.x, truth.centroid.y)), 'truth': curve}
    for band in (1, 3, 4, 8):
        if band == 1 and scene != 'peanut':      # band 1 is an arm for peanut only
            continue
        if band >= curve.band:
            out[f'band{band}'] = curve
        else:
            cut = resize(curve, band)
            out[f'band{band}'] = true_size_and_place(cut, truth) if polygon(cut).is_valid else None
    return out, curve, truth, radius


def gap(a, b):
    """Largest coefficient difference of two curves after padding to the larger band."""
    band = max(a.band, b.band)
    return float(np.max(abs(resize(a, band).coefficients - resize(b, band).coefficients)))


def slots(scene):
    """The arms of one case in run order, each a fit, a pointer to an equal start, or no valid start."""
    found, curve, truth, radius = starts(scene)
    region = curve_region(curve)
    kept, out = [], []
    for arm in ARMS:
        if arm not in found:
            continue
        start, stored = found[arm], STORED[ENTRY[arm]]
        if start is None:
            out.append(dict(arm=arm, kind='no_valid_start', reason='the cut crosses itself'))
            continue
        if start.band > stored:
            raise ValueError(f'{scene} {arm}: start band {start.band} exceeds the stored band {stored}')
        twin = next((name for name, band, other in kept if band == stored and gap(other, start) <= TOLERANCE*radius), None)
        common = dict(arm=arm, entry=ENTRY[arm], start_band=start.band,
                      start_error=area_score(curve_record(start), region),
                      is_truth=gap(start, curve) <= TOLERANCE*radius,
                      is_disc=polygon(start).symmetric_difference(polygon(found['disc'])).area/truth.area < 1e-6)
        if twin is not None:
            target = next(s for s in kept if s[0] == twin)[2]
            out.append(dict(**common, kind='pointer', target=twin, largest_coefficient_difference=gap(target, start),
                            tolerance=TOLERANCE*radius))
            continue
        kept.append((arm, stored, start))
        out.append(dict(**common, kind='fit', start=start, radius=radius))
    return out


def all_slots():
    return [(f'{scene}__c13.3', slot) for scene in SCENES for slot in slots(scene)]


# ---------------------------------------------------------------- one fit
def revision():
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def first_fit(policy_, problem, physics):
    return next(op for op in policy_.operations(problem, physics) if op.kind == 'fit')


def one_fit(entry, start, real, contrast, folder):
    """The plan's fit call. Checks the entry stage first; the runner writes its records to ``folder``."""
    solver = bem.solver(BASE)
    if solver != 'modal_muller' or bem.GEOMETRY_UPDATE != 'slider':
        raise ValueError('The default method is modal_muller with slider')
    physics, forward = campaign._physics(solver, bem.EXECUTION)
    try:
        problem, policy_ = Problem(start, real, None, contrast), policy(entry)
        first = first_fit(policy_, problem, physics)
        if (first.label, first.stage.curve_modes) != (FIRST_STAGE[entry], STORED[entry]):
            raise ValueError(f'Entry {entry}: first fit stage is {first.label} storing band {first.stage.curve_modes}')
        if start.band > first.stage.curve_modes:
            raise ValueError(f'Start band {start.band} would be cropped to {first.stage.curve_modes}')
        result = fit(problem, solver=solver, execution=bem.EXECUTION, physics=physics, forward_solve=forward,
                     geometry_update=bem.GEOMETRY_UPDATE, policy=policy_, material=MaterialUnknown(), output=folder)
    finally:
        if hasattr(physics, 'close'):
            physics.close()
    return result, policy_


def entry_record(start, entry, folder):
    """Compare the start with the curve the runner recorded on entry, in both of its own records."""
    stored = STORED[entry]
    padded = resize(start, stored)

    def difference(record):
        found = curve_from(record)
        return gap(found, padded) if found.band == stored else None
    out = dict(start_band=start.band, stored_band=stored, first_stage=FIRST_STAGE[entry],
               configuration_difference=difference(read(folder / 'configuration.json')['initial']),
               accepted_state_0_difference=None, accepted_state_0_stage=None)
    if (folder / 'accepted.json').exists():
        state = read(folder / 'accepted.json')['states'][0]
        out.update(accepted_state_0_difference=difference(state['curve']), accepted_state_0_stage=state['stage'],
                   accepted_state_0_iteration=state['iteration'])
        write(folder / 'entry_state.json', state)
    return out


def ending(outcome, detail, stages, entered, is_truth):
    """How a fit ended, by the plan: finished, not_finished, failed or no_valid_start."""
    if outcome in ('COMPLETED_SCHEDULE', 'NOISE_DISCREPANCY_REACHED') or LAST_FIXED in entered:
        return 'finished'
    if outcome in ('TRIAL_WALL_LIMIT', 'TRIAL_SOLVE_CAP'):
        return 'not_finished'
    if outcome == 'NUMERICAL_FAILURE':
        refused = (len(stages) <= 1 and all(s['accepted_steps'] == 0 for s in stages)
                   and any(text in (detail or '') for text in REFUSALS))
        return 'no_valid_start' if refused and not is_truth else 'failed'
    return 'unclassified'


def run(case, slot, folder, contrast=CONTRAST, entry=None):
    scene = case.split('__')[0]
    row = campaign.row(case)
    entry = entry or slot['entry']
    real, damped = bem.observations(BASE, row, RESULTS)
    if damped is not None:
        raise ValueError('Real data only')
    truth = curve_region(curve_from(read(campaign.ROOT / row['truth'])))
    start = slot['start']
    result, policy_ = one_fit(entry, start, real, contrast, folder)
    entered = stage_settings(result['decisions'])
    stages = [dict(**stage_row(s, truth), curve=s['curve'], settings=entered[s['stage']]) for s in result['stages']]
    record = dict(scene=scene, entry=entry, policy=dict(name=policy_.name, version=policy_.version,
                  frequency_schedule=policy_.frequency_schedule, warmup=policy_.warmup, fit_seconds=policy_.fit_seconds,
                  fit_units=policy_.fit_units),
                  start=dict(curve=curve_record(start), band=start.band, contrast=contrast,
                             area_error=area_score(curve_record(start), truth),
                             **{k: slot[k] for k in ('is_truth', 'is_disc') if k in slot}),
                  entry_check=entry_record(start, entry, folder),
                  real_data_sha256=digest(campaign.ROOT / row['data']), truth_sha256=digest(campaign.ROOT / row['truth']),
                  frequencies_hz=[o.frequency_hz for o in real], geometry_update=bem.GEOMETRY_UPDATE,
                  solver=bem.solver(BASE), localization='none', execution=result['physics']['execution'],
                  devices=result['physics']['devices'], material=result['material'],
                  work_limit=policy_.fit_units, seconds_limit=policy_.fit_seconds,
                  work_units=result['fit_and_localization_units'], seconds=result['fit_and_localization_seconds'],
                  outcome=result['outcome'], detail=result['detail'], entered_stages=list(entered),
                  entered_last_fixed_stage=LAST_FIXED in entered,
                  ending=ending(result['outcome'], result['detail'], result['stages'], entered, slot.get('is_truth', False)),
                  area_error=area_score(result['final_curve'], truth), contrast=result['final_contrast'],
                  final_curve=result['final_curve'], stages=stages)
    kept = sorted(p.name for p in folder.iterdir() if p.name not in PRUNED)
    record['runner_records'] = dict(kept=kept, pruned={name: (folder / name).stat().st_size
                                                       for name in PRUNED if (folder / name).exists()})
    for name in PRUNED:
        (folder / name).unlink(missing_ok=True)
    return record


def base_check(case, record):
    """The default from the centred start must repeat its saved fit of 19 November."""
    saved = read(SAVED / 'warmup' / f'{case}.json')
    labels = [s['stage'].replace('warmup_025_real', 'warmup_real') for s in saved['stages']]
    found = [s['stage'] for s in record['stages']]
    rows = [dict(stage=new['stage'], saved_stage=old['stage'], accepted_steps=new['accepted_steps'],
                 saved_accepted_steps=old['accepted_steps'], final_loss=new['final_loss'], saved_final_loss=old['final_loss'],
                 area_error=new['area_error'], saved_area_error=old['area_error'], contrast=new['contrast'],
                 saved_contrast=old['contrast']) for new, old in zip(record['stages'], saved['stages'])]
    return dict(saved=str((SAVED / 'warmup' / f'{case}.json').relative_to(campaign.ROOT)),
                saved_sha256=digest(SAVED / 'warmup' / f'{case}.json'), same_stages=labels == found,
                same_outcome=saved['outcome'] == record['outcome'], area_error=record['area_error'],
                saved_area_error=saved['area_error'], area_error_difference=record['area_error']-saved['area_error'],
                passed=bool(labels == found and saved['outcome'] == record['outcome']
                            and abs(record['area_error']-saved['area_error']) <= 1e-4), stages=rows)


# ---------------------------------------------------------------- the fixed reading rules
def reading(start_error, how, end_error):
    """What one arm shows: recovers, holds, misses, 'not finished' or 'no valid start'."""
    if how == 'no_valid_start':
        return 'no valid start'
    if how == 'not_finished':
        return 'not finished'
    if how == 'failed':
        return 'misses'
    if how != 'finished':
        return 'unclassified'
    if end_error > RECOVERY:
        return 'misses'
    return 'recovers' if start_error > RECOVERY else 'holds'


def read_case(scene, arms):
    """One case by the plan's rules. ``arms``: arm -> dict(start_error, entry, is_truth, is_disc, reading)."""
    out = dict(scene=scene)
    truth = {a: v for a, v in arms.items() if v.get('is_truth')}
    out['question_1'] = {a: v['reading'] for a, v in truth.items() if a in ('truth', 'band8', 'band3')}
    discs = [a for a in ('band3', 'band4') if a in arms and arms[a].get('is_disc')]     # the disc, turned
    turned = [a for a in discs if not arms[a].get('pointer')]
    out['disc'] = arms['disc']['reading']
    out['turned_disc'] = {a: arms[a]['reading'] for a in turned}
    out['parameter_origin_matters'] = any((arms[a]['reading'] == 'recovers') != (arms['disc']['reading'] == 'recovers')
                                          for a in turned)
    above = {a: v for a, v in arms.items() if v['start_error'] is not None and v['start_error'] > RECOVERY}
    outline = [a for a in ('band3', 'band4') if a in above and not above[a].get('is_disc')]
    out['outline_starts'] = {a: arms[a]['reading'] for a in outline}
    out['outline_start_recovers'] = any(arms[a]['reading'] == 'recovers' for a in outline)
    # Question 2: the unchanged default only, turned discs read with the disc, closest start first.
    order = sorted((a for a in above if arms[a]['entry'] == 'default' and a not in discs and not arms[a].get('pointer')),
                   key=lambda a: arms[a]['start_error'])
    skipped = [a for a in order if arms[a]['reading'] in ('no valid start', 'not finished', 'unclassified')]
    used = [a for a in order if a not in skipped]
    recovers_from, ordered, closer_all_well = None, True, True
    for arm in used:
        well = arms[arm]['reading'] == 'recovers'
        if well and closer_all_well:
            recovers_from = arms[arm]['start_error']
        if well and not closer_all_well:
            ordered = False
        closer_all_well = closer_all_well and well
    misses = [arms[a]['start_error'] for a in used if arms[a]['reading'] == 'misses']
    out['question_2'] = dict(order=order, skipped=skipped, recovers_from=recovers_from if ordered else None,
                             misses_from=min(misses) if misses else None, ordered=ordered)
    # Closing: no start above 5% recovers in any arm, and none of those fits is "not finished".
    out['counts_towards_closing'] = (scene != 'kite' and bool(above)
                                     and not any(v['reading'] == 'recovers' for v in above.values())
                                     and not any(v['reading'] in ('not finished', 'unclassified') for v in above.values()))
    return out


def verdict(cases):
    disc = sum(c['disc'] == 'recovers' for c in cases)
    opened = sum(c['outline_start_recovers'] for c in cases)
    closed = sum(c['counts_towards_closing'] for c in cases)
    line = 'open' if opened >= 5 else 'closed' if closed >= 5 else 'mixed'
    return dict(a_right_disc_is_enough_on=disc, outline_start_recovers_on=opened, counts_towards_closing=closed,
                ideas_3_and_4=line)


def summarize(folder):
    rows, cases = [], []
    for scene in SCENES:
        arms = {}
        for slot in slots(scene):
            arm, case = slot['arm'], f'{scene}__c13.3'
            path = folder / f'{case}__{arm}.json'
            saved = read(path) if path.exists() else None
            row = dict(case=case, arm=arm, kind=slot['kind'], entry=slot.get('entry'),
                       start_error=slot.get('start_error'), is_truth=slot.get('is_truth', False),
                       is_disc=slot.get('is_disc', False))
            if slot['kind'] == 'no_valid_start':
                row.update(reading='no valid start', ending='no_valid_start')
            elif slot['kind'] == 'pointer':
                row.update(pointer=slot['target'], **{k: arms[slot['target']][k] for k in
                           ('reading', 'ending', 'outcome', 'end_error', 'contrast', 'last_stage', 'seconds', 'detail')})
            elif saved is None:
                row.update(reading='not run', ending='not_run')
            else:
                how = saved['ending']
                row.update(ending=how, outcome=saved['outcome'], end_error=saved['area_error'], contrast=saved['contrast'],
                           last_stage=saved['stages'][-1]['stage'] if saved['stages'] else None,
                           seconds=saved['seconds'], detail=saved['detail'], work_units=saved['work_units'],
                           entry_check=saved['entry_check'],
                           reading=reading(slot['start_error'], how, saved['area_error']))
            arms[arm] = row
            rows.append(row)
        cases.append(read_case(scene, arms))
    return dict(arms=rows, cases=cases, verdict=verdict(cases))


# ---------------------------------------------------------------- command line
def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('case', nargs='?')
    parser.add_argument('--arm', choices=(*ARMS, 'centred'))
    parser.add_argument('--run-date', default=datetime.now(timezone.utc).strftime('%Y-%m-%d'))
    parser.add_argument('--throwaway', action='store_true', help='write to <run date>_throwaway, outside the run folder')
    parser.add_argument('--list', action='store_true', help='print the arm slots in run order; no fit')
    parser.add_argument('--summary', action='store_true', help='read the finished run by the fixed rules')
    args = parser.parse_args()
    if args.list:
        for case, slot in all_slots():
            print(case, slot['arm'])
        return
    folder = OUT / (args.run_date + ('_throwaway' if args.throwaway else ''))
    if args.summary:
        summary = summarize(folder)
        write(folder / 'summary.json', summary)
        print(summary['verdict'])
        return
    if args.case is None or args.arm is None:
        parser.error('Give a case and --arm, or --list, or --summary')
    scene = args.case.split('__')[0]
    if not args.throwaway and args.case not in [c for c, _ in all_slots()]:
        parser.error('Only the nine misses at contrast 13.3 belong to the run; use --throwaway for another case')
    path = folder / f'{args.case}__{args.arm}.json'
    if path.exists():
        parser.error(f'Output already exists: {path}')
    header = dict(case=args.case, arm=args.arm, started_utc=datetime.now(timezone.utc).isoformat(), commit=revision(),
                  driver_sha256=digest(Path(__file__)), throwaway=args.throwaway)
    if args.arm == 'centred':
        if not args.throwaway:
            parser.error('The centred start is the base check; it is a throwaway')
        saved = read(SAVED / 'warmup' / f'{args.case}.json')
        slot = dict(arm='centred', entry='default', kind='fit', start=curve_from(read(campaign.ROOT / campaign.row(args.case)['initial'])))
        contrast = saved['start_contrast']
    else:
        if scene not in SCENES and not args.throwaway:
            parser.error(f'{scene} is not among the nine')
        slot = next((s for s in slots(scene) if s['arm'] == args.arm), None)
        if slot is None:
            parser.error(f'{args.arm} is not an arm of {args.case}')
        contrast = float(campaign.row(args.case)['contrast'])
        if contrast != CONTRAST:
            parser.error('This diagnostic is for contrast 13.3')
    if slot['kind'] != 'fit':
        write(path, {**header, **slot, 'outcome': 'POINTER' if slot['kind'] == 'pointer' else 'NO_VALID_START'})
        print(args.case, args.arm, slot['kind'], slot.get('target', slot.get('reason')))
        return
    records = folder / f'{args.case}__{args.arm}'
    if records.exists():
        shutil.rmtree(records)
    try:
        record = run(args.case, slot, records, contrast)
        if args.arm == 'centred':
            record['base_check'] = base_check(args.case, record)
    except Exception:
        write(path, {**header, 'outcome': 'WORKER_EXCEPTION', 'detail': traceback.format_exc()})
        raise
    write(path, {**header, **record})
    print(args.case, args.arm, record['outcome'], record['ending'], f'{record["area_error"]:.3%}',
          f'contrast {record["contrast"]:.3f}', f'{record["seconds"]:.0f} s',
          'entry', record['entry_check']['configuration_difference'], record['entry_check']['accepted_state_0_difference'])
    if args.arm == 'centred':
        print('BASE CHECK', 'PASSED' if record['base_check']['passed'] else 'FAILED', record['base_check']['area_error'],
              record['base_check']['saved_area_error'])
        sys.exit(0 if record['base_check']['passed'] else 2)


if __name__ == '__main__':
    main()
