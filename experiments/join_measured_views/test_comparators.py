"""Tests of plan 05's several-view BIM and GauGal runners. No long run: BIM on one to three rows, GauGal's model on the CPU.

They use activity 37's 5 GHz rows, which were opened long ago. A test is skipped when its python or its library is missing:
the BIM process needs ``comparators.BIM_PYTHON``; the tests inside this process need eispy2d's libraries (that same
python) or GauGal (its ``src`` on PYTHONPATH, and torch).

    PYTHONPATH=solvers:.:$HOME/Gau-Gal/src python -m pytest experiments/join_measured_views/test_comparators.py -q
"""
import json
import os
import sys
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from experiments.join_measured_views import comparators as K  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402

SAVED = K.ROOT/"results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets"     # activity 37: rows and maps


def files(*views, target="FoamDielInt"):
    return [SAVED/"inputs"/f"{target}_tx{view:02d}.npz" for view in views]


def record_of(folder):
    return json.loads((folder/"record.json").read_text())


def eispy2d():
    """Activity 37's BIM module, or a skip where eispy2d's needs are missing."""
    return pytest.importorskip("experiments.test_measured_fresnel_targets.run_bim", reason="eispy2d's needs are missing")


def test_the_runners_read_rows_and_nothing_else():
    source = (K.ROOT/K.MODULES[0]).read_text()
    imports = [line.strip() for line in source.splitlines() if line.strip().startswith(("import ", "from "))]
    assert not [line for line in imports if any(word in line for word in ("truth", "score", "report", "unopened"))]
    assert not [word for word in ("FoamTable", "scattered_open", "FresnelData") if word in source]


def test_a_block_is_one_table_with_each_transmitter_once():
    rows = K.block_rows(files(3, 1, 6))
    assert [int(row["transmitter_label"]) for row in rows] == [3, 1, 6]          # the order given, not sorted
    with pytest.raises(ValueError, match="each transmitter once"):
        K.block_rows(files(2, 2))
    with pytest.raises(ValueError, match="each transmitter once"):
        K.block_rows([])
    with pytest.raises(ValueError, match="not one block"):
        K.block_rows(files(1)+files(2, target="FoamDielExt"))


def test_one_row_of_the_several_view_bim_is_activity_37s_bim(tmp_path):
    before = SAVED/"maps/bim/FoamDielInt_tx01"
    if not Path(K.BIM_PYTHON).is_file() or not (before/"map.npz").is_file():
        pytest.skip("The python with eispy2d's needs, or activity 37's saved map, is missing.")
    status, seconds = K.bim(files(1), tmp_path/"one")
    record, old = record_of(tmp_path/"one"), record_of(before)
    assert status == record["status"] == "ok", record.get("error")
    with np.load(tmp_path/"one/map.npz") as new, np.load(before/"map.npz") as saved:
        assert str(new["schema"]) == "fresnel-reconstruction/1" and str(new["method"]) == "bim_views"
        assert np.array_equal(new["relative_permittivity"], saved["relative_permittivity"])       # to the last bit
    assert record["relative_residual_per_update"] == old["relative_row_residual_per_update"]
    # Every setting of activity 37's record, with its python, its libraries and their hashes, is this run's too.
    assert {key: record["settings"][key] for key in old["settings"]} == old["settings"]
    assert record["settings"]["updates"] == 10 and record["settings"]["relative_spectral_cutoff"] == 0.02
    assert record["settings"]["sources"] == 1 and record["input_sha256"] == [old["input_sha256"]]
    assert record["map_range"][0] >= 1.0 and record["map_range"][1] <= 3.2 and record["wall_seconds"] >= record["solve_seconds"]


def test_bim_keeps_each_row_with_its_own_source_and_receivers():
    B = eispy2d()
    rows = [R.read_row(path) for path in files(3, 1, 6)]                         # not ascending, on purpose
    parts = [B.BornAdapter(row, (0., 2.2)) for row in rows]
    views, count = K.BornViews(parts), R.RECEIVERS
    assert views.uinc.shape == (64*64, 3)
    assert all(np.array_equal(views.uinc[:, s], B.RowOperator(row).uinc[:, 0]) for s, row in enumerate(rows))

    seen = {}

    class Capture:
        def solve(self, matrix, data):
            seen.update(matrix=matrix, data=data)
            return np.full(matrix.shape[1], 5.)

    measured = np.stack([row["scattered"] for row in rows], axis=1)
    answer = views.solve(scattered_field=measured, total_field=views.uinc, linear_solver=Capture())
    assert seen["matrix"].shape == (2*3*count, 64*64) and np.array_equal(answer, np.full(64*64, 2.2))    # clipped
    for s, (row, part) in enumerate(zip(rows, parts)):
        kernel, real, imag = part.GS*part.uinc[:, 0], slice(s*count, (s+1)*count), slice((3+s)*count, (4+s)*count)
        assert np.array_equal(seen["matrix"][real], kernel.real) and np.array_equal(seen["matrix"][imag], kernel.imag)
        values = row["scattered"]
        assert np.array_equal(seen["data"][real], values.real) and np.array_equal(seen["data"][imag], values.imag)

    contrast = np.zeros(views.elements)
    contrast[20:30, 25:40] = 0.3
    total, scattered = views.predict(contrast)
    for s, part in enumerate(parts):
        own_total, own_scattered = part.predict(contrast)
        assert np.array_equal(total[:, [s]], own_total) and np.array_equal(scattered[:, [s]], own_scattered)
    assert np.array_equal(views.scattered_field(contrast.ravel(), total), scattered)


