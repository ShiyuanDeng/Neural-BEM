"""Step 4 of the measured circular-model comparison: the frozen endpoints on the held-out views.

Every hash of the freeze is verified first. Only then are the held-out rows of the two tables read.
Each frozen endpoint predicts them, and ``scores.json`` gets four separate readings, in this order:

  individual_gains        errors and gains per comparison and held-out view. Always reported.
  headline                the decision rule with no margin and no control. By the rule: unresolved.
  conditional_arithmetic  NOT A VERDICT. The nested target with min_gain 0.01 and uncertainty
                          2 std from the swapped-pair sigma; the one-view objective as a plain table.
  control_stress_test     the control rod with min_gain 0.01 and uncertainty 0: does the protocol
                          invent a core in a rod known to be homogeneous?

The per-view table (errors, gain, uncertainty, min_gain, gain - u > g) is computed here with plain
arithmetic, independently of the decision code, and also written to ``gains.csv``.

Protocol: docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'bem_on_baseline_data')]
from csi_runtime import ROOT, provenance, peak_memory_gib  # noqa: E402  first: pins BLAS threads before numpy loads

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import numpy as np  # noqa: E402

import circle_models as C  # noqa: E402
import measured_rows as M  # noqa: E402
from experiments.compare_interface_topologies.comparison import score_whole_views, simplest_supported  # noqa: E402

PLAN = 'docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md'
ACTIVITY = 'recover_multiple_interfaces/05_compare_held_out_views, measured circular models'
MIN_GAIN = 0.01
COMPARISONS = {'ordered': [('disk', 'centred_core'), ('centred_core', 'offset_core'), ('disk', 'offset_core')],
               'peers': []}
SETS = (('main', 'foam'), ('main', 'rod'), ('one_view', 'foam'))
STD_FORMULA = 'sqrt(2) sigma ||p_simple - p_rich|| / (sqrt(N) ||d|| (E_simple + E_rich)), per held-out view'


def verify(fits):
    """Check every hash of the freeze before a table is opened. Returns the manifest and step 1's summary."""
    manifest = json.loads((fits/'endpoints.json').read_text())
    if manifest.get('status') != 'frozen':
        raise ValueError('endpoints.json is not a completed freeze.')
    summary_path = Path(manifest['incident_summary']['path'])
    summary_path = summary_path if summary_path.is_absolute() else ROOT/summary_path
    if M.sha256_file(summary_path) != manifest['incident_summary']['sha256']:
        raise ValueError('The sha256 of step 1\'s summary differs from the freeze.')
    for name, entry in manifest['fits'].items():
        if M.sha256_file(fits/entry['record']) != entry['record_sha256']:
            raise ValueError(f'{name}: the sha256 of the fit record differs from the freeze.')
        record = json.loads((fits/entry['record']).read_text())
        if record['endpoint'] != entry['endpoint'] or record['fit_checks'] != entry['fit_checks']:
            raise ValueError(f'{name}: the frozen endpoint or checks differ from the fit record.')
    return manifest, json.loads(summary_path.read_text())


def plain_table(rows, fields, sigma=None):
    """Per ordered pair and held-out view: both errors, the gain, the uncertainty and whether
    gain - u > g. Plain arithmetic on the frozen predictions. ``sigma=None`` means uncertainty 0;
    otherwise u = 2 std with std from STD_FORMULA."""
    out = []
    for simple, rich in COMPARISONS['ordered']:
        if simple not in fields or rich not in fields:
            continue
        for view, index in rows.by_view().items():
            observed, count = rows.data[index], len(index)
            size = float(np.linalg.norm(observed))
            error_simple, error_rich = (float(np.linalg.norm(fields[m][index]-observed)/size) for m in (simple, rich))
            gain, std = error_simple-error_rich, 0.
            if sigma is not None and error_simple+error_rich > 0:
                apart = float(np.linalg.norm(fields[simple][index]-fields[rich][index]))
                std = float(np.sqrt(2)*sigma*apart/(np.sqrt(count)*size*(error_simple+error_rich)))
            out.append(dict(simple=simple, rich=rich, view=int(view), n_rows=count, error_simple=error_simple,
                            error_rich=error_rich, gain=gain, std_gain=std, uncertainty=2*std, min_gain=MIN_GAIN,
                            gain_minus_uncertainty=gain-2*std, clears=bool(gain-2*std > MIN_GAIN)))
    return out


def margins_from(table, rows):
    """The margins argument of the decision rule, from a plain table."""
    acquisition, frequency_hz = rows.keys[0][:2]
    margins = {}
    for row in table:
        margins.setdefault((row['simple'], row['rich']), {})[(acquisition, frequency_hz, row['view'])] = dict(
            min_gain=row['min_gain'], uncertainty=row['uncertainty'])
    return margins


def clears_on_both_views(table):
    """Per ordered pair: does gain - u > g hold on every held-out view?"""
    return [dict(simple=simple, rich=rich,
                 clears_on_every_view=all(row['clears'] for row in table if (row['simple'], row['rich']) == (simple, rich)))
            for simple, rich in dict.fromkeys((row['simple'], row['rich']) for row in table)]


