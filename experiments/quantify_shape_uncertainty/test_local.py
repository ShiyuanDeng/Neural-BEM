"""Checks of the local check at an answer.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_local.py -q
"""
import json

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import local as Lo         # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import refit as R

RUN = 'results/active_sensing/2026-12-23_dry_run_series_budget_throwaway'


def test_covariance_and_axes():
    generator = np.random.default_rng(1)
    J = generator.standard_normal((40, 8))*np.r_[np.full(7, 1e3), 1.]
    H = J.T@J
    np.testing.assert_allclose(Lo.covariance(H)@H, np.eye(8), atol=1e-10)
    u = Lo.axes(H)
    np.testing.assert_allclose(u.T@H@u, np.eye(8), atol=1e-10)


@pytest.fixture(scope='module')
def checked():
    case = R.open_case(RUN, (0, 'middle'))
    end = R.refit_end(case, R.passing_ends(RUN, (0, 'middle'))[0], F.A)
    q = end['ends'][end['counts']]['q']
    return case, np.array(q), Lo.local_check(q, F.A, case)


def test_local_check_at_an_answer(checked):
    case, q, record = checked
    H, C = np.array(record['H']), Lo.covariance(np.array(record['H']))
    assert max(record['J_errors']) < 1e-6 and record['H_difference'] < 1e-6 and abs(record['S_fine']-record['S']) < 1e-6
    assert len(record['probes']) == 16 and len(record['end_points']) == 4
    assert all(p['allowed'] and 0.9 < p['rise_over_predicted'] < 1.1 for p in record['probes']+record['end_points'])
    assert record['minimum'] and max(record['predicted_drop'], record['predicted_drop_fine']) <= 1e-6
    assert record['small_steps'] == 16 and 0.009 < record['lowest_small_step'] < 0.011                            # 0.1^2, as predicted
    gradient = F.log_area_gradient(q, F.A)
    assert np.isclose(record['sd_log_area'], np.sqrt(gradient@C@gradient)) and np.isclose(record['sd_log_permittivity'], np.sqrt(C[-1, -1]))
    assert round(1.96*record['sd_log_area'], 3) == 0.029 and round(record['correlation'], 2) == -0.89           # the plan's table
    assert record['work']['factorisations'] == 15+5*(16+16+4+16) and record['work_fine']['factorisations'] == 15
    assert record['work']['reciprocal_solves'] == record['work_fine']['reciprocal_solves'] == 5
    assert (record['normal_move_rank'], len(record['sd_normal_move'])) == (7, 512) and record['normal_move_ratio'] > 0.05
    json.dumps(record, allow_nan=False)


def test_end_points_reach_the_95_percent_ends(checked):
    _, _, record = checked
    for point in record['end_points']:
        area, permittivity = (np.log(point[k]/record[k]) for k in ('area', 'permittivity'))
        if point['of'] == 'log permittivity':
            assert np.isclose(permittivity, point['sd']*record['sd_log_permittivity'])
        else:
            assert np.isclose(area, point['sd']*record['sd_log_area'], rtol=0.03)             # the area is not linear in q


def test_a_state_off_the_minimum_is_called_no_minimum(checked):
    case, q, record = checked
    record = Lo.local_check(q+0.3*Lo.axes(np.array(record['H']))[:, 0], F.A, case)
    assert not record['minimum'] and record['reason'] == Lo.DROP and record['predicted_drop'] > 0.05 and record['lowest_small_step'] < -0.01


def test_normal_spread_against_draws(checked):
    _, q, record = checked
    draws = np.random.default_rng(2).multivariate_normal(np.zeros(8), Lo.covariance(np.array(record['H'])), 20000)
    spread = (draws[:, :7]@F.normal_moves(q, F.A)[0].T).std(axis=0)
    np.testing.assert_allclose(spread, record['sd_normal_move'], rtol=0.03)
    assert np.isclose(record['largest_sd_move_over_radius'], max(record['sd_normal_move'])/record['mean_radius'], rtol=1e-4)
