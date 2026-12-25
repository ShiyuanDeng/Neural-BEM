"""Checks of outcomes, groups, weights and rows on made-up records; no solve.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_pools.py -q
"""
import json

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import refit as R          # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import pools as P
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import line_scene as S

H1 = np.diag([1e6]*7+[1e4])                                             # 1 mm and 0.01 in log permittivity


def circle(radius=0.03, x=0., permittivity=9.):
    return np.array([x, 0.12, radius, 0, 0, 0, 0, np.log(permittivity)])


def line(q, S_=20., H=H1, outcome=R.CANDIDATE, stored_area=None, reason=None, stored_S=25.):
    q = np.asarray(q, float)
    area = F.state(q, F.A).area
    end = dict(q=q.tolist(), S=S_, S_fine=S_, area=area, H=np.asarray(H).tolist(), outcome=outcome, check_reason=reason)
    return dict(outcome=outcome, counts='nearest', ends=dict(nearest=end), start_problems=dict(nearest=None, cut='crosses itself'), stored_area=stored_area or area,
                stored_S=stored_S, stored_S_fine=stored_S+1)


NO_START = dict(outcome=R.NO_START, counts=None, ends={}, start_problems=dict(nearest='crosses itself', cut='crosses itself'), stored_area=1e-3)


def check(a_line, H_fine=None, S_fine=None, **changes):
    """The local check that a perfectly linear model would give at the line's end."""
    end = P.end_of(a_line)
    q, H = np.array(end['q']), np.array(end['H'])
    point = dict(allowed=True, rise_over_predicted=1.)
    record = dict(minimum=True, reason=None, q=end['q'], S=end['S'], S_fine=end['S'] if S_fine is None else S_fine, H=H.tolist(),
                  H_fine=(H if H_fine is None else np.asarray(H_fine)).tolist(), area=end['area'],
                  permittivity=float(np.exp(q[-1])), count=40, probes=[point]*16, end_points=[point]*4,
                  largest_sd_move_over_radius=0.05, sd_log_permittivity=0.01)
    return dict(record, **changes)


def at_nearest(checks):
    """{name: check} as ``pools`` takes them: by the name and the start."""
    return {(name, 'nearest'): one for name, one in checks.items()}


def read(lines, **changes):
    groups, _ = P.group(lines)
    return P.read_pool(lines, at_nearest({one['first']: check(lines[one['first']], **changes) for one in groups}), F.A)


def flat(reading, resolution='fit'):
    return reading['readings'][resolution]['densities'][P.FLAT]


# --- groups ------------------------------------------------------------------------------------------

def test_groups_open_in_order_of_S_and_then_of_the_name():
    step = 0.06e-3*np.eye(8)[0]                                         # 0.06 standard deviations
    q = circle()
    lines = dict(c=line(q+2*step, 20.2), b=line(q+step, 20.1), a=line(q, 20.0))
    groups, multiple = P.group(lines)
    assert [g['members'] for g in groups] == [['a', 'b'], ['c']]        # c is 0.12 from a; that it is 0.06 from b does not count
    assert np.isclose(groups[0]['widest'], 0.06) and multiple == []
    lines = dict(b=line(q, 20.), a=line(q+step, 20.), z=line(q+0.5*step, 20.))       # equal S: the name decides
    assert P.group(lines)[0][0] == dict(first='a', members=['a', 'b', 'z'], widest=pytest.approx(0.06))


def test_a_candidate_between_two_groups_joins_the_first_and_is_recorded():
    step, q = 0.08e-3*np.eye(8)[0], circle()
    lines = dict(a=line(q, 20.), b=line(q+2*step, 20.1), c=line(q+step, 20.2))
    groups, multiple = P.group(lines)
    assert [g['members'] for g in groups] == [['a', 'c'], ['b']] and multiple == [('c', ['a', 'b'])]
    assert P.group(dict(a=lines['a']))[1] == []


def test_the_distance_is_measured_in_the_first_members_H():
    q, step = circle(), 0.05e-3*np.eye(8)[0]
    sharp = np.diag([1e8]*7+[1e4])                                      # the same step is 0.5 standard deviations here
    assert len(P.group(dict(a=line(q, 20.), b=line(q+step, 21., sharp)))[0]) == 1
    assert len(P.group(dict(a=line(q, 20., sharp), b=line(q+step, 21.)))[0]) == 2


