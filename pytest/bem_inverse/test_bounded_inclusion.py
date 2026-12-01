"""Verify attainable gains against an independently integrated finite disk."""
import numpy as np
import pytest
from scipy.special import hankel1

from bem_inverse import Observation, PointSourceAcquisition
from bem_inverse.bounded_inclusion import feasible_inclusion


def disk_field(center, radius, source, receivers, k, strength):
    radial, weights = np.polynomial.legendre.leggauss(10)
    distances = radius * (1+radial)/2
    angles = 2*np.pi*np.arange(64)/64
    xy = np.stack((np.cos(angles), np.sin(angles)), axis=-1)
    sites = center + distances[:, None, None]*xy
    incident = .25j*strength*hankel1(0, k*np.linalg.norm(sites-source, axis=-1))
    receiver_kernel = .25j*hankel1(0, k*np.linalg.norm(receivers[:, None, None, :]-sites, axis=-1))
    radial_weights = weights * radius/2 * distances
    return k*k*2*np.pi*((receiver_kernel*incident).mean(axis=-1) @ radial_weights)


@pytest.mark.parametrize("true_jump,expected_jump", [(.15, .15), (.6, .3), (-.3, -.2)])
def test_feasible_disk_fits_the_clipped_real_jump(true_jump, expected_jump):
    k = 2*np.pi/.75
    angles = np.arange(24)*2*np.pi/24
    receivers = 3*np.column_stack((np.cos(angles), np.sin(angles)))
    acq = PointSourceAcquisition(receivers[[0]], receivers, strength=2j, paired=False,
                                 allow_coincident_scattered=True)
    center = np.array([.24, -.39])
    atom = disk_field(center, .15, receivers[0], receivers, k, acq.strength)
    measured = true_jump*atom
    obs = Observation(k, acq, measured[None], 4e8)
    gain, jump = feasible_inclusion(obs, measured, center[None], [.15], [1.2], (1., 1.5), 1.,
                                     exterior=[False], disk=True)
    np.testing.assert_allclose(jump, [expected_jump], atol=2e-6)
    expected_gain = 1 - (1-expected_jump/true_jump)**2
    np.testing.assert_allclose(gain, [expected_gain], atol=2e-6)
    point_gain, _ = feasible_inclusion(obs, measured, center[None], [.15], [1.2], (1., 1.5), 1.,
                                       exterior=[False], disk=False)
    if true_jump == .15:
        assert gain[0] > point_gain[0] + .01
    if true_jump < 0:
        outside_gain, outside_jump = feasible_inclusion(obs, measured, center[None], [.15], [1.2], (1., 1.5),
                                                        1.2, exterior=[True], disk=True)
        assert outside_gain[0] == outside_jump[0] == 0.
