"""Activity 44: tests before the freeze. No fit.

Five kinds. (1) The configuration: what pipeline.configure() sets for each set, the seeds, the unchanged
files. (2) On saved rows of activities 38, 42 and 43: the generator, the scorer, the readings and the
four points return those activities' saved numbers, so the rules are theirs. (3) The finer solver and
the ellipse geometry. (4) The truth manifest. (5) On the throwaway runs of both sets, which went through
pipeline.py for every activity 38 script: the settings arrived in every interpreter, and nothing under
the run folders of activities 38, 40, 42 and 43 was created or changed.

This process is the disc set's. What the ellipse set configures is tested in a process of its own.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python -m pytest experiments/test_repaired_birth_blind/test_blind.py -q
"""
import csv
import functools
import io
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

from experiments.test_repaired_birth_blind import ellipses as EL
from experiments.test_repaired_birth_blind import pipeline as P
from experiments.test_repaired_birth_blind import points as PT
from experiments.test_repaired_birth_blind import read as RD
from experiments.test_repaired_birth_blind import fine_solver as FS
from experiments.test_off_distribution_cylinders import lock_outputs as LO
from experiments.test_off_distribution_cylinders import report as RP
from experiments.test_off_distribution_cylinders import score as SCORE

SC = RD.SC
GROUPS = list(SC.GROUPS)
ELLIPSE_GROUPS = list(P.ELLIPSE_GROUPS)
THROWAWAY = {which: P.run_root_of(which, True) for which in P.SETS}
ARMS = {"fit", "repaired", "selector", "selector_repaired", "bim", "april", "october"}
CODE_AT = {"experiments/start_bodies_inside_dense_discs/driver.py": "ad4808f80", "experiments/start_bodies_inside_dense_discs/births.py": "ad4808f80",
           "experiments/start_bodies_inside_dense_discs/rows.py": "ad4808f80", "experiments/repair_the_weak_disc_birth/repair.py": "d9502d13f"}
CHOSEN_42 = "exact_sizes+look_ahead_no_top"


def plain(value):
    return json.loads(json.dumps(value))


def python(code):
    """Run a few lines in a process of their own, with this one's path settings."""
    return subprocess.run([sys.executable, "-B", "-c", code], cwd=SC.ROOT, env=os.environ, capture_output=True, text=True)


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
    copies = [dict(r, method=new) for r in rows for old, new in (("fit", "repaired"), ("selector", "selector_repaired"))
              if r["method"] == old and r["variant"] == "main"]
    return rows+copies


# ---- the configuration ----

def test_configure_points_activity_38s_modules_at_the_disc_set():
    assert (SC.RUN, SC.SEED, SC.THROWAWAY_SEED, SC.PLAN) == (P.RUN, 2026120244, 44000001, P.PLAN)
    assert SC.root(False) == P.RUN and SC.root(True) == THROWAWAY["discs"]
    assert SC.seed_and_count(False) == (2026120244, 24) and SC.seed_and_count(True) == (44000001, 1)
    assert SC.FIT_GROUPS == tuple(GROUPS) and len(GROUPS) == 5 and "control_locked" not in SC.FIT_GROUPS
    assert SCORE.GROUPS_OF is LO.GROUPS_OF and set(LO.GROUPS_OF) == ARMS
    assert all(LO.GROUPS_OF[m] == tuple(GROUPS) for m in ARMS-{"april", "october"})
    assert all(LO.GROUPS_OF[m] == (*GROUPS, "control_twin") for m in ("april", "october"))
    assert SC.ACTIVITY == 38 and SC.WIDE == (1.0, 5.0)           # the generator's own constants stay
    assert RP.SHIFTED == tuple(GROUPS[1:]) and RP.SEED == 20261202
    assert (SC.DATASET, SC.NO_RELEASE) == (P.DATASET, P.NO_RELEASE) and "38" not in SC.DATASET and "series" not in SC.DATASET+SC.NO_RELEASE


def test_configure_for_the_ellipse_set_in_a_process_of_its_own():
    done = python("""
from experiments.test_repaired_birth_blind import pipeline as P
SC = P.configure("ellipses")
from experiments.test_off_distribution_cylinders import lock_outputs as LO, report as RP, score as SCORE
groups = ("control", "eps_plus_1.0")
assert SC.RUN == P.RUN/"ellipses" and SC.root(False) == P.RUN/"ellipses" and SC.root(True) == P.RUN/"ellipses/throwaway"
assert dict(SC.GROUPS) == {"control": (0.0, 0.05), "eps_plus_1.0": (1.0, 0.05)}
assert SC.FIT_GROUPS == groups and SC.NETWORK_GROUPS == groups
assert (SC.SEED, SC.THROWAWAY_SEED, SC.PLAN) == (2026120244, 44000001, P.PLAN)
assert (SC.DATASET, SC.NO_RELEASE) == (P.DATASET, P.NO_RELEASE)
assert RP.SHIFTED == ("eps_plus_1.0",) and RP.NOISE_GROUPS == ()
assert SCORE.GROUPS_OF is LO.GROUPS_OF and set(LO.GROUPS_OF) == set(P.METHODS) and len(P.METHODS) == 7
assert all(v == groups for v in LO.GROUPS_OF.values())
assert SC.acquisition()["pixel_m"] > 0 and SC.control_ranges() == dict(radius_m=(0.16, 0.39), extent_m=0.92)
try:
    P.configure("discs")
except SystemExit as error:
    assert "One process" in str(error)
else:
    raise AssertionError("a second set was accepted")
print("the ellipse set is configured")
""")
    assert done.returncode == 0 and "the ellipse set is configured" in done.stdout, done.stderr[-800:]


def test_a_report_imported_before_the_ellipse_set_is_refused():
    done = python("""
from experiments.test_off_distribution_cylinders import report
from experiments.test_repaired_birth_blind import pipeline as P
P.configure("ellipses")
""")
    assert done.returncode != 0 and "report was imported before the set was chosen" in done.stderr


