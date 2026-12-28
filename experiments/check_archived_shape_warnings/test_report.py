import unittest

from .report import passes


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.score = dict(candidate=True, warnings=["probe rise outside 0.5 to 2"])
        self.pair = dict(axis="0", up_allowed=True, down_allowed=True, up_rise=12., down_rise=9.,
                         up_linear=1., down_linear=1., up_geometry=11., down_geometry=10.)

    def test_only_change_joint_prediction(self):
        self.assertFalse(passes(self.score, [self.pair], "linear", 1))
        self.assertTrue(passes(self.score, [self.pair], "geometry", 1))
        for extra in ("end point rise outside 0.5 to 2", "probe not allowed",
                      "normal move beyond 30% of the radius"):
            s = dict(self.score, warnings=self.score["warnings"]+[extra])
            self.assertFalse(passes(s, [self.pair], "geometry", 1))
        self.assertFalse(passes(dict(self.score, candidate=False), [], "geometry", 1))

    def test_require_both_sides_on_all_axes(self):
        for bad in (dict(up_allowed=False), dict(down_rise=None), dict(up_geometry=0.),
                    dict(down_rise=4.99), dict(up_rise=22.01)):
            second = dict(self.pair, axis="1", **bad)
            self.assertFalse(passes(self.score, [self.pair, second], "geometry", 2))
        with self.assertRaises(ValueError):
            passes(self.score, [self.pair], "geometry", 2)


if __name__ == "__main__":
    unittest.main()
