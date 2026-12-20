"""Tests of plan 05's driver. No table is opened and no fit runs: the solver is called once with no step allowed.

    PYTHONPATH=solvers:. python -m pytest experiments/join_measured_views/test_unopened.py -q
"""
import json
import os
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from experiments.join_measured_views import candidates as C  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.join_measured_views import unopened as U  # noqa: E402

EXPECTED = [slot for slot in C.slots() if slot["part"] == "part_b"]      # activity 04's own list, read before any patch
ROWS, SCENES = J.SAVED/"inputs", J.SAVED/"maps/boundary_fit"             # activity 37's 5 GHz rows and scenes: opened long ago


def test_the_blocks_are_the_plans_and_none_is_at_5_ghz():
    assert U.BLOCKS == (("FoamDielInt", 4.), ("FoamDielInt", 6.), ("FoamDielExt", 4.), ("FoamDielExt", 6.), ("FoamTwinDiel", 4.))
    assert U.BUDGET == 150 and all(ghz != U.OPENED_BEFORE for _, ghz in U.BLOCKS)
    assert U.block_name("FoamDielInt", 4.) == "FoamDielInt_4GHz"
    where = U.folders("/x", 6.)
    assert (str(where["rows"]), str(where["single"]), str(where["joined"])) == ("/x/inputs/6GHz", "/x/single_view/6GHz", "/x/joined/6GHz")


def test_no_row_is_opened_without_a_go_or_outside_the_plan(tmp_path):
    frozen = dict(tables_sha256={})
    with pytest.raises(SystemExit, match="go"):
        U.export(tmp_path, "FoamDielInt", 4., "", frozen)
    with pytest.raises(SystemExit, match="not a block"):
        U.export(tmp_path, "FoamDielInt", 5., "go", frozen)
    with pytest.raises(SystemExit, match="not a block"):
        U.export(tmp_path, "FoamTwinDiel", 6., "go", frozen)
    assert not any(tmp_path.iterdir())
    source = (J.ROOT/U.MODULE).read_text()
    assert source.count("scattered_open=True") == 1             # only the export step opens a table


def test_the_freeze_names_the_code_a_fit_runs_through_and_it_is_activity_04s():
    assert set(U.code_hashes()) == set(U.FROZEN) and U.MODULE in U.FROZEN
    assert U.unchanged_since_activity_04() == []


def test_gaugals_config_is_fixed_by_rule_and_the_gate_needs_a_pushed_freeze(tmp_path):
    assert U.gaugal_config("FoamDielInt", 4.)[0] == "configs/fresnel_int_4ghz.json" and "tuned by them" in U.gaugal_config("FoamDielInt", 4.)[1]
    assert U.gaugal_config("FoamDielExt", 6.)[0] == "configs/fresnel_ext_5ghz.json" and "our transfer" in U.gaugal_config("FoamDielExt", 6.)[1]
    assert U.gaugal_config("FoamTwinDiel", 4.)[0] == "configs/fresnel_twin_4ghz.json"
    assert U.solvers_unchanged()
    assert U.pushed("experiments/join_measured_views/run.py") and not U.pushed("experiments/join_measured_views/no_such_file.py")


def test_the_budget_rule_takes_a_block_whole_or_not_at_all():
    assert U.fits_whole(112, 38) and not U.fits_whole(112, 39)
    assert U.fits_whole(0, 150) and not U.fits_whole(1, 150)


def test_the_slots_of_a_block_are_activity_04s_when_given_its_rows_and_scenes():
    U.use(ROWS, SCENES)
    for target in ("FoamDielExt", "FoamTwinDiel"):
        mine = [(s["name"], s["view"], s["kind"], s.get("reason")) for s in U.slots(target)]
        theirs = [(s["name"], s["view"], s["kind"], s.get("reason")) for s in EXPECTED if s["target"] == target]
        assert mine == theirs
    fresh = U.slots("FoamDielInt", 4.)                            # no fit of activity 02 is reused in a new block
    count = lambda name, kind: sum(s["name"] == name and s["kind"] == kind for s in fresh)
    assert [count(name, "fit") for name in C.CANDIDATES] == [8, 7, 8, 5, 6, 6]
    assert [count(name, "pointer") for name in C.CANDIDATES] == [0, 1, 0, 2, 0, 0]
    assert all(s["ghz"] == 4. for s in fresh)


def test_a_joined_slot_runs_through_activity_04s_code(tmp_path):
    U.use(ROWS, SCENES)
    slot = next(s for s in U.slots("FoamDielExt", 4.) if (s["name"], s["view"], s["kind"]) == ("lone", 4, "fit"))
    done = U.joined((slot, str(tmp_path/"lone_tx04"), str(ROWS), str(SCENES), dict(max_iterations=0)))
    record = json.loads((tmp_path/"lone_tx04/record.json").read_text())
    assert done[3] == "ok" and record["status"] == "ok" and record["frequency_ghz"] == 4. and record["block"] == "FoamDielExt_4GHz"
    assert record["views"] == [4, 5, 6, 7, 8, 1, 2, 3] and record["kept"] == "start" and len(record["relative_misfit_by_view"]["start"]) == 8
    assert U.MODULE in record["source_sha256"] and C.MODULE in record["source_sha256"]
    theirs = C.run((dict(slot), str(tmp_path/"theirs"), dict(max_iterations=0)))
    other = json.loads((tmp_path/"theirs/record.json").read_text())
    assert theirs[3] == "ok" and other["scene"] == record["scene"]
    assert np.allclose(other["relative_misfit_by_view"]["start"], record["relative_misfit_by_view"]["start"], rtol=1e-12)
    pointer = next(s for s in U.slots("FoamDielExt", 4.) if s["kind"] == "pointer")
    out = tmp_path/"joined/4GHz"/C.folder_of(pointer)
    out.parent.mkdir(parents=True)
    U.joined((pointer, str(out), str(ROWS), str(SCENES)))
    assert json.loads((out/"record.json").read_text())["status"] == "pointer"
