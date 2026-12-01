"""Activity 10. Manufactured observations and independent direct-volume references."""
import json

import numpy as np
import pytest

from experiments.reconstruct_single_view import local_correction as lc
from experiments.reconstruct_single_view.test_prior_correction import dense, geometry


def fixture():
    obs = geometry(31)
    x, y = np.meshgrid(obs["grid_x_m"], obs["grid_y_m"])
    april = 1. + .18*np.exp(-((x-.31)**2+(y+.18)**2)/.07)
    bem = 1. + .22*(((x+.05)**2+(y-.17)**2) < .31**2)
    scalar = april + .4*(bem-april)
    return obs, april, bem, scalar


def test_adjoint_duality_dense_complex_finite_difference_and_convolution():
    obs, april, bem, scalar = fixture()
    native = lc.prior.NativeTX0(obs)
    state = native.replay(scalar)
    rows = lc.adjoint_rows(native, state)
    delta = bem-april
    tangent = native.derivative(state, delta)[native.fit]
    predicted = rows @ delta.ravel()
    np.testing.assert_allclose(predicted, tangent, rtol=1e-7, atol=1e-8)
    rng = np.random.default_rng(12)
    dual = rng.normal(size=24)+1j*rng.normal(size=24)
    np.testing.assert_allclose(np.vdot(dual, tangent).real, delta.ravel() @ (rows.conj().T @ dual).real,
                               rtol=2e-8)
    h = .001
    reference = (dense(obs, scalar+h*delta) - dense(obs, scalar-h*delta))[native.fit]/(2*h)
    assert native.fit[0] == 0
    np.testing.assert_allclose(predicted, reference, rtol=2e-5, atol=2e-8)
    assert native.work["adjoint_solves"] == 24 and native.work["adjoint_gmres_iterations"] > 0

    op = native.operator
    columns = lc._convolved_columns(rows, scalar, op.x[0, 1]-op.x[0, 0])
    for sign in (1, -1):
        for r, c in ((0, 0), (10, 16), (0, 30)):
            idx = int(sign < 0)*scalar.size + r*scalar.shape[1]+c
            direction = lc._footprint(op, scalar, r, c, sign)
            np.testing.assert_allclose(columns[:, idx], rows @ direction.ravel(), rtol=1e-10, atol=5e-12)


def test_projection_changes_winner_and_full_fit_sets_the_applied_amplitude():
    # A second direction has a larger component transverse to nuisance, but its
    # ranking amplitude differs from its optimum in the full residual.
    cols = np.array([[1., .2], [0., .8], [0., .1]])
    residual = np.array([.95, .32, .05])
    nuisance = np.array([2., 0., 0.])
    raw, raw_amp, _, _ = lc._rank(residual, cols)
    projected, rank_amp, _, _ = lc._rank(residual, cols, nuisance)
    full, _ = lc._bounded_scores(residual, cols[:, projected:projected+1])
    assert raw == 0 and projected == 1
    assert raw_amp == pytest.approx(.95)
    assert rank_amp == pytest.approx((.32*.8+.05*.1)/(.8**2+.1**2))
    assert full[0] == pytest.approx((residual @ cols[:, 1])/(cols[:, 1] @ cols[:, 1]))
    assert abs(rank_amp-full[0]) > .1
    assert lc._rank(residual, cols, np.zeros(3)) == lc._rank(residual, cols)


def test_known_tent_is_selected_by_physics_and_confirmed_on_both_groups():
    obs, april, _, _ = fixture()
    op = lc.prior.NativeTX0(obs).operator
    direction = lc._footprint(op, april, 13, 19, 1)
    obs["scattered"] = dense(obs, april + .10*direction)
    fitted, receipt = lc.correct_local(obs, april, None, None, "april_local")
    pick = receipt["selected"]
    assert (pick["row"], pick["column"], pick["sign"]) == (13, 19, 1)
    assert receipt["accepted"] and len(receipt["trials"]) == 1
    amplitude = receipt["verification"]["accepted_amplitude"]
    assert amplitude == pytest.approx(.10, rel=.02)
    np.testing.assert_allclose(fitted, april + amplitude*direction, rtol=0., atol=1e-15)
    before = receipt["verification"]["initial_errors"]
    assert receipt["row_errors"]["fit"] < before["fit"]
    assert np.all(np.array(receipt["row_errors"]["confirmation"]) < before["confirmation"])
    assert receipt["work"]["adjoint_solves"] == 24 and receipt["work"]["forward_solves"] == 2
    assert receipt["verification"]["physical_off_chord_fraction"] is None