def test_the_disc_scripts_of_activity_38_are_never_run_for_the_ellipse_set():
    for script in ("make_scenes", "check_format"):
        done = subprocess.run([sys.executable, "-B", f"{P.HERE}/pipeline.py", "--set", "ellipses", script, "--throwaway"], cwd=SC.ROOT, env=os.environ,
                              capture_output=True, text=True)
        assert done.returncode != 0 and "never called for the ellipse set" in done.stderr
    assert P.chosen_set(["x", "--set", "ellipses", "run_bim"]) == "ellipses" and P.chosen_set(["x", "run_bim"]) == "discs"
    assert P.without_set(["--set", "ellipses", "run_bim", "--throwaway"]) == ["run_bim", "--throwaway"]
    with pytest.raises(SystemExit):
        P.chosen_set(["x", "--set", "squares"])


def test_the_seeds_are_new():
    assert len({P.SEED, P.THROWAWAY_SEED, P.FALLBACK_SEED, 20261202, 38000001, 20261240, 40000001, 20261241}) == 8
    assert (P.SEED, P.THROWAWAY_SEED, P.FALLBACK_SEED, P.ELLIPSE_STREAM, EL.STREAM) == (2026120244, 44000001, 2026120245, 44, 44)


def test_resampling_index_is_the_rules_own(monkeypatch):
    expected = np.random.default_rng(20261202).integers(0, 72, (10000, 72))
    assert (RP.SEED, RP.RESAMPLES, PT.SEED, PT.RESAMPLES) == (20261202, 10000, 20261202, 10000)
    assert np.array_equal(PT.resamples(72), expected)
    real, drawn = np.random.default_rng, []

    class Spy:
        def __init__(self, generator):
            self.generator = generator

        def integers(self, *args, **kwargs):
            drawn.append(self.generator.integers(*args, **kwargs))
            return drawn[-1]

    monkeypatch.setattr(np.random, "default_rng", lambda *args, **kwargs: Spy(real(*args, **kwargs)))
    RD.readings(rows_38(), True)
    assert len(drawn) >= 4 and all(np.array_equal(index, expected) for index in drawn)   # the four points, the secondary, both readings


def test_unchanged_files_of_activity_38_and_of_the_repaired_change():
    frozen = SC.read_json(P.RUN_38/"freeze.json")["source_sha256"]
    assert len(frozen) == 94 and [n for n, d in frozen.items() if SC.file_sha(SC.ROOT/n) != d] == []
    for name, commit in CODE_AT.items():
        assert SC.sha(subprocess.check_output(["git", "show", f"{commit}:{name}"], cwd=SC.ROOT)) == SC.file_sha(SC.ROOT/name), name
        assert subprocess.check_output(["git", "log", "--format=%h", "--", name], cwd=SC.ROOT, text=True).split() == [commit], name


def test_fixed_files_are_activity_38s_in_both_run_roots():
    frozen = SC.read_json(P.RUN_38/"freeze.json")
    for which in P.SETS:
        for name, (block, key) in P.FIXED.items():
            assert SC.file_sha(P.run_root_of(which)/name) == frozen[block][key] == SC.file_sha(P.RUN_38/name)
    assert SC.control_ranges() == dict(radius_m=(0.16, 0.39), extent_m=0.92)


def test_main_run_waits_for_the_committed_freeze():
    if (P.RUN/"freeze.json").exists():
        SC.require_freeze(P.RUN)
        assert (P.RUN/"freeze.json").read_bytes() == (P.RUN/P.ELLIPSES/"freeze.json").read_bytes()    # the copy activity 38's code reads for the ellipse set
    else:
        with pytest.raises(SystemExit, match="No freeze.json"):
            SC.require_freeze(P.RUN)
        assert not (P.RUN/P.ELLIPSES/"freeze.json").exists()
    assert SC.require_freeze(THROWAWAY["discs"]) is None


# ---- the rules, on saved rows of activities 38, 42 and 43 ----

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
    """Repaired rows that copy the committed fit's: both pairs must read exactly as activity 38 was read."""
    saved, check = SC.read_json(P.RUN_38/"scores/reading.json"), SC.read_json(P.RUN_38/"format_check.json")
    twin = {name: block["twin"]["paired_difference"] for name, block in check["networks"].items()}
    out = plain(RD.readings(rows_38(), bool(check["passed"]), twin))
    for pair in ("repaired", "committed"):
        for key in ("scenes", "groups", "references", "verdicts", "change_from_control", "selector_adds_to_fit", "report_items"):
            assert out[pair][key] == saved[key], (pair, key)
        assert out[pair]["control_diagnostics"]["locked"] == {}   # no locked-range rows in this activity
    lines = out["repaired"]["summary_lines"]["control"]
    assert lines.startswith("repaired fit: ") and "; selector on the repaired fit: Ours leads" in lines
    primary = out["primary"]
    assert primary["dense_gain"] == primary["all_rows_gain"] == dict(mean=0.0, low=0.0, high=0.0) and not primary["holds"]
    assert primary["wording"] == PT.WORDS["discs"]["not_shown"] and primary["rows"] == 360 and primary["rows_same"] == 360
    assert primary["points"] == dict(dense=False, all_rows=False, one_body_guard=True, control_guard=True) and primary["one_body_rows"] == 120
    assert out["under_selector"]["wording"] == PT.UNDER_SELECTOR[False]


def saved_grids(path, change=None):
    """(committed, changed, discs) of a saved per-row file of activity 42 or 43."""
    with path.open() as handle:
        rows = {(r["group"], r["scene"]): r for r in csv.DictReader(handle) if change is None or r["change"] == change}
    scenes = sorted({s for _, s in rows})
    assert len(rows) == 360 and len(scenes) == 72
    committed, changed = (np.array([[float(rows[g, s][key]) for g in GROUPS] for s in scenes]) for key in ("committed", "image_error"))
    return committed, changed, np.array([int(rows[GROUPS[0], s]["discs"]) for s in scenes])


