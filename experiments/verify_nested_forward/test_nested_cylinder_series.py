"""Checks of the exact nested-cylinder series on the five nested scenes.

Run from the repo root:
    python -m pytest experiments/verify_nested_forward/test_nested_cylinder_series.py -q
"""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import h1vp, hankel1, jv, jvp, yv, yvp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "predict_separated_rods"))
import cylinder_series as rods  # noqa: E402  (separate-rod series of the previous step)
import nested_cylinder_series as nested  # noqa: E402

# Lengths in metres. The host is centred at the origin.
HOST_RADIUS, CORE_RADIUS = 0.040, 0.0155
OFF_CENTRE = (-0.003, 0.004)  # 5 mm off centre and off every mirror line of the antenna ring
SCENES = {  # host permittivity, core permittivity, core centre
    "coated": (1.45, 3.0, (0.0, 0.0)),
    "offset_core": (1.45, 3.0, OFF_CENTRE),
    "air_cavity": (3.0, 1.0, OFF_CENTRE),
    "core_is_host": (1.45, 1.45, OFF_CENTRE),
    "host_is_air": (1.0, 3.0, OFF_CENTRE),
}
WITH_INNER_WALL = ("coated", "offset_core", "air_cavity")
ALL_GHZ = (2, 3, 4, 5, 6, 7, 8, 9, 10)


def ring(radius, step_degrees, count, first_degrees=0.0):
    angle = np.deg2rad(first_degrees + step_degrees * np.arange(count))
    return radius * np.stack([np.cos(angle), np.sin(angle)], axis=1)


SOURCES = ring(1.67, 45, 8)
RECEIVERS = ring(1.67, 1, 360)
BOTH_WAYS = np.concatenate([SOURCES, ring(1.2, 45, 8, first_degrees=20.0)])


def wavenumber(ghz):
    return 2 * np.pi * ghz * 1e9 / 299792458.0


def relative(value, reference):
    return np.linalg.norm(value - reference) / np.linalg.norm(reference)


def scene_arguments(scene, k):
    host, core, core_centre = SCENES[scene]
    return (0.0, 0.0), HOST_RADIUS, host, core_centre, CORE_RADIUS, core, k


def nested_field(scene, k, sources=SOURCES, receivers=RECEIVERS, order=None):
    return nested.scattered_field(*scene_arguments(scene, k), sources, receivers, order=order)


