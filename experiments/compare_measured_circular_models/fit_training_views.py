"""Steps 2 and 3 of the measured circular-model comparison: the nine training fits, then the freeze.

Main objective, for the nested target and for the control rod: disk (warm-up at the file's lowest
frequency, then 5 GHz), centred_core from the fitted disk, offset_core from the fitted centred core,
on the six training views. One-view objective, nested target only: the same chain at 5 GHz alone,
trained on view label 1. One start per model, no search. Every selection is made with
``allowed_views`` = the training views, so a held-out row cannot be parsed here.

Writes one record per fit and ``endpoints.json``: each endpoint, its fit checks and the hash of its
record, with the hash of step 1's summary. Commit and push it before any held-out row is scored.

Protocol: docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'bem_on_baseline_data')]
from csi_runtime import ROOT, provenance, peak_memory_gib  # noqa: E402  first: pins BLAS threads before numpy loads

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import numpy as np  # noqa: E402
import scipy  # noqa: E402
from scipy.optimize import least_squares  # noqa: E402

import circle_models as C  # noqa: E402
import measured_rows as M  # noqa: E402

PLAN = 'docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md'
ACTIVITY = 'recover_multiple_interfaces/05_compare_held_out_views, measured circular models'
FITS = (('main', 'foam'), ('main', 'rod'), ('one_view', 'foam'))   # the order of work
STAGE_LIMIT = 60      # least-squares iterations per stage (max_nfev)
WORK_CAP = 1500       # series tables the optimizer may evaluate per fit, Jacobian columns included
ROUNDING = 1e-9       # relative allowance when a training residual is compared with the model it extends
FACTOR_TOLERANCE = 1e-12
SOLVER = dict(call="scipy.optimize.least_squares(method='trf', jac='2-point', bounds=..., x_scale='jac', max_nfev=60)",
              residual='stacked real and imaginary parts of (prediction - data)/||data||, training rows of one frequency',
              stage_iteration_cap=STAGE_LIMIT, work_cap_tables=WORK_CAP)


class WorkCapReached(RuntimeError):
    """The fit asked for more series tables than its work cap."""


def relative_residual(model, x, rows):
    return float(np.linalg.norm(C.predict(model, x, rows)-rows.data)/np.linalg.norm(rows.data))


def fit_model(model, start, stages, extends_residual=None, work_cap=WORK_CAP):
    """One bounded least-squares fit through its stages (one Rows selection per stage).

    ``extends_residual`` is the 5 GHz training residual of the fitted model this one extends.
    Returns the fit part of a record and the seconds of each stage."""
    low, high = C.bounds(model)
    start = np.asarray(start, float)
    x, first_table, stage_records, stage_seconds, cap_met = start, C.tables_evaluated(), [], [], False
    for rows in stages:
        scale, seen = np.linalg.norm(rows.data), {}

        def residual(point):
            if C.tables_evaluated()-first_table >= work_cap:
                raise WorkCapReached
            difference = (C.predict(model, point, rows)-rows.data)/scale
            size = float(np.linalg.norm(difference))
            seen.setdefault('start', size)
            if size < seen.get('best', (np.inf, None))[0]:
                seen['best'] = (size, np.array(point, float))
            return np.concatenate([difference.real, difference.imag])

        tick, before = time.perf_counter(), C.tables_evaluated()
        record = dict(**rows.audit(), start=C.named(model, x))
        try:
            result = least_squares(residual, x, jac='2-point', bounds=(low, high), method='trf', x_scale='jac',
                                   max_nfev=STAGE_LIMIT)
            x, end = result.x, float(np.linalg.norm(result.fun))
            record.update(solver_status=int(result.status), solver_message=result.message, nfev=int(result.nfev),
                          njev=int(result.njev), cost=float(result.cost), optimality=float(result.optimality))
        except WorkCapReached:
            cap_met = True
            end, x = seen.get('best', (None, x))
            record.update(solver_status=None, nfev=None, njev=None, cost=None, optimality=None,
                          solver_message=f'stopped by the work cap of {work_cap} series tables; '
                                         'the best evaluated point is kept')
        record.update(end=C.named(model, x), relative_residual_start=seen.get('start'), relative_residual_end=end,
                      tables=C.tables_evaluated()-before)
        stage_records.append(record)
        stage_seconds.append(time.perf_counter()-tick)
        if cap_met:
            break
    optimizer_tables = C.tables_evaluated()-first_table

    main = stages[-1]                                   # the training rows at the main frequency
    at_start, at_end = relative_residual(model, start, main), relative_residual(model, x, main)
    changes, margins = C.collapse(model, x, main), C.bound_margins(model, x)
    fit_ok = bool(not cap_met and all(stage['solver_status'] is not None and stage['solver_status'] > 0
                                      for stage in stage_records))
    family = C.effective_family(model, changes)
    checked = C.PARAMETERS[family]                      # a collapsed model is checked as the family it collapsed to
    bounds_ok = bool((margins[:len(checked)] >= C.BOUND_MARGIN).all())
    no_worse = bool(extends_residual is None or at_end <= extends_residual*(1+ROUNDING))
    circles = C.circles(model, x)
    return dict(
        endpoint=C.named(model, x),
        endpoint_circles_mm={key: (np.asarray(value)*1e3).tolist() if 'permittivity' not in key else float(value)
                             for key, value in circles.items()},
        stages=stage_records,
        tables_evaluated=dict(optimizer=optimizer_tables, checks=C.tables_evaluated()-first_table-optimizer_tables,
                              work_cap=work_cap, work_cap_met=cap_met),
        training_relative_residual=dict(frequency_ghz=main.frequency_ghz, start=at_start, end=at_end),
        extends=C.EXTENDS[model], extends_training_relative_residual=extends_residual,
        no_larger_than_extended_model=no_worse, rounding_allowance=ROUNDING,
        collapse=dict(**changes, limit=C.COLLAPSE,
                      meaning='relative change of the training prediction when the core gets the host material '
                              '(core_as_host) and when it is centred (core_centred)'),
        bound_margins=dict(C.named(model, margins), limit=C.BOUND_MARGIN, checked_for_bounds_ok=list(checked),
                           meaning='distance to the nearest bound over the range; a collapsed model is '
                                   'checked on the numbers of the family it collapsed to'),
        fit_checks=dict(fit_ok=fit_ok, bounds_ok=bounds_ok, adequate=bool(fit_ok and bounds_ok and no_worse),
                        effective_family=family)), stage_seconds


def frozen_inputs(incident, tables):
    """Step 1's summary, checked against the tables given here. Returns (summary, its hash, rules, notes)."""
    path = incident/'summary.json'
    summary = json.loads(path.read_text())
    if summary.get('status') != 'completed' or not summary.get('checks_pass'):
        raise ValueError('Step 1 did not complete with passing checks; no fit is run.')
    rules, notes = {}, {}
    for name, table in tables.items():
        spec = table.spec
        if table.sha256 != summary['files'][name]['sha256']:
            raise ValueError(f'{name}: this table is not the one step 1 calibrated.')
        rules[name] = rule = summary['calibration'][name]['rule']
        if rule != summary['layout'][name]['chosen']:
            raise ValueError(f'{name}: step 1 names two different rules.')
        worst = 0.
        for ghz in (spec['lowest_ghz'], spec['main_ghz']):   # recomputed from training views only
            stored = M.stored_factors(summary, name, ghz, spec['training'])
            again = M.calibration(table, ghz, rule, spec['training'])
            worst = max(worst, max(abs(again[view]-stored[view])/abs(stored[view]) for view in stored))
        if worst > FACTOR_TOLERANCE:
            raise ValueError(f'{name}: recomputed calibration factors differ from step 1 by {worst:.2e}.')
        notes[name] = dict(largest_relative_difference=worst, tolerance=FACTOR_TOLERANCE)
    return summary, M.sha256_file(path), rules, notes


