"""Manufactured TX0 cases only. Dense reference uses its own ordering, assembly and direct solve."""
import json

import numpy as np
import pytest

from bem_inverse import FourierCurve, RegionInterface, RegionScene
from bem_inverse.inclusion_geometry import rasterize_scene
from experiments.reconstruct_single_view import prior_correction as pc
from experiments.single_view_development_baselines.classical_geometry import mom


def geometry(n=23):
    x, y = mom.make_domain(n)
    freq = 2.3e8
    k = 2 * np.pi * freq / mom.C_0
    rx = mom.points_on_circle(32)
    return dict(grid_x_m=x[0], grid_y_m=y[:, 0], sources_m=rx[:1], receivers_m=rx,
                frequency_hz=freq, wavenumber_per_m=k, incident_strength=1j * k * mom.ETA_0,
                transmitter_index=0, scattered=np.zeros(32, complex))


def dense(obs, image):
    x, y = np.meshgrid(obs["grid_x_m"], obs["grid_y_m"])
    return mom.simulate(image, x_grid=x, y_grid=y, tx_xy=obs["sources_m"], rx_xy=obs["receivers_m"],
                        frequency_ghz=obs["frequency_hz"]/1e9).E_scattered[:, 0]


@pytest.fixture
def wrong_support():
    obs = geometry()
    x, y = np.meshgrid(obs["grid_x_m"], obs["grid_y_m"])
    # BEM includes one correct disk and one spurious disk, and misses a third disk.
    scene = RegionScene(
        (RegionInterface("i0", FourierCurve.circle(.23, -.37+.29j), "correct", "air"),
         RegionInterface("i1", FourierCurve.circle(.20, .41+.33j), "spurious", "air")),
        regions={r: r for r in ("air", "correct", "spurious")},
        materials=dict(air=1., correct=1.34, spurious=1.30))
    bem = rasterize_scene(scene, x, y, 1.)
    april = np.where((x-.17)**2 + (y+.43)**2 < .23**2, 1.38, 1.)
    expected = np.where(bem == 1.34, bem, april)
    obs["scattered"] = dense(obs, expected)
    return obs, april, bem, scene.to_record(), expected


def test_complex_tangent_matches_independent_dense_central_difference_and_born(wrong_support):
    obs, april, bem, _, _ = wrong_support
    native = pc.NativeTX0(obs)
    image = .5 * (april + bem)
    direction = bem - april
    base = native.replay(image)
    np.testing.assert_allclose(base.field, dense(obs, image), rtol=2e-7, atol=1e-8)
    actual = native.derivative(base, direction)
    errors = []
    for h in (.04, .01, .0025):
        central = (dense(obs, image + h*direction) - dense(obs, image - h*direction)) / (2*h)
        errors.append(np.linalg.norm(actual - central) / np.linalg.norm(central))
    assert errors[1] < .15 * errors[0] and errors[2] < .15 * errors[1]
    assert errors[2] < 2e-6
    np.testing.assert_allclose(actual[0], central[0], rtol=3e-6)

    air = native.replay(np.ones_like(image))
    cell = (4, 9)
    pixel = np.zeros_like(image)
    pixel[cell] = 1.
    x, y = obs["grid_x_m"][[cell[1]]], obs["grid_y_m"][[cell[0]]]
    green_tx = mom._green(obs["sources_m"], x, y, obs["wavenumber_per_m"])[0, 0]
    green_rx = mom._green(obs["receivers_m"], x, y, obs["wavenumber_per_m"])[:, 0]
    scale = -2j*np.pi*obs["frequency_hz"]*mom.EPSILON_0 * np.diff(obs["grid_x_m"])[0]**2
    np.testing.assert_allclose(native.derivative(air, pixel), scale * green_tx * green_rx, rtol=2e-12)


def test_regional_weights_reject_wrong_support_and_retain_missed_object(wrong_support):
    obs, april, bem, record, expected = wrong_support
    image, receipt = pc.correct_prior(obs, april, bem, "regional", scene_record=record)
    assert receipt["regions"] == ["air", "correct", "spurious"]
    exterior, correct, spurious = receipt["weights"]
    assert exterior < .04 and correct > .96 and spurious < .04
    assert np.max(np.abs(image - expected)) < .015
    np.testing.assert_allclose(receipt["row_errors"]["all"],
                               np.linalg.norm(dense(obs, image) - obs["scattered"])/np.linalg.norm(obs["scattered"]),
                               rtol=2e-4, atol=2e-9)
    previous = receipt["scalar"]["row_errors"]
    for iteration in receipt["iterations"]:
        for trial in iteration["trials"]:
            if trial["accepted"]:
                assert trial["errors"]["fit"] < previous["fit"]
                assert np.all(np.array(trial["errors"]["confirmation"]) < previous["confirmation"])
                previous = trial["errors"]
    assert previous == receipt["row_errors"] != receipt["scalar"]["row_errors"]


def test_failed_confirmation_retains_fixed_and_does_not_shop_for_a_different_step(wrong_support):
    obs, april, bem, _, _ = wrong_support
    fixed = april + .5 * (bem-april)
    data = dense(obs, bem)
    group = [3, 11, 19, 27]
    data[group] = dense(obs, fixed)[group]
    image, receipt = pc.correct_prior({**obs, "scattered": data}, april, bem, "scalar")
    np.testing.assert_array_equal(image, fixed)
    assert receipt["stop_reason"] == "failed_confirmation" and receipt["fallback"] == "fixed"
    trials = receipt["iterations"][0]["trials"]
    assert len(trials) == 1 and trials[0]["errors"]["fit"] < receipt["initial_errors"]["fit"]
    assert receipt["work"]["forward_solves"] == 2


