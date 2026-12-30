"""Placement checks without running any fits or reading previous choices."""
import numpy as np
import unittest

from . import adaptive_pairs as A
from .frozen_placement import adaptive_pairs as historical


class AdaptivePairsTests(unittest.TestCase):
    def test_wide_metric_has_original_normal_and_material_units(self):
        q = A.M.circle()
        q[3:9] = [.001, .002, -.004, .001, .003, -.002]
        keep = [*range(9), 27]
        wide = A.map_change(A.L.stage_model(5), q)
        np.testing.assert_allclose(wide[np.ix_(keep, keep)], A.R.map_change(q[keep]), atol=1.e-10)
        assert np.all(np.diag(wide) > 0)


    def test_paired_gain(self):
        self.check_gain('A', 1)

    def test_mixed_gain(self):
        self.check_gain('C', 7)

    def test_historical_gains(self):
        for arm, added in (('A', 1), ('C', 7)):
            self.check_gain(arm, added, historical)

    def check_gain(self, arm, added, driver=A):
        design = driver.layout(list(A.C.INITIAL), arm)
        model = A.L.stage_model(5)
        q = A.M.circle()
        q[9], q[-2] = .0003, -.0007
        gain = driver.Gain(design, arm, dict(q=q, valid=True, N=10*len(design.links), M=20.))
        proposals = [(51., 87.), (87., 51.), (45., 45.)]
        assert len(gain.additions(proposals[0])) == added
        assert gain.states.shape == (3, 28)
        assert np.all(gain.states[0] == q)
        assert gain.past.shape == (3, len(design.links)*10, 28)
        assert 0 <= gain.halved <= 12
        np.testing.assert_allclose(gain(proposals), [gain.direct(p) for p in proposals], atol=1.e-7)
        pairs = A.S.AnglePairs(design.links, repeated=True)
        # The modal Jacobian uses an independent, doubled nodal check.
        # Keep the original 48-node comparison for historical replay.
        _, jac = model.fields(q, pairs, fine=driver is A, jacobian=True)
        expected = np.concatenate([jac.real, jac.imag], axis=0).transpose(1, 0, 2)
        np.testing.assert_allclose(gain.past[0]*A.T.ETA, expected.reshape(-1, 28), atol=1.e-10)
        with self.assertRaises(ValueError):
            driver.Gain(design, arm, dict(q=q[:10], valid=True, N=10*len(design.links), M=20.))


    def test_ordered_link_blocks_preserve_prefix(self):
        for arm in 'AC':
            sites = list(A.C.INITIAL)
            for pair in [(130., 27.), (55., 55.), (359., 1.)]:
                before = A.layout(sites, arm)
                sites = sites+[pair]
                after = A.layout(sites, arm)
                assert after.links[:len(before.links)] == before.links
                assert after.slots[:len(before.slots)] == before.slots
                assert len(after.links) == (len(sites) if arm == 'A' else len(sites)**2)
                assert tuple(after.links[len(before.links)]) == pair

    def test_twelve_halvings_record_unresolved_problem_without_replacing_endpoints(self):
        from unittest.mock import patch
        q = A.M.circle()
        with patch.object(A.S, 'state_problem', return_value='crosses itself'):
            ends, halves, problems = A.neighbours(A.L.stage_model(5), q, np.eye(28), 100., 30)
        self.assertEqual(halves, 12)
        self.assertEqual(problems, ['crosses itself']*2)
        np.testing.assert_allclose(np.mean(ends, axis=0), q)
        self.assertAlmostEqual(np.linalg.norm(ends[1]-q), 2.**-12)
