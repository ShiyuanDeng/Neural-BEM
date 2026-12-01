"""C10 joint slider trials and rollback before a candidate forward solve."""
import numpy as np
import pytest

from bem_inverse import FourierCurve, Observation, PointSourceAcquisition, RegionInterface, RegionScene
from bem_inverse.geometry_update_methods.slider import SliderUpdate
from bem_inverse.region_update import (build_trial, normalize_material_bounds, prepare_storage,
                                       prepare_update, validate_scene)
from bem_inverse.stage_types import BackendConfig


@pytest.fixture
def nested_trial():
    scene = RegionScene(
        (RegionInterface("core", FourierCurve.circle(.2, .03j), "solid", "host"),
         RegionInterface("wall", FourierCurve.circle(.8), "host", "outside")),
        {"host": "shell", "solid": "rod", "outside": "air"},
        {"air": 1., "shell": 1.4, "rod": 2.}, exterior="outside",
    )
    acquisition = PointSourceAcquisition([[1.1, 0.]], [[0., 3.]], paired=False)
    observations = (Observation(1.5, acquisition, np.ones(acquisition.data_shape), 1.e9),)
    free, bands = ("core", "wall"), {"core": 2, "wall": 0}
    scene = prepare_storage(scene, free, bands)
    validate_scene(scene, resolution=64, observations=observations)
    prepared = prepare_update(scene, free, ("shell",), bands, SliderUpdate(1., device="cpu"))
    return prepared, observations


@pytest.mark.parametrize(("core_step", "wall_step", "reason"), [
    ((.4, .3, 0., 0., 0.), 0., "intersect or touch"),
    ((.4, 0., 0., 0., 0.), -.1, "too close"),
    ((0., 2., 0., 0., 0.), 0., "declared region adjacency"),
    ((0., 0., .25, 0., 0.), .01, "self_intersection"),
    ((0., 0., 0., 0., 0.), .5, "sources must lie in the homogeneous exterior"),
], ids=["crossing", "unresolved-gap", "escaped-core", "self-crossing-core", "enclosed-source"])
def test_refused_scene_retains_every_proposed_update_and_can_retry(nested_trial, core_step, wall_step,
                                                                  reason):
    prepared, observations = nested_trial
    base = prepared.scene.to_record()
    step = np.array([*core_step, wall_step, .02])
    record, candidate, refusal = build_trial(prepared, step, resolution=64, observations=observations)
    assert candidate is None and reason in refusal
    assert prepared.scene.to_record() == base

    # The shortened C10 attempt starts from the accepted scene, including its material.
    fraction = 1 / 32
    short, retry, refusal = build_trial(prepared, fraction * step, resolution=64, observations=observations)
    assert refusal is None and retry.to_record() == short
    for attempt, length in ((record, 1.), (short, fraction)):
        assert attempt["materials"]["shell"] == pytest.approx(base["materials"]["shell"] * np.exp(.02*length))
        assert attempt["regions"] == base["regions"] and attempt["exterior"] == base["exterior"]
        for interface, row in zip(prepared.scene.interfaces, attempt["interfaces"]):
            assert (row["id"], row["inside"], row["outside"]) == (interface.id, interface.inside, interface.outside)
            delta = prepared.directions[interface.id] @ step[prepared.slices[interface.id]]
            coefficients = row["coefficients"]
            actual = np.array(coefficients["real"]) + 1j * np.array(coefficients["imag"])
            np.testing.assert_allclose(actual, interface.curve.coefficients + length*delta, rtol=0, atol=1e-15)


def test_backtrack_interpolates_each_free_material_in_log_coordinates(nested_trial):
    fixture, observations = nested_trial
    scene = fixture.scene
    keys = ('rod', 'shell')
    bounds = normalize_material_bounds((1.3, 2.1), scene, keys)
    prepared = prepare_update(scene, (), keys, {}, fixture.slider, bounds)
    bounded = prepared.bound([1., -1.], BackendConfig())
    for length in (1., .5):
        record, candidate, refusal = build_trial(prepared, length * bounded, resolution=64,
                                                observations=observations)
        assert refusal is None
        for key, limit in zip(keys, (bounds.high, bounds.low)):
            value = record['materials'][key]
            if length == 1.:
                assert value == limit
            else:
                assert value == pytest.approx(np.sqrt(scene.materials[key] * limit))
        assert candidate.materials['air'] == scene.materials['air']
