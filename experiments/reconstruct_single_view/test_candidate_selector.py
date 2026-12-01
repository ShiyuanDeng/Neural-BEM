"""Manufactured maps and observations for the two independent replay controls."""
from collections import Counter
import json
from types import SimpleNamespace

import numpy as np
import pytest

from experiments.reconstruct_single_view import candidate_selector as sel
from experiments.reconstruct_single_view.test_local_prior import observation


def candidate(folder, name, values, input_sha, *, method=None, overrides=None):
    method = method or next(iter(sel.METHODS[name]))
    settings, commit = sel.METHODS[name][method]
    time = {"april_clipped": 2., "bim": 3., "october_clipped": 5.}[name]
    receipt = dict(input_sha256=input_sha, settings_sha256=settings, work={"attempts": 1},
                   wall_seconds=time, map_sha256=sel.digest(values.tobytes()))
    receipt.update(overrides or {})
    path = folder / (name + ".npz")
    np.savez_compressed(path, schema="singletx-reconstruction/1", case_id="manufactured", method=method,
                        method_commit=commit or "a"*40, relative_permittivity=values, wall_seconds=time,
                        receipts_json=json.dumps(receipt))
    return path, sel.digest(path.read_bytes())


@pytest.fixture
def inputs(observation, tmp_path, monkeypatch):
    sha = sel.digest(observation.read_bytes())
    monkeypatch.setattr(sel, "source_commit", lambda: "a"*40)
    base = np.ones((64, 64), dtype=float)
    base[6:15, 30:48] = 1.5
    images = dict(april_clipped=base.astype(np.float32), bim=base, october_clipped=base.astype(np.float32))
    images["april_clipped"][6:15, 30:48] = 1.6
    images["october_clipped"][6:15, 30:48] = 1.8
    images["october_clipped"][0, 0] = .9
    pins = {name: candidate(tmp_path, name, image, sha) for name, image in images.items()}
    return observation, dict(expected_input_sha256=sha, april=pins["april_clipped"],
                             bim=pins["bim"], october=pins["october_clipped"]), base


@pytest.mark.parametrize("pool_size", [2, 3])
def test_exact_ties_and_frozen_replay(inputs, pool_size):
    path, pins, expected = inputs
    if pool_size == 2:
        del pins["october"]
    image, r = sel.select_pool(path, **pins)
    _, obs = sel.prior_cli.read_input(path, pins["expected_input_sha256"])
    native = sel.physics.NativeTX0(obs)
    frozen_err = native.replay(expected).errors
    np.testing.assert_array_equal(image, expected)
    assert image.dtype == np.float64
    assert r["chosen"] == "april_clipped" and r["fallback"] is None
    assert list(r["candidates"]) == list(sel.ORDER[:pool_size])
    assert all(d["errors"] == frozen_err for d in r["candidates"].values())
    assert r["work"]["replay"]["forward_solves"] == pool_size
    assert r["work"]["replay"]["forward_gmres_iterations"] == pool_size*native.work["forward_gmres_iterations"]
    assert r["wall_seconds"] == (5. if pool_size == 2 else 10.) + r["costs"]["selector_seconds"]


def test_distinct_october_winner_returns_its_native_grid(inputs, tmp_path):
    path, pins, base = inputs
    _, obs = sel.prior_cli.read_input(path, pins["expected_input_sha256"])
    target = np.ones((64, 64), dtype=np.float32)
    target[48:55, 13:24] = 1.25
    obs["scattered"] = sel.physics.NativeTX0(obs).replay(target.astype(float)).field
    np.savez(path, **obs)
    sha = sel.digest(path.read_bytes())
    images = [base.astype(np.float32), np.ones_like(base), target]
    candidates = [candidate(tmp_path, name, image, sha) for name, image in zip(sel.ORDER, images)]
    chosen, r = sel.select_pool(path, expected_input_sha256=sha, april=candidates[0], bim=candidates[1], october=candidates[2])
    assert r["chosen"] == "october_clipped" and r["candidates"]["october_clipped"]["errors"]["all"] < 1e-12
    np.testing.assert_array_equal(chosen, target.astype(np.float64))


