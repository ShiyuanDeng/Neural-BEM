"""Byte-for-byte sources at 051c45445 for the nodal replays of activities 21, 24 and 26."""
from pathlib import Path

from .. import continuous, continuous_data, cross_pair, ladder_a, noise_ladder, replay_wider_a, rules, scene, score, table


def recorded_path(path):
    """Only the three replaced drivers moved. Every digest still comes from the saved run."""
    path = Path(path)
    drivers = ('mixed_circle.py', 'adaptive_pairs.py', 'crossed_start.py')
    if path.parent == Path('experiments/choose_next_pair') and path.name in drivers:
        return Path(__file__).with_name(path.name)
    return path
