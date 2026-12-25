"""Checks of outcomes, flags, returned candidates and counts on made-up records; no solve.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/refit_stuck_cases/test_outcomes.py -q
"""
import numpy as np
import pytest

from experiments.refit_stuck_cases import outcomes as O                # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.test_pools import circle
from experiments.refit_stuck_cases import cases as K
from experiments.refit_stuck_cases import readings as Rd
from experiments.refit_stuck_cases.test_chain import end, local_check, work

CASE = R.Case(99, 'many', (), np.zeros(40), 1.)


def line(*ends, open_starts=()):
    names = 'nearest', 'cut'
    tried = dict(zip(names, ends))
    counts = next((n for n, one in tried.items() if one['outcome'] == R.CANDIDATE), next(iter(tried), None))
    return dict(counts=counts, outcome=tried[counts]['outcome'] if tried else R.NO_START, ends=tried, start_problems={n: None if n in tried or n in open_starts else 'crosses itself' for n in names},
                work=work(100*len(ends)), work_fine=work(5*len(ends)), seconds=float(len(ends)))


def read(*lines, fails=(), retries={}):
    """The pool of these lines. The check fails at the ends whose S is in ``fails``."""
    lines = {K.name_of(i): one for i, one in enumerate(lines)}
    ends = {(name, start): one for name, a_line in lines.items() for start, one in a_line['ends'].items()}
    ends.update({(name, retry['start']): retry['end'] for name, retry in retries.items()})
    checks = {key: dict(local_check(one['q'], F.A, CASE), S=one['S'], minimum=one['S'] not in fails, reason='it fails' if one['S'] in fails else None) for key, one in ends.items()}
    return O.read_pool(lines, checks, retries, F.A)


SMALL, LARGE = circle(0.030), circle(0.036)
STALL, PASSING_EDGE = end(LARGE, 90., R.NO_MINIMUM), end(LARGE, 21., R.EDGE, passes=True)
ABOVE, UNCHECKED = end(SMALL, 105., O.POINT_ABOVE), end(SMALL, 20., O.POINT_UNCHECKED)


@pytest.mark.parametrize('lines, outcome, flags', [
    ([line(end(SMALL)), line(end(LARGE, 21.)), line(ABOVE)], O.DIFFERING, (1, 1, 1, 0)),
    ([line(end(SMALL)), line(PASSING_EDGE)], O.RETURNED, (1, 1, 0, 0)),
    ([line(end(circle(0.030))), line(end(circle(0.031), 21.))], O.RETURNED, (1, 1, 0, 0)),              # two groups, not 1.3 apart
    ([line(STALL, PASSING_EDGE), line(ABOVE)], O.PASSING_ONLY, (1, 0, 0, 0)),                            # the second attempt is read too
    ([line(STALL, ABOVE), line(UNCHECKED)], O.ABOVE, (0, 0, 0, 0)),
    ([line(UNCHECKED), line(STALL)], O.UNCHECKED, (0, 0, 0, 0)),                                         # never evidence of S above the limit
    ([line(STALL), line()], O.NOTHING, (0, 0, 0, 0)),
    ([line()], O.NOTHING, (0, 0, 0, 0)),
    ([], O.NOTHING, (0, 0, 0, 0))])
def test_the_first_outcome_that_applies_and_the_flags(lines, outcome, flags):
    reading = read(*lines)
    assert reading['outcome'] == outcome and tuple(map(int, reading['flags'].values())) == flags
    assert (reading['returned'] is not None) == (outcome == O.RETURNED)


def test_an_end_that_the_check_rejects_is_a_passing_state():
    reading = read(line(end(SMALL)), fails=(20.,))
    assert reading['outcome'] == O.PASSING_ONLY and tuple(reading['flags'].values()) == (True, False, False, True)
    assert reading['failed_checks'] == [['start_0000', 'nearest', 'it fails']] and [p['name'] for p in reading['passing']] == ['start_0000'] and O.goes_on(reading)


def test_a_retry_counts_only_in_a_pool_that_asked_for_it():
    asks = line(end(SMALL, 19.), open_starts=('cut',))
    retry = dict(start='cut', outcome=R.CANDIDATE, end=end(SMALL, 20.), work=work(200), work_fine=work(5), seconds=3.)
    with pytest.raises(ValueError, match='not settled: it needs retry start_0000 cut'):
        read(asks, fails=(19.,))
    settled = read(asks, fails=(19.,), retries=dict(start_0000=retry))
    assert settled['outcome'] == O.RETURNED and settled['retries'] == ['start_0000'] and settled['added']['factorisations'] == 105+205+2*290
    quiet = read(asks, retries=dict(start_0000=retry))
    assert quiet['retries'] == [] and quiet['attempts'] == {R.CANDIDATE: 1} and quiet['added']['factorisations'] == 105+290


