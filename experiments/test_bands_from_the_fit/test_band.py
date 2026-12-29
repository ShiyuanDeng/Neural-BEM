"""Synthetic checks. No benchmark fits."""
import numpy as np
import pytest
from scipy.stats import chi2

from .band import MULTIPLIER, covariance_factor, normal_rows, swept_band
from .report import summarize


def test_normal_projection_and_joint_scale():
    assert round(np.sqrt(chi2.ppf(.95, 10)), 2) == MULTIPLIER
    q = np.zeros(10)
    q[2] = .05
    _, rows, _ = normal_rows(q)
    # At angle zero y is tangent, x is normal and material has no direct motion.
    np.testing.assert_allclose(rows[0, [0, 1, 2, 9]], [1., 0., 1., 0.])
    J = np.eye(10)
    J[1, 9] = .25
    root = covariance_factor(J, {})
    np.testing.assert_allclose(root @ root.T, np.linalg.inv(J.T @ J), atol=1e-13)
    J[0, 0] = 0.
    with pytest.raises(ValueError):
        covariance_factor(J, {})
    unit = np.exp(2j*np.pi*np.arange(256)/256)
    assert swept_band(30*unit, 2*unit).area == pytest.approx(240*np.pi, rel=.001)


def test_quarters_and_missing_bands():
    rows = [dict(draw=i, shape='circle', noise_ss=101-i, needed_half_mm=None,
                 local=dict(hit=i<=91, width_mm=6. if i<=91 else None),
                 fixed=dict(hit=True, width_mm=5.66, worst_mm=0.)) for i in range(1, 101)]
    result = summarize(rows)
    assert result['passed'] and result['overall']['local']['hits'] == 91
    assert result['quarters'][0]['local']['hits'] == 16
    rows[0]['shape'] = 'kite'
    with pytest.raises(ValueError):
        summarize(rows)
