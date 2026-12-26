"""Checks where a mistake would change an answer: the user's formula, the reading of a pool, the data and the errors.

    PYTHONPATH=solvers:. python -m pytest experiments/choose_next_pair/test_rules.py -q
"""
import numpy as np

from experiments.choose_next_pair import rules as R
from experiments.choose_next_pair import scene as S
from experiments.choose_next_pair import score as E
from experiments.choose_next_pair import table as T


def direct(A, J, d):
    """The Profiled Gap by plain least squares on the stacked system, one candidate at a time."""
    out = []
    for block, gap in zip(J, d):
        whole, right = np.vstack((A, block)), np.r_[np.zeros(len(A)), gap]
        v = np.linalg.lstsq(whole, right, rcond=None)[0]
        out.append(np.sum((whole@v-right)**2))
    return np.array(out)


def test_profiled_gap_is_the_least_squares_minimum_and_the_formula():
    generator = np.random.default_rng(1)
    A, J, d = generator.normal(size=(30, 10)), generator.normal(size=(7, 10, 10)), generator.normal(size=(7, 10))
    A[:, -1] *= 1e-3                                                             # columns of other sizes, as metres and log permittivity
    found = R.profiled(A, J, d)
    np.testing.assert_allclose(found, direct(A, J, d), rtol=1e-9)
    H = A.T@A                                                                    # the user's second form, H with an inverse
    written = [gap@np.linalg.solve(np.eye(10)+block@np.linalg.solve(H, block.T), gap) for block, gap in zip(J, d)]
    np.testing.assert_allclose(found, written, rtol=1e-8)


def test_profiled_gap_when_the_measured_rows_leave_directions_free():
    generator = np.random.default_rng(2)
    A, J, d = generator.normal(size=(4, 10)), generator.normal(size=(5, 4, 10)), generator.normal(size=(5, 4))
    np.testing.assert_allclose(R.profiled(A, J, d), 0, atol=1e-12)               # 8 rows, 10 numbers: v reaches any d_a
    A = np.vstack((A, A, generator.normal(size=(3, 10))))                        # rank 7: 3 directions are free
    J, d = generator.normal(size=(5, 6, 10)), generator.normal(size=(5, 6))
    found = R.profiled(A, J, d)
    np.testing.assert_allclose(found, direct(A, J, d), rtol=1e-9)
    assert (found > 1e-6).all() and (found < np.einsum('cr,cr->c', d, d)).all()


def test_held_directions_leave_the_quantity():
    g = np.random.default_rng(3).normal(size=10)
    Z = R.held_back(g)
    assert Z.shape == (10, 9)
    np.testing.assert_allclose(g@Z, 0, atol=1e-14)
    np.testing.assert_allclose(Z.T@Z, np.eye(9), atol=1e-14)


def record(q, M, start, passes=True, valid=True):
    return dict(q=list(q), M=M, start=start, passes=passes, valid=valid)


def test_judge_reads_the_pool_from_the_data_alone():
    circle = lambda radius: np.r_[0., 0., radius, np.zeros(6), np.log(9.)]
    pool = [record(circle(.030), 12., 0), record(circle(.031), 10., 1), record(circle(.040), 11., 2), record(circle(.020), 9., 3, passes=False),
            record(circle(.050), np.nan, 4, valid=False)]
    said = R.judge(pool)
    assert (said['first'], said['rival'], said['passing'], said['valid']) == (3, None, 3, 4)   # the answer fails the check: no gap rule
    pool[3] = record(circle(.020), 13., 3)
    said = R.judge(pool)
    assert (said['first'], said['rival'], said['two_answers'], said['first_has_rival']) == (1, 3, True, True)   # the farthest in log area
    assert R.judge(pool[:2])['triggered'] is False                               # two states, the same answer
    assert R.judge([pool[4]])['first'] is None


def test_noise_is_fixed_by_the_pair_and_reads_no_other_value():
    noise = T.unit_noise(5)
    np.testing.assert_array_equal(noise, noise.transpose(0, 2, 1))
    assert not np.array_equal(noise, T.unit_noise(6))
    pairs = S.all_pairs(6)
    assert len(pairs) == 66 and S.check_pairs(pairs) is not None
    np.testing.assert_allclose(R.apart([[0, 6]], [[6, 0], [0, 12], [70, 6]])[0], [0, 6, 2])