def test_the_lowest_S_and_then_the_lowest_start_is_returned():
    assert read(line(end(circle(0.030), 21.)), line(end(circle(0.031), 20.)))['returned'] == 'start_0001'
    assert read(line(end(circle(0.030), 20.)), line(end(circle(0.031), 20.)))['returned'] == 'start_0000'


def test_the_lowest_point_above_the_limit_is_sought_in_every_attempt():
    reading = read(line(STALL, end(SMALL, 104., O.POINT_ABOVE)), line(ABOVE), line(end(LARGE, 104., O.POINT_ABOVE)))
    assert (reading['lowest_above']['name'], reading['lowest_above']['start'], reading['lowest_above']['S']) == ('start_0000', 'cut', 104.)
    assert read(line(UNCHECKED))['lowest_above'] is None


def test_who_goes_on_and_what_is_carried():
    pair, edge, one = read(line(end(SMALL)), line(end(LARGE, 21.))), read(line(PASSING_EDGE)), read(line(end(SMALL)))
    assert [O.goes_on(r) for r in (pair, edge, one)] == [False, True, False]
    kept = O.carried(edge, {40: one, 100: None})
    assert (kept[40]['stopped'], kept[40]['outcome'], kept[100]['stopped'], kept[100]['outcome']) == (False, O.RETURNED, True, O.PASSING_ONLY)
    assert O.first_budget({1: edge, 2: edge, 5: one}) == 5 and O.first_budget({1: edge}) is None


def test_a_record_without_a_state_is_no_attempt_and_no_forbidden_start():
    reading = read(dict(line(), no_state=True), line())
    assert (reading['starts'], reading['without_state'], reading['no_allowed_start'], reading['attempts']) == (2, 1, 1, {})
    default = O.read_default(dict(a=dict(no_state=True, valid=False, problem='no stored state')))
    assert default['kinds'] == {O.NO_STATE: 1} and default['added'] == O.NO_COST and not default['flags'][O.DATA_PASS]


# --- the readings --------------------------------------------------------------------------------------------------

def errors(area, image, ratio=1.):
    return dict(area_error=area, image_error=image, area_ratio=ratio)


def test_the_tolerances_are_strict_and_a_wrong_return_has_named_parts():
    assert (Rd.SHAPE, Rd.IMAGE, Rd.SHOWN, Rd.BINS, Rd.DIFFERENT) == (0.10, 0.35, (0.05, 0.10, 0.23), (0.03, 0.07), 1.3)
    assert Rd.recovered(errors(.099, .349)) and not Rd.recovered(errors(.10, .1)) and not Rd.recovered(errors(.05, .35))
    assert [Rd.part_of_wrong(e) for e in (errors(.05, .35), errors(.4, .5, 1.3), errors(.4, .5, 1/1.31), errors(.2, .2))] == [Rd.SHAPE_ONLY, Rd.AT_DIFFERING_AREA, Rd.AT_DIFFERING_AREA, Rd.OTHER_WRONG]
    counts = Rd.count_standings([Rd.RECOVERED, Rd.WRONG, O.NOTHING], [errors(.04, .1), errors(.09, .5), None])
    assert counts['shape_recovered'] == 2 and counts['area_error_below'] == {'0.05': 1, '0.1': 2, '0.23': 2} and sum(counts['standings'].values()) == 3


def test_the_lines_of_the_readings():
    assert (Rd.PLANNED, Rd.MOST_MANY, Rd.HELPS, Rd.LOW_YIELD, Rd.DISCUSS) == (dict(many=87, stuck=103, truth_passes=93), 44, 52, 10, 10)
    assert [Rd.first_reading(n)['holds'] for n in (43, 44)] == [False, True]
    assert [Rd.third_reading(n)['says'] for n in (10, 11, 51, 52)] == ['low yield', 'it helps in part', 'it helps in part', 'the refit helps']
    assert [Rd.warning(w, 5)['outnumber'] for w in (5, 6)] == [False, True] and [Rd.seventh_reading(n)['discuss'] for n in (9, 10)] == [False, True]
    assert [Rd.bin_of(gap) for gap in (.0299, .03, .0699, .07)] == [0, 1, 1, 2]
    assert [Rd.verdict(*v) for v in ((False, False), (True, True), (True, False))] == [Rd.OPEN, Rd.REACHED, Rd.MISSED]


def test_four_counts():
    main, other = dict(a=1, b=1, c=0, d=0), dict(a=1, b=0, c=1, d=0)
    assert Rd.four_counts(main, other, 'abcd', lambda readings, c: readings[c]) == dict(zip(Rd.FOUR, (1, 1, 1, 1)))
