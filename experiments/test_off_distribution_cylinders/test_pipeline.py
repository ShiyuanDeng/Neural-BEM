"""Activity 38: tests of the scene generator, the files, the scores, the reading rules and the runners.

The scenes drawn here use seed 7: neither the test seed nor the throwaway seed.
    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python -m pytest experiments/test_off_distribution_cylinders/test_pipeline.py -q
"""
import subprocess
import sys

import numpy as np
import pytest

from experiments.test_off_distribution_cylinders import report as RP
from experiments.test_off_distribution_cylinders import scenes as SC
from experiments.test_off_distribution_cylinders.score import APRIL_CEILING, score_map

HERE = "experiments/test_off_distribution_cylinders"
ACQ, RANGES = SC.acquisition(), SC.control_ranges()
ONE = dict(geometry=-1, centres_m=[[0.3, -0.2]], radii_m=[0.25], relative_permittivity=[1.3])


def test_geometries_are_fixed_by_the_seed_separated_and_inside_the_extent():
    first, again = (SC.geometries(7, 2, RANGES, ACQ["pixel_m"]) for _ in range(2))
    assert first == again and [s["discs"] for s in first] == [1, 1, 2, 2, 3, 3]
    for scene in first:
        centres, radii = np.array(scene["centres_m"]), np.array(scene["radii_m"])
        assert np.all((radii >= RANGES["radius_m"][0]) & (radii <= RANGES["radius_m"][1]))
        assert np.all(np.abs(centres)+radii[:, None] <= RANGES["extent_m"]+1e-12)
        assert np.all((np.array(scene["relative_permittivity"]) >= 1.001) & (np.array(scene["relative_permittivity"]) <= 1.5))
        for p in range(len(radii)):
            for q in range(p):
                assert np.hypot(*(centres[p]-centres[q]))-radii[p]-radii[q] >= 2*ACQ["pixel_m"]
    assert SC.geometries(8, 2, RANGES, ACQ["pixel_m"]) != first


@pytest.mark.parametrize("shift", [0.0, 2.0])
def test_series_row_matches_the_pixel_solver_in_the_stated_convention_only(shift):
    from experiments.single_view_development_baselines.classical_geometry import NativeOperator
    block, info = SC.clean_block(ONE, shift, ACQ)
    assert block.shape == (32, 16) and info["field_change"] < SC.FIELD_CHANGE and max(info["interface_jump"].values()) < SC.INTERFACE_JUMP
    pixel = NativeOperator(SC.native_fields(ACQ)).predict(SC.truth_map(ONE, shift, ACQ)-1.)[1][:, 0]
    series = block[:, 0]

    def relative(a):
        return np.linalg.norm(a-pixel)/np.linalg.norm(pixel)
    assert relative(series) < 0.10 < 1.0 < min(relative(series.conj()), relative(series[(-np.arange(32)) % 32]))


@pytest.mark.parametrize("name", ["two_large", "small_and_large", "three_large", "three_small"])
@pytest.mark.parametrize("permittivity", [1.5, 3.5])
def test_series_converges_on_the_worst_cases_below_the_double_range(name, permittivity):
    """The review's cases: the largest and smallest discs two pixels apart, alone and in a cluster of three."""
    from experiments.test_off_distribution_cylinders.check_worst_cases import cases
    centres, radii = cases(ACQ["pixel_m"])[name]
    scene = dict(geometry=name, centres_m=centres, radii_m=radii, relative_permittivity=[permittivity]*len(radii))
    block, info = SC.clean_block(scene, 0.0, ACQ)
    assert np.isfinite(block).all() and info["order"] < info["finite_order"] <= 111
    assert info["field_change"] < SC.FIELD_CHANGE and max(info["interface_jump"].values()) < SC.INTERFACE_JUMP