def test_only_candidates_are_grouped():
    lines = dict(a=line(circle(), outcome=R.EDGE), b=NO_START, c=line(circle(), 90., outcome=R.FAILS_CHECK))
    assert P.group(lines) == ([], [])


# --- outcomes and the status of a pool -----------------------------------------------------------------

def test_a_failed_first_member_takes_its_whole_group_with_it():
    lines = dict(a=line(circle(), 20.), b=line(circle(), 20.), c=line(circle(0.036), 22.))
    checks = dict(a=check(lines['a'], minimum=False, reason='a small step descends'), c=check(lines['c']))
    reading = P.read_pool(lines, at_nearest(checks), F.A)
    assert reading['status'] == P.PARTIAL and reading['outcomes'] == {R.NO_MINIMUM: 2, R.CANDIDATE: 1}
    assert reading['reasons'] == {'no minimum: a small step descends': 2}
    assert [g['first'] for g in reading['groups']] == ['c'] and reading['pairs'] == [] and flat(reading)['row'] == 5
    assert flat(reading)['weights'] == [1.]


def test_complete_partial_empty():
    good, failed = line(circle()), line(circle(), 90., outcome=R.FAILS_CHECK, reason=R.FINE_MISSING)
    assert read(dict(a=good))['status'] == P.COMPLETE
    partial = read(dict(a=good, b=failed, c=NO_START))
    assert partial['status'] == P.PARTIAL and partial['reasons'] == {
        'minimum that fails the check: fine check not available': 1, 'no allowed start': 1}
    empty = P.read_pool({}, {}, F.A)
    assert (empty['status'], flat(empty)['row'], flat(empty)['weights'], empty['trusted']) == (P.EMPTY, P.EMPTY, None, None)
    nothing = read(dict(a=NO_START))
    assert nothing['status'] == P.PARTIAL and nothing['groups'] == [] and flat(nothing)['row'] == 5
    assert flat(nothing)['weights'] is None and flat(nothing)['supported_answer'] is None
    json.dumps([partial, empty, nothing], allow_nan=False)


# --- weights ------------------------------------------------------------------------------------------

def test_weights_by_hand():
    small, large = circle(0.030), circle(0.036)                         # areas 1.44 apart
    lines = dict(a=line(small, 20.), b=line(large, 22., 4*H1))          # det H is 4^8 times larger: exp(-1)/2^8
    reading = read(lines)
    odds = np.exp(1)*2**8
    np.testing.assert_allclose(flat(reading)['weights'], [odds/(1+odds), 1/(1+odds)])
    assert np.isclose(flat(reading)['w2'], 1/(1+odds)) and np.isclose(flat(reading)['log_odds'], np.log(odds))
    size = reading['readings']['fit']['densities'][P.SIZE]
    assert np.isclose(size['log_odds'], np.log(odds)+7*np.log(1.2))
    simulation = reading['readings']['fit']['densities'][P.SIMULATION]
    assert np.isclose(simulation['log_odds'], np.log(odds)+4*np.log(1.2))


def test_each_resolution_uses_its_own_S_and_H():
    lines = dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 20.))
    checks = dict(a=check(lines['a'], S_fine=24.), b=check(lines['b'], S_fine=20., H_fine=9*H1))
    reading = P.read_pool(lines, at_nearest(checks), F.A)
    assert np.allclose(flat(reading)['weights'], 0.5) and reading['readings']['fit']['best'] == 'a'
    odds = np.exp(2)*3.**-8                                             # b over a: lower S, larger H
    np.testing.assert_allclose(flat(reading, 'fine')['weights'], [1/(1+odds), odds/(1+odds)])
    assert reading['readings']['fine']['best'] == 'b'
    assert np.isclose(reading['readings']['fine']['width'], reading['readings']['fit']['width']/3*0.030/0.036)      # in log area, so over the radius


def test_w2_is_the_strongest_weaker_member_of_a_differing_pair():
    areas = np.array([1., 1.2, 1.5, 3.])
    assert P.pairs(areas) == [(2, 0), (3, 0), (3, 1), (3, 2)]
    assert P.second_side([0.5, 0.3, 0.15, 0.05], areas) == (0.15, (0, 2))          # 0.3 differs from the light one only
    assert P.second_side([0.1, 0.1, 0.8, 0.], areas)[1] == (2, 0) and P.second_side([0.5, 0.5], [1., 1.2]) == (None, None)
    assert P.pairs([1., 1.3]) == [(1, 0)]


