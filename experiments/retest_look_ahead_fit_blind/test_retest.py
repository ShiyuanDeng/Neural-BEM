"""Activity 40: tests before the freeze. No fit.

Three kinds. (1) On saved rows of activities 38 and 39: the scorer, the readings and the primary rule
return those activities' saved numbers, so the rules are theirs. (2) On the configuration itself: what
pipeline.configure() sets, the resampling seed, the unchanged files. (3) On the throwaway run, which went
through pipeline.py for every activity 38 script: the settings arrived in every interpreter (the scenes
are a direct draw from the new throwaway seed, every map is under this activity's folder, the lock and
the scores hold exactly the seven arms) and nothing under activity 38's run folder was created or changed.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python -m pytest experiments/retest_look_ahead_fit_blind/test_retest.py -q
"""
import csv
import functools
import io
import json
import subprocess

import numpy as np
import pytest

from experiments.retest_look_ahead_fit_blind import gain as G
from experiments.retest_look_ahead_fit_blind import pipeline as P
from experiments.retest_look_ahead_fit_blind import read as RD
from experiments.test_off_distribution_cylinders import lock_outputs as LO
from experiments.test_off_distribution_cylinders import report as RP
from experiments.test_off_distribution_cylinders import score as SCORE

SC = RD.SC
GROUPS = list(SC.GROUPS)
THROWAWAY = P.RUN/"throwaway"
ARMS = {"fit", "look_ahead", "selector", "selector_look_ahead", "bim", "april", "october"}
DRIVER, DRIVER_COMMIT = "experiments/find_why_the_fit_drops_discs/driver.py", "a88cf8022"


def plain(value):
    return json.loads(json.dumps(value))


@functools.lru_cache(None)
def members(name):
    return P.members({"inputs38": P.RUN_38/"inputs.tar.gz", "maps38": P.RUN_38/"maps.tar.gz"}[name])


@functools.lru_cache(None)
def scenes_38():
    return {SC.scene_id(s["geometry"]): s for s in SC.read_json(P.RUN_38/"truth_scoring_only/scenes.json")["scenes"]}


@functools.lru_cache(None)
def rows_38():
    """Activity 38's scored rows without the locked-range ones, and with each of ours copied under this activity's two new names."""
    rows = [r for r in RD.read_rows(P.RUN_38/"scores/per_row.csv") if r["variant"] != "locked"]
    copies = [dict(r, method=new) for r in rows for old, new in (("fit", "look_ahead"), ("selector", "selector_look_ahead"))
              if r["method"] == old and r["variant"] == "main"]
    return rows+copies


# ---- the configuration ----

def test_configure_points_activity_38s_modules_at_this_activity():
    assert (SC.RUN, SC.SEED, SC.THROWAWAY_SEED, SC.PLAN) == (P.RUN, 20261240, 40000001, P.PLAN)
    assert SC.root(False) == P.RUN and SC.root(True) == THROWAWAY
    assert SC.seed_and_count(False) == (20261240, 24) and SC.seed_and_count(True) == (40000001, 1)
    assert SC.FIT_GROUPS == tuple(GROUPS) and len(GROUPS) == 5 and "control_locked" not in SC.FIT_GROUPS
    assert SCORE.GROUPS_OF is LO.GROUPS_OF and set(LO.GROUPS_OF) == ARMS
    assert all(LO.GROUPS_OF[m] == tuple(GROUPS) for m in ARMS-{"april", "october"})
    assert all(LO.GROUPS_OF[m] == (*GROUPS, "control_twin") for m in ("april", "october"))
    assert SC.ACTIVITY == 38 and SC.WIDE == (1.0, 5.0)           # the generator's own constants stay


def test_the_seeds_are_not_activity_38s():
    assert len({P.SEED, P.THROWAWAY_SEED, P.FALLBACK_SEED, 20261202, 38000001}) == 5


def test_resampling_index_is_the_rules_own(monkeypatch):
    expected = np.random.default_rng(20261202).integers(0, 72, (10000, 72))
    assert (RP.SEED, RP.RESAMPLES, G.SEED, G.RESAMPLES) == (20261202, 10000, 20261202, 10000)
    assert np.array_equal(G.resamples(72), expected)
    real, drawn = np.random.default_rng, []

    class Spy:
        def __init__(self, generator):
            self.generator = generator

        def integers(self, *args, **kwargs):
            drawn.append(self.generator.integers(*args, **kwargs))
            return drawn[-1]

    monkeypatch.setattr(np.random, "default_rng", lambda *args, **kwargs: Spy(real(*args, **kwargs)))
    RD.readings(rows_38(), True)
    assert len(drawn) >= 4 and all(np.array_equal(index, expected) for index in drawn)   # the primary, the secondary, both readings