def test_double_range_limit_is_the_order_where_the_moved_waves_overflow():
    from experiments.predict_separated_rods import cylinder_series as S
    from experiments.test_off_distribution_cylinders.check_worst_cases import cases
    centres, radii = cases(ACQ["pixel_m"])["three_small"]
    limit = SC.finite_order(ACQ["wavenumber_per_m"], centres, radii)
    assert limit == 93

    def field(order):
        with np.errstate(all="ignore"):
            return S.scattered_field(centres, radii, [1.5]*3, ACQ["wavenumber_per_m"], ACQ["all_sources_m"], ACQ["receivers_m"], order=order)
    assert np.isfinite(field(limit)).all() and not np.isfinite(field(limit+10)).all()


def test_one_step_limit_serves_every_pixel_solve_and_passes_the_worst_cases():
    """Three 0.39 m discs at the wide bound's top need more steps than the release code allows; the review's cases need fewer."""
    from experiments.single_view_development_baselines.classical_geometry import NativeOperator
    from experiments.test_off_distribution_cylinders.check_worst_cases import cases
    solver = SC.pixel_solver(ACQ)
    centres, radii = cases(ACQ["pixel_m"])["two_large"]
    solver.predict(SC.truth_map(dict(centres_m=centres, radii_m=radii, relative_permittivity=[3.5, 3.5]), 0.0, ACQ)-1.)
    solver.predict(SC.truth_map(dict(centres_m=[[0.2, -0.1]], radii_m=[0.39], relative_permittivity=[5.0]), 0.0, ACQ)-1.)   # contrast 4.0
    assert max(solver.iterations) < 400
    centres, radii = cases(ACQ["pixel_m"])["three_large"]
    hard = SC.truth_map(dict(centres_m=centres, radii_m=radii, relative_permittivity=[5.0]*3), 0.0, ACQ)-1.
    with pytest.raises(RuntimeError):
        NativeOperator(SC.native_fields(ACQ)).predict(hard)
    total, _ = solver.predict(hard)
    assert np.isfinite(total).all() and 400 < solver.iterations[-1] < SC.GMRES["restart"]*SC.GMRES["maxiter"]
    with pytest.raises(RuntimeError, match="Forward GMRES failed"):
        solver.predict(np.full((64, 64), 4.0))                 # the whole grid at BIM's limit never converges: a numerical failure


def test_truth_map_puts_each_disc_on_its_nodes():
    truth = SC.truth_map(ONE, 0.5, ACQ)
    x, y = np.meshgrid(ACQ["grid_x_m"], ACQ["grid_y_m"])
    inside = (x-0.3)**2+(y+0.2)**2 < 0.25**2
    assert np.all(truth[inside] == 1.8) and np.all(truth[~inside] == 1.0)
    assert abs(inside.sum()*ACQ["pixel_m"]**2-np.pi*0.25**2) < 0.05*np.pi*0.25**2


def test_noise_follows_the_release_definition_and_one_draw_serves_every_level():
    block, _ = SC.clean_block(ONE, 0.0, ACQ)
    draw = SC.noise_draw(7, 3)
    assert np.array_equal(draw, SC.noise_draw(7, 3)) and not np.array_equal(draw, SC.noise_draw(7, 4))
    low, added_low, std_low = SC.noisy_row(block, draw, 0.05)
    high, added_high, std_high = SC.noisy_row(block, draw, 0.30)
    assert np.isclose(std_low, 0.05*np.sqrt(np.mean(np.abs(block)**2))/np.sqrt(2))
    assert np.allclose(added_high, 6*added_low) and np.allclose(low-added_low, block[:, 0])


