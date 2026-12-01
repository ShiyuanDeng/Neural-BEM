"""Forward-only nodal checks for prescribed interfaces between material regions."""
from dataclasses import replace

import numpy as np
import pytest

from bem_inverse import (Execution, FourierCurve, Observation, PlaneWaveAcquisition,
                         PointSourceAcquisition, RegionInterface, RegionScene,
                         SeparatedCurves, make_backend)
from bem_inverse.mie_localize import paired_data


@pytest.fixture
def forward():
    return make_backend('nodal_kress', Execution(device='cpu'))[1]


def observation(acquisition):
    return Observation(2.3, acquisition, np.ones(acquisition.data_shape), 1.)


def coated(host_eps, core_eps, center=.13-.06j):
    outer = RegionInterface('outer', FourierCurve.circle(.85), inside='host', outside='outside')
    inner = RegionInterface('inner', FourierCurve.circle(.25, center), inside='core', outside='host')
    core_material = 'air' if core_eps == 1. else 'inclusion'
    return RegionScene(interfaces=(outer, inner), exterior='outside',
                       regions={'outside': 'air', 'host': 'shell', 'core': core_material},
                       materials={'shell': host_eps, 'air': 1., core_material: core_eps})


def test_coincident_source_receiver_scattered_disk_matches_exact_series(forward):
    points = np.array([[2., .3]])
    with pytest.raises(ValueError, match="distinct"):
        PointSourceAcquisition(points, points)
    acquisition = PointSourceAcquisition(points, points, allow_coincident_scattered=True,
                                         strength=.6-.4j)
    measured = observation(acquisition)
    radius, center, eps = .7, .13-.06j, 2.5
    disk = RegionScene((RegionInterface('wall', FourierCurve.circle(radius, center), 'disk', 'air'),),
                       {'disk': 'solid', 'air': 'air'}, {'solid': eps, 'air': 1.})
    expected = acquisition.strength * paired_data(measured.wavenumber, eps, [center], [radius],
                                                  points, points, cutoff=24)[0, 0]
    actual = forward(disk, measured, contrast=None, resolution=64).prediction
    assert actual.shape == (1,)
    np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=0.)


def test_siblings_reproduce_separated_rods_on_measured_pairs(forward):
    left = FourierCurve(np.array([.025j, -.58+.11j, .28]))
    right = FourierCurve.circle(.21, .52-.08j)
    scene = RegionScene(
        interfaces=(RegionInterface('left', left, inside='first', outside='bath'),
                    RegionInterface('right', right, inside='second', outside='bath')),
        regions={'first': 'rod', 'second': 'rod', 'bath': 'fluid'},
        materials={'rod': 6., 'fluid': 2.}, exterior='bath')
    ring = np.array([[2., .2], [-.3, 2.2], [-2.1, -.1], [.4, -2.]])
    mask = np.array([[False, True, False, True], [True, False, False, True]])
    measured = observation(PointSourceAcquisition(ring[[0, 2]], ring, strength=.6-.4j,
                                                  paired=False, mask=mask))
    # The observed wavenumber is in the exterior fluid, so the old contrast is 6 / 2.
    expected = forward(SeparatedCurves((left, right)), measured, contrast=3., resolution=48)
    result = forward(scene, measured, contrast=None, resolution=48)
    assert result.prediction.shape == (4,)
    np.testing.assert_allclose(result.prediction, expected.prediction, rtol=1e-9, atol=1e-12)


@pytest.mark.parametrize('vanishing', ['inner', 'outer'])
def test_vanishing_interface_recovers_one_curve(forward, vanishing):
    scene = coated(2.5 if vanishing == 'inner' else 1., 2.5)
    visible = scene.interfaces[0 if vanishing == 'inner' else 1].curve
    measured = observation(PointSourceAcquisition([[2.3, .8], [-1.7, 1.1]],
                                                   [[1.3, -1.8], [-2.2, -.7]],
                                                   strength=.4+.7j, paired=True))
    expected = forward(visible, measured, contrast=2.5, resolution=64).prediction
    result = forward(scene, measured, contrast=None, resolution=64).prediction
    assert result.shape == (2,)
    np.testing.assert_allclose(result, expected, rtol=2e-8, atol=1e-11)


