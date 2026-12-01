"""One native transmitter and a neutral image using fabricated inputs."""
from hashlib import sha256
import json

import numpy as np
import pytest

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
