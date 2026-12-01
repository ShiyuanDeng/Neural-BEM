"""Endpoint checks on fabricated training rows, with a different row count per source."""
from types import SimpleNamespace

import numpy as np
import pytest

from bem_inverse import FourierCurve, Observation, PointSourceAcquisition, RegionInterface, RegionScene
from experiments.compare_interface_topologies.known_checks import check_endpoint


UNIT = .05
NODES = 32
IDS = (1, 7)


def wall(name, outside, radius_m, center_m=0j):
    return RegionInterface(name, FourierCurve.circle(radius_m/UNIT, center_m/UNIT), name, outside)


def report(interfaces, materials, predict, stop='completed', bounds=None, noise=.001):
    family = ('disk' if len(interfaces) == 1 else
              'siblings' if all(i.outside == 'air' for i in interfaces) else 'nested')
    scene = RegionScene(interfaces, {name: name for name in materials}, materials)
    mask = np.array([[True, True], [False, True]])
    acquisition = PointSourceAcquisition([[10., 0.], [-10., 0.]], [[0., 10.], [0., -10.]],
                                         paired=False, mask=mask)
    obs = Observation(1., acquisition, np.ones(3, complex), 1.)
    result = SimpleNamespace(scene=scene, accepted=[{'scene': scene.to_record()}], stop_reason=stop)

    def forward(candidate, observation, *, contrast, resolution):
        assert observation is obs and contrast is None and resolution == NODES
        return SimpleNamespace(prediction=np.asarray(predict(candidate), complex))

    return check_endpoint(family=family, result=result, initial=scene, observations=[obs],
                          source_ids=IDS, forward=forward, resolution=NODES, length_unit_m=UNIT,
                          bounds_m=bounds, noise_floor=noise)


@pytest.mark.parametrize(('host', 'core', 'survivor'), [(1., 3., 'core'), (2., 2., 'host')])
def test_valid_one_body_reductions_keep_the_surviving_material_and_geometry(host, core, survivor):
    interfaces = (wall('host', 'air', .035), wall('core', 'host', .012, .002j))
    materials = {'air': 1., 'host': host, 'core': core}

    def predict(candidate):
        if len(candidate.interfaces) == 1:
            remaining, = candidate.interfaces
            assert remaining.inside == survivor and remaining.outside == 'air'
            np.testing.assert_array_equal(remaining.curve.coefficients,
                                          next(i for i in interfaces if i.inside == survivor).curve.coefficients)
            assert candidate.materials == {'air': 1., survivor: materials[survivor]}
        return np.ones(3)

    checks = report(interfaces, materials, predict)
    assert checks['eligible'] and checks['effective_family'] == 'disk'
    rows = checks['collapse']['attempts'][0]['per_view']
    assert [row['source_id'] for row in rows] == list(IDS)
    assert all(row['relative_change'] == 0. for row in rows)


def test_single_training_view_vetoes_small_sibling_removal():
    interfaces = (wall('small', 'air', .001, -.025), wall('large', 'air', .015, .025))

    def predict(candidate):
        return [1., 1., 1.] if len(candidate.interfaces) == 2 else [1., 1., 1.0012]

    checks = report(interfaces, {'air': 1., 'small': 3., 'large': 2.}, predict)
    assert checks['eligible'] and checks['effective_family'] == 'siblings'
    attempt, = checks['collapse']['attempts']
    assert attempt['removed'] == ['small'] and not attempt['passes']
    assert attempt['per_view'][1]['relative_change'] == pytest.approx(.0012)


def test_incomplete_fit_retains_training_and_bound_checks():
    checks = report((wall('body', 'air', .02),), {'air': 1., 'body': 2.},
                    lambda scene: [1., 1., 1.], stop='TRIAL_SOLVE_CAP')
    assert checks['reasons'] == ['incomplete_fit'] and not checks['fit_ok'] and not checks['eligible']
    assert checks['training']['final_loss'] == 0. and checks['bounds_ok']


def test_small_nonzero_noiseless_residual_with_no_gain_fails():
    checks = report((wall('body', 'air', .02),), {'air': 1., 'body': 2.},
                    lambda scene: [1.+1e-8, 1., 1.], noise=0.)
    assert checks['reasons'] == ['no_training_loss_improvement']
    assert not checks['eligible'] and checks['training']['loss_floor'] == 0.


@pytest.mark.parametrize('bound', ['box', 'pair', 'antenna'])
def test_endpoint_within_point_one_mm_of_a_limit_is_ineligible(bound):
    interfaces = (wall('body', 'air', .02),)
    materials = {'air': 1., 'body': 2.}
    bounds = None
    if bound == 'box':
        bounds = ((-.03, -.03), (.02005, .03))
    elif bound == 'pair':
        # Both nearest points coincide with circle nodes. The solver requires two node weights.
        required = 2 * (2*np.pi*.02/NODES)
        interfaces += (wall('other', 'air', .02, .04+required+.00005),)
        materials['other'] = 3.
    else:
        required = 2 * (2*np.pi*.02/NODES)
        interfaces = (wall('body', 'air', .02, .5-.02-required-.00005),)

    checks = report(interfaces, materials, lambda scene: [1., 1., 1.], bounds=bounds)
    assert checks['reasons'] == ['active_geometry_bound']
    assert checks['fit_ok'] and not checks['bounds_ok'] and not checks['eligible']
    assert checks['training']['final_loss'] == 0.