def test_noise_is_the_activity_06_rule_exactly():
    """Same block, same seed list: the row equals neutral_inputs.noisy, with its root-two split and column 0."""
    import neutral_inputs as N
    block, _ = SC.clean_block(ONE, 0.0, ACQ)
    theirs, record = N.noisy(block, 5, 0.05)
    draw = np.random.default_rng([N.NOISE_SEED, 5]).standard_normal((2, 32, 16))
    mine, _, std = SC.noisy_row(block, draw, 0.05)
    assert np.array_equal(mine, theirs) and std == record["per_component_std"]
    assert np.isclose(std*np.sqrt(2), 0.05*np.sqrt(np.mean(np.abs(block)**2)))
    assert np.array_equal(SC.noise_draw(7, 3), np.random.default_rng([7, SC.ACTIVITY, 3, 1]).standard_normal((2, 32, 16)))


def test_every_entry_but_the_field_is_byte_identical_to_an_activity_06_export(tmp_path):
    exported = SC.ROOT/"results/multiple_interfaces/2026-12-01_reconstruct_single_view/inputs/development/c0002.npz"
    if not exported.exists():
        pytest.skip("the activity 06 development export is not on this machine")
    path = tmp_path/"g900.npz"
    SC.write_observation(path, "g900", np.zeros(32, complex), ACQ, SC.LOCKED, dict(kind="none", level=0.0))
    ours_differ = {"case_id", "dataset", "release_sha256", "scattered", "noise"}
    with np.load(path, allow_pickle=False) as mine, np.load(exported, allow_pickle=False) as theirs:
        assert set(mine.files) == set(theirs.files) == SC.KEYS
        for key in SC.KEYS-ours_differ:              # grid, receivers, source, strength, frequency, wavenumber, conventions, range
            assert mine[key].dtype == theirs[key].dtype and mine[key].shape == theirs[key].shape, key
            assert mine[key].tobytes() == theirs[key].tobytes(), key
        assert mine["scattered"].dtype == theirs["scattered"].dtype and mine["scattered"].shape == theirs["scattered"].shape


def test_throwaway_files_are_group_neutral_and_rebuilt_from_the_seed():
    folder = SC.RUN/"throwaway/inputs"
    if not folder.exists():
        pytest.skip("no throwaway run on this machine")
    scenes = SC.geometries(SC.THROWAWAY_SEED, SC.THROWAWAY_PER_COUNT, RANGES, ACQ["pixel_m"])
    for scene in scenes:
        sid, draw = SC.scene_id(scene["geometry"]), SC.noise_draw(SC.THROWAWAY_SEED, scene["geometry"])
        for group, (shift, level) in SC.GROUPS.items():
            obs = SC.read_observation(folder/group/f"{sid}.npz")
            assert obs["case"] == sid and obs["dataset"].item() == SC.DATASET and group not in obs["dataset"].item()
            assert tuple(obs["dataset_relative_permittivity_range"]) == SC.WIDE
            row, _, _ = SC.noisy_row(SC.clean_block(scene, shift, ACQ)[0], draw, level)
            assert np.array_equal(obs["scattered"], row)
    locked = SC.read_observation(folder/"control_locked/g000.npz")
    assert tuple(locked["dataset_relative_permittivity_range"]) == SC.LOCKED
    assert np.array_equal(locked["scattered"], SC.read_observation(folder/"control/g000.npz")["scattered"])


def test_observation_file_is_read_by_the_fit_and_by_the_replay(tmp_path):
    from experiments.reconstruct_single_view import prior_correction as PC
    from experiments.reconstruct_single_view.run import RANGE_FIELD, read_observation
    block, _ = SC.clean_block(ONE, 0.0, ACQ)
    path = tmp_path/"g900.npz"
    SC.write_observation(path, "g900", block[:, 0], ACQ, SC.WIDE, dict(kind="none", level=0.0))
    with np.load(path, allow_pickle=False) as archive:
        case, observation, bounds, background, x, y = read_observation(archive)
        assert tuple(archive[RANGE_FIELD]) == SC.WIDE and "truth" not in " ".join(archive.files)
        assert archive["dataset"].item() == SC.DATASET          # no group name in the file
    assert case == "g900" and background == 1.0 and x.shape == (64, 64)
    obs = SC.read_observation(path)
    replay = PC.NativeTX0(obs).replay(SC.truth_map(ONE, 0.0, ACQ))
    assert replay.errors["all"] < 0.10