def test_nonlinear_mixture_separates_local_target_from_scalar_disagreement():
    obs, april, bem, scalar = fixture()
    native = lc.prior.NativeTX0(obs)
    local = lc._footprint(native.operator, scalar, 6, 22, 1)
    obs["scattered"] = dense(obs, scalar + .3*(bem-april) + .1*local)
    projected, r = lc.correct_local(obs, april, bem, scalar, "local_projected")
    raw = r["opportunities"]["raw"]
    chosen = r["selected"]
    assert (chosen["row"], chosen["column"], chosen["sign"]) == (6, 22, 1)
    assert (raw["row"], raw["column"]) != (6, 22) and not r["opportunities"]["same_choice"]
    assert r["accepted"] and abs(chosen["ranking_amplitude"]-chosen["full_amplitude"]) > .2
    trial = r["trials"][-1]
    np.testing.assert_allclose(projected-scalar, trial["fraction"]*chosen["full_amplitude"]*local, atol=2e-16)
    # Check the ranking against independent tangent solves for the selected direction.
    native = lc.prior.NativeTX0(obs)
    base = native.replay(scalar)
    residual = native.training_vector(obs["scattered"]-base.field)
    col = native.training_vector(native.derivative(base, local))
    chord = native.training_vector(native.derivative(base, bem-april))
    u = chord / np.linalg.norm(chord)
    c, y = col - u*(u@col), residual - u*(u@residual)
    rank_amp = np.clip(c@y / (c@c), 0., 1.)
    assert chosen["ranking_gain"] == pytest.approx(y@y - np.linalg.norm(y-rank_amp*c)**2, rel=3e-7)
    assert chosen["full_amplitude"] == pytest.approx(np.clip(col@residual/(col@col), 0., 1.), rel=3e-7)


@pytest.mark.parametrize("target_gain", [.82, 1.22])
def test_april_gain_uses_correct_one_sided_column_and_full_clipped_trials(target_gain):
    obs = geometry(23)
    x, y = np.meshgrid(obs["grid_x_m"], obs["grid_y_m"])
    contrast = .5*((x+.29)**2+(y-.23)**2 < .25**2) + .24*((x-.26)**2+(y+.31)**2 < .28**2)
    april = 1.+contrast
    target = lc._gain_image(contrast, target_gain)
    obs["scattered"] = dense(obs, target)
    native = lc.prior.NativeTX0(obs)
    base = native.replay(april)
    sides = lc._gain_sides(contrast, 1.)
    for name, direction, _, _ in sides:
        h = -1e-5 if name == "shrink" else 1e-5
        difference = (lc._gain_image(contrast, 1+h) - april)/h
        np.testing.assert_allclose(difference, direction, rtol=1e-9)
        analytic = native.derivative(base, direction)
        direct = (dense(obs, lc._gain_image(contrast, 1+h))-dense(obs, april))/h
        np.testing.assert_allclose(analytic, direct, rtol=5e-5, atol=5e-7)
    _, receipt = lc.correct_local(obs, april, None, None, "april_gain_local")
    gain = receipt["gain"]
    assert gain["gain"] == pytest.approx(target_gain, abs=.015)
    first = gain["iterations"][0]["tangents"]
    assert [t["side"] for t in first] == (["shrink"] if target_gain < 1 else ["shrink", "grow"])
    assert 1 <= receipt["work"]["tangent_solves"] <= 3
    assert receipt["work"]["gain_trial_replays"] <= 9 and receipt["work"]["local_trial_replays"] <= 3
    assert receipt["work"]["adjoint_solves"] == 24
    assert receipt["local_base_replay_reused"]
    assert gain["work"]["forward_solves"] == 1 + receipt["work"]["gain_trial_replays"]
    assert receipt["local_work"]["forward_solves"] == receipt["work"]["local_trial_replays"]
    assert receipt["verification"]["initial_errors"] == gain["row_errors"]
    assert gain["row_errors"]["all"] < gain["initial_errors"]["all"]


