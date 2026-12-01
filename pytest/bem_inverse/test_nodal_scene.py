"""Nodal scattered fields and shape derivatives on measured acquisition rows."""
from dataclasses import replace

import numpy as np
import pytest

from bem_inverse import (Execution, FourierCurve, Observation, PlaneWaveAcquisition,
                         PointSourceAcquisition, SeparatedCurves, make_backend)
from bem_inverse.continuation.geometry import resize
from bem_inverse.geometry_selection import make_update
from gpr_bem_kress import cuda_assembly


@pytest.fixture(params=['off', 'per_curve'])
def backend(request):
    return make_backend('nodal_kress', Execution(device='cpu', nodal_geometry_reuse=request.param))


def observation(sources, receivers, *, paired=False, mask=None):
    acquisition = PointSourceAcquisition(sources, receivers, strength=.8-.3j, paired=paired, mask=mask)
    return Observation(2.3, acquisition, np.ones(acquisition.data_shape), 1.)


def rods(first_radius=.30):
    return SeparatedCurves((FourierCurve.circle(first_radius, -.56+.14j),
                            FourierCurve.circle(.24, .43-.07j)))


class RadiusDirection:
    """A radius increment moves every node of the selected circle outwards."""

    def velocities(self, component, boundary):
        direction = np.zeros((boundary.num_nodes, 1))
        direction[boundary.component_slices[component]] = 1.
        return direction


def test_two_rods_on_shared_ring_match_individual_measured_pairs(backend):
    context, forward = backend
    receivers = np.array([[3., .1], [.7, 2.9], [-2.8, .3], [-1.9, -2.2], [1., -3.]])
    sources = receivers[[0, 2, 4]]
    mask = np.array([[0, 1, 1, 0, 1], [0, 1, 0, 1, 0], [1, 0, 0, 1, 0]], dtype=bool)
    measured = observation(sources, receivers, mask=mask)
    scene = rods()
    state = forward(scene, measured, contrast=3., resolution=32)

    expected = []
    for source, receiver in zip(*np.nonzero(mask)):
        pair = observation(sources[[source]], receivers[[receiver]], paired=True)
        expected.append(forward(scene, pair, contrast=3., resolution=32).prediction.item())
    np.testing.assert_allclose(state.prediction, expected, rtol=1e-11, atol=1e-13)

    # The coupled field includes repeat scattering between the two interfaces.
    independent_fields = [forward(rod, measured, contrast=3., resolution=32).prediction
                          for rod in scene.curves]
    assert np.linalg.norm(state.prediction - sum(independent_fields)) > 1e-4 * np.linalg.norm(state.prediction)

    step = 1e-5
    plus = forward(rods(.30+step), measured, contrast=3., resolution=32).prediction
    minus = forward(rods(.30-step), measured, contrast=3., resolution=32).prediction
    derivative = context.derivative(state, RadiusDirection(), 0)
    assert derivative.shape == (len(expected), 1)
    np.testing.assert_allclose(derivative[:, 0], (plus-minus)/(2*step), rtol=1e-5, atol=1e-9)

    mask[0, 0] = True
    with pytest.raises(ValueError, match='distinct'):
        observation(sources, receivers, mask=mask)


def test_single_curve_mask_selects_full_field_and_full_slider_jacobian(backend):
    context, forward = backend
    sources = np.array([[3., .1], [.7, 2.9]])
    receivers = np.array([[-2.8, .3], [-1.9, -2.2], [1., -3.]])
    mask = np.array([[True, False, True], [False, True, False]])
    measured = observation(sources, receivers, mask=mask)
    curve = resize(FourierCurve(np.array([.055, .08-.11j, .45])), 6)
    masked = forward(curve, measured, contrast=3., resolution=48)
    full = forward(curve, observation(sources, receivers), contrast=3., resolution=48)
    assert full.prediction.shape == (2, 3)
    np.testing.assert_allclose(masked.prediction, full.prediction[mask], rtol=1e-12, atol=1e-14)
    one_rod = forward(SeparatedCurves((curve,)), measured, contrast=3., resolution=48)
    np.testing.assert_allclose(masked.prediction, one_rod.prediction, rtol=1e-11, atol=1e-13)

    slider, trial = make_update('slider', 1., context.execution)
    space = slider.prepare(curve, update_modes=2, curve_modes=curve.band)
    masked_jacobian = context.derivative(masked, slider, space)
    full_jacobian = context.derivative(full, slider, space)
    assert full_jacobian.shape == (2, 3, 5)
    np.testing.assert_allclose(masked_jacobian, full_jacobian[mask], rtol=1e-12, atol=1e-14)

    direction = np.array([.55, -.37, .29, .46, .52])
    step = 1e-5
    plus, _ = trial(step*direction, prepared=space)
    minus, _ = trial(-step*direction, prepared=space)
    difference = (forward(plus, measured, contrast=3., resolution=48).prediction
                  - forward(minus, measured, contrast=3., resolution=48).prediction)/(2*step)
    np.testing.assert_allclose(masked_jacobian @ direction, difference, rtol=1e-5, atol=1e-9)


