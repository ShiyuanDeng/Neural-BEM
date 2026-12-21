"""The information reading on made-up sensitivities: no solver, no curve."""
from types import SimpleNamespace

import numpy as np

from experiments.fit_space_time_shapes import information as I
from experiments.fit_space_time_shapes import methods as M

FRAMES = 6


def stub():
    return SimpleNamespace(W=FRAMES, errs=lambda X: np.zeros(FRAMES))


def test_no_sensitivity_leaves_the_prior():
    blind = [np.zeros((6, M.NA))]*FRAMES
    alone = I.alone(blind)
    assert alone['seen_mean'] == 0 and np.isclose(alone['predicted_error'], I.no_data())
    table = I.table(stub(), np.zeros((FRAMES, M.NX)), blind, np.ones((FRAMES, 1)))
    assert table['seen'] == 0 and np.isclose(table['noise_part'], I.no_data())
    assert np.isclose(I.no_data(), I.TAU*np.sqrt(np.mean(np.sum(M.PSI**2, axis=1))))


def test_a_frame_sees_no_more_directions_than_its_data_span():
    rng = np.random.default_rng(0)
    for rank in (1, 4, 6):
        F = 1e3*rng.standard_normal((rank, M.NA))
        alone = I.alone([F])
        assert alone['seen_per_frame'] == [rank] and alone['real_data_per_frame'] == rank
    full = I.alone([1e3*np.eye(M.NA)])
    assert full['seen_per_frame'] == [M.NA] and full['predicted_error'] < 1e-2


def test_one_constant_time_function_adds_the_frames_up():
    rng = np.random.default_rng(1)
    F = rng.standard_normal((6, M.NA))
    table = I.table(stub(), np.zeros((FRAMES, M.NX)), [F]*FRAMES, np.ones((FRAMES, 1)))
    covariance = np.linalg.inv(FRAMES*F.T@F + np.eye(M.NA)/I.TAU**2)
    assert np.isclose(table['noise_part'], np.sqrt(I._normal_rms(covariance)))
    assert table['unknowns'] == M.NA and table['time_terms'] == 1


def test_more_time_terms_never_shrink_the_noise_part():
    rng = np.random.default_rng(2)
    sensitivities = [rng.standard_normal((6, M.NA)) for _ in range(FRAMES)]
    tt = (np.arange(FRAMES)+0.5)/FRAMES
    parts = [I.table(stub(), np.zeros((FRAMES, M.NX)), sensitivities, M.leg_time(tt, n))['noise_part'] for n in (1, 2, 3)]
    assert parts[0] <= parts[1] <= parts[2]
