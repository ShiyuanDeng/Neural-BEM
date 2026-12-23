"""Tests of E1's truth-free steps and of the report's arithmetic. No fit runs here.

    PYTHONPATH=solvers:. python -m pytest experiments/choose_measured_views -q
"""
import json
import sys

import numpy as np
import pytest

from experiments.choose_measured_views import full_gap as G
from experiments.choose_measured_views import picks as K
from experiments.choose_measured_views import rules as U
from experiments.choose_measured_views import scores as S
from experiments.choose_measured_views import tree as T


def saved_scene(arm, view):
    from bem_inverse.region_scene import RegionScene
    record = json.loads((T.SAVED/arm/f"{arm}_tx{view:02d}"/"record.json").read_text())
    return RegionScene.from_record(record["scene"])


# The tree

def test_tree_counts_and_names():
    slots = T.slots()
    assert len(slots) == 744 and len({item["label"] for item in slots}) == 744
    assert sum(item["name"] == "hosted" for item in slots) == 512
    assert sum(item["name"] == "lone" for item in slots) == 232
    assert max(len(item["views"]) for item in slots if item["name"] == "lone") == 3


def test_rows_start_with_the_first_view_and_go_up():
    assert T.ordered(7, [1, 7]) == [7, 1]
    assert T.ordered(3, [1, 3, 5, 7]) == [3, 5, 7, 1]
    assert T.ordered(6, [2, 6, 7]) == [6, 7, 2]
    with pytest.raises(ValueError):
        T.ordered(4, [1, 2])


def test_saved_fits_are_slots_of_the_tree_with_the_saved_rows():
    labels = {item["label"]: item for item in T.slots()}
    saved = T.saved_fits()
    assert len(saved) == 32
    for item, path in saved:
        record = json.loads(path.read_text())
        assert labels[item["label"]]["views"] == record["views"] and item["start"] == record["start_kind"]


def test_a_changed_field_fails_the_base_check():
    item, path = T.saved_fits()[9]
    record, saved_map = json.loads(path.read_text()), path.with_name("map.npz")
    assert all(T.same_as_saved(record, record, saved_map, saved_map).values())
    changed = T.same_as_saved(dict(record, work_units=record["work_units"]+1), record, saved_map, saved_map)
    assert not changed["work_units"] and changed["map"]
    slower = json.loads(path.read_text())
    slower["stages"][-1]["work"]["seconds"] += 1.
    assert all(T.same_as_saved(slower, record, saved_map, saved_map).values())


def saved_map_with(tmp_path, name, **changes):
    """A copy of one of activity 04's saved maps, with entries replaced. Returns (the saved path, the copy's path)."""
    saved = T.saved_fits()[9][1].with_name("map.npz")
    with np.load(saved, allow_pickle=False) as file:
        entries = {key: file[key] for key in file.files}
    np.savez_compressed(tmp_path/name, **{**entries, **changes})
    return saved, tmp_path/name


def test_a_map_under_another_fit_name_passes_the_base_check(tmp_path):
    saved, renamed = saved_map_with(tmp_path, "renamed.npz", case_id="FoamDielInt_hosted_tx02")
    with np.load(saved, allow_pickle=False) as a, np.load(renamed, allow_pickle=False) as b:
        assert str(a["case_id"]) != str(b["case_id"])
    assert T.J.sha256(saved) != T.J.sha256(renamed)               # what the file hash saw: a different file
    assert T.same_map(renamed, saved)
    record = json.loads(saved.with_name("record.json").read_text())
    assert all(T.same_as_saved(record, record, renamed, saved).values())


