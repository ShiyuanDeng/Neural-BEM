"""Complex region data derivatives on the same rows as the forward solve."""
from dataclasses import replace

import numpy as np
import pytest

from bem_inverse import (Execution, FourierCurve, Observation, PlaneWaveAcquisition,
                         PointSourceAcquisition, RegionInterface, RegionScene, make_backend)
from bem_inverse import b8_gauss_newton
from bem_inverse.data_blocks import FrequencyBlocks


def coated(core=1.8):
    inner = RegionInterface("inner", FourierCurve.circle(.21, .15-.08j), "core", "shell")
    outer = RegionInterface("outer", FourierCurve.circle(.79), "shell", "bath")
    return RegionScene((inner, outer), {"bath": "water", "shell": "host", "core": "fill"},
                       {"water": 1.8, "host": 4.1, "fill": core}, "bath")


def change(scene, shapes, materials, scale):
    interfaces = tuple(replace(i, curve=FourierCurve(i.curve.coefficients + scale * shapes[i.id]))
                       if i.id in shapes else i for i in scene.interfaces)
    eps = {name: value * np.exp(scale * materials.get(name, 0.)) for name, value in scene.materials.items()}
    return replace(scene, interfaces=interfaces, materials=eps)


def test_full_region_direction_matches_central_difference_on_masked_exterior_rows():
    ctx, forward = make_backend("nodal_kress", Execution(device="cpu"))
    scene = coated()
    ring = np.array([[2., .2], [-.3, 2.2], [-2.1, -.1], [.4, -2.]])
    mask = np.array([[False, True, False, True], [True, False, False, True]])
    acq = PointSourceAcquisition(ring[[0, 2]], ring, paired=False, mask=mask, strength=.4-.7j)
    obs = Observation(2.3, acq, np.ones(acq.data_shape), 1.)

    def predict(scene):
        return forward(scene, obs, contrast=None, resolution=64)

    base = predict(scene)
    outer = np.array([[.013+.021j, 0.], [.12-.05j, -.07j], [.08, -.03]])
    inner = np.array([.01j, -.09+.04j, .05])
    work = []
    jacobian = ctx.region_jacobian(base, {"outer": outer, "inner": inner[:, None]},
                                   ("fill", "host"), on_work=lambda kind, identifier: work.append((kind, identifier)))
    assert work == [("reciprocal", None), ("material", "fill"), ("material", "host")]
    assert jacobian.shape == acq.data_shape + (5,)

    def central(shapes, materials):
        step = 2e-5
        return (predict(change(scene, shapes, materials, step)).prediction
                - predict(change(scene, shapes, materials, -step)).prediction) / (2*step)

    for col, (identifier, direction) in enumerate([("outer", outer[:, 0]), ("outer", outer[:, 1]), ("inner", inner)]):
        np.testing.assert_allclose(jacobian[..., col], central({identifier: direction}, {}),
                                   rtol=2e-7, atol=2e-10)
    for col, material in enumerate(("fill", "host"), start=3):
        np.testing.assert_allclose(jacobian[..., col], central({}, {material: 1.}), rtol=1e-5, atol=2e-9)
    shapes = {"inner": -.3 * inner, "outer": outer @ [1.1, -.6]}
    materials = {"host": -.28, "fill": .61}
    direction = ctx.directional_derivative(base, dcoefficients=shapes, dlog_permittivity=materials)
    np.testing.assert_allclose(direction, jacobian @ [1.1, -.6, -.3, .61, -.28], rtol=1e-12, atol=1e-14)
    expected = central(shapes, materials)
    np.testing.assert_allclose(direction, expected, rtol=1e-5, atol=2e-9)
    layout = FrequencyBlocks.from_observations([obs], [.7])
    real_jacobian = b8_gauss_newton.block_jacobian([jacobian], layout)
    real_direction = real_jacobian @ [1.1, -.6, -.3, .61, -.28]
    np.testing.assert_allclose(real_direction, layout.normalize([direction]), rtol=1e-12, atol=1e-14)
    expected_real = layout.normalize([expected])
    assert np.linalg.norm(real_direction - expected_real) < 1e-5 * np.linalg.norm(expected_real)


def test_equal_material_shape_vanishes_and_shared_material_moves_both_regions():
    ctx, forward = make_backend("nodal_kress", Execution(device="cpu"))
    separate = coated(core=4.1)
    shared = replace(separate, regions={**separate.regions, "core": "host"})
    acq = PlaneWaveAcquisition.ring(2, 3, radius=2.6)
    obs = Observation(2.3, acq, np.ones(acq.data_shape), 1.)
    first = forward(separate, obs, None, 48)
    second = forward(shared, obs, None, 48)
    direction = np.array([.01, -.11j, .04])[:, None]
    work = []
    jacobian = ctx.region_jacobian(first, {"inner": direction}, ("host", "fill"),
                                   on_work=lambda kind, name: work.append((kind, name)))
    assert work == [("material", "host"), ("material", "fill")]
    np.testing.assert_array_equal(jacobian[..., 0], 0.)
    assert np.linalg.norm(jacobian[..., 2]) > 1e-4
    both = ctx.directional_derivative(second, dlog_permittivity={"host": 1.})
    np.testing.assert_allclose(both, jacobian[..., 1] + jacobian[..., 2], rtol=4e-6, atol=1e-8)
    np.testing.assert_array_equal(ctx.directional_derivative(second), np.zeros(acq.data_shape))

    with pytest.raises(ValueError, match="fixed"):
        ctx.directional_derivative(second, dlog_permittivity={"water": 1.})
    with pytest.raises(ValueError, match="interface"):
        ctx.directional_derivative(first, dcoefficients={"typo": direction[:, 0]})
    with pytest.raises(ValueError, match="modes"):
        ctx.directional_derivative(first, dcoefficients={"inner": [1, 2]})
