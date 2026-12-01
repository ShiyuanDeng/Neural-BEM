"""Step 1 of the measured circular-model comparison: what the incident field alone decides.

For both measured tables: file and label checks, the time-convention check, the incident misfit of
the two layout rules at every frequency, the chosen rule and its fixed calibration factors. No
scattered field and no model of a target is used for any of that.

Then, under its own key ``training_swap_pairs``: the level sigma from swapped pairs among the six
training views of the 2005 table. That part reads scattered fields of training views only and is
not part of the calibration.

Protocol: docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'bem_on_baseline_data')]
from csi_runtime import provenance, peak_memory_gib  # noqa: E402  first: pins BLAS threads before numpy loads

import argparse  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import numpy as np  # noqa: E402
import scipy  # noqa: E402

import measured_rows as M  # noqa: E402

PLAN = 'docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md'
ACTIVITY = 'recover_multiple_interfaces/05_compare_held_out_views, measured circular models'
SWAP_LIMITS = [
    'A swap leaves the field unchanged only if the two antennas are of the same type. Not verified.',
    'Eleven pairs at one frequency are a rough level, and they share views.',
    'An error common to every view survives a swap, such as a line source standing in for the horn.',
    'sigma does not establish the uncertainty of the held-out gains. It feeds a conditional reading only.',
]


def describe(name, table, say):
    """Every incident-only number of one table. Returns the summary parts and whether its checks pass."""
    spec = table.spec
    declared, default_path = table.sha256 == spec['sha256'], table.path == spec['path']
    row_check = M.check_rows(table)
    file = dict(path=str(table.path), sha256=table.sha256, sha256_declared=spec['sha256'],
                is_declared_file=declared, substitute_table=not declared, row_check=row_check)
    file_ok = bool(row_check['passes'] and (declared or not default_path)
                   and (row_check['frequencies_as_declared'] or not declared))
    say(f'{name}: {table.path.name}  declared file {declared}  rows {row_check["rows"]}  label checks pass {row_check["passes"]}')
    if not row_check['passes']:
        raise ValueError(f'{name}: the label checks fail: {row_check}')

    frequencies, training, main = row_check['frequencies_ghz'], spec['training'], M.ghz_key(spec['main_ghz'])
    misfit, raw_misfit = ({rule: {M.ghz_key(g): M.incident_misfit(table, g, rule, training, conjugate=flag)
                                  for g in frequencies} for rule in M.RULES} for flag in (True, False))
    choice = M.choose_rule({rule: misfit[rule][main] for rule in M.RULES}, spec['tie_rule'])
    rule = choice['chosen']
    convention = dict(
        read_as='every complex value conjugated once',
        incident_misfit_conjugated=misfit, incident_misfit_not_conjugated=raw_misfit,
        conjugation_fits_better={r: {g: misfit[r][g] < raw_misfit[r][g] for g in misfit[r]} for r in M.RULES},
        decided_at_ghz=spec['main_ghz'], decided_under_rule=rule,
        passes=bool(misfit[rule][main] < raw_misfit[rule][main]),
        required=name == 'foam', criterion='smaller incident misfit with conjugation than without')
    layout = dict(incident_misfit=misfit, decided_at_ghz=spec['main_ghz'], decided_on_views=list(training),
                  tie_within=M.TIE, **choice)
    factors = {r: {M.ghz_key(g): M.calibration(table, g, r) for g in frequencies} for r in M.RULES}
    calibration = dict(
        rule=rule, factor_per=spec['factor_per'],
        calibration_row=('the row whose labels are 180 degrees apart; set on view 1 and shared by every view'
                         if name == 'foam' else 'the 25th row of each source block'),
        definition='measured incident field (conjugated once) over (i/4) H0^(1)(k d), d under the rule',
        factors={r: {g: (M.pair(by_view[1]) if name == 'foam' else {str(v): M.pair(c) for v, c in by_view.items()})
                     for g, by_view in factors[r].items()} for r in M.RULES})
    ok = file_ok
    if name == 'foam':
        spread = {M.ghz_key(g): M.incident_spread(table, g) for g in frequencies}
        calibration.update(incident_identical_across_views=all(v == 0 for v in spread.values()),
                           largest_incident_difference_between_views=spread)
        ok &= calibration['incident_identical_across_views'] and convention['passes']
    for r in M.RULES:
        say(f'  {r:7s} incident misfit at {main} GHz: {misfit[r][main]:.4e}   without conjugation: {raw_misfit[r][main]:.4e}')
    say(f'  rule: {rule} ({choice["why"]});  conjugation check passes: {convention["passes"]}')
    return dict(file=file, time_convention=convention, layout=layout, calibration=calibration), bool(ok), factors[rule]


def swapped_pairs(table, rule, factors, say):
    """Level sigma from the swapped pairs of the training views, with the position mismatch of each pair."""
    spec = table.spec
    main, views = spec['main_ghz'], spec['training']
    level = M.swap_level(table, main, views, {view: factors[M.ghz_key(main)][view] for view in views})
    mismatch = M.swap_mismatch(table, level['pairs'], rule)
    largest_mm = max(max(m['distance_mm']) for m in mismatch)
    largest_deg = max(max(abs(a) for a in m['angle_deg']) for m in mismatch)
    out = dict(
        note='Uses scattered fields of the training views at the main frequency. Not part of the calibration.',
        dataset='foam', frequency_ghz=main, views=list(views), layout_rule=rule,
        pairs=len(level['pairs']), pairs_expected=M.SWAP_PAIRS_EXPECTED, sigma=level['sigma'],
        definition='rms difference of the two swapped calibrated scattered fields, over sqrt(2), '
                   'relative to the rms field of those rows',
        rms_difference=level['rms_difference'], rms_field=level['rms_field'],
        actual_swaps=bool(largest_mm == 0 and largest_deg == 0),
        largest_mismatch_mm=largest_mm, largest_mismatch_deg=largest_deg,
        mismatch_meaning='per pair and per end: receiver slot against the other view\'s source position '
                         'under the chosen rule; rows are [view label, receiver label]',
        mismatch=mismatch, total_field_views_read=sorted(table.read['total']), limits=SWAP_LIMITS)
    say(f'swapped pairs: {out["pairs"]} among views {list(views)} at {main:g} GHz under {rule}; '
        f'sigma {out["sigma"]:.4e}; actual swaps {out["actual_swaps"]} '
        f'(largest mismatch {largest_mm:.3f} mm, {largest_deg:.3f} deg)')
    return out


def run(output, foam=None, rod=None):
    say, close = M.open_log(output)
    started = time.perf_counter()
    summary = dict(activity=ACTIVITY, step='1: incident-only steps, then the swapped-pair level from training rows',
                   plan=PLAN, status='started', checks_pass=False, provenance=provenance(),
                   versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__),
                   files={}, views={}, time_convention={}, layout={}, calibration={})
    try:
        ok, chosen = True, {}
        for name, path in (('foam', foam), ('rod', rod)):
            table = M.Table(name, path)
            parts, passes, factors = describe(name, table, say)
            ok &= passes
            for key in ('file', 'time_convention', 'layout', 'calibration'):
                summary[key if key != 'file' else 'files'][name] = parts[key]
            spec = table.spec
            summary['views'][name] = dict(training=list(spec['training']), heldout=list(spec['heldout']),
                                          one_view=list(spec['one_view']) if spec['one_view'] else None)
            if table.read['total']:
                raise RuntimeError('An incident-only step parsed a total field.')
            chosen[name] = (table, parts['layout']['chosen'], factors)
        summary['scattered_fields_read_by_incident_steps'] = 'none'
        summary['training_swap_pairs'] = pairs = swapped_pairs(*chosen['foam'], say)
        ok &= pairs['pairs'] == pairs['pairs_expected'] and set(pairs['total_field_views_read']) <= set(
            chosen['foam'][0].spec['training'])
        summary.update(status='completed', checks_pass=bool(ok))
        say('STEP 1 CHECKS PASS' if ok else 'STEP 1 CHECKS FAIL')
        return 0 if ok else 1
    except Exception as error:   # a failed step is still a recorded step
        summary.update(status='failed', error=dict(type=type(error).__name__, message=str(error),
                                                   traceback=traceback.format_exc()))
        say('RUN FAILED:', type(error).__name__, error)
        return 1
    finally:
        summary['elapsed_seconds'] = time.perf_counter()-started
        summary['peak_memory_gib'] = peak_memory_gib()
        M.write_json(output/'summary.json', summary)
        close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--foam', type=Path, default=None, help='2005 table (default: the measured FoamDielIntTM)')
    parser.add_argument('--rod', type=Path, default=None, help='2001 table (default: the measured dielTM_dec8f)')
    arguments = parser.parse_args()
    sys.exit(run(arguments.output, arguments.foam, arguments.rod))