def test_direct_and_shared_suite_charge_same_dependencies(wrong_support, monkeypatch):
    obs, april, bem, record, _ = wrong_support
    april = april.astype(np.float32)
    april[0, 0] = np.float32(1.6)
    calls = []
    replay = pc.NativeTX0.replay

    def counted(self, image):
        calls.append(1)
        return replay(self, image)

    monkeypatch.setattr(pc.NativeTX0, "replay", counted)
    suite = pc.correct_suite(obs, april, bem, scene_record=record)
    assert tuple(suite) == pc.ARMS
    shared = len(calls)
    direct_calls = 0
    for arm, (image, receipt) in suite.items():
        before = len(calls)
        other, direct = pc.correct_prior(obs, None if arm == "bem" else april,
                                         None if arm in ("april", "april_clipped") else bem,
                                         arm, scene_record=record)
        np.testing.assert_array_equal(other, image)
        assert direct["work"] == receipt["work"]
        assert receipt["work"]["forward_solves"] == len(calls) - before
        direct_calls += len(calls) - before
        assert receipt["wall_seconds"] == sum(receipt["phase_seconds"].values())
        json.dumps(receipt, allow_nan=False)
    assert shared == direct_calls - 2 * suite["scalar"][1]["work"]["forward_solves"]
    assert suite["april"][0][0, 0] > 1.5 and suite["april_clipped"][0][0, 0] == 1.5
    assert suite["selector"][1]["work"]["forward_solves"] == 2
    for arm in ("april", "april_clipped", "bem", "fixed"):
        assert suite[arm][1]["work"]["forward_solves"] == 0
    assert suite["regional"][1]["work"]["tangent_solves"] <= 15
    assert suite["regional_april"][1]["work"]["forward_solves"] <= 19
    assert len(suite["regional_april"][1]["regions"]) == len(suite["regional"][1]["regions"])
    # This mostly flat April image has repeated quantiles. Empty mask stays in the rank test.
    assert 0 in suite["regional_april"][1]["region_pixels"]
    assert suite["regional_april"][1]["stop_reason"] == "insufficient_rank"
    np.testing.assert_array_equal(suite["regional_april"][0], suite["scalar"][0])


def test_zero_difference_and_endpoint_tie(wrong_support):
    obs, april, *_ = wrong_support
    selector = pc.correct_prior(obs, april, april.copy(), "selector")[1]
    assert selector["chosen"] == "april_clipped"
    state, receipt = pc.correct_prior(obs, april, april, "scalar")
    np.testing.assert_array_equal(state, april)
    assert receipt["stop_reason"] == "insufficient_rank" and receipt["fallback"] == "fixed"
    assert receipt["work"]["forward_solves"] == receipt["work"]["tangent_solves"] == 1


def test_april_partition_fits_nonempty_bins_with_same_two_predictors(wrong_support):
    obs, _, bem, record, _ = wrong_support
    order = np.arange(bem.size).reshape(bem.shape)
    april = 1.02 + .08 * order / bem.size
    # Strictly increasing intensities give three known bins independent of BEM locations.
    bins = (3 * order) // bem.size
    target_weights = np.array([.15, .55, .85])
    expected = april + target_weights[bins] * (bem-april)
    obs = {**obs, "scattered": dense(obs, expected)}
    image, receipt = pc.correct_prior(obs, april, bem, "regional_april", scene_record=record)
    np.testing.assert_array_equal(receipt["region_pixels"], np.bincount(bins.ravel()))
    np.testing.assert_allclose(receipt["weights"], target_weights, atol=.01)
    np.testing.assert_allclose(image, expected, atol=.004)
    assert receipt["row_errors"]["fit"] < receipt["scalar"]["row_errors"]["fit"]


def test_scalar_recovers_interior_weight_and_selector_uses_all_rows(wrong_support):
    obs, april, bem, _, _ = wrong_support
    weight = .72
    target = april + weight * (bem-april)
    obs = {**obs, "scattered": dense(obs, target)}
    _, scalar = pc.correct_prior(obs, april, bem, "scalar")
    assert scalar["weights"] == pytest.approx([weight], abs=1e-4)
    _, selector = pc.correct_prior(obs, april, bem, "selector")
    endpoints = {"april_clipped": dense(obs, april), "bem": dense(obs, bem)}
    assert selector["chosen"] == min(endpoints, key=lambda k: np.linalg.norm(endpoints[k]-obs["scattered"]))


def test_replay_failure_is_charged_and_preserves_eligible_map(wrong_support, monkeypatch):
    obs, april, bem, scene, _ = wrong_support

    def fail(self, contrast):
        self.iterations.append(11)
        raise RuntimeError("manufactured GMRES failure")

    monkeypatch.setattr(pc.NativeOperator, "predict", fail)
    image, receipt = pc.correct_prior(obs, april, bem, "regional", scene_record=scene)
    np.testing.assert_array_equal(image, april + .5*(bem-april))
    assert receipt["stop_reason"] == "initial_replay_failure"
    assert receipt["work"]["forward_solves"] == 1 and receipt["work"]["forward_gmres_iterations"] == 11
    image, receipt = pc.correct_prior(obs, april, bem, "selector")
    assert receipt["chosen"] == receipt["fallback"] == "april_clipped"
    assert receipt["work"]["forward_solves"] == 2
    np.testing.assert_array_equal(image, april)
