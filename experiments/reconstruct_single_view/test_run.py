"""One native transmitter and a neutral image using fabricated inputs."""
from hashlib import sha256
import json

import numpy as np
import pytest

from bem_inverse import FourierCurve, RegionInterface, RegionScene
from experiments.reconstruct_single_view import freeze_predictions as freezer
from experiments.reconstruct_single_view import run as runner


def fabricated_export():
    angle = 2 * np.pi * np.arange(32) / 32
    receivers = 3. * np.column_stack((np.cos(angle), np.sin(angle)))
    return dict(schema="singletx-observation/1", case_id="c0001", dataset="fabricated",
                release_sha256="0"*64, transmitter_index=0, time_convention="exp(-i w t)",
                incident_convention=runner.INCIDENT, grid_axis_order=runner.GRID_ORDER,
                sources_m=receivers[[0]], receivers_m=receivers, scattered=np.arange(32) + 1j,
                wavenumber_per_m=8., frequency_hz=4e8, wave_speed_m_per_s=3e8,
                incident_strength=2.5j, background_relative_permittivity=1.,
                sampling_box_m=[[-.2, -.1], [.2, .1]], grid_x_m=np.linspace(-.2, .2, 64),
                grid_y_m=np.linspace(.1, -.1, 64),
                noise='{"kind": "none"}', dataset_relative_permittivity_range=[1., 3.])


def check_native_observation(obs, bounds, background, fields):
    np.testing.assert_array_equal(obs.acquisition.sources, fields["sources_m"])
    np.testing.assert_array_equal(obs.acquisition.receivers, fields["receivers_m"])
    np.testing.assert_array_equal(obs.scattered, fields["scattered"][None, :])
    np.testing.assert_array_equal(bounds, fields["sampling_box_m"])
    assert background == 1. and obs.acquisition.strength == 2.5j
    assert obs.frequency_hz == 4e8 and obs.wavenumber == 8.


def expected_image(fields):
    return (fields["background_relative_permittivity"] + np.array(fields["grid_x_m"])[None, :]
            + 2 * np.array(fields["grid_y_m"])[:, None])


@pytest.mark.parametrize("policy", ["completed_only", "last_accepted"])
def test_run_preserves_native_rows_and_writes_neutral_image(tmp_path, monkeypatch, policy):
    path = tmp_path / "case.npz"
    fields = fabricated_export()
    np.savez(path, **fields)
    output = tmp_path / "result"

    def reconstruct(obs, *, bounds_m, background, arm, budget_endpoint, output):
        check_native_observation(obs, bounds_m, background, fields)
        assert arm == "projected" and budget_endpoint == policy
        return dict(scene=None, attempts=[], work_units=0, status="background")

    def rasterize(scene, x_grid_m, y_grid_m, background):
        assert scene is None
        # Asymmetric ramp exposes any row/column swap, flip or flattening.
        return background + x_grid_m + 2 * y_grid_m

    monkeypatch.setattr(runner, "reconstruct_single_view", reconstruct)
    monkeypatch.setattr(runner, "rasterize_scene", rasterize)
    options = {} if policy == "completed_only" else {"budget_endpoint": policy}
    runner.run(path, output, "projected", **options)
    method = "single_view_projected" if policy == "completed_only" else "single_view_projected_last_accepted"
    with np.load(output / "prediction.npz", allow_pickle=False) as image:
        assert set(image.files) == {"schema", "case_id", "method", "method_commit", "relative_permittivity",
                                    "wall_seconds", "receipts_json"}
        assert image["case_id"].item() == "c0001" and image["method"].item() == method
        assert image["schema"].item() == "singletx-reconstruction/1"
        metadata = json.loads(image["receipts_json"].item())
        assert metadata["work"] == 0 and metadata["peak_memory_gib"] > 0
        assert metadata["budget_endpoint"] == policy and policy in metadata["notes"]
        np.testing.assert_allclose(image["relative_permittivity"], expected_image(fields))
    receipt = json.loads((output / "result.json").read_text())
    assert receipt["input_sha256"] == sha256(path.read_bytes()).hexdigest()
    assert len(receipt["source_commit"]) == 40 and receipt["status"] == "background"
    assert receipt["arm"] == "projected" and receipt["elapsed_seconds"] >= receipt["wall_seconds"] >= 0.
    assert receipt["prediction_shape"] == [64, 64] and receipt["case_id"] == "c0001"
    assert receipt["reconstruction_receipts"] == metadata and receipt["method"] == method
    assert receipt["budget_endpoint"] == receipt["settings"]["budget_endpoint"] == policy
    assert "material_bounds" not in metadata and "material_bounds" not in receipt["settings"]
    assert set(receipt["settings"]["source_sha256"]) == set(runner.METHOD_MODULES)
    assert metadata["settings_sha256"] == sha256(json.dumps(receipt["settings"], sort_keys=True).encode()).hexdigest()
    with pytest.raises(FileExistsError):
        runner.run(path, output, "raw")


