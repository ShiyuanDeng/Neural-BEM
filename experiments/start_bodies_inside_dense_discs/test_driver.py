"""Activity 42: tests of the birth rules and of the selection rule. No fit.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python -m pytest experiments/start_bodies_inside_dense_discs/test_driver.py -q
"""
import numpy as np
import pytest

from experiments.start_bodies_inside_dense_discs import births as B
from experiments.start_bodies_inside_dense_discs import judge as J
from experiments.start_bodies_inside_dense_discs import rows as R

SC = R.SC
ACQ = SC.acquisition()
K, SOURCE, RECEIVERS, STRENGTH = ACQ["wavenumber_per_m"], ACQ["all_sources_m"][0], ACQ["receivers_m"], ACQ["incident_strength"]


@pytest.mark.parametrize("centre, radius, eps", [((0.3, -0.2), 0.15, 1.3), ((-0.5, 0.4), 0.39, 3.5), ((0.1, 0.6), 0.45, 5.0), ((0.0, 0.0), 0.16, 2.2)])
def test_exact_disc_field_equals_the_generators_series(centre, radius, eps):
    from experiments.predict_separated_rods import cylinder_series as S
    mine = B.disc_field(K, SOURCE, STRENGTH, RECEIVERS, [centre], radius, [eps])[0, 0]
    theirs = STRENGTH*S.scattered_field(np.array([centre]), np.array([radius]), np.array([eps]), K, ACQ["all_sources_m"][[0]], RECEIVERS, order=60).T[:, 0]
    assert np.linalg.norm(mine-theirs) < 1e-12*np.linalg.norm(theirs)


def test_exact_disc_field_tends_to_the_first_born_field_for_a_small_weak_disc():
    from bem_inverse.inclusion_score import point_response
    centre, radius, eps = (0.3, -0.2), 0.01, 1.0005
    mine = B.disc_field(K, SOURCE, STRENGTH, RECEIVERS, [centre], radius, [eps])[0, 0]
    born = point_response(K, SOURCE, STRENGTH, RECEIVERS, np.array([centre]))[:, 0]*(eps-1)*np.pi*radius**2
    assert np.linalg.norm(mine-born) < 5e-3*np.linalg.norm(born)


def test_ladder_is_24_values_across_the_bound_above_the_host():
    values = B.ladder((1.0, 5.0), 1.0)
    assert len(values) == 24 and values[-1] == pytest.approx(5.0) and values[0] > 1.0
    assert np.allclose(np.diff(np.log(values)), np.log(5.0)/24)
    assert np.all(B.ladder((1.0, 5.0), 2.0) > 2.0) and len(B.ladder((1.0, 5.0), 5.0)) == 0


def test_exact_scan_finds_a_discs_own_site_and_material():
    obs, bounds, background, _, _, material_bounds = R.observation("development", "control", "g000")
    train, _ = R.fitting_rows(obs)
    grid, _, radius = R.birth_grid(obs, bounds)
    sites = grid[B.first_sites(grid, bounds, radius)]
    target, material = 700, B.ladder(material_bounds, background)[15]
    from bem_inverse.inclusion_score import _source_and_receivers
    source, receivers = _source_and_receivers(train.acquisition)
    data = B.disc_field(float(obs.wavenumber), source, train.acquisition.strength, receivers, [sites[target]], radius, [material])[0, 0]
    gains, materials = B.exact_scan(train, data, sites, radius, material_bounds, background)
    assert int(np.argmax(gains)) == target and gains[target] == pytest.approx(1.0) and materials[target] == pytest.approx(material)


@pytest.mark.parametrize("rule", B.RULES)
def test_each_rule_proposes_one_body_inside_the_box_with_a_material_inside_the_bound(rule):
    from bem_inverse import single_view as SV
    obs, bounds, background, _, _, material_bounds = R.observation("development", "eps_plus_1.0", "g000")
    train, _ = R.fitting_rows(obs)
    grid, wavelength, radius = R.birth_grid(obs, bounds)
    scene, record = B.propose(rule, None, train, None, grid, bounds, wavelength, radius, background, material_bounds)
    assert scene is not None and len(scene.interfaces) == 1 and record["rule"] == rule
    material = scene.materials[SV._materials(scene)[0]]
    assert material_bounds[0] < material <= material_bounds[1]
    assert record["radius_m"] in [pytest.approx(size*radius) for size in (B.SIZES if rule == "exact_sizes" else (1,))]
    assert SV.endpoint_bounds(scene, bounds_m=bounds, wavelength_m=wavelength, resolution=SV.NODES)["ok"]


def test_the_rule_on_the_replayed_look_ahead_returns_activity_39s_numbers():
    saved = SC.read_json(J.RUN_39/"judge.json")["switches"]["look_ahead"]
    out, _ = J.judge("development")
    mine = out["changes"]["look_ahead"]
    assert mine["all_rows_gain"] == saved["gain"] and mine["mean_image_error"] == saved["mean_image_error"]
    assert mine["one_disc_change"] == saved["guard"]["one_disc_change"] and mine["one_disc_change_by_group"] == saved["guard"]["by_group"]
    assert not mine["points"]["dense_discs"] and mine["points"]["all_rows"] and not mine["passes"]
