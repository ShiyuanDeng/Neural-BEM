"""Manufactured neutral observations and byte-pinned, scene-carrying constituent freezes."""
import json

import numpy as np
import pytest

from bem_inverse import FourierCurve, RegionInterface, RegionScene
from experiments.reconstruct_single_view import correct_prior as cli
from experiments.reconstruct_single_view import freeze_predictions, prior_constituents as pc, run as bem
from experiments.reconstruct_single_view.test_run import fabricated_export
from experiments.single_view_development_baselines import april_prior


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    case = "c0001"
    path = tmp_path / f"{case}.npz"
    k = 2*np.pi/.75
    fields = dict(fabricated_export(), grid_x_m=np.linspace(-1, 1, 64), grid_y_m=np.linspace(1, -1, 64),
                  sampling_box_m=[[-1., -1.], [1., 1.]], wavenumber_per_m=k, incident_strength=1j*k*120*np.pi,
                  dataset_relative_permittivity_range=[1., 1.5], noise=json.dumps(dict(kind="none", level=0.)))
    np.savez(path, **fields)
    input_sha = pc.digest(path.read_bytes())

    interface = RegionInterface("ring", FourierCurve.circle(.18, .25+.125j), "inner", "air")
    scene = RegionScene((interface,), {"air": "ambient", "inner": "solid"}, {"ambient": 1., "solid": 1.3})
    def fake_fit(obs, *, arm, budget_endpoint, background, material_bounds, **kwargs):
        return dict(scene=scene.to_record(), arm=arm, budget_endpoint=budget_endpoint, background=background,
                    material_bounds=list(material_bounds), work_units=7, work_is_lower_bound=False, status="complete")
    monkeypatch.setattr(bem, "reconstruct_single_view", fake_fit)
    bem_root = tmp_path / "bounded"
    bem.run(path, bem_root / case / "bounded_raw", "bounded_raw", budget_endpoint="last_accepted")
    bem_manifest = bem_root / "frozen.json"
    freeze_predictions.freeze(bem_root, bem_manifest, [case], ["bounded_raw"])

    april_dir = tmp_path / "april"
    april_dir.mkdir()
    image = np.ones((64, 64), np.float32)
    image[18:25, 31:46] = 1.58
    image[38:56, 11:15] = 1.16
    wrapper = dict(wrapper_sha256="d"*64, wrapper_commit="e"*40)
    monkeypatch.setattr(april_prior, "wrapper_pin", lambda: wrapper)
    record = dict(april_prior.core_pins(april_prior.settings()), **wrapper, case_id=case, input_sha256=input_sha,
                  noise_level=0., wall_seconds=.125, map_sha256=pc.digest(image.tobytes()), cpu_threads=1,
                  device="cpu", gpu=None, python="3.9.25", numpy="2.0.2", torch="2.8.0+cu128", stop_reason="complete",
                  peak_memory_gib=.25, work=dict(network_passes=1, phi_matvecs=1, pixels=4096))
    pred = april_dir / path.name
    np.savez_compressed(pred, schema="singletx-reconstruction/1", case_id=case, method=pc.APRIL_METHOD,
                        method_commit=record["method_commit"], relative_permittivity=image, wall_seconds=.125,
                        receipts_json=json.dumps(record))
    april_manifest = april_dir / "manifest.json"
    april_manifest.write_text(json.dumps(dict(method=pc.APRIL_METHOD, settings_sha256=pc.APRIL_SETTINGS,
        cases={case: dict(file=pred.name, sha256=pc.digest(pred.read_bytes()), input_sha256=input_sha)})))
    # Published code verifies its Git blobs. Tests can run from an uncommitted checkout.
    monkeypatch.setattr(cli, "get_method", lambda commit, math: dict(numerical_settings=math.SETTINGS))
    return path, dict(input_sha256=input_sha, april_freeze=(april_manifest, pc.digest(april_manifest.read_bytes())),
                      bem_freeze=(bem_manifest, pc.digest(bem_manifest.read_bytes())))