def test_an_unexpected_input_key_fails_before_reconstruction(tmp_path, monkeypatch):
    fields = fabricated_export()
    fields["truth"] = np.zeros((2, 2))
    path = tmp_path / "invalid.npz"
    np.savez(path, **fields)
    output = tmp_path / "result"
    monkeypatch.setattr(runner, "reconstruct_single_view",
                        lambda *args, **kwargs: pytest.fail("Unexpected field reached the solver."))
    with pytest.raises(ValueError):
        runner.run(path, output, "one")
    assert json.loads((output / "result.json").read_text())["status"] == "failed"
    assert not (output / "prediction.npz").exists()


@pytest.mark.parametrize("change", [
    {"sources_m": [[3., 0.], [0., 3.]]},
    {"scattered": np.ones((2, 32), complex)},
    {"grid_y_m": np.linspace(-.1, .1, 64)},
    {"time_convention": "exp(+i w t)"},
])
def test_refuse_extra_views_or_inconsistent_conventions(tmp_path, change):
    path = tmp_path / "invalid.npz"
    np.savez(path, **{**fabricated_export(), **change})
    with np.load(path, allow_pickle=False) as archive, pytest.raises(ValueError):
        runner.read_observation(archive)


@pytest.mark.parametrize(("limits", "background", "policy"), [
    ([1., 3.], 1., "completed_only"), ([0., 3.], 1., "last_accepted"),
    ([1., np.inf], 1., "last_accepted"), ([np.nan, 3.], 1., "last_accepted"),
    ([1., 1.], 1., "last_accepted"), ([3., 1.], 2., "last_accepted"),
    ([1., 3.], .9, "last_accepted"), ([1., 3.], 3.1, "last_accepted"),
    ([[1., 3.]], 1., "last_accepted"), (["1", "3"], 1., "last_accepted"),
])
def test_bounded_arm_checks_policy_and_input_before_solving(tmp_path, monkeypatch, limits, background, policy):
    path = tmp_path / "c0001.npz"
    np.savez(path, **{**fabricated_export(), runner.RANGE_FIELD: limits,
                      "background_relative_permittivity": background})
    monkeypatch.setattr(runner, "reconstruct_single_view", lambda *a, **kw: pytest.fail("Unexpected fit"))
    with pytest.raises(ValueError, match="material bounds|last_accepted"):
        runner.run(path, tmp_path / "run", "bounded_raw", budget_endpoint=policy)


@pytest.fixture
def run_case(tmp_path, monkeypatch):
    """Keep Git source blobs fixed while testing an uncommitted runner in the shared checkout."""
    sources = {name: (runner.ROOT / name).read_bytes() for name in runner.method_modules("bounded_raw")}
    check_output = runner.subprocess.check_output

    def snapshot(command, **kwargs):
        if command[:2] == ["git", "show"]:
            return sources[command[2].split(":", 1)[1]]
        return check_output(command, **kwargs)

    monkeypatch.setattr(runner.subprocess, "check_output", snapshot)
    fields = fabricated_export()
    fields[runner.RANGE_FIELD] = [.8, 1.5]
    path = tmp_path / "c0001.npz"
    np.savez(path, **fields)

    def reconstruct(obs, *, bounds_m, background, arm, budget_endpoint, output, **extra):
        result = dict(scene=None, background=background, work_units=0, status="background",
                      arm=arm, budget_endpoint=budget_endpoint)
        if arm in runner.BOUNDED_ARMS:
            assert extra == {"material_bounds": (.8, 1.5)} and budget_endpoint == "last_accepted"
            result["material_bounds"] = list(extra["material_bounds"])
            if arm != "bounded_raw":
                interface = RegionInterface("wall", FourierCurve.circle(.05), "body", "air")
                scene = RegionScene((interface,), {"body": "solid", "air": "ambient"},
                                    {"solid": 1.5, "ambient": background})
                result.update(scene=scene.to_record(), status="interface_limit")
        else:
            assert extra == {}
        return result

    monkeypatch.setattr(runner, "reconstruct_single_view", reconstruct)

    def run(arm, policy="last_accepted"):
        directory = tmp_path / "runs" / "c0001" / arm
        runner.run(path, directory, arm, budget_endpoint=policy)
        return directory

    return run