def test_unchanged_files_of_activity_38_and_the_driver():
    frozen = SC.read_json(P.RUN_38/"freeze.json")["source_sha256"]
    assert len(frozen) == 94 and [n for n, d in frozen.items() if SC.file_sha(SC.ROOT/n) != d] == []
    at_commit = subprocess.check_output(["git", "show", f"{DRIVER_COMMIT}:{DRIVER}"], cwd=SC.ROOT)
    assert SC.sha(at_commit) == SC.file_sha(SC.ROOT/DRIVER)
    assert subprocess.check_output(["git", "log", "--format=%h", "--", DRIVER], cwd=SC.ROOT, text=True).split() == [DRIVER_COMMIT]


def test_fixed_files_are_activity_38s():
    frozen = SC.read_json(P.RUN_38/"freeze.json")
    for name, (block, key) in P.FIXED.items():
        assert SC.file_sha(P.RUN/name) == frozen[block][key] == SC.file_sha(P.RUN_38/name)
    assert SC.control_ranges() == dict(radius_m=(0.16, 0.39), extent_m=0.92)


def test_main_run_waits_for_the_committed_freeze():
    if (P.RUN/"freeze.json").exists():
        SC.require_freeze(P.RUN)
    else:
        with pytest.raises(SystemExit, match="No freeze.json"):
            SC.require_freeze(P.RUN)
    assert SC.require_freeze(THROWAWAY) is None


# ---- the rules, on saved rows of activities 38 and 39 ----

def test_generator_returns_activity_38s_scenes_from_activity_38s_seed():
    acq, ranges = SC.acquisition(), SC.control_ranges()
    saved = scenes_38()
    drawn = SC.geometries(20261202, SC.PER_COUNT, ranges, acq["pixel_m"])
    assert len(drawn) == 72
    for scene in drawn:
        assert scene == {k: v for k, v in saved[SC.scene_id(scene["geometry"])].items() if k != "groups"}
    for geometry in (0, 24, 48):                                  # one, two and three discs: the input rows too
        sid, draw = SC.scene_id(geometry), SC.noise_draw(20261202, geometry)
        for group, (shift, level) in SC.GROUPS.items():
            row = SC.noisy_row(SC.clean_block(drawn[geometry], shift, acq)[0], draw, level)[0]
            with np.load(io.BytesIO(members("inputs38")[f"inputs/{group}/{sid}.npz"]), allow_pickle=False) as z:
                assert np.array_equal(row, z["scattered"]), (group, sid)