def test_real_plane_wave_mask_selects_the_full_table(backend):
    _, forward = backend
    curve = FourierCurve.circle(.4, -.1+.2j)
    acquisition = PlaneWaveAcquisition([[1., 0.], [0., -1.]], [[2.1, 0.], [0., 2.5], [-2.3, -.2]])
    mask = np.array([[False, True, True], [True, False, True]])
    full = Observation(2.3, acquisition, np.ones(acquisition.data_shape), 1.)
    measured = Observation(2.3, replace(acquisition, mask=mask), np.ones(mask.sum()), 1.)
    expected = forward(curve, full, contrast=3., resolution=32).prediction
    actual = forward(curve, measured, contrast=3., resolution=32).prediction
    np.testing.assert_allclose(actual, expected[mask], rtol=1e-12, atol=1e-14)


@pytest.mark.skipif(not cuda_assembly.available(), reason='CUDA unavailable')
def test_masked_cuda_fields_match_cpu_for_single_and_separated_curves():
    scene = rods()
    measured = observation([[3., 0.], [0., 3.]], [[0., 3.], [-3., 0.], [3., 0.]],
                           mask=[[True, True, False], [False, True, True]])
    _, cpu_forward = make_backend('nodal_kress', Execution(device='cpu'))
    _, cuda_forward = make_backend('nodal_kress', Execution(device='cuda', nodal_geometry_reuse='per_curve'))
    for shape in (scene.curves[0], scene):
        expected = cpu_forward(shape, measured, contrast=3., resolution=32).prediction
        result = cuda_forward(shape, measured, contrast=3., resolution=32)
        assert result.diagnostics['device'] == 'cuda'
        np.testing.assert_allclose(result.prediction, expected, rtol=1e-11, atol=1e-13)


@pytest.mark.parametrize(('inner_center', 'reason'),
                         [(0j, 'nested'), (.45+0j, 'intersect'), (.71+0j, 'too close')])
def test_nodal_scene_refuses_unsupported_topology(backend, inner_center, reason):
    _, forward = backend
    measured = observation([[3., 0.]], [[0., 3.]], mask=[[True]])
    with pytest.raises(ValueError, match=reason):
        scene = SeparatedCurves((FourierCurve.circle(.5), FourierCurve.circle(.2, inner_center)))
        forward(scene, measured, contrast=3., resolution=32)


def test_scene_refuses_transmitter_inside_a_rod(backend):
    _, forward = backend
    measured = observation([[-.56, .14]], [[3., .1]], mask=[[True]])
    with pytest.raises(ValueError, match='exterior'):
        forward(rods(), measured, contrast=3., resolution=32)


def test_damped_inputs_refuse_scenes_and_masked_single_curve_data(backend):
    _, forward = backend
    unmasked = observation([[3., 0.]], [[0., 3.]], paired=True)
    measured = observation([[3., 0.]], [[0., 3.]], mask=[[True]])
    with pytest.raises(ValueError, match='real.frequency'):
        forward(rods(), replace(unmasked, wavenumber=2.3+.2j), contrast=3., resolution=32)
    with pytest.raises(ValueError, match='real.frequency'):
        forward(FourierCurve.circle(.3), replace(measured, wavenumber=2.3+.2j),
                contrast=3., resolution=32)
