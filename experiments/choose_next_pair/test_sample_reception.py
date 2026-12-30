"""Checks of activity 29 R with no inverse fits."""
import unittest
from unittest.mock import patch

import numpy as np

from . import sample_reception as R


class SampleTests(unittest.TestCase):
    def test_link_rows_and_order(self):
        z = np.arange(15).reshape(5, 3)*(1+2j)
        rows = R.traces(z)*R.T.ETA
        np.testing.assert_allclose(rows, np.column_stack((z.real.T, z.imag.T)))
        np.testing.assert_allclose(R.traces(z[..., None])[:, :, 0], R.traces(z))

    def test_regularised_gap_in_trace_space(self):
        rng = np.random.default_rng(8)
        J = rng.normal(size=(30, 28))
        new = rng.normal(size=(7, 10, 28))
        diff = rng.normal(size=(7, 10))
        prior = R.M.L.stage_model(5).prior(28)
        old = np.vstack([J, np.diag(1/prior)])
        got = R.profiled(old, new, diff)
        expected = [d @ np.linalg.solve(np.eye(10)+B@np.linalg.solve(old.T@old, B.T), d)
                    for d, B in zip(diff, new)]
        np.testing.assert_allclose(got, expected, rtol=1.e-12)
        assert np.all(got <= R.energies(diff))

    def test_local_scale_and_antithetic_states(self):
        q = R.M.circle()
        vs = list(R.directions(q, np.diag(1/R.M.L.stage_model(5).prior(28))))
        self.assertEqual(len(vs), 24)
        for i in range(0, 24, 2):
            np.testing.assert_array_equal(vs[i][0], -vs[i+1][0])
            assert all(R.legal(q+v) for v, _ in vs[i:i+2])
        r, b = np.ones((3, 10)), np.full((3, 10), -4.)
        t = R.radius(r, b, 10.)
        self.assertAlmostEqual(max(R.energies(r+t*b)-R.energies(r)), 10.)

    def test_no_verified_sample_stops_before_scoring(self):
        with patch.object(R, 'search', side_effect=AssertionError):
            result = R.choose(list(R.A.C.INITIAL), dict(q=R.M.circle(), passes=False), None)
        self.assertEqual(result['decision'], 'stop')
        self.assertIsNone(result['rival'])
        self.assertIsNone(result['pair'])