def shown(path):
    """A path relative to the repository when it lies inside it."""
    path = Path(path).resolve()
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def run(incident, output, foam=None, rod=None, work_cap=WORK_CAP):
    if (output/'endpoints.json').exists():   # a freeze is never overwritten
        raise FileExistsError(f'{output} already holds endpoints.json; a rerun after a recorded code fix needs a new folder.')
    say, close = M.open_log(output)
    started = time.perf_counter()
    stamp = provenance()
    manifest = dict(activity=ACTIVITY, step='2 and 3: training fits and freeze', plan=PLAN, status='started',
                    provenance=stamp, versions=dict(python=sys.version.split()[0], numpy=np.__version__,
                                                    scipy=scipy.__version__))
    try:
        tables = dict(foam=M.Table('foam', foam), rod=M.Table('rod', rod))
        summary, summary_sha256, rules, factor_check = frozen_inputs(incident, tables)
        manifest.update(
            incident_summary=dict(path=shown(incident/'summary.json'), sha256=summary_sha256),
            tables={name: dict(path=str(table.path), sha256=table.sha256) for name, table in tables.items()},
            layout_rules=rules, calibration_factors_recomputed=factor_check,
            settings=dict(solver=SOLVER, models=list(C.MODELS), parameters={m: list(p) for m, p in C.PARAMETERS.items()},
                          bounds={name: list(pair) for name, pair in C.BOUNDS.items()}, centred_start=C.CENTRED_START,
                          core_start_fraction=C.CORE_START_FRACTION, bound_margin=C.BOUND_MARGIN,
                          collapse_limit=C.COLLAPSE, rounding_allowance=ROUNDING),
            fits={})
        for objective, target in FITS:
            table, spec, rule = tables[target], tables[target].spec, rules[target]
            views = spec['training'] if objective == 'main' else spec['one_view']

            def training_rows(ghz):
                return M.select_rows(table, ghz, views, allowed_views=spec['training'], rule=rule,
                                     factors=M.stored_factors(summary, target, ghz, views))
            main = training_rows(spec['main_ghz'])
            previous = None                       # (endpoint vector, 5 GHz training residual) of the model extended
            for model in C.MODELS:
                name = f'{objective}__{target}__{model}'
                stages = [training_rows(spec['lowest_ghz']), main] if (model, objective) == ('disk', 'main') else [main]
                record = dict(
                    activity=ACTIVITY, step='2: training fit', plan=PLAN, name=name, objective=objective, target=target,
                    model=model, status='started', acquisition=spec['acquisition'], layout_rule=rule,
                    training_views=list(views), heldout_views_closed=list(spec['heldout']),
                    frequency_ghz=spec['main_ghz'], stage_frequencies_ghz=[rows.frequency_ghz for rows in stages],
                    parameters=list(C.PARAMETERS[model]),
                    bounds={p: list(C.BOUNDS[p]) for p in C.PARAMETERS[model]}, solver=SOLVER,
                    start_from='the centred start' if model == 'disk'
                    else f'the endpoint of {objective}__{target}__{C.EXTENDS[model]}')
                tick, stage_seconds = time.perf_counter(), []
                try:
                    if model != 'disk' and previous is None:
                        raise RuntimeError(f'No fitted {C.EXTENDS[model]} to start from.')
                    start = C.start_of(model, None if previous is None else previous[0])
                    record['start'] = C.named(model, start)
                    fit, stage_seconds = fit_model(model, start, stages, None if previous is None else previous[1],
                                                   work_cap)
                    record.update(fit, status='completed')
                    previous = (C.vector(model, fit['endpoint']), fit['training_relative_residual']['end'])
                    checks, residual = fit['fit_checks'], fit['training_relative_residual']
                    say(f'{name:28s} solver {[s["solver_status"] for s in fit["stages"]]} nfev {[s["nfev"] for s in fit["stages"]]}'
                        f' tables {fit["tables_evaluated"]["optimizer"]:4d}  residual {residual["start"]:.4f} -> {residual["end"]:.4f}'
                        f'  fit_ok {checks["fit_ok"]} bounds_ok {checks["bounds_ok"]} adequate {checks["adequate"]}'
                        f' family {checks["effective_family"]}  {time.perf_counter()-tick:.1f} s')
                except Exception as error:   # a failed fit is kept and reported
                    previous = None
                    record.update(status='failed', endpoint=None,
                                  fit_checks=dict(fit_ok=False, bounds_ok=False, adequate=False, effective_family=model),
                                  error=dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc()))
                    say(f'{name:28s} FAILED: {type(error).__name__}: {error}')
                record.update(inputs=dict(table=str(table.path), table_sha256=table.sha256,
                                          incident_summary=manifest['incident_summary']),
                              timing=dict(seconds=time.perf_counter()-tick, stage_seconds=stage_seconds),
                              provenance=stamp)
                M.write_json(output/f'{name}.json', record)
                manifest['fits'][name] = dict(
                    objective=objective, target=target, model=model, status=record['status'],
                    record=f'{name}.json', record_sha256=M.sha256_file(output/f'{name}.json'),
                    endpoint=record['endpoint'], fit_checks=record['fit_checks'],
                    training_relative_residual=record.get('training_relative_residual'))
        read = {name: dict(total_field_views=sorted(table.read['total']), incident_field_views=sorted(table.read['incident']),
                           heldout_views=list(table.spec['heldout'])) for name, table in tables.items()}
        for name, entry in read.items():
            entry['heldout_field_values_parsed'] = bool(
                set(entry['heldout_views']) & set(entry['total_field_views']+entry['incident_field_views']))
            if entry['heldout_field_values_parsed']:
                raise RuntimeError(f'{name}: a field value of a held-out view was parsed during the fits.')
        manifest.update(field_values_parsed=read, status='frozen')
        say(f'frozen {len(manifest["fits"])} endpoints; held-out field values parsed: none')
        return 0
    except Exception as error:   # a failed step is still a recorded step
        manifest.update(status='failed', error=dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
        say('RUN FAILED:', type(error).__name__, error)
        return 1
    finally:
        manifest['elapsed_seconds'] = time.perf_counter()-started
        manifest['peak_memory_gib'] = peak_memory_gib()
        M.write_json(output/'endpoints.json', manifest)
        close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--incident', type=Path, required=True, help='output folder of prepare_incident.py')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--foam', type=Path, default=None, help='2005 table (default: the measured FoamDielIntTM)')
    parser.add_argument('--rod', type=Path, default=None, help='2001 table (default: the measured dielTM_dec8f)')
    arguments = parser.parse_args()
    sys.exit(run(arguments.incident, arguments.output, arguments.foam, arguments.rod))
