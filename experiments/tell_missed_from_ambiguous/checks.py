"""The data check, "differs", and the label of a case: pure functions of fit records (plan 02).

A record is one start's JSON of ``many_starts.fit_start``. Nothing here reads the truth or runs a solve.

- Valid: ``line_scene.state_problem`` found nothing at the end of the fit.
- Passes: valid, and M is at most the 95% chi-square point of N at the fit's resolution and at twice it.
- Two states differ when the larger area is at least 1.3 times the smaller.
- P is the set of end states that pass. The label is one-sided: "unique" means these starts found no rival.
"""
import numpy as np
from scipy.stats import chi2

DIFFERENT = 1.3                          # area ratio from which two states differ
STARTS = 200                             # starts behind a label
COMPUTE, MEASURE, STOP = 'compute more', 'measure more', 'stop'

# Limits on M by name. The labels and the rule use ``p95``; the others make the table without verdict.
LIMITS = {
    'p95': lambda count: float(chi2.ppf(.95, count)),
    'p99': lambda count: float(chi2.ppf(.99, count)),
    'discrepancy': lambda count: 1.21*count,
}


def passes(record, limit='p95'):
    """The data check. A fit that failed or ended at a state that is not valid never passes."""
    if not record.get('valid'):
        return False
    bound = LIMITS[limit](record['count'])
    return bool(all(np.isfinite(m) and m <= bound for m in (record['misfit'], record.get('misfit_fine', np.nan))))


def differs(first, second):
    """Whether two areas are 1.3 times apart or more."""
    low, high = sorted((first, second))
    if not low > 0:
        raise ValueError('Areas of valid states are positive.')
    return high >= DIFFERENT*low


def any_differ(records):
    """Whether two of these states differ. The extremes decide."""
    areas = [r['area'] for r in records]
    return len(areas) > 1 and differs(min(areas), max(areas))


def label(layout, records, limit='p95', starts=STARTS):
    """The label of one case from its complete search, with the right answer and what it rests on."""
    records = sorted(records, key=lambda r: r['index'])
    if [r['index'] for r in records] != list(range(starts)):
        raise ValueError(f'A label needs the records of starts 0 to {starts-1}, each once.')
    if layout not in ('few', 'many') or len({r['count'] for r in records if 'count' in r}) > 1:
        raise ValueError('A label is for one case of the few or many layout.')
    good = [r for r in records if passes(r, limit)]
    default = passes(records[0], limit)
    if any_differ(good):
        name, answer = 'ambiguous' if layout == 'few' else 'many_and_ambiguous', MEASURE
    elif good:
        name = 'few_and_unique' if layout == 'few' else 'found' if default else 'missed'
        answer = STOP if default else COMPUTE
    else:
        # Plan 02 names this row for MANY only; FEW gets its own name and the same answer.
        name, answer = 'few_and_stuck' if layout == 'few' else 'stuck_everywhere', COMPUTE
    areas = [r['area'] for r in good]
    return dict(label=name, right_answer=answer, limit=limit, default_passes=default, passing=len(good),
                valid=sum(bool(r.get('valid')) for r in records), failed=sum('misfit' not in r for r in records),
                area_range=[min(areas), max(areas)] if good else None,
                lowest_misfit=min(good, key=lambda r: r['misfit'])['index'] if good else None)