def series_about(centre, response, k, sources, receivers):
    """Sum response_n d_n H_n(k r) exp(i n theta) about one centre, for orders -N..N."""
    n = np.arange(-(len(response) // 2), len(response) // 2 + 1)
    s = (sources - np.asarray(centre)) @ np.array([1.0, 1.0j])
    r = (receivers - np.asarray(centre)) @ np.array([1.0, 1.0j])
    arriving = 0.25j * hankel1(n, k * np.abs(s)[:, None]) * np.exp(-1j * n * np.angle(s)[:, None])
    leaving = hankel1(n, k * np.abs(r)[:, None]) * np.exp(1j * n * np.angle(r)[:, None])
    return (arriving * response) @ leaving.T


def one_rod_closed_form(centre, radius, permittivity, k, sources=SOURCES, receivers=RECEIVERS, order=40):
    """Textbook series for one rod, written about the rod's own centre."""
    n = np.arange(-order, order + 1)
    k_in = k * np.sqrt(permittivity)
    x, y = k * radius, k_in * radius
    top = k_in * jvp(n, y) * jv(n, x) - k * jv(n, y) * jvp(n, x)
    bottom = k_in * jvp(n, y) * hankel1(n, x) - k * jv(n, y) * h1vp(n, x)
    return series_about(centre, -top / bottom, k, sources, receivers)


def coated_closed_form(k, host, core, order=40):
    """Textbook coated cylinder at the origin: per order a 4 x 4 system for the amplitudes of
    H_n outside, J_n and Y_n in the shell and J_n in the core, driven by a unit J_n outside."""
    n = np.arange(-order, order + 1)
    k_h, k_c = k * np.sqrt(host), k * np.sqrt(core)
    x, y1, y2, z = k * HOST_RADIUS, k_h * HOST_RADIUS, k_h * CORE_RADIUS, k_c * CORE_RADIUS
    zero = np.zeros(len(n))
    matrix = np.array([
        [hankel1(n, x), -jv(n, y1), -yv(n, y1), zero],
        [k * h1vp(n, x), -k_h * jvp(n, y1), -k_h * yvp(n, y1), zero],
        [zero, jv(n, y2), yv(n, y2), -jv(n, z)],
        [zero, k_h * jvp(n, y2), k_h * yvp(n, y2), -k_c * jvp(n, z)],
    ]).transpose(2, 0, 1)
    right = np.array([-jv(n, x), -k * jvp(n, x), zero, zero]).T[:, :, None]
    response = np.linalg.solve(matrix, right)[:, 0, 0]
    return series_about((0.0, 0.0), response, k, SOURCES, RECEIVERS)


@pytest.mark.parametrize("scene", WITH_INNER_WALL)
@pytest.mark.parametrize("ghz", (2, 5, 10))
def test_field_and_normal_derivative_are_continuous_across_both_circles(scene, ghz):
    mismatch = nested.interface_mismatch(*scene_arguments(scene, wavenumber(ghz)), SOURCES)
    assert sorted(mismatch) == [
        "inner_field", "inner_normal_derivative", "outer_field", "outer_normal_derivative"]
    for name, value in mismatch.items():
        assert value <= 1e-10, name


@pytest.mark.parametrize("scene", ("offset_core", "air_cavity"))
@pytest.mark.parametrize("ghz", (2, 10))
def test_swapping_sources_and_receivers_gives_the_transpose(scene, ghz):
    field = nested_field(scene, wavenumber(ghz), BOTH_WAYS, BOTH_WAYS)
    assert relative(field.T, field) <= 1e-12


@pytest.mark.parametrize("ghz", ALL_GHZ)
def test_concentric_core_matches_the_coated_cylinder_closed_form(ghz):
    k = wavenumber(ghz)
    host, core, _ = SCENES["coated"]
    assert relative(nested_field("coated", k), coated_closed_form(k, host, core)) <= 1e-12


@pytest.mark.parametrize("scene", SCENES)
@pytest.mark.parametrize("ghz", ALL_GHZ)
def test_default_order_is_converged(scene, ghz):
    k = wavenumber(ghz)
    host, core, _ = SCENES[scene]
    order = nested.default_order(k, HOST_RADIUS, host, CORE_RADIUS, core)
    field = nested_field(scene, k, order=order)
    finer = nested_field(scene, k, order=order + 8)
    assert field.shape == (8, 360)
    assert relative(field, finer) <= 1e-12


@pytest.mark.parametrize("scene", ("core_is_host", "host_is_air"))
@pytest.mark.parametrize("ghz", ALL_GHZ)
def test_a_transparent_wall_leaves_one_lone_cylinder(scene, ghz):
    k = wavenumber(ghz)
    if scene == "core_is_host":  # a lone foam disk
        centre, radius, permittivity = (0.0, 0.0), HOST_RADIUS, SCENES[scene][0]
    else:  # a lone plastic rod at its off-centre position
        centre, radius, permittivity = OFF_CENTRE, CORE_RADIUS, SCENES[scene][1]
    field = nested_field(scene, k)
    assert relative(field, one_rod_closed_form(centre, radius, permittivity, k)) <= 1e-12
    assert relative(field, rods.scattered_field([centre], [radius], [permittivity], k, SOURCES, RECEIVERS)) <= 1e-12


def test_the_inner_wall_changes_the_field():
    k = wavenumber(10)
    offset_core, air_cavity = nested_field("offset_core", k), nested_field("air_cavity", k)
    foam_disk = one_rod_closed_form((0.0, 0.0), HOST_RADIUS, 1.45, k)
    plastic_disk = one_rod_closed_form((0.0, 0.0), HOST_RADIUS, 3.0, k)
    assert relative(foam_disk, offset_core) > 1e-3
    assert relative(plastic_disk, air_cavity) > 1e-3
    assert relative(nested_field("coated", k), offset_core) > 1e-3


@pytest.mark.parametrize("scene", ("offset_core", "air_cavity"))
@pytest.mark.parametrize("ghz", (2, 10))
def test_turning_the_whole_scene_leaves_the_field_unchanged(scene, ghz):
    """Turn core, sources and receivers together; this sees the sign of the Graf phase."""
    k, turn = wavenumber(ghz), np.deg2rad(37.0)
    spin = np.array([[np.cos(turn), np.sin(turn)], [-np.sin(turn), np.cos(turn)]])
    host, core, centre = SCENES[scene]
    turned = nested.scattered_field((0.0, 0.0), HOST_RADIUS, host, np.array(centre) @ spin, CORE_RADIUS, core,
                                    k, SOURCES @ spin, RECEIVERS @ spin)
    assert relative(turned, nested_field(scene, k)) <= 1e-12
