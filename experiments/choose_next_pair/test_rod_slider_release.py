"""Activity 45 preflight on existing records only. No rankings or acquisitions."""
import unittest

import numpy as np

from . import rod_slider_release as T


class RodTests(unittest.TestCase):
    def test_start_and_reservation(self):
        T.inputs()
        table = T.F.Table()
        start = T.start_state(table)
        self.assertTrue(start['valid'])
        self.assertEqual(table.parsed, [])
        self.assertEqual(len(T.F.HELD), 144)
        self.assertFalse(set(T.F.POOL) & set(T.F.HELD))
        self.assertEqual(len(T.F.POOL), 1620)

    def test_material_and_slider(self):
        data = T.F.unpack(T.prior_read(T.START)['values'][:3])
        q = np.array(T.prior_read(T.SHARED)['stages'][0]['q'])
        q[3:12] = np.arange(9)*1e-5
        rows = T.observe(q, T.F.START, data)
        m, cost, g, h = T.W.material(q, T.F.START, data)
        np.testing.assert_allclose([rows.misfit, rows.cost], [m, cost], rtol=1e-13)
        update = T.P.MF.slider.SliderUpdate(T.P.S.LENGTH, device='cpu')
        for free, modes in ((6, 2), (16, 5), (28, 13)):
            space, mapping = T.P.prepare(q, free, modes, update)
            local = T.P.local(rows, mapping)
            np.testing.assert_allclose(local.gradient, mapping.T@g, atol=1e-9)
            np.testing.assert_allclose(local.matrix, mapping.T@h@mapping, atol=1e-8)
            move = np.arange(mapping.shape[1])*1e-9
            x, _ = T.P.MF.trial(q, move, T.P.M.held_indices(free), space, update)
            np.testing.assert_allclose(x, q+mapping@move, atol=1e-14)

    def test_guard_and_chord_derivative(self):
        bad = T.read(T.W.OUT/'failed_sampled/fits/preset_4.json')['stages'][-1]['q']
        self.assertLess(T.W.clearance(np.array(bad)), 0)
        q = np.array(T.prior_read(T.SHARED)['stages'][0]['q'])
        q[3:-1] = np.arange(1, 25)*1.e-6
        chords = T.W.Chords()
        v, jac = chords.value_jac(q)
        self.assertAlmostEqual(v.min(), T.W.clearance(q), places=12)
        update = T.P.MF.slider.SliderUpdate(T.P.S.LENGTH, device='cpu')
        _, mapping = T.P.prepare(q, 16, 5, update)
        direction = mapping@np.linspace(-.3, .3, mapping.shape[1])
        delta = direction*1.e-9
        diff = (chords.value_jac(q+delta)[0]-chords.value_jac(q-delta)[0])/2.e-9
        np.testing.assert_allclose(diff, jac@direction, atol=1.e-8)
