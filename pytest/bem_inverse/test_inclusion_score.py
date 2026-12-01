"""One illumination and fabricated receiver rows for the opt-in inclusion map."""
from dataclasses import replace

import numpy as np
import pytest
from scipy.special import hankel1

from bem_inverse import (Execution, FourierCurve, Observation, PointSourceAcquisition,
                         RegionInterface, RegionScene, make_backend)
from bem_inverse.inclusion_score import inclusion_score


def observation(unit=1.):
    angles = np.linspace(0., 2*np.pi, 12, endpoint=False)
    ring = 1.2*np.column_stack((np.cos(angles), np.sin(angles))) / unit
    mask = np.ones((1, len(ring)), bool)
    mask[0, [0, 3, 11]] = False
    acq = PointSourceAcquisition(ring[[0]], ring, strength=.7-1.2j, paired=False, mask=mask)
    return Observation(5.5*unit, acq, np.ones(acq.data_shape), 1.)


def atom(obs, point):
    acq = obs.acquisition
    green = lambda distance: .25j*hankel1(0, obs.wavenumber*distance)
    return (obs.wavenumber**2 * acq.strength * green(np.linalg.norm(acq.sources[0]-point))
            * green(np.linalg.norm(acq.receivers[acq.mask[0]]-point, axis=1)))


def test_projecting_real_nuisance_columns_recovers_the_additional_inclusion():
    obs = observation()
    points = np.array([[-.28, -.10], [.14, .20], [.01, -.30], [.22, -.25]]).reshape(2, 2, 2)
    nuisance, extra = [atom(obs, xy) for xy in points[0]]
    tangent = np.column_stack([nuisance, nuisance*1e-12, nuisance*0.])
    residual = 10*nuisance + .002*extra
    result = inclusion_score(obs, points, residual, tangent)
    assert result.tangent_rank == 1 and result.raw.shape == (2, 2)
    assert result.raw.argmax() == 0 and result.projected.argmax() == 1
    assert result.raw[0, 0] > .99 and result.projected[0, 0] == 0.
    assert result.identifiable_fraction[0, 0] == 0. and result.identifiable_fraction[0, 1] > .2
    assert result.projected[0, 1] == pytest.approx(1.)
    assert result.projected_amplitude[0, 1] == pytest.approx(.002)

    # A real shift along a complex nuisance column removes only its real direction.
    result = inclusion_score(obs, points, extra, (1j*extra)[:, None])
    assert result.projected[0, 1] == pytest.approx(1.)
    assert result.identifiable_fraction[0, 1] == pytest.approx(1.)


def test_remaining_atom_norm_can_change_ranking_at_a_stationary_fit():
    obs = observation()
    sites = np.array([[.12, .14], [.19, .20]])
    a, b = [atom(obs, xy) for xy in sites]
    residual = b + .3j*b
    residual /= np.linalg.norm(residual)
    tangent = a - residual*np.vdot(residual, a).real
    assert abs(np.vdot(tangent, residual).real) < 1e-14
    result = inclusion_score(obs, sites, residual, tangent[:, None])
    assert result.raw.argmax() == 1 and result.projected.argmax() == 0
    assert .2 < result.identifiable_fraction[0] < 1.
    assert result.projected[0] == pytest.approx(1.)


def test_exact_small_disk_scattered_field_checks_point_source_phase_sign_and_physical_units():
    obs = observation(unit=.05)
    point_m = np.array([.14, .20])
    radius_m, jump = .0006, .1
    curve = FourierCurve.circle(radius_m/.05, complex(*point_m)/.05)
    scene = RegionScene((RegionInterface('wall', curve, 'disk', 'air'),),
                        {'disk': 'material', 'air': 'air'}, {'material': 1.+jump, 'air': 1.})
    ctx, forward = make_backend('nodal_kress', Execution(device='cpu', frequency_threads=1))
    try:
        fields = forward(scene, obs, contrast=None, resolution=32).prediction
    finally:
        ctx.close()
    result = inclusion_score(obs, point_m, fields, length_unit_m=.05)
    assert result.raw == pytest.approx(1., abs=1e-8)
    assert result.raw_amplitude == pytest.approx(np.pi*radius_m**2*jump, rel=2e-5)
    negative = inclusion_score(obs, point_m, -fields, contrast=-1., length_unit_m=.05)
    assert negative.projected == pytest.approx(result.projected)
    assert negative.projected_amplitude == pytest.approx(-result.raw_amplitude)


@pytest.mark.parametrize('zero', ['source', 'residual', 'remaining'])
def test_missing_field_directions_are_finite(zero):
    obs = observation()
    point = np.array([.25, -.20])
    residual = atom(obs, point)
    tangent = np.zeros((len(residual), 0), complex)
    if zero == 'source':
        obs = replace(obs, acquisition=replace(obs.acquisition, strength=0.))
    elif zero == 'residual':
        residual[:] = 0.
    else:
        tangent = residual[:, None]
    result = inclusion_score(obs, point, residual, tangent)
    assert result.projected == 0. and result.projected_amplitude == 0.
    assert np.isfinite([result.raw, result.raw_amplitude, result.identifiable_fraction]).all()
    if zero != 'residual':
        assert result.identifiable_fraction == 0.


def test_rejects_multiple_transmitters_and_singular_grid_points():
    obs = observation()
    with pytest.raises(ValueError, match='antennas'):
        inclusion_score(obs, obs.acquisition.sources, obs.scattered)
    paired = PointSourceAcquisition([[1., 0.], [0., 1.]], [[-1., 0.], [0., -1.]])
    other = Observation(1., paired, np.ones(2), 1.)
    with pytest.raises(ValueError, match='single transmitter'):
        inclusion_score(other, [[0., 0.]], other.scattered)
