"""The truth-data generator at small node counts (seconds)."""
import numpy as np

from experiments.fit_space_time_shapes import truth_data as T
from experiments.fit_space_time_shapes.parallel import guarded_map


def test_one_frame_agrees_between_node_counts():
    coarse, fine = T.frame_fields(('B', 5, 64)), T.frame_fields(('B', 5, 128))
    assert coarse.shape == (3, 1)
    assert np.linalg.norm(coarse-fine)/np.linalg.norm(fine) < 1e-10


def test_all_pairs_frame_has_64_traces():
    assert T.frame_fields(('A', 0, 64)).shape == (3, 64)


def test_guarded_map_keeps_the_order():
    assert guarded_map(abs, [-3, 2, -1, 0], workers=2, minimum_free_gb=0.0) == [3, 2, 1, 0]