def test_offset_air_cavity_removes_the_core_volume_to_first_order(forward):
    # At unit permittivity the field derivative is linear in the material
    # perturbation. A shell is the full outer body minus the offset core.
    measured = observation(PlaneWaveAcquisition([[1., 0.], [0., -1.]],
                                                 [[1.4, 1.9], [-2.3, -.2], [.3, -2.]],
                                                 mask=[[True, False, True], [False, True, True]]))

    def fields(relative_change):
        scene = coated(1. + relative_change, 1.)
        shell = forward(scene, measured, contrast=None, resolution=64).prediction
        disks = [forward(interface.curve, measured, contrast=1. + relative_change,
                         resolution=64).prediction for interface in scene.interfaces]
        return shell, disks[0] - disks[1]

    plus, expected_plus = fields(1e-4)
    minus, expected_minus = fields(-1e-4)
    np.testing.assert_allclose((plus - minus)/2e-4, (expected_plus - expected_minus)/2e-4,
                               rtol=8e-7, atol=1e-8)


def test_offset_cavity_is_reciprocal_and_independent_of_interface_order(forward):
    scene = coated(2.7, 1.)
    a = np.array([[2.4, .3], [-1.5, .9]])
    b = np.array([[.4, -2.3], [1.1, 1.6], [-2.1, -.8]])
    measured = observation(PointSourceAcquisition(a, b, paired=False))
    reverse = observation(PointSourceAcquisition(b, a, paired=False))
    result = forward(scene, measured, contrast=None, resolution=64).prediction
    reordered = replace(scene, interfaces=tuple(reversed(scene.interfaces)))
    transpose = forward(reordered, reverse, contrast=None, resolution=64).prediction
    assert result.shape == (2, 3)
    np.testing.assert_allclose(result, transpose.T, rtol=2e-8, atol=1e-11)


def test_inserting_an_interface_inside_one_material_preserves_a_deeper_core(forward):
    scene = coated(2.7, 1.4, center=.08+.04j)
    outer, inner = scene.interfaces
    middle = RegionInterface('middle', FourierCurve.circle(.57), inside='middle', outside='host')
    subdivided = replace(scene, interfaces=(replace(inner, outside='middle'), outer, middle),
                         regions={**scene.regions, 'middle': 'shell'})
    measured = observation(PlaneWaveAcquisition.ring(2, 3, radius=2.6))
    expected = forward(scene, measured, contrast=None, resolution=64).prediction
    actual = forward(subdivided, measured, contrast=None, resolution=64).prediction
    np.testing.assert_allclose(actual, expected, rtol=2e-8, atol=1e-11)


@pytest.mark.parametrize('position', ['source', 'receiver'])
def test_antennas_in_an_air_cavity_are_outside_the_exterior_domain(forward, position):
    scene = coated(2., 1.)
    source = [[.13, -.06]] if position == 'source' else [[2., .3]]
    receiver = [[.13, -.06]] if position == 'receiver' else [[-1.9, .8]]
    measured = observation(PointSourceAcquisition(source, receiver))
    with pytest.raises(ValueError, match='exterior'):
        forward(scene, measured, contrast=None, resolution=64)


@pytest.mark.parametrize(('center', 'declared_outside'), [
    (0j, 'outside'),           # Nested geometry declared as siblings.
    (1.5+0j, 'host'),          # Disjoint geometry declared as a child.
    (.78+0j, 'host'),          # Intersecting even though the child's centre is inside.
    (.595+0j, 'host'),         # Contained but below the cross-quadrature clearance.
])
def test_declared_regions_must_match_resolved_geometry(forward, center, declared_outside):
    measured = observation(PlaneWaveAcquisition.ring(1, 2, radius=3.))
    with pytest.raises(ValueError):
        scene = coated(2., 1.4, center=center)
        outer, inner = scene.interfaces
        scene = replace(scene, interfaces=(outer, replace(inner, outside=declared_outside)))
        forward(scene, measured, contrast=None, resolution=64)


def test_region_graph_requires_stable_ids_and_known_materials():
    scene = coated(2., 1.5)
    outer, inner = scene.interfaces
    with pytest.raises(ValueError, match='unique'):
        replace(scene, interfaces=(outer, replace(inner, id=outer.id)))
    with pytest.raises(ValueError, match='cycle'):
        replace(scene, interfaces=(replace(outer, outside='core'), inner))
    with pytest.raises(ValueError, match='unknown material'):
        replace(scene, regions={**scene.regions, 'core': 'undeclared'})


def test_scene_rejects_ambiguous_contrast_damping_and_explicit_cuda(forward):
    scene = coated(2., 1.)
    measured = observation(PlaneWaveAcquisition.ring(1, 2, radius=3.))
    with pytest.raises(ValueError, match='contrast'):
        forward(scene, measured, contrast=2., resolution=64)
    with pytest.raises(ValueError, match='real'):
        forward(scene, replace(measured, wavenumber=2.3+.1j), contrast=None, resolution=64)
    _, cuda_forward = make_backend('nodal_kress', Execution(device='cuda'))
    with pytest.raises((ValueError, RuntimeError), match='(?i)cpu|cuda'):
        cuda_forward(scene, measured, contrast=None, resolution=64)