def test_scorer_returns_activity_38s_scores():
    acq, saved = SC.acquisition(), members("maps38")
    with (P.RUN_38/"scores/per_row.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if r["variant"] == "main"]
    assert len(rows) == 5*5*72
    truths = {(g, s): SC.truth_map(scene, shift, acq) for g, (shift, _) in SC.GROUPS.items() for s, scene in scenes_38().items()}
    for row in rows:
        name = "prediction.npz" if row["method"] == "fit" else "map.npz"
        image = P.saved_map(saved[f"maps/{row['method']}/{row['group']}/{row['scene']}/{name}"]).astype(float)
        scored = SCORE.score_map(image, truths[row["group"], row["scene"]])
        assert all(scored[key] == float(row[key]) for key in ("image_error", "area_error", "absolute_error_norm")), row


def test_readings_return_activity_38s_reading_in_both_places():
    """Look-ahead rows that copy the committed fit's: both pairs must read exactly as activity 38 was read."""
    saved, check = SC.read_json(P.RUN_38/"scores/reading.json"), SC.read_json(P.RUN_38/"format_check.json")
    twin = {name: block["twin"]["paired_difference"] for name, block in check["networks"].items()}
    out = plain(RD.readings(rows_38(), bool(check["passed"]), twin))
    for pair in ("look_ahead", "committed"):
        for key in ("scenes", "groups", "references", "verdicts", "change_from_control", "selector_adds_to_fit", "report_items"):
            assert out[pair][key] == saved[key], (pair, key)
        assert out[pair]["control_diagnostics"]["locked"] == {}   # no locked-range rows in this activity
    lines = out["look_ahead"]["summary_lines"]["control"]
    assert lines.startswith("look-ahead fit: ") and "; selector on the look-ahead fit: Ours leads" in lines
    primary = out["primary"]
    assert primary["gain"] == dict(mean=0.0, low=0.0, high=0.0) and primary["wording"] == G.NOT_SHOWN and not primary["holds"]
    assert primary["rows"] == 360 and primary["rows_same"] == 360 and primary["guard"]["holds"] and primary["one_disc_rows"] == 120
    assert out["under_selector"]["wording"] == G.UNDER_SELECTOR[False]


def test_primary_rule_returns_activity_39s_judgement():
    saved = SC.read_json(P.RUN_39/"judge.json")["switches"]["look_ahead"]
    with (P.RUN_39/"changes_per_row.csv").open() as handle:
        rows = {(r["group"], r["scene"]): r for r in csv.DictReader(handle) if r["switch"] == "look_ahead"}
    scenes = sorted({s for _, s in rows})
    committed, changed = (np.array([[float(rows[g, s][key]) for g in GROUPS] for s in scenes]) for key in ("committed", "image_error"))
    out = G.rule(committed, changed, np.array([int(rows[GROUPS[0], s]["discs"]) for s in scenes]), GROUPS)
    assert out["gain"] == saved["gain"] and out["look_ahead_mean"] == saved["mean_image_error"]
    assert out["guard"]["one_disc_change"] == saved["guard"]["one_disc_change"] and out["guard"]["by_group"] == saved["guard"]["by_group"]
    assert out["holds"] is True and saved["passes"] is True and out["wording"] == G.HOLDS
    assert (out["rows_better"], out["rows_worse"], out["rows_same"]) == (saved["rows_better"], saved["rows_worse"], saved["rows_same"])
    assert (round(out["gain"]["mean"], 4), round(out["gain"]["low"], 4), round(out["gain"]["high"], 4)) == (0.0504, 0.0229, 0.0804)


def synthetic(change_several=0.0, change_one=0.0, one_group=None, noise=0.0):
    """72 geometries x 5 groups: a committed error, and a look-ahead error moved by the given amounts."""
    rng = np.random.default_rng(7)
    discs = np.repeat([1, 2, 3], 24)
    committed = rng.uniform(.2, .9, (72, 5))
    changed = committed+noise*rng.standard_normal((72, 5))
    changed[discs > 1] += change_several
    if one_group is None:
        changed[discs == 1] += change_one
    else:
        changed[discs == 1, one_group] += change_one
    return committed, changed, discs


def test_primary_wording_by_case():
    assert G.rule(*synthetic(change_several=-.05, noise=.01), GROUPS)["wording"] == G.HOLDS
    assert G.rule(*synthetic(noise=.05), GROUPS)["wording"] == G.NOT_SHOWN
    assert G.rule(*synthetic(change_several=+.05, noise=.01), GROUPS)["wording"] == G.BEHIND
    # the guard wins over an interval that clears zero: over all one-disc rows, and in one group alone
    for case in (synthetic(change_several=-.2, change_one=+.011), synthetic(change_several=-.2, change_one=+.021, one_group=3)):
        out = G.rule(*case, GROUPS)
        assert out["gain"]["low"] > 0 and not out["guard"]["holds"] and not out["holds"] and out["wording"] == G.GUARD_FAILS
    held = G.rule(*synthetic(change_several=-.2, change_one=+.009), GROUPS)
    assert held["guard"]["holds"] and held["holds"]
    assert G.rule(*synthetic(change_several=+.2, change_one=+.011), GROUPS)["wording"] == G.GUARD_FAILS


def test_a_broken_identity_check_gives_the_gain_with_those_rows_set_to_the_committed_map():
    rows = [dict(r) for r in rows_38()]
    for r in rows:                                               # make look-ahead better on two rows only
        if r["method"] == "look_ahead" and r["scene"] in ("g030", "g050") and r["group"] == "control":
            r["image_error"] -= 0.1
    assert G.read(rows, GROUPS)["rows_better"] == 2
    again = G.read(rows, GROUPS, as_committed=["control/g030"])
    assert again["rows_better"] == 1 and again["rows_same"] == 359


# ---- the throwaway run: every activity 38 script went through pipeline.py ----

def direct_draw(seed, geometry, count, low, high, extent, gap):
    """The plan's draw, written out here with numpy only: per disc radius, centre x, centre y, permittivity."""
    rng = np.random.default_rng([seed, 38, geometry])
    while True:
        discs = []
        for _ in range(count):
            radius = rng.uniform(low, high)
            x, y = rng.uniform(-(extent-radius), extent-radius, 2)
            discs.append((x, y, radius, rng.uniform(1.001, 1.5)))
        if all(np.hypot(a[0]-b[0], a[1]-b[1])-a[2]-b[2] >= gap for i, a in enumerate(discs) for b in discs[:i]):
            return discs


def throwaway_scenes():
    path = THROWAWAY/"truth_scoring_only/scenes.json"
    assert path.exists(), "the throwaway run has not been made"
    return SC.read_json(path)


def test_throwaway_scenes_are_a_direct_draw_from_the_new_seed_and_not_activity_38s():
    made, pixel = throwaway_scenes(), SC.acquisition()["pixel_m"]
    assert made["seed"] == 40000001 and made["plan"] == P.PLAN and len(made["scenes"]) == 3
    theirs = SC.read_json(P.RUN_38/"throwaway/truth_scoring_only/scenes.json")
    for scene, old in zip(made["scenes"], theirs["scenes"]):
        discs = direct_draw(40000001, scene["geometry"], scene["discs"], 0.16, 0.39, 0.92, 2*pixel)
        assert scene["centres_m"] == [[float(d[0]), float(d[1])] for d in discs]
        assert scene["radii_m"] == [float(d[2]) for d in discs] and scene["relative_permittivity"] == [float(d[3]) for d in discs]
        assert scene["centres_m"] != old["centres_m"] and scene["radii_m"] != old["radii_m"]
        # the noise is the direct draw too, and the input file says so
        draw = np.random.default_rng([40000001, 38, scene["geometry"], 1]).standard_normal((2, 32, 16))
        sid = SC.scene_id(scene["geometry"])
        with np.load(THROWAWAY/"truth_scoring_only/control"/f"{sid}.npz", allow_pickle=False) as z:
            added, block = z["added_noise_tx0"], z["clean_block"]
        std = 0.05*float(np.sqrt(np.mean(np.abs(block)**2)))/np.sqrt(2)
        assert np.array_equal(added, std*(draw[0, :, 0]+1j*draw[1, :, 0]))
        obs = SC.read_observation(THROWAWAY/"inputs/control"/f"{sid}.npz")
        assert obs["noise_record"]["seed"] == [40000001, 38, scene["geometry"], 1] and np.array_equal(obs["scattered"], block[:, 0]+added)
        assert tuple(obs["dataset_relative_permittivity_range"]) == (1.0, 5.0)


def test_throwaway_maps_are_all_under_this_activitys_folder_for_exactly_the_seven_arms():
    scenes = [SC.scene_id(s["geometry"]) for s in throwaway_scenes()["scenes"]]
    expected = {f"{m}/{g}/{s}" for m, groups in LO.GROUPS_OF.items() for g in groups for s in scenes}
    assert len(expected) == 5*5*3+2*6*3
    on_disk = {str(p.parent.relative_to(THROWAWAY/"maps")) for p in (THROWAWAY/"maps").rglob("*.npz") if p.name in ("map.npz", "prediction.npz")}
    assert on_disk == expected
    assert not list((THROWAWAY/"maps").glob("*/control_locked"))  # no method ran on the locked-range rows
    assert sorted(p.name for p in (THROWAWAY/"maps").iterdir()) == sorted(ARMS)
    locked = SC.read_json(THROWAWAY/"outputs_manifest.json")
    assert set(locked["maps"]) == expected and locked["missing"] == [] and locked["present_with_a_failed_record"] == []
    assert locked["plan"] == P.PLAN
    with (THROWAWAY/"scores/per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    scored = {(r["method"], r["group"], r["variant"]) for r in rows}
    planned = {(m, g, "main") for m in ARMS for g in GROUPS} | {(m, "control", "twin") for m in ("april", "october")}
    planned |= {(m, g, "reference") for m in ("empty", "april_ceiling") for g in GROUPS}
    assert scored == planned and len(rows) == 3*len(planned) and not any(r["failed"] == "True" for r in rows)
    assert (THROWAWAY/"inputs/control_locked").is_dir()            # the generator writes those inputs; nothing reads them


def test_throwaway_readings_ran_and_the_identity_check_holds():
    primary, reading = SC.read_json(THROWAWAY/"scores/primary.json"), SC.read_json(THROWAWAY/"scores/reading.json")
    assert primary["throwaway"] and reading["throwaway"] and primary["rule"]["seed"] == 20261202 and reading["rules"]["seed"] == 20261202
    assert primary["primary"]["rows"] == 15 and set(reading["verdicts"]) == set(GROUPS)
    drawn = primary["drawn"]
    assert drawn["fits"]["fit"]["rows"] == drawn["fits"]["look_ahead"]["rows"] == 15
    assert drawn["fits"]["fit"]["failed"] == drawn["fits"]["look_ahead"]["failed"] == 0
    assert drawn["identity_check"]["holds"] and drawn["identity_check"]["rows_checked"] == 15-drawn["pairs"]["rows_with_a_kept_pair"]


def test_nothing_under_activity_38s_run_folder_was_created_or_changed():
    assert throwaway_scenes()                                    # only meaningful once every script has run through pipeline.py
    changed, status = P.changed_in_activity_38()
    assert changed == [] and status == ""
