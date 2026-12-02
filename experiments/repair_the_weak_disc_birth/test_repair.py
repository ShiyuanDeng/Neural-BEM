"""Activity 43: tests of the repaired birth. No fit.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python -m pytest experiments/repair_the_weak_disc_birth/test_repair.py -q
"""
import csv

import numpy as np

from experiments.repair_the_weak_disc_birth import repair as P
from experiments.start_bodies_inside_dense_discs import rows as R


def proposals(which, group, sid):
    obs, bounds, background, _, _, material_bounds = R.observation(which, group, sid)
    train, _ = R.fitting_rows(obs)
    grid, wavelength, radius = R.birth_grid(obs, bounds)
    args = (None, train, None, grid, bounds, wavelength, radius, background, material_bounds)
    return {rule: P.propose(rule, *args) for rule in ("exact_sizes", "bounded_disc", P.RULE)}


def same(first, second):
    return all(first[1][key] == second[1][key] for key in ("center_m", "radius_m", "feasible_material_jump"))


def test_the_hole_and_its_repair_on_the_weak_disc_of_activity_40():
    found = proposals("check", "control", "g015")
    centre, radius, material = R.discs("check", "control", "g015")[0]
    assert material < 1.01 and found["exact_sizes"][0] is None and found["exact_sizes"][1]["reason"] == "no_observable_inclusion"
    scene, record = found[P.RULE]
    assert scene is not None and len(scene.interfaces) == 1 and record["took"] == "bounded_disc" and record["share_exact_sizes"] == 0.
    assert np.hypot(*(np.array(record["center_m"])-centre)) < radius           # born inside the true disc
    assert 1.0 < 1.0+record["feasible_material_jump"] < 1.069                  # below the exact scan's first material


def test_a_dense_row_keeps_the_exact_scans_proposal():
    for group in R.DENSE:
        found = proposals("development", group, "g000")
        assert found[P.RULE][1]["took"] == "exact_sizes" and same(found[P.RULE], found["exact_sizes"])
        assert found[P.RULE][1]["share_exact_sizes"] > found[P.RULE][1]["share_bounded_disc"]


def test_a_row_where_the_first_born_disc_explains_more_takes_it():
    with (P.RUN_42/"birth/development/per_row.csv").open() as handle:
        row = next(r for r in csv.DictReader(handle) if float(r["bounded_disc_gain"]) > float(r["exact_sizes_gain"]))
    found = proposals("development", row["group"], row["scene"])
    assert found[P.RULE][1]["took"] == "bounded_disc" and same(found[P.RULE], found["bounded_disc"])
