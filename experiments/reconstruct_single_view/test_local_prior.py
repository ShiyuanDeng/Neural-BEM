"""One manufactured observation, local suite receipts, and the direct selector release override."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from experiments.reconstruct_single_view import local_prior as cli
from experiments.reconstruct_single_view.test_run import fabricated_export


@pytest.fixture
def observation(tmp_path):
    path = tmp_path / "manufactured.npz"
    k = 2 * np.pi / .75
    synthetic_field = 1e-3*np.exp(2j*np.pi*np.arange(32)/32)
    fields = dict(fabricated_export(), case_id="manufactured", scattered=synthetic_field,
                  grid_x_m=np.linspace(-1, 1, 64), grid_y_m=np.linspace(1, -1, 64),
                  sampling_box_m=[[-1., -1.], [1., 1.]], wavenumber_per_m=k,
                  incident_strength=1j*k*120*np.pi, dataset_relative_permittivity_range=[1., 1.5],
                  noise=json.dumps(dict(kind="none", level=0.)))
    np.savez(path, **fields)
    return path


@pytest.fixture
def frozen(observation, tmp_path, monkeypatch):
    # Give the manufactured endpoint records the real frozen numerical settings.
    method = json.loads(cli.pc.checked(cli.PRIOR_ROOT / "method.json", cli.METHOD_SHA))
    root = tmp_path / "prior"
    monkeypatch.setattr(cli, "PRIOR_ROOT", root)
    monkeypatch.setattr(cli, "settings_for_arm", lambda a, c: dict(
        arm=a, prior_settings_by_arm_sha256={n: method["settings_by_arm_sha256"][n] for n in cli.needed(a)}))
    directory = root / "original16/clean"
    sha = cli.pc.digest(observation.read_bytes())
    case, obs = cli.old.read_input(observation, sha)
    april, bem = (np.ones((64, 64)) for _ in range(2))
    april[15:29, 34:40] = 1.27
    bem[20:31, 33:45] = 1.4
    rows = []
    for name in ("april_clipped", "bem", "scalar"):
        image, detail = cli.physics.correct_prior(obs, april, bem, name)
        components = {n: dict(wall_seconds={"april": .25, "bem": 4.}[n], work={"operations": 1},
                              peak_memory_gib=.1) for n in cli.old.required(name)}
        settings = dict(method["settings"], arm=name)
        rec = dict(arm=name, case_id=case, input_sha256=sha, source_commit=cli.REFERENCE,
                   settings=settings, settings_sha256=cli.old.settings_digest(settings),
                   method="prior_correction_" + name, constituents=components)
        d = directory / case / name
        d.mkdir(parents=True)
        cli.old.save_prediction(d, rec, image, detail, suite=False)
        files = {str(p.relative_to(directory)): cli.pc.digest(p.read_bytes()) for p in d.iterdir()}
        row = {k: rec[k] for k in ("arm", "case_id", "input_sha256", "settings_sha256", "status", "source_commit")}
        rows.append(dict(row, prediction_available=True, files=files))
    manifest = dict(schema="singletx-prior-correction-freeze/1", cohort="original16", condition="clean",
                    cases=[case], run_root=".", method_reference_commit=cli.REFERENCE,
                    method_manifest_sha256=cli.METHOD_SHA, endpoints=rows)
    p = directory / "frozen.json"
    p.write_text(json.dumps(manifest))
    pin = p, cli.pc.digest(p.read_bytes())
    monkeypatch.setitem(cli.FREEZES, ("original16", "clean"), pin[1])
    return pin


def read_output(directory):
    rec = json.loads((directory / "result.json").read_bytes())
    data = (directory / "prediction.npz").read_bytes()
    assert cli.pc.digest(data) == rec["prediction_sha256"]
    with np.load(directory / "prediction.npz", allow_pickle=False) as z:
        assert str(z["method_commit"]) == rec["source_commit"]
        assert str(z["method"]) == rec["method"]
        assert float(z["wall_seconds"]) == rec["costs"]["total_seconds"]
        assert json.loads(str(z["receipts_json"])) == rec["reconstruction_receipts"]
        image = z["relative_permittivity"]
    assert rec["map_sha256"] == cli.pc.digest(image.tobytes()) and image.shape == (64, 64)
    return rec, image


def test_cached_suite_charges_standalone_costs_once(observation, frozen, tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("A pinned suite tried to run a constituent")
    monkeypatch.setattr(cli, "direct_priors", forbidden)
    out = tmp_path / "local"
    cli.run(observation, out, "suite", prior_freeze=frozen)
    suite = json.loads((out / "suite.json").read_bytes())
    assert suite["failed_arms"] == [] and suite["elapsed_seconds"] > 0
    for arm in cli.ARMS:
        rec, image = read_output(out / arm)
        assert set(rec["priors"]) == set(cli.needed(arm))
        expected = rec["priors"][rec["base_arm"]]["costs"]
        c, detail = rec["costs"], rec["correction"]
        assert c["base_total_seconds"] == expected["total_seconds"]
        assert c["total_seconds"] == c["base_total_seconds"] + detail["wall_seconds"]
        assert c["work"]["base_correction"] == expected["work"]["correction"]
        assert c["work"]["local"] == detail["work"]
        assert c["work"]["correction"]["forward_solves"] == (expected["work"]["correction"]["forward_solves"]
                                                              + detail["work"]["forward_solves"])
        assert {"opportunities", "trials", "verification", "phase_work", "phase_seconds"} <= detail.keys()
        assert rec["priors"][rec["base_arm"]]["freeze_sha256"] == frozen[1]
        assert np.all((1 <= image) & (image <= 1.5))
        if arm.startswith("april"):
            assert c["bem_seconds"] == 0 and c["work"]["bem"] is None
        else:
            assert detail["inherited_scalar_correction"]["work"] == c["work"]["base_correction"]


def test_broken_scalar_cache_preserves_april_arms(observation, frozen, tmp_path):
    p = frozen[0].parent / "manufactured/scalar/prediction.npz"
    p.write_bytes(p.read_bytes() + b"changed")
    out = tmp_path / "partial"
    with pytest.raises(RuntimeError, match="SHA-256 mismatch"):
        cli.run(observation, out, "suite", prior_freeze=frozen)
    for arm in cli.ARMS:
        if arm.startswith("april"):
            read_output(out / arm)
        else:
            bad = json.loads((out / arm / "result.json").read_bytes())
            assert bad["status"] == "failed" and bad["prior_freeze_sha256"] == frozen[1]
            assert not (out / arm / "prediction.npz").exists()


def test_uncached_suite_builds_each_source_once(observation, tmp_path, monkeypatch):
    method = json.loads(cli.pc.checked(cli.PRIOR_ROOT / "method.json", cli.METHOD_SHA))
    sha = cli.pc.digest(observation.read_bytes())
    release = tmp_path / "release"
    calls = []
    def april(path, *, expected_input_sha256, release_dir):
        assert (path, expected_input_sha256, release_dir) == (observation, sha, release)
        calls.append("april")
        image = np.full((64, 64), 1.1, dtype=np.float32)
        image[2:5] = 1.6
        record = dict(method["settings"]["constituent_pins"]["april"], input_sha256=sha, case_id="manufactured",
                      map_sha256=cli.pc.digest(image.tobytes()), portable_runner_sha256=cli.PORTABLE_SHA,
                      wall_seconds=.25, work={"network_passes": 1}, peak_memory_gib=.2)
        return image, record
    def boundary(path, input_sha, case, direct_root, pin, obs):
        assert path == observation and input_sha == sha and pin is None
        calls.append("bem")
        image = np.ones((64, 64))
        return cli.pc.Constituent(image, dict(wall_seconds=.75, work=17, peak_memory_gib=.1, origin="direct"))
    monkeypatch.setattr(cli.portable_april, "predict_observation", april)
    monkeypatch.setattr(cli.pc, "get_bem", boundary)
    monkeypatch.setattr(cli, "settings_for_arm", lambda arm, commit: dict(arm=arm))
    destination = tmp_path / "direct"
    cli.run(observation, destination, "suite", release_dir=release)
    assert calls == ["april", "bem"]
    for arm in cli.ARMS:
        rec, _ = read_output(destination / arm)
        assert rec["costs"]["april_seconds"] == .25
        assert rec["costs"]["bem_seconds"] == (.75 if arm.startswith("local_") else 0.)
        assert all(r["origin"] == "direct" for r in rec["priors"].values())
    with np.load(destination / "_constituents/prior09/april_clipped/prediction.npz") as z:
        assert z["relative_permittivity"].max() == 1.5


@pytest.mark.parametrize("mutation", ["input", "digest", "location", "release_override"])
def test_cache_binding(observation, frozen, tmp_path, mutation):
    p, sha = frozen
    if mutation == "input":
        observation.write_bytes(observation.read_bytes() + b"changed")
    if mutation == "digest":
        sha = "0"*64
    if mutation == "location":
        p = tmp_path / "moved.json"
        p.write_bytes(frozen[0].read_bytes())
    release = tmp_path if mutation == "release_override" else None
    with pytest.raises((RuntimeError, ValueError)):
        cli.run(observation, tmp_path / "bad", "april_local", prior_freeze=(p, sha), release_dir=release)
    assert not (tmp_path / "bad/prediction.npz").exists()


def test_cli_direct_selector_external_release(observation, tmp_path):
    from experiments.single_view_development_baselines import april_prior
    settings = april_prior.settings()
    original = Path(settings["release_directory"])
    if not original.is_dir():
        pytest.skip("External April release is unavailable")
    release = tmp_path / "external-release"
    for name in settings["source_sha256"]:
        asset = release / name
        asset.parent.mkdir(parents=True, exist_ok=True)
        asset.symlink_to(original / name)
    out = tmp_path / "selector"
    subprocess.run([sys.executable, "-B", "-m", cli.__name__, "--input", str(observation), "--output", str(out),
                    "--release-dir", str(release)], cwd=cli.pc.ROOT, check=True)
    rec, image = read_output(out)
    assert rec["arm"] == "selector" and rec["prior_freeze"] is None
    base = rec["priors"]["selector"]
    april, bem = (base["constituents"][k] for k in ("april", "bem"))
    assert base["origin"] == april["origin"] == bem["origin"] == "direct"
    assert april["release_directory"] == str(release) and april["portable_runner_sha256"] == cli.PORTABLE_SHA
    assert rec["correction"]["work"]["forward_solves"] == 2
    assert rec["costs"]["local_seconds"] == 0 and rec["costs"]["bem_seconds"] > 0
    endpoints = rec["correction"]["endpoints"]
    assert rec["correction"]["chosen"] == min(endpoints, key=lambda name: endpoints[name]["errors"]["all"])
    with np.load(base["prediction_file"], allow_pickle=False) as generated:
        np.testing.assert_array_equal(image, generated["relative_permittivity"])