def test_the_classes_of_step_4():
    of = lambda w2, status=P.COMPLETE, candidates=True, supported=True: P.class_of(status, candidates, supported, w2)
    assert [of(v) for v in (0.050000000001, 0.05, 0.010000000001, 0.01, 0.00999, 0.)] == [
        P.ABOVE_HEAVY, P.ABOVE_NEGLIGIBLE, P.ABOVE_NEGLIGIBLE, P.AT_NEGLIGIBLE, P.BELOW, P.BELOW]
    assert of(None) == P.NO_PAIR and of(None, P.PARTIAL) == of(None, P.PARTIAL, False, False) == P.NONE_FOUND            # a partial pool claims no absence
    assert of(None, supported=False) == P.NO_SUPPORT and of(None, P.EMPTY, False, False) == P.NO_END
    reading = read(dict(a=line(circle()), c=line(circle(), outcome=R.EDGE)))
    assert (flat(reading)['row'], flat(reading)['class']) == (5, P.NONE_FOUND)


def test_the_saved_pair():
    pair = lambda S_a, S_b: flat(read(dict(a=line(circle(0.030), S_a), b=line(circle(0.036), S_b))))['pair']
    assert pair(20., 21.) == dict(heavier='a', lighter='b', equal=False) and pair(21., 20.) == dict(heavier='b', lighter='a', equal=False)
    assert pair(20., 20.)['equal'] is True and flat(read(dict(a=line(circle()))))['pair'] is None


def test_a_numerical_failure_is_never_a_weight():
    good = check(line(circle()))
    for change in (dict(S=float('nan')), dict(H=np.zeros((8, 8)).tolist()), dict(H=np.diag([-1e6]+[1e6]*6+[1e4]).tolist()), dict(H=np.full((8, 8), np.nan).tolist())):
        with pytest.raises(ValueError, match='No weight'):
            P.weigh([good, dict(good, **change)], F.A, P.FLAT)


def test_very_unlikely_groups_do_not_break_the_sums():
    reading = read(dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 20.+4000)))
    assert flat(reading)['weights'] == [1., 0.] and flat(reading)['w2'] == 0. and np.isclose(flat(reading)['log_odds'], 2000)
    json.dumps(reading, allow_nan=False)


# --- densities ---------------------------------------------------------------------------------------

def test_the_density_of_the_simulation_by_draws():
    """The share of drawn objects in two cells of q against the density: drawn as ``draw_truth`` draws them."""
    q = np.array([0., 0.12, 0.025, 0.002, 0, 0.001, 0, np.log(6.)])
    other = np.array([0., 0.12, 0.035, 0.002, 0, 0.001, 0, np.log(12.)])
    ratio = np.exp(P.log_density(other, F.A, P.SIMULATION)-P.log_density(q, F.A, P.SIMULATION))
    assert np.isclose(ratio, 2*(0.025/0.035)**4)
    generator = np.random.default_rng(5)
    n = 4_000_000
    radius, permittivity = generator.uniform(*S.RADIUS, n), generator.uniform(*S.PERMITTIVITY, n)
    ellipse, lobes = (radius*f*np.sqrt(generator.uniform(size=n)) for f in (S.ELLIPSE_FRACTION, S.SECOND_FRACTION))
    count = lambda p: np.sum((abs(radius-p[2]) < 1e-3) & (abs(np.log(permittivity)-p[7]) < 0.05) & (ellipse < 0.005) & (lobes < 0.0025))
    assert np.isclose(count(other)/count(q), ratio, rtol=0.06)


def test_the_support_of_the_simulation():
    inside = np.array([0.05, 0.10, 0.03, 0.005, 0.005, 0.003, 0, np.log(9.)])
    assert np.isfinite(P.log_density(inside, F.A, P.SIMULATION))
    for k, value in ((0, 0.11), (1, 0.07), (2, 0.041), (7, np.log(4.9)), (7, np.log(16.1)), (3, 0.0105), (5, 0.0046)):
        outside = inside.copy()
        outside[k] = value
        assert P.log_density(outside, F.A, P.SIMULATION) == -np.inf and np.isfinite(P.log_density(outside, F.A, P.SIZE))
    with pytest.raises(ValueError):
        P.log_density(np.zeros(10), F.D, P.SIZE)
    assert P.log_density(np.zeros(10), F.D, P.FLAT) == 0


