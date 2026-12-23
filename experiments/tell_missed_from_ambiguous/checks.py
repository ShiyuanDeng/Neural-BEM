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


# The plan's names: the outcome within a layout, split by start 0 where the plan does so.
NAMES = {
    ('few', 'ambiguous'): 'ambiguous', ('few', 'unique'): 'few_and_unique', ('few', 'stuck'): 'few_and_stuck',
    ('middle', 'ambiguous'): 'middle_and_ambiguous', ('middle', 'unique'): 'middle_and_unique',
    ('middle', 'stuck'): 'middle_and_stuck', ('many', 'ambiguous'): 'many_and_ambiguous',
    ('many', 'unique'): dict([(True, 'found'), (False, 'missed')]), ('many', 'stuck'): 'stuck_everywhere',
}


def outcome_of(records, limit='p95'):
    """ambiguous, unique or stuck: what the states that pass the check say."""
    good = [r for r in records if passes(r, limit)]
    return 'ambiguous' if any_differ(good) else 'unique' if good else 'stuck'


def right_answer(outcome, default_passes):
    return MEASURE if outcome == 'ambiguous' else STOP if default_passes else COMPUTE


def label(layout, records, limit='p95', starts=STARTS):
    """The label of one case from its complete search. The outcome and the right answer never read the layout."""
    records = sorted(records, key=lambda r: r['index'])
    if [r['index'] for r in records] != list(range(starts)):
        raise ValueError(f'A label needs the records of starts 0 to {starts-1}, each once.')
    if len({r['count'] for r in records if 'count' in r}) > 1:
        raise ValueError('A label is for one case.')
    good, default = [r for r in records if passes(r, limit)], passes(records[0], limit)
    outcome = outcome_of(good, limit)
    name, areas = NAMES[layout, outcome], [r['area'] for r in good]
    return dict(label=name if isinstance(name, str) else name[default], outcome=outcome,
                right_answer=right_answer(outcome, default), limit=limit, default_passes=default, passing=len(good),
                valid=sum(bool(r.get('valid')) for r in records), failed=sum('misfit' not in r for r in records),
                area_range=[min(areas), max(areas)] if good else None,
                lowest_misfit=min(good, key=lambda r: r['misfit'])['index'] if good else None)