def test_four_points_return_activity_43s_judgement_on_the_development_rows():
    saved = SC.read_json(P.RUN_43/"judge.json")
    out = PT.rule(*saved_grids(P.RUN_43/"per_row.csv"), GROUPS, "discs")
    assert out["dense_gain"] == saved["dense_gain"] and out["all_rows_gain"] == saved["all_rows_gain"]
    assert out["one_body_change"] == saved["one_disc_change"] and out["one_body_change_by_group"] == saved["one_disc_change_by_group"]
    assert out["control_change"] == saved["control_change"] and out["repaired_mean"] == saved["mean_image_error"]
    assert list(out["points"].values()) == [saved["points"][k] for k in ("dense_discs", "all_rows", "one_disc_guard", "control_guard")] == [True]*4
    assert out["holds"] and out["wording"] == "The repaired birth's gain holds on fresh discs"
    rounded = [round(v, 4) for v in (*out["dense_gain"].values(), *out["all_rows_gain"].values(), out["one_body_change"],
                                    max(out["one_body_change_by_group"].values()), out["control_change"])]
    assert rounded == [0.2466, 0.1485, 0.3454, 0.1475, 0.0990, 0.1946, -0.2392, -0.0012, -0.0815]    # the plan's numbers


def test_four_points_return_activity_42s_failed_guard_on_its_check_rows():
    saved = SC.read_json(P.RUN_42/"check/judge.json")["changes"][CHOSEN_42]
    out = PT.rule(*saved_grids(P.RUN_42/"check/changes_per_row.csv", CHOSEN_42), GROUPS, "discs")
    assert out["dense_gain"] == saved["dense_gain"] and out["all_rows_gain"] == saved["all_rows_gain"]
    assert out["one_body_change"] == saved["one_disc_change"] and out["one_body_change_by_group"] == saved["one_disc_change_by_group"]
    assert out["control_change"] == saved["control_change"]
    assert out["points"] == dict(dense=True, all_rows=True, one_body_guard=False, control_guard=True) and saved["points"]["one_disc_guard"] is False
    assert not out["holds"] and out["wording"] == "The repaired birth fails the one-disc guard"   # the guard line, though both intervals clear zero
    assert [round(out["one_body_change_by_group"][g], 3) for g in ("control", "noise_30")] == [0.038, 0.041]