def test_one_changed_map_value_fails_the_base_check(tmp_path):
    saved = T.saved_fits()[9][1].with_name("map.npz")
    with np.load(saved, allow_pickle=False) as file:
        image = file["relative_permittivity"].copy()
    image[17, 40] = np.nextafter(image[17, 40], np.inf)           # the smallest change one value can have
    _, changed = saved_map_with(tmp_path, "changed.npz", relative_permittivity=image)
    assert not T.same_map(changed, saved)
    record = json.loads(saved.with_name("record.json").read_text())
    same = T.same_as_saved(record, record, changed, saved)
    assert not same["map"] and not all(same.values()) and all(value for key, value in same.items() if key != "map")
    for name, changes in (("type.npz", dict(relative_permittivity=image.astype(np.float32))),
                          ("shape.npz", dict(relative_permittivity=image[:-1])),
                          ("method.npz", dict(method="another"))):
        assert not T.same_map(saved_map_with(tmp_path, name, **changes)[1], saved)
    assert not T.same_map(tmp_path/"missing.npz", saved)


def test_a_fit_stopped_by_its_work_limit_is_collected_with_its_final_work(tmp_path):
    item = next(item for item in T.slots() if item["label"] == "hosted_tx01_rows12")       # not one of activity 04's fits
    where = tmp_path/T.folder_of(item)
    (where/"receipts").mkdir(parents=True)
    # Made up: the warm-up completed at 65 units; the work limit of 320 then cut the second stage short at 319.
    warmup = dict(work_units=65, solves={"warmup_real:trial": 49}, reciprocal_batches={"warmup_real:shape_derivative": 16})
    final = dict(work_units=319, solves={"warmup_real:trial": 49, "full_real:trial": 222},
                 reciprocal_batches={"warmup_real:shape_derivative": 16, "full_real:shape_derivative": 32})
    stages = [dict(stage="warmup_real", reason="maximum_iterations", work=warmup)]
    record = dict(status="ok", stop_reason="TRIAL_SOLVE_CAP", stages=stages, work_units=319, kept="endpoint",
                  kept_reason="work limit", wall_seconds=1., peak_memory_gib=1., scene=dict(a=1), start=dict(scene=dict(a=0)),
                  relative_misfit_by_view=dict(start=[.4]*8, offered=[.1]*8), bodies=[], map_sha256="x")
    (where/"record.json").write_text(json.dumps(record))
    (where/"receipts/result.json").write_text(json.dumps(dict(stages=stages, work=final, stop_reason="TRIAL_SOLVE_CAP")))
    collected = T.collect(tmp_path)
    assert len(collected["fits"]) == 1 and len(collected["missing"]) == 743
    fit = collected["fits"][0]
    assert (fit["solves"], fit["reciprocal_batches"]) == (271, 48)                         # not the warm-up's 49 and 16
    assert fit["solves"]+fit["reciprocal_batches"] == fit["work_units"] == 319
    assert fit["stop_reason"] == "TRIAL_SOLVE_CAP" and fit["last_stage"] == "maximum_iterations"


# The rules

def test_farthest_is_the_opposite_view_then_cyclic_order_from_the_start():
    assert U.farthest_order(3, [3])[0] == 7
    assert U.farthest_order(3, [3, 7])[:2] == [5, 1]             # both two steps away; 5 comes first after 3
    assert U.farthest_order(7, [3, 7])[:2] == [1, 5]
    assert U.farthest_order(8, [8])[0] == 4


def scored(rows, rival="lone_tx01", **scores):
    candidates = [view for view in range(1, 9) if view not in rows]
    return dict(rows=rows, object_1="hosted_tx01", rival=rival,
                candidates={str(view): {name: values[index] for name, values in scores.items()}
                            for index, view in enumerate(candidates)})


def test_a_gap_rule_takes_the_largest_score_and_ties_go_to_the_farthest():
    row = scored([1], raw=[1., 5., 2., 5., 0., 0., 0.], quick=[1.]*7, information_gain=[0., 0., 0., 0., 0., 9., 0.])
    assert U.choose("raw", 1, [1], row) == (5, "score")           # views 3 and 5 tie at 5; 5 is farther from 1
    assert U.choose("quick", 1, [1], row) == (5, "score")         # all equal: the farthest view
    assert U.choose("information_gain", 1, [1], row) == (7, "score")
    assert U.choose("farthest", 1, [1], row) == (5, "rule")


