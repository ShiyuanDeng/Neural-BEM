"""Exercise denominators and predeclared tests with constructed numbers only."""
import pytest

from . import report as Q


def example(z, rise=1., problem=None):
    value = dict(z=z, error=z*.01, sd=.01)
    metric = dict(ellipsoid=15., rise=rise, valid=rise >= -1e-6)
    band = dict(problem=problem, multiplier=3., maximum=2.5, coarse=1.9, max_sd=.001)
    return dict(area=value, permittivity=value, band=band, fit=metric, fine=metric)


def test_conditional_rate_and_band_failures():
    rows = [example(1.96), example(-1.97, -1., "no projection")]
    result = Q.report_set(rows, True)
    events = result["coverage"][95]
    assert events["area"]["n"] == 2
    assert events["area"]["hit"] == 1
    assert events["fit_ellipsoid"]["hit"] == 2
    assert events["fit_rise"]["hit"] == 1
    assert events["fit_signed_rise"]["hit"] == 2
    assert result["fit"]["worse_than_truth"] == 1
    assert events["band"]["hit"] == 1
    assert events["pointwise_over_curve"]["hit"] == 0
    assert result["band"]["failures"] == {"no projection": 1}
    assert result["area"]["width95"]["median"] == pytest.approx(.0392)
    assert result["area"]["low_misses"] == 1
    assert "fine" not in Q.report_set(rows, False)


def test_no_output_and_no_projection_are_different():
    empty = Q.report_set([], True)
    assert empty["area"] is None
    assert empty["coverage"][95]["area"]["fraction"] is None
    assert empty["coverage"][95]["band"]["wilson"] is None
    assert Q.rate(0, 100)["wilson"][1] == pytest.approx(.0369935, abs=1e-6)
    assert Q.rate(100, 100)["wilson"][0] == pytest.approx(.9630065, abs=1e-6)


def test_holm_monotone_and_stops_after_nonrejection():
    checks = Q.holm([dict(p=v) for v in (.024, .021, .013, .01)])
    assert [r["holm_p"] for r in checks] == pytest.approx([.04, .04, .042, .042])
    checks = Q.holm([dict(p=v) for v in (.001, .03, .031)])
    assert [r["reject"] for r in checks] == [True, False, False]


def test_primary_uses_only_pre_filter_exact_local_results():
    cases = {}
    for i in range(3):
        for layout in ("middle", "many"):
            event = Q.rate(95 if i else 75, 100)
            cases[f"{i}_{layout}_exact"] = dict(local=dict(minimum=dict(coverage={
                95: dict(area=event, permittivity=Q.rate(0, 0))})))
    tests = Q.primary(cases)
    assert len(tests) == 12 and sum(t["reject"] for t in tests) == 2
    assert sum(t["tested"] for t in tests) == 6


def test_all_draw_chance_does_not_ignore_abstention(tmp_path):
    import csv
    rows = [example(1.) for _ in range(8)]
    records = dict(n=10, **{key: Q.report_set(rows, False) for key in Q.SETS})
    table = tmp_path/"rates.csv"
    Q.table({"example": dict(local=records, search=records)}, table)
    with table.open() as stream:
        row = next(r for r in csv.DictReader(stream) if r["level"] == "95" and r["metric"] == "area")
    assert row["missing"] == "2"
    assert row["conditional"] == "1.0"
    assert row["returned_and_hit"] == "0.8"