def test_the_gradients_of_the_support_edges():
    q = np.array([0.05, 0.10, 0.03, 0.005, 0.004, 0.003, -0.001, np.log(9.)])
    for i, (_, _, gradient) in enumerate(P.support_edges(q)):
        difference = [(P.support_edges(q+h)[i][1]-P.support_edges(q-h)[i][1])/2e-7 for h in 1e-7*np.eye(8)]
        np.testing.assert_allclose(gradient, difference, atol=1e-6)


def test_near_an_edge_of_the_support_on_either_side():
    H = np.diag([1e6]*7+[1e4])
    for x, near in ((0.0985, ['x high']), (0.1015, ['x high']), (0.0975, []), (0.1025, [])):       # 1 mm is one standard deviation
        assert P.near_support_edges(circle(x=x), H) == near
    lobes = circle()
    lobes[5] = 0.15*0.03-1.9e-3                                         # the room 0.15 r - |c| has standard deviation 1.011 mm
    assert P.near_support_edges(lobes, H) == ['three-lobed part']


def test_no_supported_answer():
    lobed = circle()
    lobed[5] = 0.16*0.03
    reading = read(dict(a=line(lobed, H=4*H1)))
    simulation = reading['readings']['fit']['densities'][P.SIMULATION]
    assert (simulation['supported_answer'], simulation['weights'], simulation['w2'], simulation['row']) == (False, None, None, None)
    assert flat(reading)['row'] == 4 and flat(reading)['supported_answer']
    big = lobed*np.r_[1, 1, np.full(5, 1.2), 1]
    reading = read(dict(a=line(big, 25.), b=line(circle(), 20.)))       # one side in the support: its rival has weight 0
    simulation = reading['readings']['fit']['densities'][P.SIMULATION]
    assert simulation['weights'] == [1., 0.] and (simulation['w2'], simulation['row'], simulation['supported']) == (0., 2, 1)
    assert simulation['log_odds'] == P.INFINITE and flat(read(dict(a=line(circle()))))['log_odds'] is None


# --- rows --------------------------------------------------------------------------------------------

def test_the_rows_in_the_plans_order():
    small, large, failed = line(circle(0.030), 20.), line(circle(0.036), 21.), line(circle(), outcome=R.EDGE)
    unlikely = line(circle(0.036), 30.)
    assert flat(read(dict(a=small, b=large)))['row'] == 1
    partial = read(dict(a=small, b=large, c=failed))                    # a pair found is a fact, also in a partial pool
    assert (flat(partial)['row'], partial['status'], partial['pairs']) == (1, P.PARTIAL, [['a', 'b']])
    assert flat(read(dict(a=small, b=unlikely)))['row'] == flat(read(dict(a=small, b=unlikely, c=failed)))['row'] == 2
    assert flat(read(dict(a=small, c=failed)))['row'] == 5
    assert flat(read(dict(a=small)))['row'] == 4
    close = read(dict(a=small, b=line(circle(0.033), 20.)))             # two groups 1.21 apart: no differing pair
    assert flat(close)['row'] == 4 and len(close['groups']) == 2 and np.isclose(close['area_span'], 1.21)
    assert flat(close)['w2'] is None and np.isclose(flat(close)['second'], 0.5)


def test_width_by_hand_and_its_limit():
    q = circle(0.03)                                                    # log area = 2 log r: its sd is 2 sd(r) / r
    for sd_r, row in ((1.01e-3, 3), (1.00e-3, 4)):                      # full widths 0.264 and 0.261 against 0.2624
        reading = read(dict(a=line(q, H=np.diag([1e6, 1e6, sd_r**-2, 1e6, 1e6, 1e6, 1e6, 1e4]))))
        assert np.isclose(reading['readings']['fit']['width'], 4*1.96*sd_r/0.03) and flat(reading)['row'] == row
    at = np.log(1.3)
    assert [P.row_of(P.COMPLETE, False, dict(w2=None), w) for w in (at, np.nextafter(at, 0))] == [3, 4]
    span = P.passing_span(dict(count=40, S=20.), 2*1.96*0.05)
    assert np.isclose(span, np.exp(2*np.sqrt(C.LIMITS['p95'](40)-20)*0.05))


def test_the_rows_limits_are_strict():
    assert P.row_of(P.PARTIAL, True, dict(w2=0.05), 1.) == 2 and P.row_of(P.PARTIAL, True, dict(w2=0.0501), 1.) == 1


# --- trust -------------------------------------------------------------------------------------------

