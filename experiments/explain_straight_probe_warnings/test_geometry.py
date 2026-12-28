import unittest

import numpy as np

from experiments.quantify_shape_uncertainty import family as F
from .geometry import ANGLES, Curve, align

Q = np.array([.0, .12, .03, -.003, -.004, .001, -.002, -.001, .002, np.log(11.5)])


class GeometryTest(unittest.TestCase):
    def test_exact_area_and_sign(self):
        curve = Curve(Q, F.C)
        delta = np.arange(1., 11.)*1.e-4
        delta[-1] = .025
        trial = [F.state(Q+s*delta, F.C) for s in (1, -1)]
        pair = [dict(area=p.area, permittivity=p.permittivity) for p in trial]
        np.testing.assert_allclose(align(Q, F.C, -delta, pair), delta)
        effect = curve.expand(delta)
        even = .5*(trial[0].area+trial[1].area)-curve.state.area
        self.assertAlmostEqual(2*np.pi*Q[2]*effect.radius_step[2], even, places=16)
        np.testing.assert_allclose(curve.expand(-delta).second, effect.second, atol=1.e-17)
        np.testing.assert_allclose(curve.expand(-delta).first, -effect.first, atol=1.e-17)
        pair[1]["permittivity"] *= 2
        with self.assertRaises(ValueError):
            align(Q, F.C, -delta, pair)

    def test_tangent_at_circle(self):
        q = Q.copy()
        q[3:-1] = 0
        curve = Curve(q, F.C)
        h = .0004
        delta = np.zeros_like(q)
        delta[0], delta[7] = -h, h
        effect = curve.expand(delta)
        np.testing.assert_allclose(effect.first, 0., atol=1e-18)
        np.testing.assert_allclose(effect.second, 2*h**2*np.sin(ANGLES)**2/q[2], atol=1e-18)
        self.assertAlmostEqual(effect.metrics["slide_share"], 1.)
        self.assertLess(effect.metrics["remaining_mm"], 1e-12)

    def test_normal_expansion_has_cubic_remainder(self):
        curve = Curve(Q, F.C)
        delta = np.array([.2, -.8, .3, -.1, .1, .2, .1, -.25, -.7, 0.])*1.e-3
        errors = []
        for step in (delta, .5*delta):
            effect = curve.expand(step)
            normal = curve.normal_graph(step, effect.shift)
            errors.append(curve.rms(normal-effect.first-effect.second))
            self.assertLess(errors[-1], curve.rms(normal-effect.first))
        self.assertTrue(7.5 < errors[0]/errors[1] < 8.5)

    def test_radius_only(self):
        q = Q.copy()
        q[3:-1] = 0
        curve = Curve(q, F.C)
        delta = np.zeros_like(q)
        delta[2] = .001
        effect = curve.expand(delta)
        np.testing.assert_allclose(effect.second, 0., atol=1e-17)
        np.testing.assert_allclose(curve.normal_graph(delta, effect.shift), delta[2], atol=1e-17)
        self.assertAlmostEqual(effect.metrics["area_even_mm2"], np.pi)


if __name__ == "__main__":
    unittest.main()
