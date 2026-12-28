import unittest

import numpy as np

from .analysis import moments, switch_counts
from .geometry import N, disk_gap, nearest, paired, profile, sample


def circle(radius_mm, phase=0.):
    return np.array([0j, .03+.12j, radius_mm*.001*np.exp(1j*phase)])


class ErrorTest(unittest.TestCase):
    def test_sign_ignores_start_angle_and_disks_prove_common_miss(self):
        truth = sample(circle(31, .41))
        width = np.full(512, .0002)
        a = profile(truth, circle(30), width, 3)
        c = profile(truth, circle(32, .87), width, 3)
        np.testing.assert_allclose(a.error, -1., atol=1e-10)
        np.testing.assert_allclose(c.error, 1., atol=1e-10)
        result = paired(truth, a, c)
        self.assertTrue(result["certified"])
        self.assertTrue(.38 < result["gap_mm"] <= .4+1e-9)
        self.assertLess(disk_gap(a.coefficients[1]+.030, a), 0)
        with self.assertRaisesRegex(ValueError, "circuit"):
            nearest(truth[::-1], circle(30))

    def test_error_decomposition(self):
        data = np.array([[1., 2.], [3., 4.], [1., 2.], [3., 4.]])
        facts, values = moments(data, np.ones_like(data), 3*np.ones_like(data),
                                np.array([3., 1.]), [0, 1, 50, 51])
        np.testing.assert_allclose(values["mean"], [2., 3.])
        self.assertAlmostEqual(facts["split_mm2"], 5.25)
        self.assertAlmostEqual(facts["repeat_mm2"], 5.25-1/3)
        self.assertAlmostEqual(facts["scatter_mm2"], 4/3)
        self.assertAlmostEqual(facts["rms_mm"], 2.5)
        self.assertTrue(facts["dominant"])
        centred = data-values["mean"]
        result, _ = moments(centred, np.ones_like(data), np.ones_like(data),
                            np.ones(2), [0, 1, 50, 51])
        self.assertLess(result["repeat_mm2"], 0)
        self.assertFalse(result["dominant"])

    def test_width_swap_and_loss(self):
        truth = sample(circle(31))
        a = profile(truth, circle(30), np.full(512, .0002), 3)
        c = profile(truth, circle(30.2), np.full(512, .0004), 3)
        row = paired(truth, a, c)
        self.assertEqual(len(c.half), N)
        self.assertFalse(row["AA"] or row["CA"] or row["common_miss"])
        self.assertTrue(row["AC"] and row["CC"])
        self.assertEqual(switch_counts([row], "A", "C")["width"], 1)
        self.assertEqual(sum(switch_counts([row], "C", "A").values()), 0)


if __name__ == "__main__":
    unittest.main()
