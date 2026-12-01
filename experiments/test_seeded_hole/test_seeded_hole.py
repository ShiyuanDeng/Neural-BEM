"""Light tests of the seeded-hole code on made-up scenes. No study row is read and no study fit is run.

Run: PYTHONPATH=solvers:. python -B -m pytest experiments/test_seeded_hole/test_seeded_hole.py -q
"""
import numpy as np

from bem_inverse import FourierCurve, Observation, PointSourceAcquisition, RegionInterface, RegionScene, make_backend
from bem_inverse.single_view import EXECUTION
from experiments.test_seeded_hole import seeded_hole as S

X = np.linspace(-1., 1., 64)
Y = np.linspace(1., -1., 64)
BOX = np.array([[-1., -1.], [1., 1.]])


def solid(host=1.9):
    """A made-up solid: an off-centre, slightly egg-shaped curve."""
    curve = FourierCurve(np.array([0.03, 0.02+0.01j, 0.05-0.04j, 0.48, 0.05j]))        # modes -2..2
    return RegionScene((RegionInterface("outer", curve, "host", "exterior"),), {"exterior": "background", "host": "host"},
                       {"background": 1., "host": host}, exterior="exterior")


def observation(scene, receivers=24, shift=0.):
    """One transmitter at (3, 0) and a ring of receivers at 3 m, 0.4 GHz, with the data of a given scene."""
    angles = 2*np.pi*(np.arange(receivers)+.5+shift)/receivers
    points = 3*np.column_stack((np.cos(angles), np.sin(angles)))
    acquisition = PointSourceAcquisition(np.array([[3., 0.]]), points, paired=False, strength=1., allow_coincident_scattered=True)
    blank = Observation(2*np.pi/.75, acquisition, np.ones((1, receivers), complex), .4e9)
    return Observation(blank.wavenumber, acquisition, predict(scene, blank).reshape(1, -1), blank.frequency_hz)


def predict(scene, given):
    context, forward = make_backend("nodal_kress", EXECUTION)
    try:
        return forward(scene, given, contrast=None, resolution=S.NODES).prediction.reshape(-1)
    finally:
        context.close()


def ring():
    """A made-up ring: the solid with an air hole of 0.22 m, a little off its centre."""
    return S.with_hole(solid(2.1), [0.06, -0.03], .22)


