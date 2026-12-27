"""Tests with fabricated observations and no physical solves."""
from collections import Counter

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import family as F
from . import design as D, fit, run


def test_schedule_limits_and_no_legacy_refit():
    keys = list(D.settings())
    assert len(keys) == len(set(keys)) == 800
    assert Counter(p for key in keys for p in D.phases(*key[:2])) == {"A": 400, "C": 800, "default": 100}
    assert all(D.phases(name, "local") == ("C",) for name in D.REUSED)


def test_families_share_start_and_have_expected_omissions():
    for name in D.FRESH:
        truth, q = D.fixed_shape(name)
        wide = D.initial(q, F.C)
        assert len(wide) == 10
        assert np.array_equal(F.state(wide, F.C).coefficients, F.state(q, F.A).coefficients)
        assert np.array_equal(wide[7:9], [0, 0])
        assert np.allclose(wide[-1], q[-1])
        diff = truth.coefficients - np.pad(F.state(q, F.A).coefficients, 1)
        if name == "base":
            assert not diff.any()
        else:
            i, fraction = (6, .10) if name == "plus2" else (0, .08)
            assert np.count_nonzero(diff) == 1
            assert abs(diff[i])/q[2] == pytest.approx(fraction)


def test_fresh_noise_is_paired_without_passing_truth():
    def noise(model, scale, draw):
        clean = np.ones((5, 8), complex)*(scale+1j)
        case = D.observations(model, dict(model=model, eta=scale, clean=D.prior.pack(clean)), draw)
        assert not hasattr(case, "truth")
        return (case.data-clean)/scale
    assert np.allclose(noise("base", 1, 17), noise("plus2", 2, 17))
    assert not np.allclose(noise("base", 1, 17), noise("minus4", 1, 18))


def test_default_cost_is_paid_by_each_arm(monkeypatch):
    def stub(function, case, budget, family, q):
        assert function is fit.refit
        return budget, q
    monkeypatch.setattr(fit, "timed", stub)
    common = dict(cpu=24., status="projected", projected_A=[1, 2, 3])
    for arm in ("A", "C"):
        assert fit.phase(arm, None, None, common) == (96., [1, 2, 3])
        assert not fit.phase(arm, None, None, dict(status="timeout"))["candidate"]
        with pytest.raises(ValueError):
            fit.phase(arm, None, [1, 2, 3], common)
    with pytest.raises(ValueError):
        fit.phase("default", None, [1], None)


def test_weak_data_fit_gets_local_check_before_selection(monkeypatch):
    work = dict(fit.R.NO_WORK, factorisations=1)
    end = dict(work=work, work_fine=work, outcome=fit.R.FAILS_CHECK, q=[])
    monkeypatch.setattr(fit.R, "refit", lambda *a: end)
    monkeypatch.setattr(fit.local, "local_check",
                        lambda *a: dict(work=work, work_fine=work, minimum=True))
    monkeypatch.setattr(fit.pools, "distrust", lambda x: [])
    row = fit.phase("C", None, D.fixed_shape("base")[1], None)
    assert row["minimum"] and not row["candidate"] and not row["trusted"]
    assert row["work"]["factorisations"] == 4


def test_no_second_attempt_after_interruption(tmp_path, monkeypatch):
    monkeypatch.setattr(D, "OUT", tmp_path)
    key = ("plus2", "search", 4)
    calls = []

    def execute(name, case, q, common):
        calls.append(name)
        if name == "A":
            raise RuntimeError("stopped")
        return fit.empty("example")

    monkeypatch.setattr(fit, "phase", execute)
    with pytest.raises(RuntimeError, match="stopped"):
        run.attempt((key, None, None))
    status = run.attempt((key, None, None))
    assert run.attempt((key, None, None)) == status
    assert status["A"] == "interrupted"
    assert calls == ["default", "A", "C"]


def test_timeout_cannot_produce_a_return():
    def interrupted(case, row):
        row.update(minimum=True, candidate=True, trusted=True)
        raise fit.prior_fit.CpuLimit()
    row = fit.timed(interrupted, None, 7.)
    assert row["status"] == "timeout" and not row["work_complete"]
    assert not (row["minimum"] or row["candidate"] or row["trusted"])


def test_search_dispatch_uses_only_the_finished_common_projection(tmp_path, monkeypatch):
    monkeypatch.setattr(D, "OUT", tmp_path)
    start = D.fixed_shape("base")[1]
    seen = []

    def stub_search(case, record):
        seen.append("default")
        return start

    def stub_refit(case, record, name, q):
        assert np.array_equal(q, start)
        seen.append(name)
        record.update(status="checked")

    monkeypatch.setattr(fit.prior_fit, "search", stub_search)
    monkeypatch.setattr(fit, "refit", stub_refit)
    task = (("plus2", "search", 1), object(), None)
    assert run.attempt(task) == {"default": "projected", "A": "checked", "C": "checked"}
    run.attempt(task)
    assert seen == ["default", "A", "C"]


def test_prior_interrupted_default_stays_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(D, "OUT", tmp_path)
    key = ("plus2", "search", 0)
    path = run.result_path(key)
    path.parent.mkdir(parents=True)
    run.store(path, dict(key=key, records={"default": fit.empty("interrupted")}))
    monkeypatch.setattr(fit, "timed", lambda *args: pytest.fail("No retry"))
    assert run.attempt((key, None, None)) == {
        "default": "interrupted", "A": "default interrupted", "C": "default interrupted"}