def test_bounded_arms_freeze_with_their_source_and_material_settings(tmp_path, run_case):
    arms = ["bounded_raw", "feasible_point", "feasible_disk"]
    for arm in arms:
        run_case(arm)
    manifest = freezer.freeze(tmp_path / "runs", tmp_path / "freeze.json", ["c0001"], arms)
    assert manifest["budget_endpoint"] == "last_accepted" and manifest["failed_count"] == 0
    for record in manifest["endpoints"]:
        arm = record["arm"]
        receipt = json.loads((tmp_path / "runs" / "c0001" / arm / "result.json").read_bytes())
        assert record["interface_count"] == int(arm != "bounded_raw")
        for obj in (record, receipt, receipt["settings"], receipt["reconstruction_receipts"]):
            assert obj["material_bounds"] == [.8, 1.5] and obj["background"] == 1.
            assert obj["budget_endpoint"] == "last_accepted"
        assert set(receipt["settings"]["source_sha256"]) == {
            *runner.METHOD_MODULES, "solvers/bem_inverse/bounded_inclusion.py", "solvers/bem_inverse/region_update.py"}


def rewrite_prediction(directory, metadata, *, injected_pixel=None):
    path = directory / "prediction.npz"
    with np.load(path, allow_pickle=False) as archive:
        fields = dict(archive)
    fields["receipts_json"] = json.dumps(metadata)
    if injected_pixel is not None:
        fields["relative_permittivity"][0, 0] = injected_pixel
    np.savez_compressed(path, **fields)


@pytest.mark.parametrize(("field", "error"), [
    ("bounds", "disagree"), ("background", "disagree"), ("metadata", "disagree"),
    ("scene", "outside"), ("exterior", "exterior material"), ("pixel", "absent"),
    ("source_list", "source list"), ("source_hash", "Run-time source"), ("policy", "last_accepted"),
])
def test_freeze_rejects_bounded_receipt_conflicts(tmp_path, run_case, field, error):
    directory = run_case("feasible_disk")
    path = directory / "result.json"
    receipt = json.loads(path.read_bytes())
    settings = receipt["settings"]
    metadata = receipt["reconstruction_receipts"]
    if field == "bounds":
        receipt["material_bounds"] = [.7, 1.5]
    elif field == "background":
        receipt["background"] = .9
    elif field == "metadata":
        metadata["material_bounds"] = [.7, 1.5]
    elif field == "scene":
        receipt["scene"]["materials"]["solid"] = 1.6
    elif field == "exterior":
        receipt["scene"]["materials"]["ambient"] = .9
    elif field == "source_list":
        del settings["source_sha256"]["solvers/bem_inverse/region_update.py"]
    elif field == "source_hash":
        settings["source_sha256"]["solvers/bem_inverse/bounded_inclusion.py"] = "0" * 64
    elif field == "policy":
        del receipt["budget_endpoint"]
    metadata["settings_sha256"] = receipt["settings_sha256"] = sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
    rewrite_prediction(directory, metadata, injected_pixel=1.2 if field == "pixel" else None)
    path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match=error):
        freezer.freeze(tmp_path / "runs", tmp_path / "freeze.json", ["c0001"], ["feasible_disk"])


@pytest.mark.parametrize("legacy_policy", [None, "last_accepted"])
def test_legacy_freezes_keep_original_keys(tmp_path, run_case, legacy_policy):
    directory = run_case("raw", legacy_policy or "completed_only")
    path = directory / "result.json"
    receipt = json.loads(path.read_bytes())
    if legacy_policy is None:
        settings, metadata = receipt["settings"], receipt["reconstruction_receipts"]
        for obj in (receipt, settings, metadata):
            del obj["budget_endpoint"]
        metadata["settings_sha256"] = receipt["settings_sha256"] = sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
        rewrite_prediction(directory, metadata)
        path.write_text(json.dumps(receipt))
    bundle = freezer.freeze(tmp_path / "runs", tmp_path / "freeze.json", ["c0001"], ["raw"])
    endpoint, = bundle["endpoints"]
    assert endpoint["prediction_available"] and endpoint["settings_sha256"] == receipt["settings_sha256"]
    assert "material_bounds" not in endpoint and "background" not in endpoint
    for obj in (endpoint, bundle):
        if legacy_policy is None:
            assert "budget_endpoint" not in obj
        else:
            assert obj["budget_endpoint"] == legacy_policy
    assert freezer.freeze(tmp_path / "runs", tmp_path / "freeze.json", ["c0001"], ["raw"]) == bundle
