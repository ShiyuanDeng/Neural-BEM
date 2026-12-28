"""Small checks for the continuous selector and off-grid data path. CPU only."""
import numpy as np
import pytest

from bem_inverse import mie_localize
from experiments.benchmark import scenes as benchmark

from . import compare_continuous as comparison
from . import continuous as C
from . import continuous_data as D
from . import fitter as X
from . import model as M
from . import rules as R
from . import scene as S
from . import table as T


def test_angle_pairs_wrap_allow_coincidence_and_reject_reverse_repeats():
    angles = S.AnglePairs([(-0.125, 360.), (12., 12.), (12., 12.000001)])
    np.testing.assert_array_equal(angles.degrees, [[0., 359.875], [12., 12.], [12., 12.000001]])
    np.testing.assert_allclose(np.abs(angles.positions()), S.RING_RADIUS)
    with pytest.raises(ValueError, match='once'):
        S.AnglePairs([[360., 13.5], [13.5, 0.]])
    for bad in ([], [[np.nan, 1.]], [0., 45.], [[1., 2., 3.]]):
        with pytest.raises(ValueError):
            S.AnglePairs(bad)


def test_scattered_readings_match_exact_disc_and_have_noise_at_every_gap():
    disc = benchmark.truth_fixture('circle')
    ring = D.Ring(disc, 4.)
    pairs = S.AnglePairs([(33.456, 33.456), (359.999999, 0.), (11.123, 24.831)])
    antenna = D.acquisition(pairs)
    exact = np.array([mie_localize.paired_data(
        S.wavenumber(f)*S.LENGTH, 4., [disc.coefficients[1]], [abs(disc.coefficients[2])],
        antenna.sources, antenna.receivers, 40)[0, 0] for f in S.FREQUENCIES_HZ])
    clean, draw = ring.signal(pairs), D.noise(0, 0)
    np.testing.assert_allclose(clean, exact, atol=1e-12, rtol=1e-9)
    assert np.all(np.abs(draw) > 0)
    np.testing.assert_allclose(ring.measure(pairs, draw)-clean, draw[:, :3], atol=1e-16)
    np.testing.assert_array_equal(ring.measure(S.AnglePairs(pairs.degrees[:2]), draw),
                                  ring.measure(pairs, draw)[:, :2])
    assert not np.array_equal(draw, D.noise(0, 1))


def test_fitter_handles_both_integer_indices_and_physical_angles_in_one_batch():
    q = np.r_[0., 0., .05, np.zeros(6), np.log(8.)]
    grid = np.array([[0, 2], [24, 26]])
    angles = S.AnglePairs([(0., 10.), (120., 130.), (20.5, 20.5)])
    model = M.Model()
    batch = X._Batch([(grid, np.ones((5, 2)), T.ETA, q), (angles, np.ones((5, 3)), T.ETA, q)], model)
    expected = np.concatenate((S.positions()@[1, 1j], [S.RING_RADIUS*np.exp(1j*np.deg2rad(20.5))]))
    np.testing.assert_allclose(batch.antennas.numpy(), expected[[[0, 24, 0, 2, 26, 2], [0, 24, 72, 2, 26, 72]]])
    np.testing.assert_equal(batch.weight.numpy(), [[1, 1, 0], [1, 1, 1]])


def test_gain_and_old_grid_pick_match_original_table_calculation():
    model = M.Model()
    q = S.numbers(S.State(benchmark.truth_fixture('kite').coefficients*S.LENGTH, 10.))
    old = np.asarray(C.INITIAL, int)//5
    grid = S.all_pairs(2)
    _, first = model.jacobian_table(q)
    past = R.stacked(first, old, T.ETA)
    minus, plus, _ = R.valley_ends(q, past, 20., len(past))
    gains = []
    for state in [q, minus, plus]:
        _, J = model.jacobian_table(state)
        gains.append(R.information(R.stacked(J, old, T.ETA), R.pair_rows(J, grid, T.ETA)))
    want = np.mean(gains, axis=0)
    score = C.Gain(model, C.INITIAL, q, 20., T.ETA)
    np.testing.assert_allclose(score(C.GRID), want, atol=1e-8, rtol=1e-8)
    assert len(C.GRID) == 630
    assert C.search(score, C.INITIAL, 'grid')['pair'] == (5*grid[R.pick(want, grid, old)]).tolist()


@pytest.mark.parametrize('target', [(39.127, 39.127), (359.35, 2.015), (37.235, 166.762)])
def test_optimizer_finds_continuous_optima_across_the_seam_and_at_wide_gaps(target):
    def score(pairs):
        def distance(to):
            return np.sum(1.-np.cos(np.deg2rad(pairs-to)), axis=1)
        return -np.minimum(distance(target), distance(target[::-1]))

    grid, rotate, free = [C.search(score, C.INITIAL, arm) for arm in C.ARMS]
    assert rotate['gap_deg'] == pytest.approx(10.)
    assert free['gain'] >= max(grid['gain'], rotate['gain'])
    np.testing.assert_allclose(free['pair'], np.sort(target), atol=1e-4, rtol=0)
    if target[0] == target[1]:
        assert free['gap_deg'] == 0.


def test_summary_counts_missing_fits_and_requires_each_decision_once():
    rows = []
    for shape in comparison.SHAPES:
        for repeat in range(comparison.REPEATS):
            base = dict(shape=shape, repeat=repeat, seconds=0.)
            rows.append(dict(base, arm='shared', n=3))
            for arm, error in zip(C.ARMS, (.2, .15, .1)):
                for n in comparison.COUNTS:
                    rows.append(dict(base, arm=arm, n=n, valid=True,
                                     errors=dict(area_error=error), capped_area=error))
    assert comparison.summary(rows)['promising']
    rows[-1].update(valid=False, errors=None, capped_area=2.)
    result = comparison.summary(rows)
    assert not result['promising']
    assert result['arms']['free']['missing'] == 1
    assert result['differences']['free_minus_rotate']['shape_wins'] == 3
    assert result['arms']['free']['mean'] == pytest.approx((23*.1+2.)/24.)
    for bad in (rows[:-1], rows+[rows[0]]):
        with pytest.raises(ValueError, match='Missing or duplicate'):
            comparison.summary(bad)