def test_bim_fits_rows_made_from_one_map_and_not_rows_given_to_the_wrong_source():
    B = eispy2d()
    rows = [R.read_row(path) for path in files(1, 4, 6)]
    x, y = np.meshgrid(rows[0]["grid_x_m"], rows[0]["grid_y_m"])
    made_up = 0.3*((x-0.015)**2+(y+0.01)**2 < 0.02**2)                           # a disc of this test, no target
    for row in rows:
        row["scattered"] = B.RowOperator(row).predict(made_up)[1][:, 0]
    image, residuals, inner = K.bim_views(rows, 10, 0.02)
    assert image.shape == (64, 64) and len(residuals) == 10 and np.shape(inner) == (10, 3)
    wrong = [dict(row, scattered=other["scattered"]) for row, other in zip(rows, rows[1:]+rows[:1])]
    assert residuals[-1] < 0.25 < 1.0 < K.bim_views(wrong, 10, 0.02)[1][-1]      # 0.17 against 1.7


def test_a_failed_bim_or_gaugal_run_is_recorded_and_not_raised(tmp_path, monkeypatch):
    (tmp_path/"own_config.json").write_text("{}")
    calls = dict(no_row=lambda out: K.bim([tmp_path/"none.npz"], out),
                 two_tables=lambda out: K.bim(files(1)+files(2, target="FoamDielExt"), out),
                 no_config=lambda out: K.gaugal(files(1, 2), out, "configs/no_such_config.json", "a test"),
                 own_config=lambda out: K.gaugal(files(1, 2), out, str(tmp_path/"own_config.json"), "a test"),
                 no_python=lambda out: K.bim(files(1), out))
    for name, call in calls.items():
        if name == "no_python":
            monkeypatch.setattr(K, "BIM_PYTHON", str(tmp_path/"no_python"))
        status, seconds = call(tmp_path/name)
        record = record_of(tmp_path/name)
        assert status == record["status"] == "failed" and record["error"] and record["wall_seconds"] >= 0
        assert record["cases"] and not (tmp_path/name/"map.npz").exists()
        if name == "two_tables" and Path(K.BIM_PYTHON).is_file():
            assert "not one block" in record["error"]
        if name == "own_config" and "No module named" not in record["error"]:
            assert "not a committed, unchanged file" in record["error"]             # only its authors' files run
    with pytest.raises(FileExistsError):                                         # a run never writes into an old folder
        K.gaugal(files(1, 2), tmp_path/"no_config", "configs/no_such_config.json", "a test")


def test_gaugal_gets_the_rows_in_order_at_the_tables_scale():
    torch, package = pytest.importorskip("torch"), pytest.importorskip("gaugal")
    config = json.loads((Path(package.__file__).resolve().parents[2]/"configs/fresnel_int_5ghz.json").read_text())
    rows = K.block_rows(files(3, 1, 6))
    model, scale = K.gaugal_model(rows, config, "cpu", torch.complex64)
    factor = abs(complex(rows[0]["calibration_factor"]))
    assert scale == pytest.approx(factor*np.sqrt(8/3)) and model.amp == pytest.approx(scale)
    assert model.data.shape == model.receiver_mask.shape == (3, R.RING) and model.x_receive.shape == (R.RING,)
    for s, row in enumerate(rows):
        slots = row["receiver_label"]-1
        assert int(model.receiver_mask[s].sum()) == R.RECEIVERS and bool(model.receiver_mask[s, slots].all())
        assert np.allclose(model.data[s, slots].numpy(), scale*row["scattered"], rtol=1e-5, atol=1e-7)
        assert not model.data[s, ~model.receiver_mask[s]].any()
        assert np.allclose([float(model.x_transmit[s]), float(model.y_transmit[s])], row["sources_m"][0], rtol=1e-6)
        assert np.allclose(np.c_[model.x_receive[slots], model.y_receive[slots]], row["receivers_m"], rtol=1e-6, atol=1e-7)

    # Activity 37's rule: every view of the table gets the table's own factor, one view sqrt(8) times it.
    assert K.gaugal_model(K.block_rows(files(*range(1, 9))), config, "cpu", torch.complex64)[1] == pytest.approx(factor)
    one = K.gaugal_model(K.block_rows(files(1)), config, "cpu", torch.complex64)[1]
    saved = record_of(SAVED/"maps/gaugal/FoamDielInt_tx01")["model"]["amp"][0]   # 22.8 sqrt(8): the factor rounded
    assert one == pytest.approx(factor*np.sqrt(8)) and one == pytest.approx(saved, rel=2e-3)

    # The frequency is the rows', whatever the config's; a config of another table is refused.
    moved, _ = K.gaugal_model(rows, dict(config, frequency_ghz=4.0), "cpu", torch.complex64)
    assert moved.frequency_ghz == model.frequency_ghz == 5.0 and moved.kb == model.kb
    with pytest.raises(ValueError, match="another table"):
        K.gaugal_model(rows, dict(config, input="data/fresnel/raw/FoamDielExtTM.exp"), "cpu", torch.complex64)


def test_the_command_line_asks_gaugal_for_its_config_and_label(tmp_path, monkeypatch, capsys):
    words = ["comparators", "gaugal", "--rows", *map(str, files(1, 2)), "--output", str(tmp_path/"out")]
    monkeypatch.setattr(sys, "argv", words)
    with pytest.raises(SystemExit):
        K.main()
    assert "--config and --label" in capsys.readouterr().err and not (tmp_path/"out").exists()
