"""No forward/inverse solver calls. Fixed design, pairing, scoring, and failure accounting."""
import json

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import family as F
from experiments.tell_missed_from_ambiguous import line_scene as S
from . import design as D, fit, run, score


def cell(i=0, layout="few", model="exact"):
    truth, start = D.shapes(i, model)
    blank = D.pack(np.zeros((5, len(S.LAYOUTS[layout])), complex))
    return dict(index=i, layout=layout, model=model, clean=blank, eta=1., start=start.tolist(),
                truth=truth.record(), predictions=dict(fit=blank, fine=blank))


def record(data, arm="local"):
    q = np.array(data["start"])
    H = np.diag([1e6]*7+[100.])
    return dict(cell="one", draw=2, arm=arm, status="candidate", minimum=True, candidate=True,
                trusted=True, local=dict(q=q.tolist(), H=H.tolist(), H_fine=H.tolist(), S=1., S_fine=1.))


def test_valid_fixed_objects_and_paired_draws():
    assert D.DRAWS == 100
    for i in range(3):
        for layout in D.LAYOUTS:
            a, b = cell(i, layout), cell(i, layout, "omitted")
            assert a["start"] == b["start"]
            assert F.numbers(S.State.from_record(a["truth"]), F.A) == pytest.approx(a["start"])
            with pytest.raises(ValueError):
                F.numbers(S.State.from_record(b["truth"]), F.A)
            new = D.noisy_case(a, 73)
            assert not hasattr(new, "truth")
            assert np.array_equal(new.data, D.noisy_case(b, 73).data)
            assert not np.array_equal(new.data, D.noisy_case(a, 74).data)
    tasks = dict(run.jobs({"one": a}))
    assert len(tasks) == 200
    assert tasks["one", "search", 2][-1] is None
    assert np.allclose(tasks["one", "local", 2][-1], a["start"])
    with pytest.raises(ValueError):
        fit.attempt(("one", "search", new, np.zeros(8)))


def test_projection_of_circles_and_phase():
    q = np.array([0, .12, .03, 0, 0, 0, 0, np.log(10.)])
    base = F.state(q, F.A)
    sd = np.full(512, .001)
    assert score.project(S.State.circle(.12j, .032, 10), base, sd)["maximum"] == pytest.approx(2.)
    distant = S.State.circle(.09+.12j, .03, 10)
    assert score.project(distant, base, sd)["problem"] is not None
    for i in range(3):
        same, _ = D.shapes(i, "exact")
        shifted = S.State(same.coefficients*np.exp(.163j*F.STORED), same.permittivity)
        assert score.project(shifted, same, sd)["maximum"] < 1e-9


def test_scores_keep_wrong_model_separate_and_check_pair():
    data = cell()
    r = record(data)
    found = score.score(data, r)
    assert found["fit"]["ellipsoid"] < 1e-15
    assert found["fit"]["rise"] == pytest.approx(np.linalg.norm(D.noisy_case(data, 2).data)**2-1)
    assert found["area"]["z"] == pytest.approx(0.)
    assert found["band"]["maximum"] < 1e-9
    wrong = score.score(cell(model="omitted"), r)
    assert "fit" not in wrong and "fine" not in wrong
    assert wrong["area"]["error"] < 0
    assert "area" not in score.score(data, dict(r, minimum=False))
    other = record(data, "search")
    assert score.pair(r, other)["same"]
    other["local"]["q"][0] += .001
    assert score.pair(r, other)["distance"] == pytest.approx(1.)
    assert not score.pair(r, other)["same"]
    assert score.pair(r, dict(other, minimum=False)) is None
    json.dumps(run.plain(found), allow_nan=False)


def test_timeout_is_missing_not_a_success(monkeypatch):
    def stop(case, row):
        row["stage"] = "example"
        raise fit.CpuLimit()
    monkeypatch.setattr(fit, "search", stop)
    row = fit.attempt(("one", "search", D.noisy_case(cell(), 0), None))
    assert row["status"] == "timeout" and row["stage"] == "example"
    assert not row["minimum"] and not row["work_complete"]
    assert not row["trusted"] and not row["candidate"]


def test_above_limit_is_checked_before_filtering(monkeypatch):
    data = cell()
    q = np.array(data["start"])
    work = dict(fit.R.NO_WORK)
    end = dict(q=q.tolist(), S=90., predicted_drop=0., weakest=.1, work=work)
    monkeypatch.setattr(fit.R, "minimise", lambda *a: end)
    monkeypatch.setattr(fit.R, "evaluate", lambda *a, **k: fit.R.Point(None, S=90.))
    monkeypatch.setattr(fit.local, "local_check",
                        lambda *a: dict(minimum=True, work=work, work_fine=work))
    monkeypatch.setattr(fit.pools, "distrust", lambda c: [])
    row = fit.attempt(("one", "local", D.noisy_case(data, 0), q))
    assert row["minimum"] and not row["candidate"] and not row["trusted"]
    assert row["status"] == "minimum above limit"
