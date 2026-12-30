"""Activity 42 checks. Saved draw 2 only, no fit or acquisition."""
import unittest

import numpy as np

from . import crossed_release as R


def saved():
    obs = R.read(R.N.OUT/'observations/star_2_3_X.json')
    fit = R.read(R.N.OUT/'fits/star_2_3_X.json')
    links = R.C.physical(list(R.A.C.INITIAL), 'X')[2]
    return obs, fit, links


class CrossedReleaseTests(unittest.TestCase):
    def test_saved_full_gain(self):
        _, fit, links = saved()
        pick = R.read(R.N.OUT/'picks/star_2_4_X.json')
        end = dict(fit['stages'][-1], count=5, design_free=28)
        gain = R.PrefixGain(R.A.layout(links, 'A'), 'A', end)
        np.testing.assert_allclose(gain([pick['pair']])[0], pick['gain'], atol=1.e-7, rtol=1.e-8)
        np.testing.assert_allclose(gain.direct(pick['pair']), pick['gain'], atol=1.e-7, rtol=1.e-8)

    def test_prefix_excludes_future_and_reserves_rows(self):
        obs, fit, links = saved()
        data = R.readings(obs)
        q = np.array(fit['stages'][0]['q'])
        pairs = R.S.AnglePairs(links)
        update = R.MF.slider.SliderUpdate(R.S.LENGTH, device='cpu')
        before = R.observe(q, pairs, data[:2])
        data[2:] = np.nan
        after = R.observe(q, pairs, data[:2])
        np.testing.assert_array_equal(before.jac, after.jac)
        assert before.cost == after.cost and after.misfit > 1.21*12
        choice, report = R.atlas(q, after, 2, 6, 2, update, .001)
        assert choice is None and len(report['candidates']) == 2
        assert all(c['reason'] == 'too few rows' for c in report['candidates'])
        gain = R.PrefixGain(R.A.layout(links, 'A'), 'A', dict(
            q=q, count=2, N=12, M=after.misfit, valid=True, design_free=12))
        assert gain.past.shape == (3, 12, 12)
        assert np.all(gain.states[:, R.M.held_indices(12)] == q[R.M.held_indices(12)])
        pair = [50., 51.]
        np.testing.assert_allclose(gain([pair])[0], gain.direct(pair), atol=1.e-8)

    def test_independent_bands_and_cartesian_cost(self):
        obs, fit, links = saved()
        q = np.array(fit['stages'][0]['q'])
        pairs = R.S.AnglePairs(links)
        data = R.readings(obs)[:3]
        update = R.MF.slider.SliderUpdate(R.S.LENGTH, device='cpu')
        rows = R.observe(q, pairs, data)
        misfit, cost, g, h = R.L.stage_model(3).evaluate(q, pairs, data, R.T.ETA)
        np.testing.assert_allclose([rows.misfit, rows.cost], [misfit, cost])
        for free, modes in ((6, 2), (12, 2), (12, 5), (28, 13)):
            held = R.M.held_indices(free)
            space, mapping = R.prepare(q, free, modes, update)
            assert mapping.shape == (28, 2*modes+2)
            np.testing.assert_array_equal(mapping[held], 0.)
            local = R.local(rows, mapping)
            np.testing.assert_allclose(local.gradient, mapping.T@g, atol=1.e-8)
            np.testing.assert_allclose(local.matrix, mapping.T@h@mapping, rtol=1.e-8, atol=1.e-5)
            move = np.arange(mapping.shape[1])*1.e-8
            moved, _ = R.MF.trial(q, move, held, space, update)
            np.testing.assert_allclose(moved, q+mapping@move, atol=1.e-14)
            np.testing.assert_array_equal(moved[held], q[held])
            if modes == R.MODES[R.BANDS.index(free)]:
                _, expected = R.MF.prepare(q, held, update)
                np.testing.assert_array_equal(mapping, expected)
        assert R.options(12, 2, 3) == [(12, 5), (16, 2), (16, 5)]
        assert R.options(28, 13, 5) == []
        assert all(len(v) == 64 for v in R.sources().values())