def test_rejected_conditional_confirmation_retains_base():
    obs, april, _, _ = fixture()
    op = lc.prior.NativeTX0(obs).operator
    displaced = april + .2*lc._footprint(op, april, 11, 9, 1)
    observed = dense(obs, displaced)
    held = lc.SETTINGS["confirmation_rows"][0]
    observed[held] = dense(obs, april)[held]
    image, receipt = lc.correct_local({**obs, "scattered": observed}, april, None, None, "april_local")
    np.testing.assert_array_equal(image, april)
    assert receipt["stop_reason"] == "failed_confirmation" and len(receipt["trials"]) == 1
    assert receipt["work"]["local_trial_replays"] == 1


def test_zero_gain_and_failed_adjoint_keep_start_and_count_attempts(monkeypatch):
    obs, april, _, _ = fixture()
    obs["scattered"] = lc.prior.NativeTX0(obs).replay(april).field
    image, r = lc.correct_local(obs, april, None, None, "april_local")
    assert r["stop_reason"] == "no_predicted_gain" and r["selected"] is None
    assert r["trials"] == [] and r["work"]["adjoint_solves"] == 24
    np.testing.assert_array_equal(image, april)

    def fail(op, rhs, *, callback, **kwargs):
        callback(1.)
        return np.zeros_like(rhs), 1

    monkeypatch.setattr(lc, "gmres", fail)
    image, r = lc.correct_local(obs, april, None, None, "april_local")
    assert r["stop_reason"] == "numerical_failure" and r["fallback"] == "april_clipped"
    assert r["work"]["adjoint_solves"] == r["work"]["adjoint_gmres_iterations"] == 1
    assert r["work"]["forward_solves"] == 1 and r["work"]["local_trial_replays"] == 0
    np.testing.assert_array_equal(image, april)


def test_suite_and_direct_match_including_inherited_and_off_chord_work(monkeypatch):
    obs, april, bem, scalar = fixture()
    op = lc.prior.NativeTX0(obs).operator
    target = scalar + .2*lc._footprint(op, scalar, 11, 9, 1)
    obs["scattered"] = dense(obs, target)
    inherited = dict(work=dict(forward_solves=4, tangent_solves=3, forward_gmres_iterations=15,
                               tangent_gmres_iterations=12), wall_seconds=.25)
    calls = []
    original = lc.adjoint_rows

    def counted(native, base):
        calls.append(1)
        return original(native, base)

    monkeypatch.setattr(lc, "adjoint_rows", counted)
    suite = lc.correct_local_suite(obs, april, bem, scalar, scalar_receipt=inherited)
    assert tuple(suite) == lc.ARMS and len(calls) == 3
    for arm in lc.ARMS:
        is_scalar = arm.startswith("local_")
        image, r = lc.correct_local(obs, april, bem if is_scalar else None, scalar if is_scalar else None,
                                    arm, scalar_receipt=inherited if is_scalar else None)
        np.testing.assert_array_equal(image, suite[arm][0])
        assert r["work"] == suite[arm][1]["work"]
        json.dumps(r, allow_nan=False)
        extra = r["work"]
        total = r["total_correction_work"]
        assert total["forward_solves"] == extra["forward_solves"] + (4 if is_scalar else 0)
        assert extra["forward_solves"] == 1 + extra["local_trial_replays"] + extra["gain_trial_replays"]
        assert extra["adjoint_solves"] == 24 and r["wall_seconds"] == sum(r["phase_seconds"].values())
        if is_scalar:
            assert r["accepted"] and "projected" in r["opportunities"]
            chord = (bem-april).ravel()
            delta = (image-scalar).ravel()
            normal = delta - chord * ((delta @ chord)/(chord @ chord))
            expected = np.linalg.norm(normal)/np.linalg.norm(delta)
            assert r["verification"]["physical_off_chord_fraction"] == pytest.approx(expected)
            assert expected > .5
        else:
            assert "projected" not in r["opportunities"]
            assert r["inherited_scalar_correction"] is None
