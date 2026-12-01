"""Checks of the exact rod series on the two separated-rod scenes.

Run from the repo root:
    python -m pytest experiments/predict_separated_rods/test_cylinder_series.py -q
"""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import h1vp, hankel1, jv, jvp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cylinder_series as series  # noqa: E402

# Lengths in metres: (centres, radii) of the two rods.
SCENES = {
    "fitted": (
        np.array([[-0.012275586860791192, -0.0430100359534781], [-0.0025720833536714647, 0.045546358030689134]]),
        np.array([0.016260136738562625, 0.015808982599444839]),
    ),
    "nominal": (np.array([[0.0, -0.045], [0.0, 0.045]]), np.array([0.015, 0.015])),
}
PERMITTIVITY = np.array([3.0, 3.0])
ALL_GHZ = (1, 2, 3, 4, 5, 6, 7, 8)


def ring(radius, step_degrees, count):
    angle = np.deg2rad(step_degrees * np.arange(count))
    return radius * np.stack([np.cos(angle), np.sin(angle)], axis=1)


SOURCES = ring(0.72, 10, 36)
RECEIVERS = ring(0.76, 5, 72)


def wavenumber(ghz):
    return 2 * np.pi * ghz * 1e9 / 299792458.0


def relative(value, reference):
    return np.linalg.norm(value - reference) / np.linalg.norm(reference)


def one_rod_closed_form(centre, radius, permittivity, k, sources, receivers, order=30):
    """Textbook series for one rod, written about the rod's own centre."""
    n = np.arange(-order, order + 1)
    k_in = k * np.sqrt(permittivity)
    x, y = k * radius, k_in * radius
    top = k_in * jvp(n, y) * jv(n, x) - k * jv(n, y) * jvp(n, x)
    bottom = k_in * jvp(n, y) * hankel1(n, x) - k * jv(n, y) * h1vp(n, x)
    s = (sources - centre) @ np.array([1.0, 1.0j])
    r = (receivers - centre) @ np.array([1.0, 1.0j])
    arriving = 0.25j * hankel1(n, k * np.abs(s)[:, None]) * np.exp(-1j * n * np.angle(s)[:, None])
    leaving = hankel1(n, k * np.abs(r)[:, None]) * np.exp(1j * n * np.angle(r)[:, None])
    return (arriving * (-top / bottom)) @ leaving.T


@pytest.mark.parametrize("scene", SCENES)
@pytest.mark.parametrize("ghz", (1, 4, 8))
def test_field_and_normal_derivative_are_continuous_across_the_circles(scene, ghz):
    centers, radii = SCENES[scene]
    mismatch = series.interface_mismatch(centers, radii, PERMITTIVITY, wavenumber(ghz), SOURCES)
    assert mismatch["field"] <= 1e-10
    assert mismatch["normal_derivative"] <= 1e-10


@pytest.mark.parametrize("scene", SCENES)
@pytest.mark.parametrize("ghz", (1, 8))
def test_swapping_sources_and_receivers_gives_the_transpose(scene, ghz):
    centers, radii = SCENES[scene]
    k = wavenumber(ghz)
    forward = series.scattered_field(centers, radii, PERMITTIVITY, k, SOURCES, RECEIVERS)
    backward = series.scattered_field(centers, radii, PERMITTIVITY, k, RECEIVERS, SOURCES)
    assert relative(backward.T, forward) <= 1e-12


@pytest.mark.parametrize("scene", SCENES)
@pytest.mark.parametrize("ghz", (1, 8))
def test_rods_with_the_background_permittivity_do_not_scatter(scene, ghz):
    centers, radii = SCENES[scene]
    k = wavenumber(ghz)
    field = series.scattered_field(centers, radii, np.ones(2), k, SOURCES, RECEIVERS)
    distance = np.linalg.norm(SOURCES[:, None, :] - RECEIVERS[None, :, :], axis=2)
    incident = 0.25j * hankel1(0, k * distance)
    assert np.abs(field).max() <= 1e-13 * np.abs(incident).max()


@pytest.mark.parametrize("scene", SCENES)
@pytest.mark.parametrize("ghz", ALL_GHZ)
def test_one_rod_matches_the_closed_form(scene, ghz):
    centers, radii = SCENES[scene]
    k = wavenumber(ghz)
    field = series.scattered_field(centers[:1], radii[:1], PERMITTIVITY[:1], k, SOURCES, RECEIVERS)
    exact = one_rod_closed_form(centers[0], radii[0], PERMITTIVITY[0], k, SOURCES, RECEIVERS)
    assert relative(field, exact) <= 1e-12


@pytest.mark.parametrize("scene", SCENES)
@pytest.mark.parametrize("ghz", ALL_GHZ)
def test_default_order_is_converged(scene, ghz):
    centers, radii = SCENES[scene]
    k = wavenumber(ghz)
    order = series.default_order(k, radii, PERMITTIVITY)
    field = series.scattered_field(centers, radii, PERMITTIVITY, k, SOURCES, RECEIVERS, order=order)
    finer = series.scattered_field(centers, radii, PERMITTIVITY, k, SOURCES, RECEIVERS, order=order + 8)
    assert field.shape == (36, 72)
    assert relative(field, finer) <= 1e-12


@pytest.mark.parametrize("scene", SCENES)
def test_uncoupled_field_is_the_sum_of_the_single_rods(scene):
    centers, radii = SCENES[scene]
    k = wavenumber(8)
    uncoupled = series.scattered_field(centers, radii, PERMITTIVITY, k, SOURCES, RECEIVERS, coupled=False)
    single = sum(
        one_rod_closed_form(centers[p], radii[p], PERMITTIVITY[p], k, SOURCES, RECEIVERS) for p in range(2)
    )
    assert relative(uncoupled, single) <= 1e-12


def test_coupling_between_the_rods_changes_the_field():
    centers, radii = SCENES["fitted"]
    k = wavenumber(8)
    coupled = series.scattered_field(centers, radii, PERMITTIVITY, k, SOURCES, RECEIVERS)
    uncoupled = series.scattered_field(centers, radii, PERMITTIVITY, k, SOURCES, RECEIVERS, coupled=False)
    assert relative(uncoupled, coupled) > 1e-3