def test_no_rival_falls_back_but_a_missing_score_is_incomplete():
    none = scored([1], rival=None, information_gain=[1.]*7)
    assert U.choose("raw", 1, [1], none) == (5, "fallback")
    assert U.choose("full", 1, [1], none) == (5, "fallback")
    assert U.choose("information_gain", 1, [1], none)[1] == "score"
    hole = scored([1], raw=[1., None, 2., 5., 0., 0., 0.], information_gain=[1.]*7)
    assert U.choose("raw", 1, [1], hole) == (None, "incomplete")
    assert U.choose("raw", 1, [1], dict(hole, object_1=None)) == (None, "incomplete")
    assert U.choose("information_gain", 1, [1], dict(hole, object_1=None)) == (None, "incomplete")


def test_the_full_gap_needs_its_search_and_a_failed_search_is_incomplete():
    row = scored([1], raw=[1.]*7)
    with pytest.raises(KeyError):
        U.choose("full", 1, [1], row, {})
    name = U.search_name([1], "lone_tx01")
    assert U.choose("full", 1, [1], row, {name: dict(status="failed")}) == (None, "incomplete")
    assert U.choose("full", 1, [1], row, {name: dict(status="incomplete", gap={"2": 1.})}) == (None, "incomplete")
    gaps = {str(view): float(view == 6) for view in range(2, 9)}
    assert U.choose("full", 1, [1], row, {name: dict(status="ok", gap=gaps)}) == (6, "score")


def test_a_path_ends_at_an_incomplete_step():
    sets = {"1": scored([1], raw=[1., 5., 2., 5., 0., 0., 0.]), "15": dict(scored([1, 5], raw=[1.]*6), object_1=None)}
    path = U.path("raw", 1, sets)
    assert [step["pick"] for step in path] == [5, None] and path[-1]["how"] == "incomplete"


# The data check

def row(misfit, fine=None, free=True):
    return dict(crossing_free=free, misfit=misfit, misfit_fine=misfit if fine is None else fine)


def test_the_data_check_is_a_tie_within_1_05_at_both_node_counts():
    table = dict(a=row(.100), b=row(.104), c=row(.106), d=row(.050, free=False), e=row(.103, fine=.107))
    best, passing = S.decide(table)
    assert best == "a" and passing == ["a", "b"]                 # c is outside; d crosses; e fails at 128 nodes


def test_equal_misfits_go_to_the_first_name_and_a_node_disagreement_is_unresolved():
    assert S.decide(dict(b=row(.1), a=row(.1)))[0] == "a"
    assert S.decide(dict(a=row(.10, fine=.20), b=row(.20, fine=.10))) == (None, [])
    assert S.decide(dict(a=row(.1, free=False))) == (None, [])


# What a rule may read

def test_a_view_that_is_not_in_use_is_only_its_antennas():
    S.open_rows([1])
    plain = S.geometry(2)
    S.open_rows([1], seed=7)
    masked = S.geometry(2)
    assert np.array_equal(plain.scattered, masked.scattered) and np.all(plain.scattered == 1)
    assert np.array_equal(plain.acquisition.receivers, masked.acquisition.receivers)
    with pytest.raises(PermissionError):
        S.measured(2)
    opened = S.measured(1).scattered
    S.open_rows([1])
    assert np.array_equal(opened, S.measured(1).scattered)      # a row in use is never masked
    S.open_rows([1, 2], seed=7)
    assert not np.array_equal(S.read_row(3)["scattered"], opened) and np.array_equal(S.measured(1).scattered, opened)
    S.open_rows([])


