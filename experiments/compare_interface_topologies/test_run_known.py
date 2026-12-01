"""Exercise the freeze and control rules with fabricated receipts and fields."""
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from experiments.compare_interface_topologies import run_known as runner


@pytest.fixture
def receipts(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "source_hashes", lambda: {"fixture": "fabricated-source"})
    for truth in runner.FAMILIES:
        keys = [("synthetic_" + truth, runner.FREQUENCY, source, receiver)
                for source in runner.TRAIN for receiver in range(32)
                if 6 <= (receiver - 4*source) % 32 <= 26]
        for model in runner.FAMILIES:
            cell = tmp_path / "train" / truth / model
            (cell / "fit").mkdir(parents=True)
            scene = runner.initial_scene(model).to_record()
            accepted = [{"scene": scene, "loss": 0.}]
            fit = dict(scene=scene, accepted=accepted, stop_reason="completed", stages=[], work={})
            checks = dict(eligible=True, fit_ok=True, bounds_ok=True, effective_family=model)
            runner.write_json(cell / "training.json", dict(truth=truth, sources=runner.TRAIN,
                keys=keys, observed={"real": [1.] * len(keys), "imag": [0.] * len(keys)}))
            runner.write_json(cell / "fit/configuration.json", dict(initial=scene))
            runner.write_json(cell / "fit/accepted.json", accepted)
            runner.write_json(cell / "fit/checkpoint.json", dict(scene=scene))
            runner.write_json(cell / "fit/result.json", fit)
            runner.write_json(cell / "endpoint.json", dict(truth=truth, model=model, scene=scene,
                stop_reason=fit["stop_reason"], stages=fit["stages"], work=fit["work"], checks=checks))
            runner.write_json(cell / "manifest.json", dict(version=1, truth=truth, model=model,
                sources=runner.TRAIN, source_sha256=runner.source_hashes(),
                files={p: runner.sha256(cell / p) for p in runner.TRAIN_FILES}))
    return tmp_path


def test_freeze_requires_and_hashes_every_original_endpoint(receipts):
    path = receipts / "train/nested/nested/endpoint.json"
    original = path.read_bytes()
    path.unlink()
    with pytest.raises(FileNotFoundError):
        runner.freeze(receipts)
    assert not (receipts / "frozen.json").exists()

    path.write_bytes(original)
    runner.freeze(receipts)
    files = runner.read_json(receipts / "frozen.json")["files"]
    assert set(files) == {f"{t}/{m}" for t in runner.FAMILIES for m in runner.FAMILIES}
    for cell, hashes in files.items():
        assert hashes["endpoint.json"] == runner.sha256(receipts / "train" / cell / "endpoint.json")


def test_interrupted_fit_keeps_last_accepted_endpoint_and_traceback(tmp_path, monkeypatch):
    def interrupted_fit(*, initial, output, **kwargs):
        output.mkdir()
        scene = initial.to_record()
        scene["materials"]["body-material"] = 2.2
        runner.write_json(output / "configuration.json", dict(initial=initial.to_record()))
        runner.write_json(output / "accepted.json", [dict(scene=scene, work={"work_units": 7})])
        runner.write_json(output / "checkpoint.json", dict(stages=[], work={"work_units": 8}))
        raise RuntimeError("fabricated interruption")

    monkeypatch.setattr(runner, "fit_regions", interrupted_fit)
    runner.train(tmp_path, "disk", "disk")
    cell = tmp_path / "train/disk/disk"
    endpoint = runner.read_json(cell / "endpoint.json")
    assert endpoint["scene"]["materials"]["body-material"] == 2.2
    assert endpoint["work"]["work_units"] == 8
    assert not endpoint["checks"]["eligible"]
    assert "fabricated interruption" in (cell / "failure.txt").read_text()
    assert runner.read_json(cell / "manifest.json")["files"] == runner.training_hashes(cell)


@pytest.mark.parametrize("update_cell_manifest", [False, True])
def test_score_rejects_changes_before_generating_fields(receipts, monkeypatch, update_cell_manifest):
    runner.freeze(receipts)
    cell = receipts / "train/nested/nested"
    endpoint = runner.read_json(cell / "endpoint.json")
    endpoint["checks"]["fit_ok"] = False
    runner.write_json(cell / "endpoint.json", endpoint)
    if update_cell_manifest:
        manifest = runner.read_json(cell / "manifest.json")
        manifest["files"]["endpoint.json"] = runner.sha256(cell / "endpoint.json")
        runner.write_json(cell / "manifest.json", manifest)

    field_generator = Mock(side_effect=AssertionError("Changed receipt reached field generation."))
    monkeypatch.setattr(runner, "observation", field_generator)
    with pytest.raises(ValueError):
        runner.score(receipts)
    field_generator.assert_not_called()
    assert not (receipts / "scores.json").exists()


@pytest.mark.parametrize(("disk_winner", "control_status"), [
    ("disk", "supported"), ("siblings", "supported"), (None, "unresolved")])
def test_score_propagates_disk_control_to_both_other_truths(receipts, monkeypatch,
                                                           disk_winner, control_status):
    """The correct richer model wins both fabricated views, subject to the disk control."""
    runner.freeze(receipts)

    def fabricated_observation(truth, views):
        keys = runner.row_keys(truth, views)
        return SimpleNamespace(truth=truth, scattered=np.ones(len(keys), complex)), keys

    def fabricated_forward(scene, obs, **kwargs):
        model = next(m for m in runner.FAMILIES if tuple(i.inside for i in scene.interfaces) == runner.IDS[m])
        desired = disk_winner if obs.truth == "disk" else obs.truth
        error = .001 if model == desired else .2
        return SimpleNamespace(prediction=obs.scattered + error)

    monkeypatch.setattr(runner, "observation", fabricated_observation)
    monkeypatch.setattr(runner, "make_backend", lambda *args: (Mock(), fabricated_forward))
    runner.score(receipts)
    truths = runner.read_json(receipts / "scores.json")["truths"]
    assert truths["disk"]["decision"]["status"] == control_status
    assert truths["disk"]["decision"]["selected"] == disk_winner
    for truth in ("siblings", "nested"):
        decision = truths[truth]["decision"]
        pair = next(p for p in decision["pairs"] if (p["left"], p["right"]) == ("disk", truth))
        assert [v["gain"] for v in pair["views"]] == pytest.approx([.199, .199])
        if disk_winner == "disk":
            assert decision["selected"] == truth
        else:
            assert decision["status"] == "unresolved" and decision["selected"] is None
            assert any("control" in reason for reason in decision["reasons"])