def test_scores_meet_their_limits():
    truth = SC.truth_map(ONE, 0.7, ACQ)                         # one disc at 2.0
    same, empty = score_map(truth, truth), score_map(np.ones_like(truth), truth)
    assert same["image_error"] == 0 and same["area_error"] == 0 and same["absolute_error_norm"] == 0
    assert np.isclose(empty["image_error"], 1) and empty["area_error"] == 1
    assert np.isclose(empty["absolute_error_norm"], empty["truth_contrast_norm"])
    assert np.isclose(score_map(np.minimum(truth, APRIL_CEILING), truth)["image_error"], 0.4)


def rows_of(errors, failing=None):
    """Scored rows for 12 scenes: errors[group][method] is a constant image error, or an array over the scenes.

    `failing` maps a group to the methods that failed numerically on its first four scenes."""
    failing = failing or {}
    rows = []
    for group in SC.GROUPS:
        for i in range(12):
            for method in RP.METHODS:
                e = float(np.broadcast_to(errors[group][method], 12)[i])
                for variant in (("main", "locked", "twin") if group == "control" else ("main",)):
                    rows.append(dict(group=group, variant=variant, scene=f"g{i:03d}", discs=1+i//4, method=method, failed=False,
                                     numerical_failure=method in failing.get(group, ()) and i < 4, image_error=e, area_error=e,
                                     area_error_every_cylinder=e, absolute_error_norm=10*e, truth_contrast_norm=10.,
                                     smallest_gap_m=np.nan if i < 4 else .07 if i < 6 else .2, weakest_drawn_permittivity=1.02 if i == 0 else 1.3))
            for method, e in (("empty", 1.), ("april_ceiling", .3)):
                rows.append(dict(group=group, variant="reference", scene=f"g{i:03d}", discs=1+i//4, method=method, failed=False,
                                 numerical_failure=False, image_error=e, area_error=e, area_error_every_cylinder=e, absolute_error_norm=10*e,
                                 truth_contrast_norm=10., smallest_gap_m=np.nan, weakest_drawn_permittivity=1.3))
    return rows


