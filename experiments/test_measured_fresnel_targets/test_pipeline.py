"""Activity 37: checks of the reader, the neutral row file and the scores. No fit, no measured scattered value."""
import numpy as np
import pytest

from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import synthetic as S
from experiments.test_measured_fresnel_targets import truth as T


@pytest.fixture(scope="module")
def nested_table(tmp_path_factory):
    path = tmp_path_factory.mktemp("tables")/"nested.txt"
    S.write_table(path, "nested")
    return path


def test_reader_recovers_the_generating_rule_and_factor(nested_table):
    table = R.FoamTable(nested_table, S.VIEWS, scattered_open=True)
    calibration = R.calibrate(table)
    assert table.check()["passes"]
    assert calibration["chosen"] == S.SCENES["nested"]["rule"]
    assert abs(calibration["factor"]-S.GAIN) < 1e-12


def test_row_is_the_series_field_plus_the_stated_noise(nested_table, tmp_path):
    table = R.FoamTable(nested_table, S.VIEWS, scattered_open=True)
    R.write_row(tmp_path/"row.npz", "nested_tx04", "nested", 4, table, R.calibrate(table))
    row = R.read_row(tmp_path/"row.npz")
    clean = S.clean_field("nested", float(row["wavenumber_per_m"]), row["sources_m"], row["receivers_m"])[0]
    assert np.array_equal(row["relative_angle_deg"], np.arange(60., 301.))
    assert .03 < np.linalg.norm(row["scattered"]-clean)/np.linalg.norm(clean) < .07


def test_a_closed_table_refuses_scattered_values(nested_table):
    table = R.FoamTable(nested_table, S.VIEWS)
    assert np.isfinite(R.factor(table, "labels"))             # the incident column stays readable
    with pytest.raises(R.ScatteredClosed):
        R.row_arrays(table, 1, R.calibrate(table))
    assert table.totals_parsed == 0


def test_truth_images_and_metric_limits():
    counts = {name: (int(np.isclose(T.raster(b), 1.45).sum()), int(np.isclose(T.raster(b), 3.).sum()))
              for name, b in T.PUBLISHED.items()}
    assert counts == dict(FoamDielInt=(750, 130), FoamDielExt=(880, 132), FoamTwinDiel=(750, 262))   # the release's counts
    assert all(T.limits(bodies) for bodies in T.PUBLISHED.values())


def test_supports_follow_the_plan_on_a_published_target():
    truth = T.raster(T.PUBLISHED["FoamDielExt"])
    strongest, whole = T.supports(truth, truth)["strongest"][0], T.supports(truth, truth)["whole"][0]
    assert strongest.sum() == 132 and whole.sum() == 880+132     # the rod alone; every body


def test_registered_reading_finds_a_known_shift():
    bodies = T.PUBLISHED["FoamDielInt"]
    score = T.score(T.raster(bodies, (-.002, .001)), bodies)
    assert score["image_error"] > .2 and score["image_error_registered"] == 0.
    assert np.allclose(score["shift_m"], (-.002, .001))
