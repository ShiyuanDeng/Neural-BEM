"""Hand-made rings for the cohort order and the five outcomes."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replication as P  # noqa: E402

AXIS = np.linspace(-1, 1, 64)
X, Y = np.meshgrid(AXIS, -AXIS)


def graded_ring(inner=.3, outer=.6, peak=2.2, skirt=.1):
    r = np.hypot(X, Y)
    return 1.+(peak-1.)*np.clip((r-inner)/skirt, 0, 1)*np.clip((outer-r)/skirt, 0, 1)


def test_cohort_takes_the_next_passing_zeros_in_order_and_counts_the_rest():
    good, small = graded_ring(), graded_ring(inner=.08)
    truths = np.stack([good, good, small, good, good, small, good])
    labels = np.array([0., 0., 0., 7., 0., 0., 0.])
    chosen, passed_over = P.next_rings(truths, labels, start=1, count=3)
    assert chosen == [1, 4, 6] and passed_over == [2, 5]          # 0 is before the start, 3 has another label
    assert P.next_rings(truths, labels, start=1, count=9)[0] == [1, 4, 6]


def test_the_five_outcomes():
    assert P.outcome(True, True, True, False) == 'found'
    assert P.outcome(True, True, False, False) == 'misplaced'
    assert P.outcome(True, False, False, False) == 'missed'
    assert P.outcome(False, False, False, False) == 'kept_solid'
    assert P.outcome(False, True, False, False) == 'false_hole'      # a YES on a filled copy
    assert P.outcome(False, False, False, True) == 'false_hole'      # or a hole drawn in the selected map