def test_the_picker_sees_no_all_row_diagnostics(tmp_path):
    fits = [dict(label="hosted_tx01_rows1", status="ok", scene=dict(a=1), warmup_scene=None, misfit_by_view=[.1]*8,
                 bodies=[], map_sha256="x")]
    (tmp_path/"tree_fits.json").write_text(json.dumps(dict(fits=fits)))
    assert S.load_fits(tmp_path) == {"hosted_tx01_rows1": dict(status="ok", scene=dict(a=1), warmup_scene=None)}


def test_no_truth_blocks_the_truth_module():
    kept = sys.modules.pop(S.TRUTH_MODULE, None)
    try:
        S.no_truth()
        with pytest.raises(ImportError):
            __import__(S.TRUTH_MODULE)
    finally:
        sys.modules.pop(S.TRUTH_MODULE, None)
        if kept is not None:
            sys.modules[S.TRUTH_MODULE] = kept


def test_the_tenth_of_a_wavelength_is_about_6_mm():
    assert S.differs_m() == pytest.approx(0.005996, abs=1e-5)


def test_centre_comes_before_wall_count():
    hosted, lone, off = saved_scene("host_2views", 1), saved_scene("lone_2views", 1), saved_scene("host_2views", 7)
    limit = S.differs_m()
    assert S.dispute(off, hosted, limit) == "centre" and S.dispute(hosted, hosted, limit) is None
    assert abs(S.centre_m(lone)-S.centre_m(hosted)) < limit and S.dispute(lone, hosted, limit) == "walls"
    assert S.held_wall(off, "centre") == "body1-wall" and S.held_wall(lone, "walls") is None
    assert S.modes_for(off, "body1-wall") == {"body1-wall": 0, "host-wall": 2}


def test_saved_scenes_do_not_cross_and_a_looped_outline_does():
    hosted = saved_scene("host_2views", 1)
    assert S.crossing_free(hosted)
    circle = np.array([0., 0., 0., .02, 0.], complex)                              # modes -2..2: 0.02 e^{it}
    looped = np.array([0., 0., 0., .01, .02], complex)                             # 0.01 e^{it} + 0.02 e^{2it}: an inner loop
    assert S.outlines_free([circle]) and not S.outlines_free([looped])
    assert not S.outlines_free([circle[::-1]])                                     # clockwise
    assert not S.outlines_free([circle, circle+np.array([0, 0, .03, 0, 0])])       # two discs that overlap
    assert S.outlines_free([circle, circle+np.array([0, 0, .05, 0, 0])])


# The held refits

@pytest.mark.parametrize("arm, view, kind", [("host_2views", 7, "centre"), ("lone_2views", 1, "centre"),
                                             ("lone_2views", 1, "walls"), ("host_2views", 1, "walls")])
def test_six_distinct_starts_that_hold_the_quantity(arm, view, kind):
    rival = saved_scene(arm, view)
    held = S.held_wall(rival, kind)
    listed = G.starts(rival, held)
    records = [scene.to_record() for _, scene in listed]
    assert len(listed) >= G.STARTS and all(records.count(record) == 1 for record in records)
    assert listed[0][0] == "rival" and all(G.holds(scene, rival, held) is None for _, scene in listed)