def test_map_is_the_first_order_effect_of_a_small_air_disc():
    scene, given = solid(), observation(ring())
    result = S.sensitivity(scene, given, X, Y)
    assert result["domain"].sum() > 100 and np.isnan(result["values"][~result["domain"]]).all()
    base = result["predicted"]
    observed = given.scattered.reshape(-1)
    allowed = [p for p, centre in enumerate(result["points"]) if S.valid(scene, centre, .02)]   # where the solver takes a 2 cm disc
    assert len(allowed) > 50
    for pixel in (allowed[0], allowed[len(allowed)//2], allowed[-1]):
        centre = result["points"][pixel]
        errors = []
        for radius in (.02, .01):
            area = np.pi*radius**2
            actual = predict(S.with_hole(scene, centre, radius), given)-base
            errors.append(np.linalg.norm(actual-area*result["field_change"][:, pixel])/np.linalg.norm(actual))
            misfit = (np.linalg.norm(base+actual-observed)**2-np.linalg.norm(base-observed)**2)/np.linalg.norm(observed)**2
        slope = result["values"][result["domain"]][pixel]
        assert abs(misfit/area-slope) < .02*np.nanmax(abs(result["values"]))   # the misfit slope, from the 1 cm disc
        assert errors[0] < .05 and errors[1] < errors[0]/2          # first order: within 5% at 2 cm, under half that at 1 cm


def test_map_points_at_a_made_up_hole():
    truth = ring()
    result = S.sensitivity(solid(2.1), observation(truth), X, Y)
    found = S.patch_circle(result["values"], result["domain"], X, Y)
    i, j = found["minimum_pixel"]
    assert found["minimum"] < 0 and np.hypot(X[j]-.06, Y[i]+.03) < .22  # the minimum falls inside the true hole


def test_patch_circle_takes_the_connected_patch_around_the_minimum():
    values = np.zeros((64, 64))
    values[30:33, 30:33] = -1.                   # nine pixels around the minimum
    values[31, 31] = -1.1
    values[10, 10] = -1.05                       # as deep, but not connected
    values[31, 33] = -.5                         # connected, but above 0.85 of the minimum
    domain = np.ones_like(values, bool)
    found = S.patch_circle(values, domain, X, Y)
    assert found["minimum_pixel"] == [31, 31] and found["patch_pixels"] == 9
    assert np.allclose(found["centre_m"], [X[31], Y[31]]) and found["radius_m"] == S.MIN_RADIUS
    domain[:] = False
    assert S.patch_circle(values, domain, X, Y)["centre_m"] is None


def test_place_keeps_the_seed_inside_the_solver_limits():
    scene = solid()
    domain = S.sensitivity(scene, observation(scene), X, Y)["domain"]
    kept = S.place(scene, dict(centre_m=[0., 0.], radius_m=.15), domain, X, Y)
    shrunk = S.place(scene, dict(centre_m=[0., 0.], radius_m=.45), domain, X, Y)
    moved = S.place(scene, dict(centre_m=[.40, 0.], radius_m=.10), domain, X, Y)
    assert (kept["rule"], shrunk["rule"], moved["rule"]) == ("patch_circle", "minimum_radius", "moved_centre")
    assert shrunk["radius_m"] == moved["radius_m"] == S.MIN_RADIUS and moved["centre_m"][0] < .40
    assert all(S.valid(scene, s["centre_m"], s["radius_m"]) for s in (kept, shrunk, moved))
    assert S.place(scene, dict(centre_m=None, radius_m=None), domain, X, Y)["rule"] == "none"


def test_steps_move_one_block_at_a_time(tmp_path):
    truth = ring()
    given = observation(truth)
    scene = S.with_hole(solid(1.8), [0.02, 0.], .12)
    losses, used = [], 0
    for name in S.STEPS:
        before = scene
        scene, record, state = S.step(name, scene, given, BOX, S.MAX_WORK-used, tmp_path/name)
        assert state in ("completed", "budget_stopped") and scene.materials["core"] == S.AIR
        used += record["work_units"]
        coefficients = [np.array_equal(a.curve.coefficients[len(a.curve.coefficients)//2-1:len(a.curve.coefficients)//2+2],
                                       b.curve.coefficients[len(b.curve.coefficients)//2-1:len(b.curve.coefficients)//2+2])
                        for a, b in zip(before.interfaces, scene.interfaces)]
        if name.startswith("host"):
            assert all(coefficients)                                   # curves untouched
            assert record["settings"]["free_interfaces"] == () and record["work_units"] <= S.HOST_WORK
        else:
            assert scene.materials["host"] == before.materials["host"]  # no material moved
            assert [s["stage"] for s in record["stages"]] == [("warmup_real", "full_real")[int(name[-1])-1]]
            assert set(record["stages"][0]["update_modes"].values()) == {int(name[-1])}
        if record["accepted_moves"]:
            losses += [record["loss_start"], record["loss_end"]]
    assert 0 < used <= S.MAX_WORK and len(losses) >= 4 and all(b <= a*(1+1e-9) for a, b in zip(losses, losses[1:]))


def test_one_row_runs_end_to_end_and_feeds_the_pinned_call(tmp_path, monkeypatch):
    import json
    from bem_inverse.single_view import _native_data, _subset
    from experiments.replicate_ring_recovery.cavity_call import make_call
    from experiments.revise_ring_schedule.evaluate import endpoint, held_back
    native = observation(ring(), receivers=32)
    train = _subset(native, *_native_data(native), S.TRAIN)
    start = solid(1.8)                                                  # stands in for a fitted solid
    given = dict(native=native, train=train, box=BOX, x=X, y=Y, solid=start, input_sha256="made-up")
    monkeypatch.setattr(S, "RUN", tmp_path)
    monkeypatch.setattr(S, "load", lambda case: given)
    result = S.sensitivity(start, train, X, Y)
    seed = S.place(start, S.patch_circle(result["values"], result["domain"], X, Y), result["domain"], X, Y)
    (tmp_path/"seeds.json").write_text(json.dumps(dict(rows=dict(made_up=dict(seed=seed)))))
    receipt = S.one("made_up", tmp_path/"cases/made_up")
    assert receipt["status"] in ("completed", "budget_stopped") and receipt["fit_work"]["work_units"] <= S.MAX_WORK
    assert receipt["accepted_moves"] <= 2*S.MOVES and [s["step"] for s in receipt["steps"]] == list(S.STEPS)
    nested = endpoint(tmp_path/"cases/made_up", native, S.NODES)        # the reader the pinned call was built for
    assert nested["usable"] and nested["materials"]["core"] == S.AIR and nested["valid_enclosure"]
    outer = dict(usable=True, reason=None, held_back_relative_residual=held_back(start, native, S.NODES), map="none", map_sha256="none")
    call = make_call(outer, nested)
    assert abs(call["margins"]["core_ceiling"]-.15) < 1e-12 and call["cavity"] and call["selected_topology"] == "outer_plus_nested"
    json.dumps(S.plain(call)), json.dumps(S.plain(nested))               # both go into calls.json