@pytest.mark.parametrize(("errors", "chosen"), [
    ([.8, .7, .2], "october_clipped"), ([None, .3, .3], "bim"),
    ([None, None, .6], "october_clipped"), ([.6, None, None], "april_clipped"),
    ([None, None, None], "april_clipped"),
])
def test_ranking_and_failed_attempt_costs(inputs, monkeypatch, errors, chosen):
    path, pins, _ = inputs
    # Different values on all/fit ensure selection follows the all-32 metric.
    class Native:
        def __init__(self, obs):
            self.work = Counter(forward_solves=0, forward_gmres_iterations=0)
        def replay(self, image):
            value = errors[self.work["forward_solves"]]
            self.work.update(forward_solves=1, forward_gmres_iterations=7)
            if value is None:
                raise RuntimeError("manufactured failed solve")
            return SimpleNamespace(errors=dict(all=value, fit=1-value, confirmation=[.1, .2]))
    monkeypatch.setattr(sel.physics, "NativeTX0", Native)
    _, r = sel.select_pool(path, **pins)
    assert r["chosen"] == chosen and r["fallback"] == (chosen if None in errors else None)
    assert r["work"]["replay"] == dict(forward_solves=3, forward_gmres_iterations=21)
    assert r["costs"]["total_seconds"] == 10. + r["costs"]["selector_seconds"]
    for name, value in zip(sel.ORDER, errors):
        d = r["candidates"][name]
        assert d["replay_work"]["forward_solves"] == 1
        assert d["replay_seconds"] >= 0.
        if value is None:
            assert d["errors"] is None and "failed solve" in d["error"]
        else:
            assert d["errors"]["all"] == value


@pytest.mark.parametrize("bad", ["input", "bytes", "missing", "role", "bind", "settings", "map", "time", "bim_bounds"])
def test_invalid_required_candidate_fails(inputs, tmp_path, bad):
    path, pins, base = inputs
    if bad == "input":
        pins["expected_input_sha256"] = "0"*64
    elif bad == "role":
        pins["bim"] = pins["october"]
    elif bad == "bytes":
        pins["bim"] = (pins["bim"][0], "0"*64)
    elif bad == "missing":
        pins["bim"][0].unlink()
    else:
        changes = dict(bind=dict(input_sha256="0"*64), settings=dict(settings_sha256="0"*64),
                       map=dict(map_sha256="0"*64), time=dict(wall_seconds=-2.), bim_bounds={})[bad]
        if bad == "bim_bounds":
            base[3, 7] = 1.75
        pins["bim"] = candidate(tmp_path, "bim", base, pins["expected_input_sha256"], overrides=changes)
    with pytest.raises(sel.PoolFailure) as exc:
        sel.select_pool(path, **pins)
    r = exc.value.receipt
    assert r["status"] == "failed" and not r["work"]["replay"]
    if bad != "input":
        assert "error" in r["candidates"]["bim"]
        assert r["costs"]["endpoint_seconds"] == {"april_clipped": 2., "october_clipped": 5.}


def test_cli_writes_individual_october_and_failure(inputs, tmp_path, monkeypatch):
    path, pins, base = inputs
    args = ["candidate_selector", "--input", str(path), "--input-sha256", pins["expected_input_sha256"]]
    for name in ("april", "bim", "october"):
        args += ["--" + name, str(pins[name][0]), pins[name][1]]
    directory = tmp_path / "out"
    monkeypatch.setattr(sel.sys, "argv", [*args, "--output", str(directory)])
    sel.main()
    rec = json.loads((directory / "result.json").read_bytes())
    for name, key in (("prediction.npz", rec["prediction_sha256"]),
                      ("october_clipped.npz", rec["clipped_october_file"]["sha256"])):
        assert sel.digest((directory / name).read_bytes()) == key
        with np.load(directory / name, allow_pickle=False) as z:
            np.testing.assert_array_equal(z["relative_permittivity"], base)
            d = json.loads(z["receipts_json"].item())
            assert d["input_sha256"] == pins["expected_input_sha256"]
            if name == "october_clipped.npz":
                assert z["method"].item() == "candidate_selector_october_clipped"
                assert z["wall_seconds"].item() == 5. + d["preparation_seconds"]
                assert d["raw_prediction_sha256"] == pins["october"][1]
                assert d["map_sha256"] == sel.digest(base.tobytes()) != d["raw_map_sha256"]
                assert d["work"] == dict(endpoint={"attempts": 1}, clip_pixels=4096)
    failed = tmp_path / "failed"
    pins["bim"][0].unlink()
    monkeypatch.setattr(sel.sys, "argv", [*args, "--output", str(failed)])
    with pytest.raises(SystemExit):
        sel.main()
    assert json.loads((failed / "result.json").read_bytes())["status"] == "failed"
    assert not (failed / "prediction.npz").exists()