def test_the_reproduction_covers_the_rows_where_the_repairs_own_choice_shows():
    """56 rows of activity 43, every map identical: the 24 check rows, every other row on which the repair differs from activity 42's change
    or whose first body is first-Born, and the weak disc of activity 40's rows."""
    with (P.RUN_43/"per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    check = {(g, s) for g in ("control", "eps_plus_1.0", "noise_30") for s in ("g000", "g001", "g012", "g024", "g025", "g048", "g049", "g060")}
    differ = {(r["group"], r["scene"]) for r in rows if abs(float(r["activity_42_change"])-float(r["image_error"])) > 1e-9}
    first_born = {(r["group"], r["scene"]) for r in rows if r["first_birth_took"] == "bounded_disc"}
    assert (len(differ), len(differ-check), len(first_born), len(first_born & check), len((differ | first_born)-check)) == (28, 26, 7, 0, 30)
    runner = SC.read_json(P.RUN/"tests/repaired_runner.json")
    assert runner["passed"] and runner["rows"] == runner["identical"] == 56
    development = {(r["group"], r["scene"]) for r in runner["detail"] if r["rows_of"] == "development"}
    assert development == check | differ | first_born
    assert sorted((r["group"], r["scene"]) for r in runner["detail"] if r["rows_of"] == "check") == [("control", "g015"), ("noise_30", "g015")]
    took = {(r["rows_of"], r["group"], r["scene"]) for r in runner["detail"] if r["first_body_by_the_first_born_disc"]}
    assert took == {("development", *row) for row in first_born} | {("check", "control", "g015"), ("check", "noise_30", "g015")}
    assert all(r["identical"] and r["status"] == "ok" for r in runner["detail"])


def made_up(groups, several=None, one=None, noise=0.0):
    """72 geometries x the groups: a committed error, and a repaired error moved per group on the rows of several bodies and of one body."""
    rng = np.random.default_rng(7)
    bodies = np.repeat([1, 2, 3], 24)
    committed = rng.uniform(.2, .9, (72, len(groups)))
    repaired = committed.copy()
    scatter = rng.standard_normal((48, len(groups)))
    repaired[bodies > 1] += noise*(scatter-scatter.mean(axis=0))   # no mean of its own in any group: the moves below set every mean
    for moves, rows in ((several, bodies > 1), (one, bodies == 1)):
        for group, move in (moves or {}).items():
            repaired[rows, groups.index(group)] += move
    return committed, repaired, bodies, groups


def test_wording_by_case_for_the_discs():
    w, G = PT.WORDS["discs"], GROUPS
    everywhere = dict.fromkeys(G, -.05)
    assert PT.rule(*made_up(G, everywhere, noise=.01), "discs")["wording"] == w["holds"] == "The repaired birth's gain holds on fresh discs"
    assert PT.rule(*made_up(G, noise=.05), "discs")["wording"] == w["not_shown"] == "The repaired birth's gain is not shown on fresh discs"
    dense_only = PT.rule(*made_up(G, {"eps_plus_1.0": -.2, "eps_plus_2.0": -.2, "eps_plus_0.5": +.2, "noise_30": +.2}, noise=.05), "discs")
    assert dense_only["points"]["dense"] and not dense_only["points"]["all_rows"]
    assert dense_only["wording"] == "The gain holds on dense discs but is not shown on all rows"
    others_only = PT.rule(*made_up(G, {"eps_plus_0.5": -.3, "noise_30": -.3}, noise=.05), "discs")
    assert others_only["wording"] == "The gain holds on all rows but is not shown on dense discs"
    behind = PT.rule(*made_up(G, {g: +.05 for g in G if g != "control"}, noise=.01), "discs")
    assert behind["points"]["control_guard"] and behind["wording"] == w["behind"] == "On fresh discs the committed fit is ahead"
    mixed = PT.rule(*made_up(G, {"eps_plus_1.0": -.1, "eps_plus_2.0": -.1, "eps_plus_0.5": +.4, "noise_30": +.4}, noise=.01), "discs")
    assert mixed["wording"] == "The gain holds on dense discs, but on all rows the committed fit is ahead"
    half = PT.rule(*made_up(G, {"eps_plus_1.0": +.1, "eps_plus_2.0": +.1, "eps_plus_0.5": -.1, "noise_30": -.1}, noise=.05), "discs")
    assert half["wording"] == "The repaired birth's gain is not shown on fresh discs; on dense discs the committed fit is ahead"
    # a guard wins over intervals that clear zero: over all one-disc rows, in one group alone, and in the control
    for one in (dict.fromkeys(G, +.011), {"eps_plus_2.0": +.021}):
        out = PT.rule(*made_up(G, dict.fromkeys(G, -.2), one), "discs")
        assert out["dense_gain"]["low"] > 0 and out["all_rows_gain"]["low"] > 0 and not out["holds"]
        assert out["wording"] == "The repaired birth fails the one-disc guard"
    assert PT.rule(*made_up(G, dict.fromkeys(G, -.2), dict.fromkeys(G, +.009)), "discs")["holds"]
    control = PT.rule(*made_up(G, {**dict.fromkeys(G, -.2), "control": +.02}), "discs")
    assert control["all_rows_gain"]["low"] > 0 and control["wording"] == "The repaired birth fails the control guard"
    both = PT.rule(*made_up(G, {**dict.fromkeys(G, -.2), "control": +.02}, {"noise_30": +.03}), "discs")
    assert both["wording"] == "The repaired birth fails the one-disc guard and the control guard"


def test_wording_by_case_for_the_ellipses():
    G = ELLIPSE_GROUPS
    assert PT.rule(*made_up(G, dict.fromkeys(G, -.05), noise=.01), "ellipses")["wording"] == "The gain carries over to separated ellipses"
    assert PT.rule(*made_up(G, noise=.05), "ellipses")["wording"] == "On ellipses the gain is not shown"
    assert PT.rule(*made_up(G, {"eps_plus_1.0": -.2, "control": +.005}, noise=.01), "ellipses")["wording"] == "The gain carries over to separated ellipses"
    dense_only = PT.rule(*made_up(G, {"eps_plus_1.0": -.2, "control": +.2}, noise=.05), "ellipses")
    assert dense_only["points"] == dict(dense=True, all_rows=False, one_body_guard=True, control_guard=False)    # a worse control fails its guard, and that line wins
    assert dense_only["wording"] == "On ellipses the repaired birth fails the control guard"
    assert PT.wording("ellipses", (True, True), dict(mean=.1, low=.05, high=.2), dict(mean=.0, low=-.1, high=.1)) == "On ellipses the gain holds at +1.0 but is not shown on all rows"
    assert PT.wording("ellipses", (True, True), dict(mean=.0, low=-.1, high=.1), dict(mean=.1, low=.05, high=.2)) == "On ellipses the gain holds on all rows but is not shown at +1.0"
    assert PT.wording("ellipses", (True, True), dict(mean=-.1, low=-.2, high=-.05), dict(mean=-.1, low=-.2, high=-.05)) == "On ellipses the committed fit is ahead"
    assert PT.rule(*made_up(G, dict.fromkeys(G, -.2), {"control": +.021}), "ellipses")["wording"] == "On ellipses the repaired birth fails the one-body guard"
    assert PT.rule(*made_up(G, {"eps_plus_1.0": -.3, "control": +.02}), "ellipses")["wording"] == "On ellipses the repaired birth fails the control guard"
    assert PT.DENSE == {"discs": ("eps_plus_1.0", "eps_plus_2.0"), "ellipses": ("eps_plus_1.0",)}
    assert (PT.GUARD_ALL, PT.GUARD_GROUP, PT.GUARD_CONTROL) == (.01, .02, .01)


def test_ellipse_sentences_follow_activity_38s_verdicts():
    against = {c: dict(reading="ours leads", numerical_failures=0) for c in RP.COMPARATORS}
    note = " (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders)"
    assert RD.ellipse_wording(dict(verdict="advantage", against=against), "control") == "On separated ellipses under the wide bound, ours leads"+note
    assert RD.ellipse_wording(dict(verdict="advantage", keeps="keeps", against=against), "eps_plus_1.0") == "On dense ellipses ours leads and keeps its error"+note
    for keeps in ("loses", "unresolved"):
        assert RD.ellipse_wording(dict(verdict="advantage", keeps=keeps, against=against), "eps_plus_1.0") == "On dense ellipses ours leads, but its own error rises"+note
    assert RD.ellipse_wording(dict(verdict="no advantage shown", against=against), "control") == "No advantage shown"+note
    assert RD.ellipse_wording(dict(verdict="does not recover", keeps="loses", against=against), "eps_plus_1.0") == "Ours does not recover these scenes"+note
    failed = dict(against, bim=dict(reading="the comparator failed numerically", numerical_failures=5))
    assert "BIM, 10 updates failed numerically on 5 rows" in RD.ellipse_wording(dict(verdict="no advantage shown", against=failed), "control")


def test_an_advantage_on_ellipses_needs_both_checks():
    yes, no = dict(passed=True), dict(passed=False)
    assert RD.checks_passed("discs", yes) and not RD.checks_passed("discs", no)
    assert RD.checks_passed("ellipses", yes, yes)
    assert not RD.checks_passed("ellipses", yes, no) and not RD.checks_passed("ellipses", no, yes) and not RD.checks_passed("ellipses", yes, None)
    # and a failed check takes the advantage away, whatever the intervals say
    led = RD.readings(rows_38(), True)["repaired"]["verdicts"]["control"]["selector"]
    not_led = RD.readings(rows_38(), False)["repaired"]["verdicts"]["control"]["selector"]
    assert led["verdict"] == "advantage" and not_led["verdict"] == "no advantage shown"
    assert led["comparator_minus_ours"] == not_led["comparator_minus_ours"]


def test_the_births_cases_of_activity_43_still_pass():
    done = subprocess.run([sys.executable, "-B", "-m", "pytest", "experiments/repair_the_weak_disc_birth/test_repair.py", "-q", "-p", "no:cacheprovider"],
                          cwd=SC.ROOT, env=os.environ, capture_output=True, text=True)
    assert done.returncode == 0 and "3 passed" in done.stdout, done.stdout[-600:]


# ---- the finer solver and the ellipse geometry ----

def test_at_the_releases_grid_the_finer_solvers_code_is_activity_38s_pixel_solver():
    acq = SC.acquisition()
    scene = scenes_38()["g030"]
    truth = SC.truth_map(scene, 1.0, acq)
    theirs = SC.pixel_solver(acq).predict(truth-1.)[1][:, 0]
    alone = FS.operator(acq, acq["grid_x_m"], acq["grid_y_m"], acq["all_sources_m"][[0]]).predict(truth-1.)[1][:, 0]
    together = FS.operator(acq, acq["grid_x_m"], acq["grid_y_m"], acq["all_sources_m"]).predict(truth-1.)[1]
    assert np.array_equal(alone, theirs)                          # transmitter 0 alone: the same numbers
    assert together.shape == (32, 16) and np.abs(together[:, 0]-theirs).max() <= 1e-13*np.abs(theirs).max()   # with all 16: to rounding
    x, y = FS.axes(acq, 4)
    assert len(x) == 256 and np.allclose(x, -y) and np.isclose(x[1]-x[0], acq["pixel_m"]/4)
    assert np.allclose(x.reshape(64, 4).mean(axis=1), acq["grid_x_m"], atol=1e-6)      # each release pixel holds 4 x 4 cells


def test_maps_of_an_ellipse_of_ratio_one_and_of_its_area():
    acq = SC.acquisition()
    for scene in scenes_38().values():                            # a scene of discs is one of ellipses with equal half-axes
        for shift in (0.0, 1.0):
            assert np.array_equal(EL.truth_map(scene, shift, acq), SC.truth_map(scene, shift, acq))
    x, y = FS.axes(acq, 4)
    for body in ((0.21, -0.33, 0.5515, 0.2758, 0.7), (-0.4, 0.5, 0.2263, 0.1131, 2.1), (0.1, 0.1, 0.3, 0.3, 0.)):
        share = FS.contrast_map([body], [1.0], x, y)
        assert 0 <= share.min() and share.max() <= 1
        assert abs(share.sum()*(x[1]-x[0])**2/(np.pi*body[2]*body[3])-1) < 1e-3
    two = FS.contrast_map([(0.3, 0.3, 0.2, 0.1, 0.), (-0.3, -0.3, 0.2, 0.2, 0.)], [0.5, 2.0], x, y)
    assert np.isclose(two.max(), 2.0) and np.isclose(two[y > 0][:, x > 0].max(), 0.5)


def test_the_finer_grid_passed_its_limits_on_open_circles_and_on_ellipses():
    validation, worst = SC.read_json(FS.VALIDATION), SC.read_json(FS.WORST_CASES)
    assert (FS.MEDIAN_LIMIT, FS.LARGEST_LIMIT, FS.LEAST_DIVISOR, FS.FACTORS, FS.SUB) == (0.005, 0.02, 2.0, (4, 8), 4)
    assert validation["limits"] == dict(median=0.005, largest=0.02) and validation["chosen_factor"] in FS.FACTORS
    tried = [s for s in validation["sizes_tried"] if not s["for_scale_only"]]
    assert [s["factor"] for s in tried] == list(FS.FACTORS[:FS.FACTORS.index(validation["chosen_factor"])+1])     # in order, and no further than the first that passes
    chosen = tried[-1]
    assert chosen["passes"] and chosen["passes_on_circles"] and set(chosen["by_group"]) == set(ELLIPSE_GROUPS) and not any(s["passes"] for s in tried[:-1])
    for block in chosen["by_group"].values():                     # against the exact series
        assert block["rows"] == 72 and block["not_converged"] == 0 and block["median"] <= 0.005 and block["largest"] <= 0.02
    # what a doubling of the grid reads, where the true error is known: the ellipse limits are the circle limits over that ratio, at least halved
    doubling, ratios = chosen["doubling_on_open_circles"], [r["error_over_doubling"] for r in chosen["rows"]]
    assert len(ratios) == 144 and doubling["largest_ratio_of_error_to_difference"] == max(ratios) and doubling["divisor"] == max(2.0, max(ratios))
    assert all(np.isclose(r["error_over_doubling"], r["difference"]/r["doubling_difference"]) for r in chosen["rows"])
    limits = validation["ellipse_limits"]
    assert limits == chosen["ellipse_limits"] == dict(median=0.005/doubling["divisor"], largest=0.02/doubling["divisor"])
    assert limits["median"] <= 0.0025 and limits["largest"] <= 0.01 and FS.ellipse_limits() == limits
    assert worst["factor"] == validation["chosen_factor"] and worst["passes"] and worst["rows"] == 6 and worst["not_converged"] == 0 and worst["limits"] == limits
    assert worst["median"] <= limits["median"] and worst["largest"] <= limits["largest"] and worst["most_steps"] < SC.GMRES["restart"]*SC.GMRES["maxiter"]
    rehearsal = validation["open_ellipses"]                       # 72 open ellipse geometries from the throwaway seed, both groups
    assert rehearsal["passes"] and rehearsal["seed"] == P.THROWAWAY_SEED and rehearsal["geometries"] == 72 and rehearsal["limits"] == limits
    for block in rehearsal["by_group"].values():
        assert block["rows"] == 72 and block["not_converged"] == 0 and block["median"] <= limits["median"] and block["largest"] <= limits["largest"]


def direct_ellipses(seed, geometry, count, low, high, extent, smallest_gap):
    """The plan's draw, written out here with numpy only: per body radius, ratio, angle, centre x, centre y, permittivity."""
    rng = np.random.default_rng([seed, 44, geometry])
    t = 2*np.pi*np.arange(720)/720

    def edge(x, y, a, b, angle):
        return np.column_stack([x+a*np.cos(t)*np.cos(angle)-b*np.sin(t)*np.sin(angle), y+a*np.cos(t)*np.sin(angle)+b*np.sin(t)*np.cos(angle)])

    def holds(body, points):
        x, y, a, b, angle = body
        u = (points[:, 0]-x)*np.cos(angle)+(points[:, 1]-y)*np.sin(angle)
        v = -(points[:, 0]-x)*np.sin(angle)+(points[:, 1]-y)*np.cos(angle)
        return ((u/a)**2+(v/b)**2 < 1).any()

    while True:
        bodies = []
        for _ in range(count):
            radius = rng.uniform(low, high)
            ratio = rng.uniform(1.5, 2.0)
            angle = rng.uniform(0., np.pi)
            a, b = radius*np.sqrt(ratio), radius/np.sqrt(ratio)
            half_x, half_y = np.hypot(a*np.cos(angle), b*np.sin(angle)), np.hypot(a*np.sin(angle), b*np.cos(angle))    # half the bounding box
            x = rng.uniform(-(extent-half_x), extent-half_x)
            y = rng.uniform(-(extent-half_y), extent-half_y)
            bodies.append((x, y, a, b, angle, radius, ratio, rng.uniform(1.001, 1.5)))
        apart = True
        for i, first in enumerate(bodies):
            for second in bodies[:i]:
                p, q = edge(*first[:5]), edge(*second[:5])
                distance = np.sqrt(((p[:, None, :]-q[None, :, :])**2).sum(axis=2)).min()
                apart &= distance >= smallest_gap and not holds(second[:5], p) and not holds(first[:5], q)
        if apart:
            return bodies


def same_as_direct(scene, bodies):
    return (scene["centres_m"] == [[float(b[0]), float(b[1])] for b in bodies] and scene["semi_axes_m"] == [[float(b[2]), float(b[3])] for b in bodies]
            and scene["angle_rad"] == [float(b[4]) for b in bodies] and scene["radii_m"] == [float(b[5]) for b in bodies]
            and scene["axis_ratio"] == [float(b[6]) for b in bodies] and scene["relative_permittivity"] == [float(b[7]) for b in bodies])


def test_ellipse_generator_draws_what_the_plan_says():
    """On the throwaway seed only: the main seed is never drawn from before the freeze."""
    acq, ranges = SC.acquisition(), SC.control_ranges()
    drawn = EL.geometries(P.THROWAWAY_SEED, 1, ranges, acq["pixel_m"])
    assert [s["discs"] for s in drawn] == [1, 2, 3] and all(s["shape"] == "ellipse" for s in drawn)
    for scene in drawn:
        assert same_as_direct(scene, direct_ellipses(P.THROWAWAY_SEED, scene["geometry"], scene["discs"], 0.16, 0.39, 0.92, 2*acq["pixel_m"]))
        for (x, y), (a, b), angle, radius, ratio, eps in zip(scene["centres_m"], scene["semi_axes_m"], scene["angle_rad"], scene["radii_m"],
                                                             scene["axis_ratio"], scene["relative_permittivity"]):
            assert 0.16 <= radius <= 0.39 and 1.5 <= ratio <= 2.0 and 0 <= angle < np.pi and 1.001 <= eps <= 1.5
            assert np.isclose(a*b, radius**2) and np.isclose(a/b, ratio)                # the disc's area, the drawn ratio
            edge = EL.edge((x, y, a, b, angle))
            assert np.abs(edge).max() <= 0.92+1e-12                                     # inside the discs' extent
        if scene["discs"] > 1:
            assert scene["smallest_gap_m"] >= 2*acq["pixel_m"]
        else:
            assert scene["smallest_gap_m"] is None
    assert (EL.RATIO, EL.EDGE_POINTS, EL.PERMITTIVITY, EL.MIN_GAP_PIXELS, EL.TRIES, EL.COUNTS) == ((1.5, 2.0), 720, SC.PERMITTIVITY, SC.MIN_GAP_PIXELS, SC.TRIES, SC.COUNTS)


def test_the_gap_of_two_bodies():
    assert abs(EL.gap((0., 0., .3, .3, 0.), (1., 0., .2, .2, 0.))-.5) < 1e-12              # two discs: centre distance minus the radii
    assert abs(EL.gap((0., 0., .4, .2, 0.), (0., .5, .4, .2, 0.))-.1) < 1e-12              # two ellipses side by side, short axes in line
    assert EL.gap((0., 0., .4, .2, 0.), (.5, 0., .4, .2, 0.)) == -np.inf                   # they overlap
    assert EL.gap((0., 0., .5, .4, 0.), (0., 0., .1, .1, 0.)) == -np.inf                   # one holds the other
    assert EL.inside(np.array([.39, 0., 0.]), np.array([0., .19, .21]), (0., 0., .4, .2, 0.)).tolist() == [True, True, False]


# ---- the truth manifest ----

def copy_of_truth(tmp_path, which="ellipses"):
    root = tmp_path/which
    shutil.copytree(THROWAWAY[which]/"truth_scoring_only", root/"truth_scoring_only")
    (root/"inputs").mkdir()
    shutil.copyfile(THROWAWAY[which]/P.TRUTH_MANIFEST, root/P.TRUTH_MANIFEST)
    return root


def test_truth_manifest_lists_every_truth_file_and_a_changed_truth_is_refused(tmp_path):
    for which, groups in (("discs", GROUPS), ("ellipses", ELLIPSE_GROUPS)):
        manifest = SC.read_json(THROWAWAY[which]/P.TRUTH_MANIFEST)
        expected = {"truth_scoring_only/scenes.json"} | {f"truth_scoring_only/{g}/g{n:03d}.npz" for g in groups for n in range(3)}
        assert set(manifest["files"]) == expected and manifest["set"] == which and manifest["plan"] == P.PLAN
        assert P.check_truth(THROWAWAY[which], committed=False) == len(expected)
    root = copy_of_truth(tmp_path)
    assert P.check_truth(root, committed=False) == 7
    victim = root/"truth_scoring_only/control/g001.npz"
    raw = bytearray(victim.read_bytes())
    raw[len(raw)//2] ^= 1
    victim.write_bytes(bytes(raw))
    with pytest.raises(SystemExit, match="Truth files differ"):
        P.check_truth(root, committed=False)
    root = copy_of_truth(tmp_path/"again")
    scenes = root/"truth_scoring_only/scenes.json"
    scenes.write_text(scenes.read_text().replace("ellipse-scenes/1", "ellipse-scenes/2"))
    with pytest.raises(SystemExit, match="Truth files differ"):
        P.check_truth(root, committed=False)
    (root/P.TRUTH_MANIFEST).unlink()
    with pytest.raises(SystemExit, match="no truth manifest"):
        P.check_truth(root, committed=False)
    with pytest.raises(SystemExit, match="not committed"):       # the main run's manifest must be in git
        P.check_truth(copy_of_truth(tmp_path/"uncommitted"), committed=True)


# ---- the throwaway runs: every activity 38 script went through pipeline.py, for both sets ----

def direct_discs(seed, geometry, count, low, high, extent, smallest_gap):
    """Activity 38's draw, written out here with numpy only: per disc radius, centre x, centre y, permittivity."""
    rng = np.random.default_rng([seed, 38, geometry])
    while True:
        discs = []
        for _ in range(count):
            radius = rng.uniform(low, high)
            x, y = rng.uniform(-(extent-radius), extent-radius, 2)
            discs.append((x, y, radius, rng.uniform(1.001, 1.5)))
        if all(np.hypot(a[0]-b[0], a[1]-b[1])-a[2]-b[2] >= smallest_gap for i, a in enumerate(discs) for b in discs[:i]):
            return discs


def throwaway_scenes(which):
    path = THROWAWAY[which]/"truth_scoring_only/scenes.json"
    assert path.exists(), f"the throwaway run of the {which} has not been made"
    return SC.read_json(path)


def check_noise_and_input(which, stream, scene, group="control", level=0.05):
    """The noise is a direct draw from the throwaway seed, and the input file says so."""
    sid = SC.scene_id(scene["geometry"])
    draw = np.random.default_rng([44000001, stream, scene["geometry"], 1]).standard_normal((2, 32, 16))
    with np.load(THROWAWAY[which]/"truth_scoring_only"/group/f"{sid}.npz", allow_pickle=False) as z:
        added, block = z["added_noise_tx0"], z["clean_block"]
    std = level*float(np.sqrt(np.mean(np.abs(block)**2)))/np.sqrt(2)
    assert block.shape == (32, 16) and np.array_equal(added, std*(draw[0, :, 0]+1j*draw[1, :, 0]))
    obs = SC.read_observation(THROWAWAY[which]/"inputs"/group/f"{sid}.npz")            # refuses any file without exactly the schema's fields
    assert obs["noise_record"]["seed"] == [44000001, stream, scene["geometry"], 1] and np.array_equal(obs["scattered"], block[:, 0]+added)
    assert tuple(obs["dataset_relative_permittivity_range"]) == (1.0, 5.0)
    assert (obs["dataset"].item(), obs["release_sha256"].item()) == (P.DATASET, P.NO_RELEASE)     # one label for both sets, true of both
    return obs


def test_throwaway_discs_are_a_direct_draw_from_the_new_seed():
    made, pixel = throwaway_scenes("discs"), SC.acquisition()["pixel_m"]
    assert made["seed"] == 44000001 and made["plan"] == P.PLAN and len(made["scenes"]) == 3
    earlier = [SC.read_json(run/"throwaway/truth_scoring_only/scenes.json")["scenes"] for run in (P.RUN_38, P.RUN_40)]
    for n, scene in enumerate(made["scenes"]):
        discs = direct_discs(44000001, scene["geometry"], scene["discs"], 0.16, 0.39, 0.92, 2*pixel)
        assert scene["centres_m"] == [[float(d[0]), float(d[1])] for d in discs]
        assert scene["radii_m"] == [float(d[2]) for d in discs] and scene["relative_permittivity"] == [float(d[3]) for d in discs]
        assert all(scene["centres_m"] != old[n]["centres_m"] and scene["radii_m"] != old[n]["radii_m"] for old in earlier)
        check_noise_and_input("discs", 38, scene)


def test_throwaway_ellipses_are_a_direct_draw_from_the_new_seed():
    made, pixel = throwaway_scenes("ellipses"), SC.acquisition()["pixel_m"]
    assert made["seed"] == 44000001 and made["plan"] == P.PLAN and made["stream"] == 44 and len(made["scenes"]) == 3
    assert made["groups"] == {g: dict(permittivity_shift=s, noise_level=n) for g, (s, n) in P.ELLIPSE_GROUPS.items()}
    validation = SC.read_json(FS.VALIDATION)
    assert made["forward"]["factor"] == validation["chosen_factor"] and made["forward"]["validation_sha256"] == SC.file_sha(FS.VALIDATION)
    disc_file = SC.read_observation(THROWAWAY["discs"]/"inputs/control/g000.npz")
    for scene in made["scenes"]:
        assert same_as_direct(scene, direct_ellipses(44000001, scene["geometry"], scene["discs"], 0.16, 0.39, 0.92, 2*pixel))
        for group, (shift, level) in P.ELLIPSE_GROUPS.items():
            obs = check_noise_and_input("ellipses", 44, scene, group, level)
            # nothing in an input file names its set: the same fields, labels and acquisition as a disc row
            for key in sorted(SC.KEYS-{"scattered", "noise", "case_id"}):
                assert np.array_equal(obs[key], disc_file[key]), key
            with np.load(THROWAWAY["ellipses"]/"truth_scoring_only"/group/f"{SC.scene_id(scene['geometry'])}.npz", allow_pickle=False) as z:
                assert np.array_equal(z["relative_permittivity"], EL.truth_map(scene, shift, SC.acquisition()))


def test_the_ellipse_scenes_file_gives_the_scorer_what_it_reads():
    """The scorer takes the count, the closest pair and the weakest body from the scenes file; the closest pair must be the ellipses' edge-to-edge distance."""
    t = 2*np.pi*np.arange(7200)/7200                              # ten times the generator's points, written out here
    for scene in throwaway_scenes("ellipses")["scenes"]:
        assert SCORE.facts(scene) == dict(discs=scene["discs"], smallest_gap_m=scene["smallest_gap_m"], weakest_drawn_permittivity=min(scene["relative_permittivity"]))
        edges = [np.column_stack([x+a*np.cos(t)*np.cos(angle)-b*np.sin(t)*np.sin(angle), y+a*np.cos(t)*np.sin(angle)+b*np.sin(t)*np.cos(angle)])
                 for (x, y), (a, b), angle in zip(scene["centres_m"], scene["semi_axes_m"], scene["angle_rad"])]
        gaps = [np.sqrt(((p[:, None, :]-q[None, :, :])**2).sum(axis=2)).min() for i, p in enumerate(edges) for q in edges[:i]]
        if scene["discs"] == 1:
            assert scene["smallest_gap_m"] is None and gaps == []
        else:
            assert abs(scene["smallest_gap_m"]-min(gaps)) < 1e-4 and min(gaps) >= 2*SC.acquisition()["pixel_m"]-1e-4
            assert scene["smallest_gap_m"] == min(EL.gap(first, second) for i, first in enumerate(EL.bodies(scene)) for second in EL.bodies(scene)[:i])


def maps_on_disk(which):
    root = THROWAWAY[which]/"maps"
    return {str(p.parent.relative_to(root)) for p in root.rglob("*.npz") if p.name in ("map.npz", "prediction.npz")}


def test_throwaway_maps_are_all_under_this_activitys_folder_for_exactly_the_seven_arms():
    scenes = [f"g{n:03d}" for n in range(3)]
    expected = {"discs": {f"{m}/{g}/{s}" for m, groups in LO.GROUPS_OF.items() for g in groups for s in scenes},
                "ellipses": {f"{m}/{g}/{s}" for m in ARMS for g in ELLIPSE_GROUPS for s in scenes}}
    assert len(expected["discs"]) == 5*5*3+2*6*3 == 111 and len(expected["ellipses"]) == 7*2*3 == 42
    for which in P.SETS:
        assert maps_on_disk(which) == expected[which]
        assert sorted(p.name for p in (THROWAWAY[which]/"maps").iterdir()) == sorted(ARMS)
        assert not list((THROWAWAY[which]/"maps").glob("*/control_locked"))    # no method ran on the locked-range rows
        locked = SC.read_json(THROWAWAY[which]/"outputs_manifest.json")
        assert set(locked["maps"]) == expected[which] and locked["missing"] == [] and locked["present_with_a_failed_record"] == []
        assert locked["plan"] == P.PLAN
        with (THROWAWAY[which]/"scores/per_row.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        groups = GROUPS if which == "discs" else ELLIPSE_GROUPS
        planned = {(m, g, "main") for m in ARMS for g in groups} | {(m, g, "reference") for m in ("empty", "april_ceiling") for g in groups}
        if which == "discs":
            planned |= {(m, "control", "twin") for m in ("april", "october")}
        assert {(r["method"], r["group"], r["variant"]) for r in rows} == planned and len(rows) == 3*len(planned)
        assert not any(r["failed"] == "True" for r in rows)
    assert (THROWAWAY["discs"]/"inputs/control_locked").is_dir()   # the disc generator writes those inputs; nothing reads them
    assert sorted(p.name for p in (THROWAWAY["ellipses"]/"inputs").iterdir() if p.is_dir()) == sorted(ELLIPSE_GROUPS)


def test_throwaway_readings_ran_for_both_sets_with_the_rules_seed():
    for which, groups in (("discs", GROUPS), ("ellipses", ELLIPSE_GROUPS)):
        primary, reading, committed = (SC.read_json(THROWAWAY[which]/"scores"/name) for name in ("primary.json", "reading.json", "reading_committed.json"))
        assert primary["throwaway"] and reading["throwaway"] and primary["set"] == reading["set"] == committed["set"] == which
        assert primary["rule"]["seed"] == reading["rules"]["seed"] == committed["rules"]["seed"] == 20261202
        assert primary["primary"]["rows"] == 3*len(groups) and primary["primary"]["set"] == which and set(reading["verdicts"]) == set(groups)
        drawn = primary["drawn"]["fits"]
        assert drawn["fit"]["rows"] == drawn["repaired"]["rows"] == 3*len(groups) and drawn["fit"]["failed"] == drawn["repaired"]["failed"] == 0
        births = primary["drawn"]["births_of_the_repaired_fit"]
        assert births["by_the_exact_scan"]+births["by_the_first_born_disc"] >= 3*len(groups)
    refinement = SC.read_json(THROWAWAY["ellipses"]/FS.REFINEMENT)
    assert refinement["throwaway"] and not refinement["decides"] and set(refinement["by_group"]) == set(ELLIPSE_GROUPS)
    assert refinement["limits"] == FS.ellipse_limits() and refinement["against_cells"] == 2*refinement["cells"]
    assert SC.read_json(THROWAWAY["ellipses"]/"scores/reading.json")["checks"]["refinement_check"]["passed"] == refinement["passed"]
    sentence = SC.read_json(THROWAWAY["ellipses"]/"scores/reading.json")["verdicts"]["control"]["fit"]["wording"]
    assert sentence.endswith("(on ellipses; fields from the finer pixel solver; the networks were trained on cylinders)")


def test_nothing_under_the_other_run_folders_was_created_or_changed():
    assert throwaway_scenes("discs") and throwaway_scenes("ellipses")   # only meaningful once every script has run through pipeline.py
    changed, status = P.changed_in_other_run_folders()
    assert changed == [] and status == ""
