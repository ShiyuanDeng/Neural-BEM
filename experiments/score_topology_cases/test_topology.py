"""Hand-made maps for the object, hole, matching and cavity rules."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import topology as T  # noqa: E402


def blank(n=12):
    return np.ones((n, n))


def test_diagonal_pixels_are_two_objects_and_do_not_close_a_hole():
    mask = np.zeros((5, 5), bool)
    mask[1, 1] = mask[2, 2] = True
    assert T.objects(mask)[1] == 2
    ring = np.zeros((5, 5), bool)
    ring[1, 1:4] = ring[3, 1:4] = ring[1:4, 1] = ring[1:4, 3] = True
    assert [int(h.sum()) for h in T.holes(ring)] == [1]
    ring[1, 1] = False                       # a missing corner lets the background out by a diagonal step
    assert T.holes(ring) == []


def test_filled_core_is_not_a_hole_but_the_half_peak_cut_makes_one():
    truth = blank()
    truth[2:10, 2:10] = 1.4
    truth[4:8, 4:8] = 1.1                    # weaker material inside stronger material
    described = T.describe_truth(truth)
    assert described['objects'] == 1 and described['enclosed_background_pixels'] == []
    assert [c['pixels'] for c in described['filled_cores']] == [16]
    assert described['half_peak_holes'] == [dict(pixels=16, true_background_pixels=0, material_pixels=16)]


def test_true_enclosed_background_is_reported_as_background():
    truth = blank()
    truth[2:10, 2:10] = 1.3
    truth[5:7, 5:7] = 1.
    described = T.describe_truth(truth)
    assert described['enclosed_background_pixels'] == [4] and described['filled_cores'] == []
    assert described['half_peak_holes'] == [dict(pixels=4, true_background_pixels=4, material_pixels=0)]


def test_half_peak_drops_a_weak_object_and_the_actual_reading_keeps_it():
    truth = blank()
    truth[1:4, 1:4] = 1.4
    truth[7:10, 7:10] = 1.1
    assert T.describe_truth(truth)['objects'] == 2 and T.describe_truth(truth)['half_peak_objects'] == 1
    perfect = T.match(T.actual_support(truth), T.map_support(truth.copy(), truth))
    assert (perfect['found'], perfect['missed'], perfect['false'], perfect['iou']) == (2, 0, 0, 1.)


def test_one_blob_over_two_objects_finds_one_and_misses_one():
    truth = blank()
    truth[2:5, 1:4] = truth[2:5, 8:11] = 1.3
    image = blank()
    image[2:5, 1:11] = 1.3
    merged = T.match(T.actual_support(truth), T.map_support(image, truth))
    assert (merged['map_objects'], merged['found'], merged['missed'], merged['false']) == (1, 1, 1, 0)
    image[9:11, 5:7] = 1.3                   # a stray blob that touches nothing true
    assert T.match(T.actual_support(truth), T.map_support(image, truth))['false'] == 1


def test_cavity_rules_and_dip():
    n = 32
    axis = np.linspace(-1, 1, n)
    x, y = np.meshgrid(axis, -axis)
    host = np.hypot(x, y) <= .7
    cavity = np.hypot(x-.2, y) <= .25
    image = np.where(host & ~cavity, 1.3, 1.)
    seen = T.cavity_outcome(image-1 >= .15, cavity, (.2, 0.), .25, x, y)
    assert seen['cavity_true'] and not seen['cavity_missed'] and seen['false_holes'] == []
    assert T.dip(image, cavity, host & ~cavity)['dip'] == 1.
    wrong = np.where(host & ~(np.hypot(x+.2, y) <= .25), 1.3, 1.)      # a hole on the other side
    missed = T.cavity_outcome(wrong-1 >= .15, cavity, (.2, 0.), .25, x, y)
    assert missed['cavity_missed'] and len(missed['false_holes']) == 1
    solid = np.where(host, 1.3, 1.)
    filled = T.cavity_outcome(solid-1 >= .15, cavity, (.2, 0.), .25, x, y)
    assert filled['cavity_missed'] and filled['false_holes'] == [] and T.dip(solid, cavity, host & ~cavity)['dip'] == 0.
    control = T.cavity_outcome(wrong-1 >= .15, None, None, None, x, y)   # any hole in a control is false
    assert not control['cavity_true'] and not control['cavity_missed'] and len(control['false_holes']) == 1
