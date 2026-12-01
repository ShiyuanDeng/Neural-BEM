"""Fabricated scenes for birth eligibility, endpoint clearance and image orientation."""
import numpy as np
import pytest

from bem_inverse import FourierCurve, RegionInterface, RegionScene
from bem_inverse.inclusion_geometry import admissible_birth_sites, endpoint_bounds, rasterize_scene


SETTINGS = dict(bounds_m=((-1., -1.), (1., 1.)), wavelength_m=.25, resolution=64)


def nested_scene():
    child = RegionInterface("inner", FourierCurve.circle(.08), "core", "shell")
    host = RegionInterface("outer", FourierCurve.circle(.30), "shell", "bath")
    return RegionScene((child, host), {"core": "liquid", "shell": "glass", "bath": "air"},
                       {"liquid": 1.25, "glass": 2.5, "air": 1.}, exterior="bath")


def test_sites_assign_deepest_parent_and_use_declared_radius_and_clearances():
    points = np.array([[.8, 0.], [.16, 0.], [0., 0.], [.27, 0.], [.38, 0.], [.99, 0.]])
    parents, radii, valid = admissible_birth_sites(nested_scene(), points, radius_m=.2, **SETTINGS)
    assert list(parents) == ["bath", "shell", "core", "shell", "bath", "bath"]
    np.testing.assert_allclose(radii, [.05, .05, .032, .05, .05, .05])
    np.testing.assert_array_equal(valid, [True, True, True, False, False, False])
    parents, radii, valid = admissible_birth_sites(None, points, radius_m=.2, **SETTINGS)
    assert set(parents) == {"exterior"}
    np.testing.assert_allclose(radii, .05)
    assert valid[0] and not valid[-1]


def test_endpoint_retains_slack_on_near_and_intersecting_siblings_and_box_contacts():
    def siblings(distance):
        first = RegionInterface("one", FourierCurve.circle(.1), "left", "air")
        second = RegionInterface("two", FourierCurve.circle(.1, distance), "right", "air")
        return RegionScene((first, second), {"left": "a", "right": "a", "air": "air"},
                           {"a": 2., "air": 1.})

    result = endpoint_bounds(siblings(.22), **SETTINGS)
    assert not result["ok"] and result["reason"] == "insufficient_pair_clearance"
    assert result["pair_slack_m"] == pytest.approx(.02 - 2 * .1 * 2 * np.pi / 64)
    assert result["box_slack_m"] == pytest.approx(.68)
    assert result["required_pair_slack_m"] == pytest.approx(.0025)
    assert endpoint_bounds(siblings(.23), **SETTINGS)["ok"]
    crossing = endpoint_bounds(siblings(.15), **SETTINGS)
    assert not crossing["ok"] and crossing["pair_slack_m"] < 0.
    touching = endpoint_bounds(siblings(.9), **SETTINGS)
    assert not touching["ok"] and touching["box_slack_m"] == pytest.approx(0.)
    assert endpoint_bounds(None, **SETTINGS)["box_slack_m"] is None


def test_raster_traverses_unordered_nesting_and_preserves_pixel_positions():
    x = np.array([.8, .16, .0])
    y = np.array([.5, .02])
    expected = np.array([[1., 1., 1.], [1., 2.5, 1.25]])
    scene = nested_scene()
    np.testing.assert_array_equal(rasterize_scene(scene, x, y, 1.), expected)
    # Mesh inputs can encode a different native flattening convention.
    xx, yy = np.meshgrid(x, y, indexing="ij")
    np.testing.assert_array_equal(rasterize_scene(scene, xx, yy, 1.), expected.T)
    np.testing.assert_array_equal(rasterize_scene(None, x, y, 1.5), np.full((2, 3), 1.5))
