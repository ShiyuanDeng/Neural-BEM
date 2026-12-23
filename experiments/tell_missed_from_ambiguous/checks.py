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


NO_END, INVALID, UNCHECKED, FAILS, PASSES = KINDS = (
    'no end', 'invalid end state', 'check not computed', 'fails the check', 'passes')


def end_kind(record, limit='p95'):
    """What the end of a fit is: one of ``KINDS``. The stop reason plays no part.

    No end: the fit raised. Check not computed: a valid state whose M is not finite at the fit's resolution or at
    twice it. Records written before ``fine_problem`` existed marked a failed fine check as an invalid state with
    the problem 'exception'; the check only runs on a valid state, so they are read as that.
    """
    if 'misfit' not in record:
        return NO_END
    if not record['valid'] and record.get('problem') != 'exception':
        return INVALID
    values = record['misfit'], record.get('misfit_fine', np.nan)
    if not np.isfinite(values).all():
        return UNCHECKED
    return PASSES if max(values) <= LIMITS[limit](record['count']) else FAILS


def passes(record, limit='p95'):
    """The data check. A fit that failed or ended at a state that is not valid never passes."""
    return end_kind(record, limit) == PASSES


def has_valid_end(record):
    return end_kind(record) not in (NO_END, INVALID)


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


# The plan's names: the outcome within a layout. A unique MANY case is named by start 0's end (``unique_many``).
NAMES = {
    ('few', 'ambiguous'): 'ambiguous', ('few', 'unique'): 'few_and_unique', ('few', 'stuck'): 'few_and_stuck',
    ('middle', 'ambiguous'): 'middle_and_ambiguous', ('middle', 'unique'): 'middle_and_unique',
    ('middle', 'stuck'): 'middle_and_stuck', ('many', 'ambiguous'): 'many_and_ambiguous',
    ('many', 'stuck'): 'stuck_everywhere',
}
# MANY and unique: the rows of "default failed, search passed", beside ``found``. ``missed`` is the strict one.
DEFAULT_FAILED = ('missed', 'failed_with_agreeing_area', 'default_invalid', 'default_exception')


def outcome_of(records, limit='p95'):
    """ambiguous, unique or stuck: what the states that pass the check say."""
    good = [r for r in records if passes(r, limit)]
    return 'ambiguous' if any_differ(good) else 'unique' if good else 'stuck'


def right_answer(outcome, default_passes):
    return MEASURE if outcome == 'ambiguous' else STOP if default_passes else COMPUTE


def unique_many(kind, area_differs):
    """The label of a MANY case whose passing ends agree, from the kind of start 0's end and its area."""
    if kind == FAILS:
        return 'missed' if area_differs else 'failed_with_agreeing_area'
    return {PASSES: 'found', INVALID: 'default_invalid', NO_END: 'default_exception', UNCHECKED: 'default_exception'}[kind]


def label(layout, records, limit='p95', starts=STARTS):
    """The label of one case from its complete search. The outcome and the right answer never read the layout.

    ``default_area_differs`` compares start 0's end with the passing end of the lowest M; it is None without a
    passing end, and when start 0 has no end or its outline encloses no positive area.
    """
    records = sorted(records, key=lambda r: r['index'])
    if [r['index'] for r in records] != list(range(starts)):
        raise ValueError(f'A label needs the records of starts 0 to {starts-1}, each once.')
    if len({r['count'] for r in records if 'count' in r}) > 1:
        raise ValueError('A label is for one case.')
    kinds = [end_kind(r, limit) for r in records]
    good, default = [r for r, kind in zip(records, kinds) if kind == PASSES], kinds[0]
    best, outcome = min(good, key=lambda r: r['misfit'], default=None), outcome_of(good, limit)
    differ = differs(records[0]['area'], best['area']) if best and records[0].get('area', 0) > 0 else None
    name = unique_many(default, differ) if (layout, outcome) == ('many', 'unique') else NAMES[layout, outcome]
    areas = [r['area'] for r in good]
    return dict(label=name, outcome=outcome, right_answer=right_answer(outcome, default == PASSES), limit=limit,
                default_kind=default, default_passes=default == PASSES, default_area_differs=differ, passing=len(good),
                ends={kind: kinds.count(kind) for kind in KINDS}, area_range=[min(areas), max(areas)] if good else None,
                lowest_misfit=best['index'] if best else None)
