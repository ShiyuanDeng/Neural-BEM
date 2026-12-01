"""Hand-made rings for the filled control, the preference rule and the control's false-hole count."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ring_diagnostic as D  # noqa: E402

AXIS = np.linspace(-1, 1, 64)
X, Y = np.meshgrid(AXIS, -AXIS)


def graded_ring(inner=.3, outer=.6, peak=2.2, skirt=.1):
    r = np.hypot(X, Y)
    return 1.+(peak-1.)*np.clip((r-inner)/skirt, 0, 1)*np.clip((outer-r)/skirt, 0, 1)


def test_fill_removes_every_hole_and_keeps_the_outside():
    truth = graded_ring()
    control, hole, strong, value = D.fill_hole(truth)
    air = D.RR.ring(truth)['hole']
    assert hole[air].all() and hole.sum() > air.sum()                  # the air and the inner skirt
    assert np.array_equal(control[~hole], truth[~hole]) and np.all(control[hole] == value)
    assert abs(value-truth[strong].mean()) < 1e-12 and D.T.holes(control > 1.) == [] and D.T.holes(D.RR.wall(control)) == []


def test_preference_needs_both_margins():
    assert D.prefer_nested(.50, .40)                 # 0.10 lower, a fifth of the outer value
    assert not D.prefer_nested(.50, .47)             # more than 0.02 but under a tenth
    assert not D.prefer_nested(.10, .085)            # a tenth and more, but under 0.02
    assert not D.prefer_nested(.30, .35)


def test_control_scores_flag_a_false_hole_and_read_the_former_air():
    truth = graded_ring()
    control, hole, strong, _ = D.fill_hole(truth)
    air = D.RR.ring(truth)['hole']
    perfect = D.score_control(control.copy(), control, air, hole, strong)
    assert perfect['contrast_error'] == 0. and perfect['truth_level']['false_holes'] == [] and perfect['own_half_peak']['false_holes'] == []
    assert abs(perfect['mean_permittivity_in_former_air']-perfect['truth_fill_value']) < 1e-12
    holed = D.score_control(truth.copy(), control, air, hole, strong)   # the ring itself, offered as a map of the control
    assert [h['pixels'] for h in holed['truth_level']['false_holes']] == [int(hole.sum())] and holed['mean_permittivity_in_former_air'] == 1.


def test_receiver_split():
    assert D.HELD.tolist() == [3, 7, 11, 15, 19, 23, 27, 31] and len(D.FIT) == 24 and not set(D.HELD) & set(D.FIT)
