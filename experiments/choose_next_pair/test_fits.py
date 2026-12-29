"""Checks of the fit-side model and the batched fitter, where a mistake would change an answer. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m pytest experiments/choose_next_pair/test_fits.py -q

All on the CPU, so they run on any machine. The disc is checked against the exact series, not against the data route.
"""
import numpy as np
import torch

from bem_inverse import mie_localize as mie

from . import fitter as X
from . import model as M
from . import scene as S

PAIRS = np.array([[0, 20], [10, 45], [30, 66], [5, 50]])
RING = np.array([[k, (k+27) % 72] for k in range(0, 72, 8)])
RING.sort(axis=1)
CPU = X.Settings(device='cpu', fine=False)


def shape():
    q = S.numbers(S.draw_truth(0))
    return q


def test_disc_against_the_exact_series():
    q = np.zeros(S.NUMBERS)
    q[:3], q[-1] = (0.03, -0.05, 0.035), np.log(12.)
    table, antennas = M.Model().predict(q), S.positions()
    i, j = S.all_pairs().T
    orders = np.arange(-30, 31)
    for f, hz in enumerate(S.FREQUENCIES_HZ):
        k = S.wavenumber(hz)
        exact = (mie.geometric_products(k, np.array([0.03-0.05j]), antennas[i], antennas[j], orders)[0]
                 * mie.radial_coefficients(k, 12/S.BACKGROUND_PERMITTIVITY, [0.035], orders)[0]).sum(-1)
        assert np.abs(table[f, i, j]-exact).max() < 1e-11*np.abs(exact).max()


def test_jacobian_against_differences():
    q, model = shape(), M.Model()
    J = model.jacobian(q, PAIRS)
    for column in range(S.NUMBERS):
        step = np.zeros(S.NUMBERS)
        step[column] = 1e-6
        difference = (model.predict_rows(q+step, PAIRS)-model.predict_rows(q-step, PAIRS))/2e-6
        assert np.abs(J[..., column]-difference).max() < 1e-6*np.abs(difference).max()


def test_rows_are_the_table_and_the_table_is_symmetric():
    q, model = shape(), M.Model()
    table, J = model.jacobian_table(q)
    assert np.abs(table-table.transpose(0, 2, 1)).max() < 1e-12*np.abs(table).max()
    assert np.abs(model.predict_rows(q, PAIRS)-table[:, PAIRS[:, 0], PAIRS[:, 1]]).max() < 1e-12*np.abs(table).max()
    assert np.abs(model.jacobian(q, PAIRS)-J[:, PAIRS[:, 0], PAIRS[:, 1]]).max() < 1e-12*np.abs(J).max()


def test_more_threads_and_more_nodes_change_nothing():
    """torch's LU on the CPU went wrong with two threads at 192 rows: the model must not show it."""
    q, threads = np.stack([S.numbers(S.draw_truth(seed)) for seed in range(8)]), torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        one = M.Model(96).predict_rows(q, PAIRS)
        torch.set_num_threads(2)
        two = M.Model(96).predict_rows(q, PAIRS)
    finally:
        torch.set_num_threads(threads)
    assert np.array_equal(one, two)
    assert np.abs(M.Model().predict_rows(q, PAIRS)-one).max() < 1e-9*np.abs(one).max()


def test_allowed_refuses_what_the_scene_refuses():
    q, model = shape(), M.Model()
    flipped, crossed, far, cusp = q.copy(), q.copy(), q.copy(), np.zeros(S.NUMBERS)
    flipped[2] *= -1
    crossed[3], crossed[5] = 0.05, 0.03
    far[0] += 0.2
    cusp[2], cusp[7], cusp[-1] = 0.03, 0.0145, 2.                        # r e^{it} + c_2 e^{2it}: a cusp at c_2 = r/2
    assert model.allowed(model.tensor(np.stack([q, flipped, crossed, far, cusp]))).tolist() == [True, False, False, False, False]
    assert S.problem(cusp) is None                                        # the speed rule is the fit's own


def test_a_fit_finds_the_state_behind_clean_data():
    q = shape()
    y = M.Model(64).predict_rows(q, RING)
    start = q+np.r_[0.004, -0.003, 0.002, np.zeros(S.NUMBERS-4), 0.1]
    end, = X.fit(RING, y, 1e-6, start[None], CPU)
    assert end['stop'] == X.CONVERGED and end['stationary'] and np.abs(np.array(end['q'])-q).max() < 1e-7


def test_held_rows_hold_the_step():
    q = shape()
    y = M.Model(64).predict_rows(q, RING)
    start, held = q+np.r_[0.004, -0.003, 0.002, np.zeros(S.NUMBERS-3)], np.eye(S.NUMBERS)[[2]]
    end, = X.fit(RING, y, 1e-4, start[None], X.Settings(device='cpu', fine=False, stages=((),)), held=held)
    assert abs(end['q'][2]-start[2]) < 1e-12 and abs(end['q'][0]-q[0]) < 5e-3


def test_fit_recovers_contrast_above_four():
    q = shape()
    q[-1] = np.log(22.)
    y = M.Model(64).predict_rows(q, RING)
    start = q.copy()
    start[-1] = np.log(12.)
    end, = X.fit(RING, y, 1e-4, start[None], CPU)
    assert end['valid'] and not end['at_limit']
    np.testing.assert_allclose(end['q'][-1], q[-1], atol=1e-6, rtol=0)


def test_removed_ceiling_still_requires_finite_permittivity_above_the_floor():
    model = M.Model()
    trials = np.tile(shape(), (4, 1))
    trials[:, -1] = [np.log(S.BACKGROUND_PERMITTIVITY), np.log(22.), 1000., np.nan]
    expected = [False, True, False, False]
    assert model.allowed(model.tensor(trials)).tolist() == expected
    assert [S.problem(q) is None for q in trials] == expected


def test_jobs_with_different_pair_counts_do_not_mix():
    """A job padded to the longest pair list gives what it gives alone."""
    q = shape()
    y = M.Model(64).predict_rows(q, RING)
    starts = S.draw_starts(0, 2)
    alone = X.fit(RING[:3], y[:, :3], 1e-3, starts, CPU)
    mixed = X.fit_many([(RING[:3], y[:, :3], 1e-3, starts), (RING, y, 1e-3, starts)], CPU)[0]
    for a, b in zip(alone, mixed):
        assert a['stop'] == b['stop'] and a['N'] == b['N'] == 30 and np.allclose(a['q'], b['q'], atol=1e-9)


def test_the_cheap_refit_searches_only_when_the_warm_fit_is_poor():
    q = shape()
    y = M.Model(64).predict_rows(q, RING)
    starts, near = S.draw_starts(0, 2), q+np.r_[0.002, -0.001, 0.001, np.zeros(S.NUMBERS-3)]
    far = np.r_[-0.08, 0.06, 0.02, np.zeros(S.NUMBERS-4), np.log(4.5)]
    (good, searched), (poor, searched_poor), (none, searched_none) = X.fit_next_many([(RING, y, 1e-4, starts)]*3, [near, far, None], CPU)
    assert not searched and len(good) == 1 and good[0]['start'] == X.WARM and good[0]['passes']
    assert searched_none and [r['start'] for r in none] == [0, 1]
    assert searched_poor == (not (poor[0]['passes'] and poor[0]['M'] <= 18.)) and len(poor) == (3 if searched_poor else 1)
    assert np.allclose(X.fit_next(RING, y, 1e-4, near, starts, CPU)[0]['q'], good[0]['q'], atol=1e-10)
