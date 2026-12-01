"""Light tests of the air-core fit on a made-up ring. No study row is read and no study fit is run.

Run: PYTHONPATH=solvers:. python -B -m pytest experiments/test_air_core_fit/test_air_core_fit.py -q
"""
import json

import numpy as np

from experiments.test_air_core_fit import air_core_fit as A
from experiments.test_seeded_hole import seeded_hole as S
from experiments.test_seeded_hole.test_seeded_hole import BOX, X, Y, observation, ring, solid


def test_start_is_the_activity_19_circles_with_an_air_core():
    scene = A.start(BOX)
    radii = [abs(i.curve.coefficients[i.curve.band+1]) for i in scene.interfaces]
    centres = [i.curve.coefficients[i.curve.band] for i in scene.interfaces]
    assert [(i.id, i.inside, i.outside) for i in scene.interfaces] == [("outer", "host", "exterior"), ("inner", "core", "host")]
    assert radii == [.5, .25] and centres == [0j, 0j]
    assert dict(scene.materials) == {"background": 1., "host": 1.75, "core": 1.}


def test_one_row_runs_end_to_end_and_feeds_the_pinned_call(tmp_path, monkeypatch):
    from bem_inverse.single_view import _native_data, _subset
    from experiments.replicate_ring_recovery.cavity_call import make_call
    from experiments.revise_ring_schedule.evaluate import endpoint, held_back
    native = observation(ring(), receivers=32)
    given = dict(native=native, train=_subset(native, *_native_data(native), S.TRAIN), box=BOX, x=X, y=Y, solid=solid(1.8), input_sha256="made-up")
    monkeypatch.setattr(A, "RUN", tmp_path)
    monkeypatch.setattr(S, "load", lambda case: given)
    receipt = A.one("made_up", tmp_path/"cases/made_up")
    assert receipt["status"] in ("completed", "budget_stopped") and receipt["fit_work"]["work_units"] <= S.MAX_WORK
    assert [s["step"] for s in receipt["steps"]] == list(S.STEPS) and receipt["accepted_moves"] <= 2*S.MOVES
    for record in receipt["steps"]:
        before, after = record["start"]["materials"], record["scene"]["materials"]
        assert after["core"] == S.AIR and (record["step"].startswith("host") or after["host"] == before["host"])
    nested = endpoint(tmp_path/"cases/made_up", native, S.NODES)
    outer = dict(usable=True, reason=None, held_back_relative_residual=held_back(given["solid"], native, S.NODES), map="none", map_sha256="none")
    call = make_call(outer, nested)
    assert nested["usable"] and abs(call["margins"]["core_ceiling"]-.15) < 1e-12 and call["cavity"]
    json.dumps(S.plain(call)), json.dumps(S.plain(nested))