def test_trust():
    good = check(line(circle()))
    assert P.distrust(good) == []
    with_probe = lambda key, **change: dict(good, **{key: good[key][:-1]+[dict(good[key][0], **change)]})
    for key, name in (('probes', 'probe'), ('end_points', 'end point')):
        assert P.distrust(with_probe(key, allowed=False, rise_over_predicted=None)) == [f'{name} not allowed']
        assert P.distrust(with_probe(key, rise_over_predicted=None)) == [f'{name} not solved']
        assert P.distrust(with_probe(key, rise_over_predicted=-0.1)) == [f'{name} below the candidate', f'{name} rise outside 0.5 to 2']
        assert P.distrust(with_probe(key, rise_over_predicted=2.01)) == P.distrust(with_probe(key, rise_over_predicted=0.49)) == [f'{name} rise outside 0.5 to 2']
        assert P.distrust(with_probe(key, rise_over_predicted=2.)) == P.distrust(with_probe(key, rise_over_predicted=0.5)) == []
    assert P.distrust(dict(good, largest_sd_move_over_radius=0.16)) == ['normal move beyond 30% of the radius']
    assert P.distrust(dict(good, sd_log_permittivity=1.)) == ['permittivity range beyond 4.2 to 60']
    lines = dict(a=line(circle(0.030)), b=line(circle(0.036)))
    checks = dict(a=check(lines['a']), b=check(lines['b'], sd_log_permittivity=1.))
    reading = P.read_pool(lines, at_nearest(checks), F.A)
    assert reading['trusted'] is False and [g['distrust'] == [] for g in reading['groups']] == [True, False]


def test_refits_that_end_away_from_their_stored_end():
    reading = read(dict(a=line(circle(0.03)), b=line(circle(0.03), stored_area=np.pi*0.026**2)))
    assert reading['ends_moved_apart'] == 1


def test_gaps():
    lines = dict(a=line(circle(), 20., stored_S=19.), b=line(circle(), 20.+1e-9, stored_S=24.), c=line(circle(), outcome=R.EDGE, stored_S=40.))
    found = P.gaps(lines, read(lines))['fit']
    assert found['stored'] == dict(ends=3, above_c95_1=2, above_c95_p=1, negative=0, lowest=0., median=5., highest=21.)
    assert found['across'] == dict(ends=3, above_c95_1=2, above_c95_p=1, negative=1, lowest=-1., median=4., highest=20.)
    assert found['candidates']['ends'] == 2 and found['candidates']['highest'] < 1e-8
    assert P.gaps(lines, read(lines))['fine']['across']['lowest'] == 0.
    failed = dict(c=lines['c'])
    assert P.gaps(failed, read(failed))['fit']['across'] is None and P.gaps({}, read({}))['fit']['stored'] is None


def test_a_member_below_its_first_member_gives_no_negative_gap():
    lines = dict(a=line(circle(), 20., stored_S=24.), b=line(circle(), 20.+1e-9, stored_S=24.))
    P.end_of(lines['b'])['S_fine'] = P.end_of(lines['a'])['S_fine']-1e-6            # the order turns at twice the resolution
    reading = read(lines)
    assert reading['groups'][0]['first'] == 'a' and reading['groups'][0]['members'] == ['a', 'b']
    found = P.gaps(lines, reading)
    for resolution in P.RESOLUTIONS:
        assert found[resolution]['candidates']['negative'] == 0 and found[resolution]['candidates']['lowest'] == 0.
    assert np.isclose(found['fine']['candidates']['highest'], 1e-6, rtol=1e-3)
    assert found['fine']['across']['lowest'] == lines['a']['stored_S_fine']-reading['groups'][0]['S_fine']       # still against the best candidate


def test_the_end_that_a_label_rests_on():
    of = lambda **areas: {name: dict(stored_area=a) for name, a in areas.items()}
    assert P.rare_ends(of(a=1., b=1.1, c=1.5)) == ['c'] and P.rare_ends(of(a=1., b=1.1)) == [] and P.rare_ends({}) == []
    assert P.rare_ends(of(a=1., b=1.5)) == ['a', 'b'] and P.rare_ends(of(a=1., b=1., c=1.5, d=1.5)) == []


def test_the_rules_question():
    heavy = read(dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 21.)))
    light = read(dict(a=line(circle(0.030), 20.), b=line(circle(0.036), 30.)))
    assert P.heavy_pair(heavy) and not P.heavy_pair(light) and not P.heavy_pair(P.read_pool({}, {}, F.A))


# --- settling in rounds -----------------------------------------------------------------------------------

