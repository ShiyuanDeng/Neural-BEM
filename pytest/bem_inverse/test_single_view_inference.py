"""Reconstruct an exact-series disk using only the native single-transmitter geometry."""
import numpy as np
import pytest

from bem_inverse import Observation, PointSourceAcquisition, RegionScene
from bem_inverse.mie_localize import paired_data
from bem_inverse import single_view


BOUNDS = ((-1., -1.), (1., 1.))
TRAINING = [i for i in range(32) if i % 4 != 3]
SELECTION = [i for i in range(32) if i % 4 == 3]


def disk_observation():
    frequency = 4e8
    wave = 2*np.pi*frequency/3e8
    theta = 2*np.pi*np.arange(32)/32
    receivers = 3*np.column_stack((np.cos(theta), np.sin(theta)))
    strength = 1j*wave*120*np.pi
    acquisition = PointSourceAcquisition(receivers[[0]], receivers, strength=strength,
                                         paired=False, allow_coincident_scattered=True)
    sources = np.repeat(acquisition.sources, 32, axis=0)
    field = strength*paired_data(wave, 1.55, [0j], [.15], sources, receivers, cutoff=22)[0, 0]
    return Observation(wave, acquisition, field.reshape(1, 32), frequency)


def test_centered_disk_recovers_positive_contrast_and_maps_only_training_rows(monkeypatch):
    observation = disk_observation()
    mapped_views = []
    original = single_view.inclusion_score

    def track_map(map_observation, *args, **kwargs):
        acquisition = map_observation.acquisition
        used = (acquisition.receivers if acquisition.mask is None else
                acquisition.receivers[np.flatnonzero(acquisition.mask[0])])
        np.testing.assert_array_equal(used, observation.acquisition.receivers[TRAINING])
        np.testing.assert_array_equal(map_observation.scattered.ravel(), observation.scattered.ravel()[TRAINING])
        mapped_views.append(len(used))
        return original(map_observation, *args, **kwargs)

    monkeypatch.setattr(single_view, 'inclusion_score', track_map)
    receipt = single_view.reconstruct_single_view(observation, bounds_m=BOUNDS)
    assert mapped_views and receipt['attempts']
    assert receipt['training_rows'] == TRAINING
    assert sorted(np.asarray(receipt['selection_rows']).ravel()) == SELECTION
    assert receipt['scene'] is not None, receipt['status']
    scene = RegionScene.from_record(receipt['scene'])
    body, = scene.interfaces
    assert body.outside == scene.exterior
    assert scene.materials[scene.regions[body.inside]] > scene.materials[scene.regions[scene.exterior]] > 0.


def test_multiple_transmitters_rejected():
    single = disk_observation()
    receivers = single.acquisition.receivers
    acquisition = PointSourceAcquisition(receivers[[0, 16]], receivers, strength=single.acquisition.strength,
                                         paired=False, allow_coincident_scattered=True)
    observation = Observation(single.wavenumber, acquisition, np.ones((2, 32), complex), single.frequency_hz)
    with pytest.raises(ValueError, match='(?i)(single|one|transmitter)'):
        single_view.reconstruct_single_view(observation, bounds_m=BOUNDS)


def test_ineligible_addition_keeps_last_accepted_image(monkeypatch):
    original = single_view._refine

    def fail_second_proposal(scene, *args):
        if len(scene.interfaces) == 2:
            return scene, dict(ok=False, stop_reason="completed", work_units=1,
                               bounds=dict(ok=False, reason="insufficient_pair_clearance"))
        return original(scene, *args)

    monkeypatch.setattr(single_view, "_refine", fail_second_proposal)
    result = single_view.reconstruct_single_view(disk_observation(), bounds_m=BOUNDS)
    assert result["status"] == "ineligible_update"
    assert [a["accepted"] for a in result["attempts"]] == [True, False]
    assert len(result["scene"]["interfaces"]) == 1
    assert result["refit"]["ok"]