def run(fits, output, foam=None, rod=None):
    if (output/'scores.json').exists():   # a scoring record is never overwritten
        raise FileExistsError(f'{output} already holds scores.json; use a new folder.')
    say, close = M.open_log(output)
    started = time.perf_counter()
    result = dict(
        activity=ACTIVITY, step='4: held-out scoring', plan=PLAN, status='started', heldout_rows_opened=False,
        scope='Circular models at one frequency. Nothing here speaks about free shapes.',
        decision_code='experiments/compare_interface_topologies/comparison.py (scores and decision rule, not edited)',
        provenance=provenance(), elapsed_seconds=None, peak_memory_gib=None)
    try:
        manifest, summary = verify(fits)
        tables = dict(foam=M.Table('foam', foam), rod=M.Table('rod', rod))     # labels and hash only so far
        for name, table in tables.items():
            if table.sha256 != manifest['tables'][name]['sha256']:
                raise ValueError(f'{name}: the sha256 of this table differs from the freeze.')
        say(f'every hash of the freeze matches ({len(manifest["fits"])} fit records, step 1 summary, two tables)')
        swaps = summary['training_swap_pairs']
        sigma = float(swaps['sigma'])
        result.update(
            verified=dict(endpoints_sha256=M.sha256_file(fits/'endpoints.json'), fit_records=len(manifest['fits']),
                          incident_summary_sha256=manifest['incident_summary']['sha256'],
                          tables={name: table.sha256 for name, table in tables.items()}),
            settings=dict(min_gain=MIN_GAIN, comparisons=COMPARISONS['ordered'], layout_rules=manifest['layout_rules'],
                          sigma=sigma, sigma_from=dict(pairs=swaps['pairs'], layout_rule=swaps['layout_rule'],
                                                       actual_swaps=swaps['actual_swaps']),
                          std_gain=STD_FORMULA, row_key='(acquisition, frequency_hz, view label, receiver label)'))

        result['heldout_rows_opened'] = True
        heldout = {}
        for name, table in tables.items():
            spec = table.spec
            heldout[name] = M.select_rows(table, spec['main_ghz'], spec['heldout'], allowed_views=spec['heldout'],
                                          rule=manifest['layout_rules'][name],
                                          factors=M.stored_factors(summary, name, spec['main_ghz'], spec['heldout']))
        sets = {}
        for objective, target in SETS:
            name, rows = f'{objective}__{target}', heldout[target]
            entries = {model: manifest['fits'][f'{name}__{model}'] for model in C.MODELS}
            fields = {model: C.predict(model, C.vector(model, entry['endpoint']), rows)
                      for model, entry in entries.items() if entry['endpoint'] is not None}
            observed = dict(zip(rows.keys, rows.data.tolist()))
            scores = score_whole_views(observed, {model: dict(zip(rows.keys, field.tolist()))
                                                  for model, field in fields.items()}, heldout_keys=rows.keys)
            sets[name] = dict(objective=objective, target=target, rows=rows, fields=fields, scores=scores,
                              checks={model: entry['fit_checks'] for model, entry in entries.items()},
                              table=plain_table(rows, fields, None if target == 'rod' else sigma))

        # a. individual gains, with a cross-check of my errors against the scores of the decision code
        individual = {}
        for name, s in sets.items():
            rows, spec = s['rows'], tables[s['target']].spec
            acquisition, frequency_hz = rows.keys[0][:2]
            errors = [dict(model=model, view=int(view), n_rows=len(index),
                           relative_error=float(np.linalg.norm(field[index]-rows.data[index])/np.linalg.norm(rows.data[index])))
                      for model, field in s['fields'].items() for view, index in rows.by_view().items()]
            difference = max(abs(e['relative_error']-s['scores'][e['model']][(acquisition, frequency_hz, e['view'])]['relative_l2'])
                             for e in errors)
            if difference > 1e-12:
                raise ValueError(f'{name}: my errors differ from the scores of the decision code by {difference:.2e}.')
            individual[name] = dict(
                objective=s['objective'], target=s['target'], acquisition=acquisition, frequency_hz=frequency_hz,
                training_views=list(spec['training'] if s['objective'] == 'main' else spec['one_view']),
                heldout_views=list(rows.views), errors=errors, largest_difference_from_decision_code_scores=difference,
                gains=[{key: row[key] for key in ('simple', 'rich', 'view', 'n_rows', 'error_simple', 'error_rich', 'gain')}
                       for row in s['table']],
                fit_checks=s['checks'])
            for row in s['table']:
                say(f'gain  {name:14s} {row["simple"]:>12s} -> {row["rich"]:12s} view {row["view"]:2d}: errors '
                    f'{row["error_simple"]:.4f} {row["error_rich"]:.4f}  gain {row["gain"]:+.4f}')

        # b. headline: no margin, no control
        headline = dict(note='No defensible bound on the uncertainty of the held-out gains is known, so no margin '
                             'is passed and control is None. The returned objects are recorded as they are.')
        for name in ('main__foam', 'main__rod'):
            headline[name] = simplest_supported(sets[name]['scores'], comparisons=COMPARISONS, margins={},
                                                fit_checks=sets[name]['checks'], control=None)
            if headline[name]['status'] != 'unresolved':
                raise ValueError(f'{name}: the decision rule resolved a call that has no margin.')
            say(f'headline  {name}: {headline[name]["status"]} (no margin, no control)')

        # d. stress test on the control rod (computed before c, which takes its control flag from it)
        rod_set = sets['main__rod']
        rod_pairs = clears_on_both_views(rod_set['table'])
        invents = any(pair['clears_on_every_view'] for pair in rod_pairs)
        clean = all(c['fit_ok'] and c['bounds_ok'] and c['adequate'] for c in rod_set['checks'].values())
        stress = dict(
            label='A false-positive stress test, not a pass/fail qualification. Uncertainty 0 is not a claim '
                  'that the measured uncertainty is zero.',
            min_gain=MIN_GAIN, uncertainty=0., invents_cores=bool(invents),
            invents_cores_means='some richer model gains more than min_gain on every held-out view of the rod',
            pairs=rod_pairs, control_fits_clean=bool(clean), fit_checks=rod_set['checks'], table=rod_set['table'],
            rule_output=simplest_supported(rod_set['scores'], comparisons=COMPARISONS,
                                           margins=margins_from(rod_set['table'], rod_set['rows']),
                                           fit_checks=rod_set['checks'], control=None))
        say(f'control stress test: invents_cores {invents}; control fits clean {clean}')

        # c. conditional arithmetic for the nested target
        if invents:
            control, why = False, 'the stress test finds invented cores on the control rod'
        elif not clean:
            control, why = None, 'a control fit fails its clean-fit checks'
        else:
            control, why = True, ('no richer model gains more than min_gain on every held-out view of the control rod, '
                                  'and the three control fits are clean')
        foam_set, one_view = sets['main__foam'], sets['one_view__foam']
        conditional = dict(
            label='NOT A VERDICT. If the antennas are the same type and sigma were the whole uncertainty, '
                  'the rule would say what rule_output holds.',
            min_gain=MIN_GAIN, uncertainty='2 std_gain', std_gain=STD_FORMULA, sigma=sigma,
            main__foam=dict(control=control, control_from=f'the control stress test: {why}',
                            margins=[dict(simple=row['simple'], rich=row['rich'],
                                          view=[*foam_set['rows'].keys[0][:2], row['view']],
                                          min_gain=row['min_gain'], uncertainty=row['uncertainty']) for row in foam_set['table']],
                            pairs=clears_on_both_views(foam_set['table']), table=foam_set['table'],
                            rule_output=simplest_supported(foam_set['scores'], comparisons=COMPARISONS,
                                                           margins=margins_from(foam_set['table'], foam_set['rows']),
                                                           fit_checks=foam_set['checks'], control=control)),
            one_view__foam=dict(label='Descriptive only: one training view (label 1, a proxy for the released '
                                      'single-transmitter view). No control and no decision call.',
                                pairs=clears_on_both_views(one_view['table']), table=one_view['table']))
        for name in ('main__foam', 'one_view__foam'):
            for row in sets[name]['table']:
                say(f'conditional arithmetic, not a verdict  {name:14s} {row["simple"]:>12s} -> {row["rich"]:12s} '
                    f'view {row["view"]:2d}: gain {row["gain"]:+.4f}  u {row["uncertainty"]:.4f}  g {row["min_gain"]}  '
                    f'gain - u > g {row["clears"]}')
        say(f'conditional arithmetic used control={control}: {why}')

        result.update(individual_gains=individual, headline=headline, conditional_arithmetic=conditional,
                      control_stress_test=stress, status='completed')
        with (output/'gains.csv').open('w', newline='') as handle:
            columns = ['objective', 'target', 'reading', 'simple', 'rich', 'view', 'n_rows', 'error_simple', 'error_rich',
                       'gain', 'std_gain', 'uncertainty', 'min_gain', 'gain_minus_uncertainty', 'clears']
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            for s in sets.values():
                reading = 'control_stress_test' if s['target'] == 'rod' else 'conditional_arithmetic (not a verdict)'
                writer.writerows(dict(row, objective=s['objective'], target=s['target'], reading=reading)
                                 for row in s['table'])
        return 0
    except Exception as error:   # a failed step is still a recorded step
        result.update(status='failed', error=dict(type=type(error).__name__, message=str(error),
                                                  traceback=traceback.format_exc()))
        say('RUN FAILED:', type(error).__name__, error)
        return 1
    finally:
        result.update(elapsed_seconds=time.perf_counter()-started, peak_memory_gib=peak_memory_gib())
        M.write_json(output/'scores.json', result)
        close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fits', type=Path, required=True, help='output folder of fit_training_views.py')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--foam', type=Path, default=None, help='2005 table (default: the measured FoamDielIntTM)')
    parser.add_argument('--rod', type=Path, default=None, help='2001 table (default: the measured dielTM_dec8f)')
    arguments = parser.parse_args()
    sys.exit(run(arguments.fits, arguments.output, arguments.foam, arguments.rod))