BAD = dict(minimum=False, reason='a small step descends')


def two_starts(q, S_=20.):
    return dict(line(q, S_), start_problems=dict(nearest=None, cut=None))


def retry(q, S_=20., outcome=R.CANDIDATE):
    return dict(start='cut', outcome=outcome, end=P.end_of(line(q, S_, outcome=outcome)))


def test_settling_names_what_it_needs_and_stops_there():
    lines = dict(a=two_starts(circle(), 19.), b=two_starts(circle()), c=line(circle(0.036), 22.))
    assert P.settle(lines, {}, {}) == dict(needs=[('check', 'a', 'nearest'), ('check', 'c', 'nearest')])
    checks = at_nearest(dict(a=check(lines['a'], **BAD)))
    assert P.settle(lines, checks, {})['needs'] == [('check', 'c', 'nearest')]                     # no retry before the round's checks are there
    checks['c', 'nearest'] = check(lines['c'])
    assert P.settle(lines, checks, {})['needs'] == [('retry', 'a', 'cut'), ('retry', 'b', 'cut')]
    retries = dict(a=retry(circle(0.033)), b=retry(circle(), outcome=R.EDGE))
    assert P.settle(lines, checks, retries)['needs'] == [('check', 'a', 'cut')]
    with pytest.raises(ValueError, match='not settled: it needs check a cut'):
        P.read_pool(lines, checks, F.A, retries=retries)
    checks['a', 'cut'] = check(P.with_retry(lines['a'], retries['a']) | dict(ends=dict(cut=retries['a']['end'])))
    settled = P.settle(lines, checks, retries)
    assert settled['needs'] == [] and settled['checks'] == [('a', 'nearest'), ('c', 'nearest'), ('a', 'cut')] and settled['retries'] == ['a', 'b']
    assert settled['ends']['a'] == dict(outcome=R.CANDIDATE, reason=None, counts='cut', retry=R.CANDIDATE, rejected=[['nearest', BAD['reason']]])
    assert settled['ends']['b'] == dict(outcome=R.NO_MINIMUM, reason=BAD['reason'], counts='nearest', retry=R.EDGE, rejected=[['nearest', BAD['reason']], ['cut', R.EDGE]])
    assert lines['a']['counts'] == 'nearest' and list(lines['a']['ends']) == ['nearest']           # the first refit's line is not touched
    reading = P.read_pool(lines, checks, F.A, retries=retries)
    assert reading['status'] == P.PARTIAL and [(g['first'], g['start']) for g in reading['groups']] == [('a', 'cut'), ('c', 'nearest')]


def test_a_retry_that_fails_its_check_too_ends_there():
    lines = dict(a=two_starts(circle()))
    retries, checks = dict(a=retry(circle(0.036))), {('a', 'nearest'): check(lines['a'], **BAD)}
    checks['a', 'cut'] = dict(checks['a', 'nearest'], reason='predicted drop above 1e-6 at twice the resolution')
    reading = P.read_pool(lines, checks, F.A, retries=retries)
    assert reading['status'] == P.PARTIAL and reading['groups'] == [] and reading['ends']['a']['reason'] == checks['a', 'cut']['reason']
    assert [start for start, _ in reading['ends']['a']['rejected']] == ['nearest', 'cut']


def test_a_pool_reads_a_retry_only_when_its_own_rounds_asked():
    """``z`` is the first member of the larger pool, and its check fails. In the smaller pool ``a`` stands on its first refit."""
    lines = dict(a=two_starts(circle(), 20.), z=two_starts(circle(), 19.))
    retries = dict(a=retry(circle(0.036)), z=retry(circle(0.036), 21.))
    checks = {('z', 'nearest'): check(lines['z'], **BAD), ('a', 'nearest'): check(lines['a']), ('a', 'cut'): check(dict(counts='cut', ends=dict(cut=retries['a']['end'])))}
    small, large = P.read_pool(dict(a=lines['a']), checks, F.A, retries=retries), P.read_pool(lines, checks, F.A, retries=retries)
    assert small['ends']['a']['counts'] == 'nearest' and small['retries'] == [] and small['checks'] == [('a', 'nearest')]
    assert large['ends']['a']['counts'] == 'cut' and large['retries'] == ['z', 'a'] and large['checks'] == [('z', 'nearest'), ('a', 'cut')]
    assert P.gaps_of_ends(lines, large, retries)['fit']['candidates'] == dict(a=0., z=1.)