def test_a_moved_centre_or_another_densest_wall_breaks_the_hold():
    from dataclasses import replace
    rival = saved_scene("host_2views", 7)
    held = S.held_wall(rival, "centre")
    dense = rival.regions[next(i for i in rival.interfaces if i.id == held).inside]
    assert "densest wall" in G.holds(replace(rival, materials={**rival.materials, dense: 1.05}), rival, held)
    moved = tuple(replace(i, curve=type(i.curve)(i.curve.coefficients+(1e-5 if i.id == held else 0)*np.eye(len(i.curve.coefficients))[len(i.curve.coefficients)//2]))
                  for i in rival.interfaces)
    assert "moved" in G.holds(replace(rival, interfaces=moved), rival, held)
    bigger = tuple(replace(i, curve=G.scaled(i.curve, 1.25)) if i.id == held else i for i in rival.interfaces)
    assert G.holds(replace(rival, interfaces=bigger), rival, held) is None


def test_a_wall_without_contrast_no_longer_counts():
    from dataclasses import replace
    hosted = saved_scene("host_2views", 1)
    faded = replace(hosted, materials={**hosted.materials, "host-material": 1.005})
    assert G.lost_contrast(hosted) == [] and G.lost_contrast(faded) == ["host-wall"]
    assert G.holds(faded, hosted, None) is not None and G.holds(hosted, hosted, None) is None


# The masking comparison and the report's arithmetic

def test_differences_allow_no_real_change():
    a = dict(x=[1., 2.], name="hosted_tx01", seconds=3.)
    assert K.differences(a, dict(x=[1., 2.*(1+1e-12)], name="hosted_tx01", seconds=9.)) == []
    assert K.differences(a, dict(x=[1., 2.001], name="hosted_tx01", seconds=3.))
    assert K.differences(a, dict(x=[1., 2.], name="lone_tx01", seconds=3.))
    assert K.differences(a, dict(x=[1.], name="hosted_tx01", seconds=3.))


def test_midrank_and_the_middle():
    from experiments.choose_measured_views import report as P
    values = {2: .3, 3: .5, 4: .5, 5: .9, 6: .2, 7: .7}
    assert P.midrank(values, 6) == 1 and P.midrank(values, 3) == 3.5 and P.midrank(values, 5) == 6
    assert P.above_middle(3, 7) and not P.above_middle(4, 7)
    assert P.above_middle(3, 6) and not P.above_middle(3.5, 6)   # 3.5 is exactly the middle of six
    assert P.above_middle(2, 5) and not P.above_middle(3, 5)


def test_the_line_needs_six_of_eight_and_a_strictly_lower_mean():
    from experiments.choose_measured_views import report as P

    def start(index, above, error, mean=.5, how="score"):
        return dict(start=index, complete=True, above_middle=above, image_error=error, same_rows_mean=mean, rank=1., pick=5,
                    farthest=5, how=how, rod_offset_mm=1., farthest_image_error=error)

    good = [start(i, i <= 6, .4) for i in range(1, 9)]
    assert P.line(good)["reading"] == "pass" and P.line(good)["above_middle"] == 6
    assert P.line([start(i, i <= 5, .4) for i in range(1, 9)])["reading"] == "fail"
    assert P.line([start(i, True, .5) for i in range(1, 9)])["reading"] == "fail"           # equal means: not lower
    assert P.line(good[:7]+[dict(start=8, complete=False)])["reading"] == "incomplete"
    assert P.line([start(i, True, .4, how="fallback") for i in range(1, 9)])["picked_by_score"] == 0


def test_the_decision_table():
    from experiments.choose_measured_views import report as P
    line = lambda reading, used=8: dict(reading=reading, picked_by_score=used)
    assert P.decision(dict(information_gain=line("pass"), full=line("fail", 0))).startswith("information gain passes")
    assert "stop the active line" in P.decision(dict(information_gain=line("fail"), full=line("fail", 4)))
    assert "not tested on this target" in P.decision(dict(information_gain=line("fail"), full=line("pass", 3)))
    assert "passes with a rival" in P.decision(dict(information_gain=line("fail"), full=line("pass", 5)))
    assert P.decision(dict(information_gain=line("incomplete"), full=line("fail"))).startswith("incomplete")


def made_up(order):
    """Made-up outcomes and scores for every row set: ``order`` maps a rule to +1 (its score follows the error) or -1."""
    from experiments.choose_measured_views import report as P
    rng = np.random.default_rng(3)
    scored = {item["label"]: dict(valid=True, reason=None, image_error=float(rng.uniform(.2, 1.)), rod_offset_mm=1.,
                                  area_error_strongest=0., area_error_whole=0.)
              for item in T.slots() if item["name"] == "hosted"}
    sets, full = {}, {}
    for members in S.row_sets():
        rival = "lone_tx01" if len(members) == 1 and members[0] <= 5 else None
        candidates = {}
        for view in range(1, 9):
            if view not in members:
                # Every start that holds these rows sees the same scores; the made-up score follows start 1's outcome.
                error = np.mean([scored[T.label("hosted", first, [*members, view])]["image_error"] for first in members])
                candidates[str(view)] = dict(information_gain=order["information_gain"]*error,
                                             raw=order["raw"]*error if rival else None, quick=order["quick"]*error if rival else None)
        sets[U.key(members)] = dict(rows=members, object_1="hosted_tx01", rival=rival, e=.1, candidates=candidates,
                                    differing_within={"1.05": rival is not None, "2.0": True},
                                    states=dict(lone_tx01=dict(crossing_free=True, dispute="centre", ratio=1.02, ratio_fine=1.03, misfit=.102),
                                                hosted_tx01=dict(crossing_free=True, dispute=None, ratio=1., ratio_fine=1., misfit=.1)))
        if rival:
            full[U.search_name(members, rival)] = dict(status="ok", gap={view: order["full"]*row["raw"]/order["raw"]+10 for view, row in candidates.items()},
                                                       single_start_gap={view: 40. for view in candidates})
    paths = {rule: {str(first): U.path(rule, first, sets, full, added=1) for first in range(1, 9)} for rule in U.RULES}
    return P.summarise(paths, sets, full, scored), paths


def test_the_summary_on_made_up_outcomes():
    from experiments.choose_measured_views import report as P
    summary, paths = made_up(dict(information_gain=-1, raw=-1, quick=1, full=1))
    first = summary["first_added_view"]
    gain = first["information_gain"]
    assert gain["reading"] == "pass" and gain["above_middle"] == 8 and gain["mean_rank"] == 1 and gain["picked_by_score"] == 8
    assert first["farthest"]["picked_by_score"] == 0 and first["farthest"]["fallback"] == 0
    assert first["raw"]["picked_by_score"] == 5 and first["raw"]["fallback"] == 3            # a rival from starts 1 to 5 only
    assert first["full"]["picked_by_score"] == 5 and first["full"]["reading"] == "fail"       # its score follows the error
    assert summary["decision"].startswith("information gain passes")
    # With one added view, a random pick is the mean over the seven views.
    assert summary["random_path_mean"][0] == pytest.approx(first["farthest"]["same_rows_mean"])
    assert len(summary["greedy_best_mean"]) == 3 and summary["greedy_best_mean"][0] < summary["random_path_mean"][0]
    assert summary["greedy_best_mean"][0] == pytest.approx(gain["mean_image_error"])         # this made-up gain picks the best view
    steps = summary["rules"]["full"]["steps"][0]
    assert all(steps[first-1]["how"] == ("score" if first <= 5 else "fallback") for first in range(1, 9))
    assert all(row["pick"] == row["farthest"] for row in steps[5:])
    assert [row["complete"] for row in summary["rules"]["full"]["steps"][1]] == [False]*8     # the made-up paths end after one view
    counts = summary["rival_counts"]
    assert counts["by_size"]["1"]["rival_by_the_check"] == 5 and counts["by_size"]["1"]["within"] == {"1.05": 5, "2.0": 8}
    assert counts["along_the_farthest_path"][0]["starts"][0]["nearest_differing"]["name"] == "lone_tx01"
    assert summary["single_over_many_start_gap"]["count"] == 35


def test_both_failing_stops_the_active_line():
    summary, _ = made_up(dict(information_gain=1, raw=1, quick=1, full=1))
    assert summary["first_added_view"]["information_gain"]["reading"] == "fail"
    assert "stop the active line" in summary["decision"]
