"""Check the paired denominators and geometry with synthetic records, no fits."""
import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import family as F
from . import design as D, report


def fake_record(label, shape):
    family = F.FAMILIES[label]
    state, start = D.fixed_shape(shape)
    q = D.initial(start, family)
    size = len(q)
    H = np.diag([1e8]*(size-1)+[1e4])
    cell = dict(truth=state.record(), clean=D.prior.pack(np.zeros((5, 8))), eta=1,
                predictions={k: D.prior.pack(np.zeros((5, 8))) for k in ("fit", "fine")},
                model=shape)
    check = dict(q=q, H=H, minimum=True, family=family, weakest=.2, normal_move_ratio=.3,
                 predicted_drop=0., H_difference=1e-10, J_errors=[0]*size, S=10., S_fine=10.,
                 probes=[dict(axis=0, rise_over_predicted=x) for x in (2.1, 3.)],
                 end_points=[dict(rise_over_predicted=1.)])
    row = dict(minimum=True, candidate=True, trusted=True, status="candidate", local=check, distrust=[])
    return report.scores(label, row, shape, cell, 0)


def test_both_families_on_base_and_stress():
    for label in report.FAMILIES:
        base = fake_record(label, "base")
        assert "rise_fit" in base
        assert base["area"]["z"] == pytest.approx(0.)
        assert base["band"]["worst_error_mm"] < 1.e-8
        assert report.covers(base, "band")
        outside = fake_record(label, "minus4")
        assert "rise_fit" not in outside
        assert not report.covers(outside, "band")
        assert ("rise_fit" in fake_record(label, "plus2")) == (label == "C")


def test_pairs_expose_selection_and_discordant_hits():
    hit = fake_record("C", "base")
    missing = dict(minimum=False, candidate=False, trusted=False)
    miss = fake_record("A", "minus4")
    rows = [dict(A=a, C=c) for a, c in [(miss, hit), (missing, hit), (hit, missing), (missing, missing)]]
    metrics = report.compare(rows, "candidate")
    assert metrics["returns"] == dict(A_only=1, C_only=1, both=1, neither=1)
    assert metrics["coverage"]["band"] == dict(both=0, A_only=1, C_only=2, neither=1)
    assert metrics["shared_hits"]["band"] == dict(both=0, A_only=0, C_only=1, neither=0)
    assert metrics["shared"]["C"]["probe"]["bad_axes"] == {0: 1}
    assert metrics["worst_error_mm"]["n"] == 1
    c = report.summarise([r["C"] for r in rows], "candidate")["metrics"]["band"]
    assert c["per_attempt"]["fraction"] == .5 and c["conditional"]["fraction"] == 1.
    assert report.primary(dict(C_only=5, A_only=0))["p_one_sided"] == 1/32
    assert report.primary(dict(C_only=0, A_only=0))["p_one_sided"] == 1.
    assert report.summarise([missing], "candidate")["metrics"]["band"]["conditional"]["fraction"] is None
