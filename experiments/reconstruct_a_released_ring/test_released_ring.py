"""Hand-made graded rings for the selection rule and the ring scores."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import released_ring as R  # noqa: E402

AXIS = np.linspace(-1, 1, 64)
X, Y = np.meshgrid(AXIS, -AXIS)


def graded_ring(inner=.3, outer=.6, peak=2.2, skirt=.1):
    """A ring whose value falls off linearly over a skirt on both edges, like a blurred digit stroke."""
    r = np.hypot(X, Y)
    rise = np.clip((r-inner)/skirt, 0, 1)*np.clip((outer-r)/skirt, 0, 1)
    return 1.+(peak-1.)*rise


def test_rule_accepts_a_clear_ring_and_gives_its_hole():
    found = R.ring(graded_ring())
    assert found and found['hole_pixels'] > 200 and found['inscribed_radius_pixels'] >= 3
    assert found['half_peak_hole_pixels'] > found['hole_pixels']        # the half-peak hole also holds the skirt


def test_rule_rejects_small_holes_open_rings_and_extra_objects():
    assert R.ring(graded_ring(inner=.08, outer=.5)) is None             # hole under 50 pixels
    opened = graded_ring()
    opened[30:34, 32:] = 1.                                             # a slit lets the background out
    assert R.ring(opened) is None
    extra = graded_ring()
    extra[2:5, 2:5] = 2.
    assert R.ring(extra) is None                                        # a second object
    weak = graded_ring()
    weak[20:44, 32:] = np.minimum(weak[20:44, 32:], 1.3)                # the ring closes only in weak material
    assert R.ring(weak) is None


def test_first_ring_follows_archive_order_and_label():
    truths = np.stack([graded_ring(), graded_ring(inner=.08), graded_ring(peak=2.4), graded_ring()])
    assert R.first_ring(truths, np.array([3., 0., 0., 0.]))[0] == 2      # 0 has the wrong label, 1 fails the tests


def test_scores_for_a_perfect_a_filled_and_an_empty_map():
    truth = graded_ring()
    perfect = R.score_map(truth.copy(), truth, X, Y)
    assert perfect['contrast_error'] == 0. and perfect['dip'] == 1.
    for reading in ('truth_level', 'own_half_peak'):
        assert perfect[reading]['hole_seen'] and perfect[reading]['false_holes'] == []
        assert perfect[reading]['hole_iou'] == 1. and perfect[reading]['air_pixels_inside_map_hole'] == perfect['true_air_pixels']
        assert perfect[reading]['objects']['found'] == 1 and perfect[reading]['objects']['false'] == 0
    filled = np.where(np.hypot(X, Y) <= .6, 2.2, 1.)
    solid = R.score_map(filled, truth, X, Y)
    assert not solid['truth_level']['hole_seen'] and solid['truth_level']['map_hole_pixels'] == 0 and abs(solid['dip']) < 1e-12
    assert solid['truth_level']['objects']['found'] == 1
    empty = R.score_map(np.ones_like(truth), truth, X, Y)
    assert empty['contrast_error'] == 1. and not empty['own_half_peak']['hole_seen'] and empty['own_half_peak']['objects']['found'] == 0


def test_a_hole_in_the_wrong_place_is_false():
    truth = graded_ring()
    shifted = np.where((np.hypot(X, Y) <= .7) & (np.hypot(X-.45, Y) > .12), 2.2, 1.)
    scored = R.score_map(shifted, truth, X, Y)
    assert not scored['truth_level']['hole_seen'] and len(scored['truth_level']['false_holes']) == 1