def test_frozen_suite_and_standalone(inputs, tmp_path):
    path, pins = inputs
    suite = tmp_path / "suite"
    cli.run(path, suite, "suite", **pins)
    assert json.loads((suite/"suite.json").read_bytes())["failed_arms"] == []
    images = {}
    for arm in cli.ARMS:
        directory = suite / arm
        receipt = json.loads((directory / "result.json").read_bytes())
        with np.load(directory / "prediction.npz", allow_pickle=False) as archive:
            assert str(archive["method"]) == "prior_correction_" + arm
            assert json.loads(str(archive["receipts_json"])) == receipt["reconstruction_receipts"]
            images[arm] = archive["relative_permittivity"]
        assert receipt["prediction_sha256"] == pc.digest((directory / "prediction.npz").read_bytes())
        entries = receipt["constituents"]
        assert set(entries) == set(cli.required(arm))
        for key, record in entries.items():
            assert pc.digest((directory / record["prediction_file"]).read_bytes()) == record["prediction_sha256"]
            assert record["input_sha256"] == pins["input_sha256"] and record["origin"] == "cache"
            assert receipt["costs"]["work"][key] == record["work"]
            if key == "bem":
                assert record["scene"]["interfaces"][0]["id"] == "ring"
            if arm == key:
                assert receipt["map_sha256"] == record["map_sha256"]
        seconds = sum(value["wall_seconds"] for value in entries.values()) + receipt["correction"]["wall_seconds"]
        assert receipt["wall_seconds"] == pytest.approx(seconds)
    np.testing.assert_array_equal(images["april_clipped"], np.clip(images["april"], 1., 1.5))
    np.testing.assert_allclose(images["fixed"], (images["april_clipped"] + images["bem"]) / 2)
    cli.run(path, tmp_path / "standalone", "bounded_raw", input_sha256=pins["input_sha256"],
            bem_freeze=pins["bem_freeze"])
    with np.load(tmp_path / "standalone/prediction.npz") as standalone:
        np.testing.assert_array_equal(standalone["relative_permittivity"], images["bem"])


def test_broken_cache_keeps_independent_suite_arms(inputs, tmp_path):
    path, pins = inputs
    pred = pins["april_freeze"][0].parent / path.name
    pred.write_bytes(pred.read_bytes() + b"changed")
    output = tmp_path / "bad"
    with pytest.raises(RuntimeError, match="SHA-256"):
        cli.run(path, output, "suite", **pins)
    assert (output / "bem/prediction.npz").is_file()
    for arm in set(cli.ARMS) - {"bem"}:
        assert not (output / arm / "prediction.npz").exists()
        assert "Traceback" in json.loads((output / arm / "result.json").read_bytes())["error"]


@pytest.mark.parametrize("change", ["observation", "freeze", "geometry"])
def test_reject_mismatched_input_or_bem_cache(inputs, tmp_path, change):
    path, pins = inputs
    manifest_path, _ = pins["bem_freeze"]
    if change == "observation":
        path.write_bytes(path.read_bytes() + b"changed")
    elif change == "freeze":
        pins["bem_freeze"] = (manifest_path, "0"*64)
    else:
        receipt = manifest_path.parent / "c0001/bounded_raw/result.json"
        row = json.loads(receipt.read_bytes())
        row["scene"]["interfaces"][0]["coefficients"]["real"][0] += .02
        receipt.write_text(json.dumps(row))
    with pytest.raises(RuntimeError):
        cli.run(path, tmp_path / "bad", "bem", input_sha256=pins["input_sha256"], bem_freeze=pins["bem_freeze"])
    assert json.loads((tmp_path / "bad/result.json").read_bytes())["status"] == "failed"
    assert not (tmp_path / "bad/prediction.npz").exists()