def test_reading_rules():
    wobble = np.linspace(-.02, .02, 12)
    base = dict(fit=.2+wobble, selector=.18+wobble, april=.35-wobble, october=.4+wobble/2, bim=.75+0*wobble)
    errors = {group: dict(base) for group in SC.GROUPS}
    errors["eps_plus_0.5"] = dict(base, fit=.25+wobble, april=.6-wobble)                     # ours leads and keeps; April loses
    errors["eps_plus_1.0"] = dict(base, fit=.45+wobble, selector=.45+wobble, april=.7-wobble, october=.6+wobble)   # ours leads but its own error rises
    errors["eps_plus_2.0"] = dict(base, fit=.8+wobble, selector=.8+wobble, april=.95-wobble, october=.9+wobble)   # ahead, yet no recovery
    errors["noise_30"] = dict(base, fit=.45+wobble, april=.44-wobble)                          # behind April
    out = RP.reading(rows_of(errors), True)
    v, change = out["verdicts"], out["change_from_control"]
    assert v["control"]["fit"]["verdict"] == "advantage"
    assert (v["eps_plus_0.5"]["fit"]["verdict"], v["eps_plus_0.5"]["fit"]["keeps"]) == ("advantage", "keeps")
    assert v["eps_plus_0.5"]["fit"]["wording"] == "Off the training distribution, ours leads and keeps its error"
    assert change["eps_plus_0.5"]["april"]["verdict"] == "loses"
    assert (v["eps_plus_1.0"]["fit"]["verdict"], v["eps_plus_1.0"]["fit"]["keeps"]) == ("advantage", "loses")
    assert v["eps_plus_1.0"]["fit"]["wording"] == "Ours leads there, but its own error rises"
    assert v["eps_plus_2.0"]["fit"]["verdict"] == "does not recover" and v["eps_plus_2.0"]["selector"]["verdict"] == "does not recover"
    assert v["noise_30"]["fit"]["verdict"] == "no advantage shown" and v["noise_30"]["selector"]["verdict"] == "advantage"
    assert np.isclose(change["eps_plus_1.0"]["fit"]["absolute_error_norm"]["mean"], 2.5)
    assert out["selector_adds_to_fit"]["control"]["adds"]
    failed_format = RP.reading(rows_of(errors), False)["verdicts"]
    assert failed_format["eps_plus_0.5"]["fit"]["verdict"] == "no advantage shown"
    # the noise group is worded against the weights that were run, and both of ours stand in one summary line
    assert v["noise_30"]["selector"]["wording"].startswith("At 30% noise, ours leads the 5%-trained weights")
    assert v["noise_30"]["selector"]["wording"].endswith("(against the 5%-trained weights; the release's 30%-trained weights were not run)")
    assert "Off the training distribution" not in out["summary_lines"]["noise_30"]
    assert all(line.startswith("boundary fit: ") and "; selector: " in line for line in out["summary_lines"].values())
    # the 0.5 floor holds in the control too
    high = dict(errors, control=dict(base, fit=.55+wobble, selector=.55+wobble, april=.7-wobble, october=.8+wobble))
    assert RP.reading(rows_of(high), True)["verdicts"]["control"]["fit"]["verdict"] == "does not recover"
    # report items beside the rules
    assert np.isclose(v["eps_plus_1.0"]["fit"]["clamp_line_minus_ours"]["mean"], .3-.45)
    assert out["report_items"]["close_pairs"]["geometries"] == 2 and out["report_items"]["close_pairs"]["of_several_discs"] == 8
    assert out["report_items"]["weak_discs"]["geometries"] == 1


def test_a_lead_over_a_comparator_that_failed_numerically_is_not_an_advantage():
    wobble = np.linspace(-.02, .02, 12)
    base = dict(fit=.2+wobble, selector=.18+wobble, april=.35-wobble, october=.4+wobble/2, bim=.75+0*wobble)
    errors = {group: dict(base) for group in SC.GROUPS}
    out = RP.reading(rows_of(errors, failing={"eps_plus_2.0": ("bim",)}), True)["verdicts"]     # BIM fails on 4 rows there: more than 3
    assert out["eps_plus_1.0"]["fit"]["verdict"] == "advantage"
    assert out["eps_plus_2.0"]["fit"]["verdict"] == "no advantage shown"
    assert out["eps_plus_2.0"]["fit"]["against"]["bim"] == dict(numerical_failures=4, reading="the comparator failed numerically")
    assert "BIM, 10 updates failed numerically on 4 rows" in out["eps_plus_2.0"]["fit"]["wording"]


def test_main_run_waits_for_the_committed_freeze():
    if (SC.RUN/"freeze.json").exists():
        pytest.skip("the freeze exists")
    with pytest.raises(SystemExit):
        SC.require_freeze(SC.RUN)
    assert SC.require_freeze(SC.RUN/"throwaway") is None


@pytest.mark.parametrize("command", [["run_networks.py", "--release", "april"], ["run_networks.py", "--release", "october"],
                                     ["run_bim.py"], ["run_selector.py"]])
def test_runners_reproduce_the_saved_activity_12_maps(command):
    """With the release's range and rows, each runner returns the saved map exactly (each in its own python)."""
    done = subprocess.run([sys.executable, f"{HERE}/{command[0]}", *command[1:], "--reproduce"], cwd=SC.ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout[-600:]+done.stderr[-600:]
    assert "reproduced exactly" in done.stdout
