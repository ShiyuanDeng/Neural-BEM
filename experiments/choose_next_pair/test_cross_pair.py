"""Small checks of reciprocal rows, common draws and joint gain. No fits."""
import numpy as np

from . import cross_pair as X


def test_twin_links_and_role_order():
    sites = list(X.C.INITIAL_10) + [(320., 320.), (45., 45.), (359.9999, .0001)]
    four = X.layout(sites[:4])
    five = X.layout(sites[:5])
    assert len(four.links) == 16 and len(five.links) == 25 and five.exact == 24
    assert (3, 4) in five.slots and (4, 3) in five.slots
    assert five.links[:16] == four.links
    assert (320., 10.) in four.links and (0., 320.) in four.links
    assert len(X.layout(sites).links) == 36 and X.layout(sites).exact == 35
    six = X.layout(sites[:5]+[(70., 70.)])
    assert len(six.links) == 36 and six.exact == 33
    assert len(X.layout([(5., 5.), (70., 70.), (120., 120.)]).links) == 9
    assert X.layout([(350., 15.), (250., 130.)]).links == [(350., 15.), (250., 130.), (350., 130.), (250., 15.)]


def test_draws_and_baseline():
    saved = X.baseline()
    assert len(saved) == 48
    noise = X.noise(0, 2)
    np.testing.assert_array_equal(np.column_stack([noise[i, i] for i in range(6)]), X.D.noise(0, 2))
    assert len(set(tuple(v) for v in noise.values())) == 36


def test_joint_score_agrees_with_direct_stacked_rows_including_repeated_positions():
    old = X.layout(list(X.C.INITIAL_10)+[(80., 80.)])
    q = np.r_[0., 0., .05, np.zeros(6), np.log(8.)]
    score = X.JointGain(old, dict(q=q, M=60.))
    candidates = [(80., 80.), (50., 50.), (150., 40.), (40., 150.), (0., 10.)]
    want = []
    for pair in candidates:
        links = X.layout(old.stations+[pair]).links[len(old.links):]
        if not links:
            want.append(0.)
            continue
        rows = X.C.jacobian_rows(score.gain.model, score.gain.states, links, X.T.ETA)
        want.append(np.mean([X.R.information(a, j.reshape(1, -1, len(q)))[0]
                             for a, j in zip(score.gain.past, rows)]))
    np.testing.assert_allclose(score(candidates), want, atol=1.e-8)
    assert abs(want[2]-want[3]) > 1.e-5
    gains = X.information_at_a(q, old.links, old.links, old.links)
    np.testing.assert_allclose(list(gains.values()), 0., atol=1.e-10)


def test_shared_data_are_preserved_even_if_recomputed_diagonal_rounds_differently():
    class FakeRing:
        def signal(self, links):
            return np.full((5, len(links.degrees)), 1.e-17, complex)

    draws = {slot: np.zeros(5) for slot in X.noise(0, 2)}
    paired = dict(real=np.zeros((5, 3)), imag=np.zeros((5, 3)))
    links, data = X.measure(FakeRing(), X.layout(X.C.INITIAL_10), draws, None, paired)
    first = dict(pairs=links.degrees, real=data.real, imag=data.imag)
    _, next_data = X.measure(FakeRing(), X.layout(list(X.C.INITIAL_10)+[(40., 70.)]), draws, first)
    np.testing.assert_array_equal(next_data[:, :9], data)


def test_same_site_start_preserves_distinct_cross_links_and_free_choices():
    assert X.C.INITIAL == ((0., 0.), (120., 120.), (240., 240.))
    assert X.C.INITIAL_10 == ((0., 10.), (120., 130.), (240., 250.))
    assert X.checked_rule.fixed_pair(X.C.INITIAL_10) == [80., 90.]
    assert X.checked_rule.fixed_pair(X.C.INITIAL) == [80., 90.]
    stations = list(X.C.INITIAL)
    old = X.layout(stations)
    assert len(old.links) == 9 and old.exact == 6
    assert len(X.layout(stations+[(60.,60.)]).links) == 16
    assert len(X.layout(stations+[(60.,70.)]).links) == 16
    q = np.r_[.01, .01, .05, np.zeros(6), np.log(16.)]
    score = X.JointGain(old, dict(q=q, M=60.))
    for pair, value in zip([(60.,60.),(60.,70.)], score([(60.,60.),(60.,70.)])):
        rows = X.C.jacobian_rows(score.gain.model, score.gain.states,
                                X.layout(stations+[pair]).links[9:], X.T.ETA)
        expected = [X.R.information(a, j.reshape(1,-1,10))[0] for a,j in zip(score.gain.past,rows)]
        np.testing.assert_allclose(value, np.mean(expected), atol=1.e-8)
    for links in (stations, old.links):
        checks = X.check_start(dict(valid=True, q=q, M=20., N=len(links)*10), links)
        assert checks['largest_relative_error'] < .001


def test_independent_twins_count_in_measurement_and_gain_without_any_gap_jump():
    stations = list(X.C.INITIAL)
    ring = X.D.Ring(X.curve_from(X.read(X.benchmark.INPUTS/'inputs'/'circle'/'truth.json')), 4.)
    draw = X.noise(0, 2)
    old = X.layout(stations)
    links, data = X.measure(ring, old, draw, None)
    assert data.shape == (5,9) and len(ring.clean) == 6
    left, right = old.slots.index((0,1)), old.slots.index((1,0))
    np.testing.assert_array_equal(links.degrees[left],links.degrees[right])
    np.testing.assert_allclose(data[:,left]-data[:,right],draw[0,1]-draw[1,0],rtol=1.e-12)
    assert not np.array_equal(data[:,left],data[:,right])
    q = np.r_[.01, .01, .05, np.zeros(6), np.log(16.)]
    score = X.JointGain(old, dict(q=q,M=60.))
    assert score.gain.past.shape == (3,90,10)
    values = score([(45.,45.),(45.,45.00001),(45.,45.0011)])
    np.testing.assert_allclose(values,values[0],rtol=1.e-5)
    for n in range(3,7):
        repeated = X.layout(stations, repeats=True)
        assert len(repeated.slots) == n*n and repeated.exact == n
        assert all(repeated.links.count(tuple(pair)) == n for pair in stations)
        assert repeated.slots == X.layout(stations).slots
        stations.append((n*10.,n*10.))
    assert [X.firings(n,'C') for n in range(3,7)] == [3,7,12,18]
    assert X.firings(6,'A') == 6 and X.firings(6,'R') == 36