def test_errors_of_circles():
    small, large = S.State.circle(.01+.02j, .03, 9.), S.State.circle(.01+.02j, .03*np.sqrt(1.3), 9.)
    found = E.errors(large, small)
    np.testing.assert_allclose([found['area_error'], found['excess'], found['missing']], [.3, .3, 0], atol=1e-9)
    np.testing.assert_allclose(found['image_error'], np.sqrt(.3), atol=1e-9)
    assert E.differs(small, large) and not E.differs(small, S.State.circle(0, .031, 9.))
    assert E.errors(small, small)['image_error'] < 1e-12


def test_aimed_rule_picks_a_close_pair_on_the_fitted_side_in_an_unseen_direction():
    candidates, pairs = S.all_pairs(2), np.array([[0, 2], [24, 26]])
    q = np.r_[0.08*np.cos(np.radians(100)), 0.08*np.sin(np.radians(100)), .03, np.zeros(6), np.log(9.)]   # the answer sits towards 100 degrees
    scores = R.aimed_scores(q, pairs, candidates)
    best = candidates[R.pick(scores, candidates, pairs)]
    assert S.separation([best])[0] == R.CLOSE and best.tolist() == [18, 20]      # 95 degrees is nearest; 125 is seen, as is 5
    assert np.isfinite(scores).sum() == 36-2*5                                   # 36 close pairs, less those within 30 degrees of 5 or 125
    np.testing.assert_allclose(np.angle(R.direction([[0, 2], [70, 0], [0, 36]])[:2], deg=True), [5, -5], atol=1e-9)


def test_label_information_runs_from_nothing_to_log_two():
    found = R.label_information([0., 1., 4., 400.])
    np.testing.assert_allclose(found[[0, 3]], [0, np.log(2)], atol=1e-6)
    assert found[0] < found[1] < found[2] < found[3]
    np.testing.assert_allclose(found[2], 0.3371, atol=2e-3)                      # two signals 2 sd apart: 0.4864 bits


def test_overlap_never_raises_and_the_grid_count_agrees_with_the_exact_areas():
    from experiments.choose_next_pair import score as E
    a, b = S.state(np.r_[0., 0., .03, np.zeros(6), np.log(9.)]), S.state(np.r_[.01, 0., .03, .004, 0, .003, 0, 0, .002, np.log(7.)])
    exact = E._parts(a, b)
    np.testing.assert_allclose(E._raster(E.polygon(a), E.polygon(b)), exact, rtol=0, atol=2e-3*a.area)
    crossing = S.state(np.r_[0., 0., .01, .03, 0, .03, .02, 0, .03, np.log(9.)])                          # an outline that crosses itself
    assert not E.polygon(crossing).is_valid
    parts = E._parts(crossing, a)
    assert all(np.isfinite(parts)) and min(parts) >= 0 and np.isfinite(E.image_distance(crossing, a))
    assert np.isclose(E._parts(a, a)[2], E.polygon(a).area, rtol=1e-9) and E._parts(a, a)[0] < 1e-9*a.area


def test_committee_of_two_orders_the_candidates_as_the_gap_and_saturates():
    generator = np.random.default_rng(5)
    gaps = generator.uniform(0, 30, size=40)
    two = np.zeros((2, 2, 40))
    two[0, 1] = two[1, 0] = gaps
    found = R.told_apart(two)
    assert (np.argsort(found) == np.argsort(gaps)).all() and found.max() < np.log(2)
    far = np.full((4, 4, 3), 1e4)
    far[np.arange(4), np.arange(4)] = 0
    np.testing.assert_allclose(R.told_apart(far), np.log(4), atol=1e-9)
    np.testing.assert_allclose(R.told_apart(np.zeros((3, 3, 5))), 0, atol=1e-12)
    # three states: a pair that splits all three beats a pair that splits one from two with a far larger gap
    three = np.zeros((3, 3, 2))
    three[:, :, 0] = 40*(1-np.eye(3))
    three[0, 1:, 1] = three[1:, 0, 1] = 4000
    found = R.told_apart(three)
    assert found[0] > found[1]
