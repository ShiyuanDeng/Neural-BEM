"""Light tests of the learned-hole check on made-up data. No study measurement and no truth is read; one study file gives the acquisition only.

Run: PYTHONPATH=solvers:. python -B -m pytest experiments/verify_learned_holes/test_verify.py -q
"""
import numpy as np

from bem_inverse import make_backend
from bem_inverse.single_view import EXECUTION, rasterize_scene
from experiments.test_seeded_hole import seeded_hole as S
from experiments.test_seeded_hole.test_seeded_hole import ring, solid
from experiments.verify_learned_holes import verify as V


def acquisition():
    case = V.cases("open19")[0]
    fields, _ = V.read("open19", case)
    return fields, S.load(case)["native"]                 # acquisition fields; the measured samples are not used


def data(scene, native):
    context, forward = make_backend("nodal_kress", EXECUTION)
    try:
        return forward(scene, native, contrast=None, resolution=256).prediction.reshape(-1)
    finally:
        context.close()


def test_interpolation_is_exact_inside_the_band_and_good_on_a_made_up_field():
    fields, native = acquisition()
    receivers = fields["receivers_m"]
    angles = np.arctan2(receivers[:, 1], receivers[:, 0])
    rng = np.random.default_rng(0)
    orders = np.arange(-V.BAND, V.BAND+1)
    limited = np.exp(1j*np.outer(angles, orders)) @ (rng.standard_normal(len(orders))+1j*rng.standard_normal(len(orders)))
    assert np.allclose(V.interpolate(limited, receivers), limited, atol=1e-9)
    made_up = data(ring(), native)                          # a made-up ring about one wavelength across
    error = np.linalg.norm(V.interpolate(made_up, receivers)[V.HELD]-made_up[V.HELD])/np.linalg.norm(made_up[V.HELD])
    assert error < .02
    assert np.array_equal(V.interpolate(made_up, receivers)[V.FIT], made_up[V.FIT])


def test_proposal_fills_an_enclosed_hole_at_the_wall_value():
    image = np.ones((64, 64))
    image[20:44, 20:44] = 2.
    image[28:36, 28:36] = 1.1
    holes, filled = V.proposal(image)
    assert len(holes) == 1 and holes[0].sum() == 64 and np.allclose(filled[28:36, 28:36], 2.) and np.array_equal(filled[20:28], image[20:28])
    assert V.proposal(filled)[0] == [] and V.proposal(np.ones((64, 64)))[0] == []


def test_the_check_keeps_a_true_hole_and_refuses_a_false_one():
    from classical_geometry import NativeOperator
    fields, native = acquisition()
    operator = NativeOperator(fields)
    x, y = fields["grid_x_m"], fields["grid_y_m"]
    with_hole = rasterize_scene(ring(), x, y, 1.)           # a map that shows the made-up ring's hole
    for rows in (np.arange(32), V.HELD):
        true_call, kept = V.decide(with_hole, operator, data(ring(), native), rows)
        false_call, changed = V.decide(with_hole, operator, data(solid(2.1), native), rows)
        assert true_call["cavity"] and np.array_equal(kept, with_hole)
        assert not false_call["cavity"] and V.proposal(changed)[0] == []
    no_hole, same = V.decide(rasterize_scene(solid(2.1), x, y, 1.), operator, data(ring(), native), np.arange(32))
    assert not no_hole["cavity"] and no_hole["holes"] == 0
