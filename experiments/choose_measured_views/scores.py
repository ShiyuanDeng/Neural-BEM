"""E1 of choose_measurements_actively: the states a rule may compare, the rival, and the cheap scores.

For a set S of rows in use (one, two or three measured views of FoamDielInt):

- the pool: end states fitted to exactly the rows of S (hosted and lone starts from every view of S);
  for one row also the saved warm-up and activity 37's saved single-view scene of that view;
- each state's misfit on the rows of S at 64 and at 128 nodes, after a crossing check at 512 points;
- the data check (a relative tie: within 1.05 times the best valid misfit at both node counts),
  object 1 (lowest misfit among the states that pass) and the rival (the lowest that passes and differs);
- for every candidate view a not in S: the raw gap R(a), the quick refitted gap S(a) and the
  information gain, in the plan's units.

What is held (the plan, after the review): if the rival's densest centre is more than a tenth of the
wavelength from object 1's, its densest wall is held at band 0 (place kept, size free: an
approximation to holding the centre alone, which can overstate a gap). If only the number of walls
differs, nothing is held: the fixed topology keeps the count.

Truth-free, and blind to unmeasured rows: every row is read through ``read_row``; for a view that
is not in use only its antennas are kept. ``MASK`` replaces the scattered values of every such view
by random numbers at that one reader; the masking test reruns everything so and compares.
No fit runs here.
Plan: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.scores --run-date 2026-12-23 --workers 8
    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.scores --run-date 2026-12-23 --workers 8 --masked
"""
import argparse
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread, run_tasks

one_thread()

import numpy as np  # noqa: E402

from experiments.choose_measured_views import tree as T  # noqa: E402
from experiments.join_measured_views import candidates as C  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402

NODES, FINE, POINTS = 64, 128, 512                     # fit nodes; twice the nodes; points of the crossing check
CHECK = 1.05                                           # activity 04's relative tie, used as the data check
FACTORS = (1.05, 1.25, 1.5, 2.0)                       # for the fit-free table of differing states; no pick uses it
WAVELENGTH_FRACTION = 10                               # centres differ beyond the wavelength over this
PRIOR_WALL_M, PRIOR_LOG = 0.15, float(np.log(3.2/1.0))  # one prior unit: the box width; the whole material range
FREE_BAND, HELD_BAND = 2, 0                            # band 0 leaves a wall its size only
TRUTH_MODULE = "experiments.test_measured_fresnel_targets.truth"
MODULE = "experiments/choose_measured_views/scores.py"
MASK = dict(seed=None, opened=frozenset())             # the rows in use; with a seed, other rows hold random values
_BACKEND = {}


def backend():
    """One nodal context per process: it caches geometry."""
    if not _BACKEND:
        from bem_inverse import single_view as SV
        from bem_inverse.geometry_selection import make_update
        from bem_inverse.physics import make_backend
        context, forward = make_backend("nodal_kress", SV.EXECUTION)
        slider, _ = make_update("slider", 1., SV.EXECUTION)
        _BACKEND.update(context=context, forward=forward, slider=slider)
    return _BACKEND["context"], _BACKEND["forward"], _BACKEND["slider"]


def open_rows(members, seed=None):
    """Name the rows in use. Every later read of another row's values fails, or returns random values under a seed."""
    MASK.update(opened=frozenset(members), seed=seed)


def read_row(view):
    """The one reader of row files. Under a mask seed, a view that is not in use gets random scattered values."""
    row = dict(R.read_row(J.SAVED/"inputs"/f"{C.case(T.TARGET, view)}.npz"))
    if MASK["seed"] is not None and view not in MASK["opened"]:
        rng = np.random.default_rng([MASK["seed"], view])
        shape = row["scattered"].shape
        row["scattered"] = (rng.normal(size=shape)+1j*rng.normal(size=shape)).astype(row["scattered"].dtype)
    return row


def measured(view):
    """The measured row of a view in use."""
    if view not in MASK["opened"]:
        raise PermissionError(f"View {view} is not in use: its measured values may not be read.")
    return R.observation(read_row(view))


def geometry(view):
    """A view's antennas and wavenumber with placeholder values: all a rule may know of an unmeasured view."""
    row = read_row(view)
    row["scattered"] = np.ones_like(row["scattered"])
    return R.observation(row)


def differs_m():
    """A tenth of the acquisition wavelength, from the row wavenumber alone (about 6 mm at 5 GHz)."""
    return float(2*np.pi/float(geometry(1).wavenumber)/WAVELENGTH_FRACTION)


def outline(coefficients, count=POINTS):
    """Points of a Fourier curve; modes run from -band to band."""
    coefficients = np.asarray(coefficients, complex)
    band = len(coefficients)//2
    angle = 2*np.pi*np.arange(count)/count
    return (coefficients[None, :]*np.exp(1j*np.outer(angle, np.arange(-band, band+1)))).sum(1)


def outlines_free(curves, count=POINTS):
    """No outline crosses itself or another, on ``count`` points each, and each runs anticlockwise."""
    from shapely.geometry import LinearRing
    rings = []
    for coefficients in curves:
        z = outline(coefficients, count)
        ring = LinearRing(np.c_[z.real, z.imag])
        if not ring.is_simple or not ring.is_ccw:
            return False
        rings.append(ring)
    return not any(a.intersects(b) for a, b in combinations(rings, 2))


def crossing_free(scene, count=POINTS):
    """The crossing check of every retained scene: no wall crosses itself or another wall, on 512 points each."""
    return outlines_free([interface.curve.coefficients for interface in scene.interfaces], count)


def centre_m(scene):
    """The quantity of interest: the centre of the densest body (activity 02's rule)."""
    return complex(J.centre(J.densest_interface(scene).curve))


def dispute(scene, other, limit_m):
    """How two states differ: 'centre' first, then 'walls'; None if neither."""
    if abs(centre_m(scene)-centre_m(other)) > limit_m:
        return "centre"
    return "walls" if len(scene.interfaces) != len(other.interfaces) else None


def predict(scene, observation, resolution=NODES):
    _, forward, _ = backend()
    return forward(scene, observation, contrast=None, resolution=resolution).prediction.reshape(-1)


def relative(scene, observation, resolution=NODES):
    data = observation.scattered.reshape(-1)
    return float(np.linalg.norm(predict(scene, observation, resolution)-data)/np.linalg.norm(data))


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def pool(members, fits):
    """Named scenes fitted to exactly these rows, without repeats. ``fits``: label -> status, scene, warm-up scene."""
    from bem_inverse.region_scene import RegionScene
    members = sorted(members)
    found = {}
    for first in members:
        for kind in T.LARGEST:
            row = fits.get(T.label(kind, first, members))
            if row is not None and row["status"] == "ok":
                found[f"{kind}_tx{first:02d}"] = row["scene"]
        if len(members) == 1:
            hosted = fits.get(T.label("hosted", first, members))
            if hosted is not None and hosted.get("warmup_scene") is not None:
                found[f"warmup_tx{first:02d}"] = hosted["warmup_scene"]
            saved, _ = C.saved_scene(T.TARGET, first)
            if saved is not None:
                found[f"single_view_tx{first:02d}"] = saved.to_record()
    out, same = {}, {}
    for name in sorted(found):                                    # a stable state ID; a repeated scene keeps the first
        twin = next((other for other in out if found[other] == found[name]), None)
        if twin is None:
            out[name] = found[name]
        else:
            same[name] = twin
    return {name: RegionScene.from_record(record) for name, record in out.items()}, same


def decide(table, factor=CHECK):
    """Object 1 and who passes, from the misfits alone. ``table``: name -> crossing_free, misfit, misfit_fine.

    A state passes when it is within ``factor`` of the best valid misfit at 64 nodes and at 128 nodes.
    Object 1 is the passing state with the lowest 64-node misfit; ties go to the first name.
    Returns (object 1 or None, the names that pass). None with valid states means the two node counts disagree.
    """
    valid = sorted(name for name, row in table.items() if row["crossing_free"])
    if not valid:
        return None, []
    low = min(table[name]["misfit"] for name in valid)
    low_fine = min(table[name]["misfit_fine"] for name in valid)
    passing = [name for name in valid
               if table[name]["misfit"] <= factor*low and table[name]["misfit_fine"] <= factor*low_fine]
    if not passing:
        return None, []
    return min(passing, key=lambda name: (table[name]["misfit"], name)), passing


def judge(states, rows, limit_m):
    """Misfits, the data check, object 1, the rival and the nearest excluded state. ``rows``: measured rows by view."""
    table = {}
    for name, scene in states.items():
        centre = centre_m(scene)
        row = dict(walls=len(scene.interfaces), centre_mm=[1e3*centre.real, 1e3*centre.imag],
                   densest_wall=J.densest_interface(scene).id,
                   densest_permittivity=float(scene.materials[scene.regions[J.densest_interface(scene).inside]]),
                   crossing_free=crossing_free(scene))
        if row["crossing_free"]:
            row["relative_misfit"] = {str(view): relative(scene, observation) for view, observation in rows.items()}
            row["relative_misfit_fine"] = {str(view): relative(scene, observation, FINE) for view, observation in rows.items()}
            row.update(misfit=rms(list(row["relative_misfit"].values())), misfit_fine=rms(list(row["relative_misfit_fine"].values())))
        table[name] = row
    best, passing = decide(table)
    out = dict(object_1=best, rival=None, dispute=None, nearest_excluded=None,
               unresolved=best is None and any(row["crossing_free"] for row in table.values()))
    if best is None:
        return table, out
    low, low_fine = table[best]["misfit"], min(table[name]["misfit_fine"] for name in table if table[name]["crossing_free"])
    for name, row in table.items():
        if row["crossing_free"]:
            row.update(passes=name in passing, dispute=dispute(states[name], states[best], limit_m),
                       ratio=row["misfit"]/low, ratio_fine=row["misfit_fine"]/low_fine)
    others = sorted((name for name, row in table.items() if row["crossing_free"] and name != best and row["dispute"]),
                    key=lambda name: (table[name]["misfit"], name))
    rival = next((name for name in others if table[name]["passes"]), None)
    out.update(rival=rival, dispute=None if rival is None else table[rival]["dispute"])
    excluded = next((name for name in others if not table[name]["passes"]), None)
    if excluded is not None:
        row = table[excluded]
        out["nearest_excluded"] = dict(name=excluded, dispute=row["dispute"], misfit=row["misfit"], ratio=row["ratio"],
                                       ratio_fine=row["ratio_fine"],
                                       reason=f"misfit {row['ratio']:.3f} times the best at 64 nodes and "
                                              f"{row['ratio_fine']:.3f} times at 128; the check allows {CHECK}")
    # Fit-free table: is there a differing state within each factor, at both node counts? No pick reads this.
    out["differing_within"] = {str(factor): bool(any(table[name]["ratio"] <= factor and table[name]["ratio_fine"] <= factor
                                                     for name in others)) for factor in FACTORS}
    return table, out


def held_wall(scene, kind):
    """The wall a refit holds: the rival's densest wall in a centre dispute; none where only the wall count differs."""
    return J.densest_interface(scene).id if kind == "centre" else None


def modes_for(scene, held):
    """Bands of a refit: band 0 on the held wall (place kept, size free), band 2 on every other wall."""
    return {interface.id: HELD_BAND if interface.id == held else FREE_BAND for interface in scene.interfaces}


def sensitivity(scene, observation, modes, counts):
    """Prediction and its change per unit of each free coordinate (B6 to B7), with the coordinate labels."""
    from bem_inverse.region_update import normalize_selection, prepare_storage, prepare_update
    context, forward, slider = backend()
    interfaces, materials, bands = normalize_selection(scene, None, J.materials(scene), modes)
    stored = prepare_storage(scene, interfaces, bands)
    prepared = prepare_update(stored, interfaces, materials, bands, slider, None)
    prediction = forward(stored, observation, contrast=None, resolution=NODES)
    counts["forward_solves"] += 1

    def charge(kind, material=None):
        counts["reciprocal_batches" if kind == "reciprocal" else "material_solves"] += 1

    block = context.region_jacobian(prediction, prepared.directions, prepared.free_materials, on_work=charge)
    return prediction.prediction.reshape(-1), block.reshape(-1, block.shape[-1]), prepared.labels


def real(values):
    values = np.asarray(values)
    return np.concatenate([values.real, values.imag])


def prior(labels):
    return np.diag([1/(PRIOR_LOG if name == "log_permittivity" else PRIOR_WALL_M)**2 for _, name in labels])


def curvature(scene, rows, modes, e, counts):
    """H of the rows in use at a state, in noise units, with the weak prior; and the labels."""
    blocks, labels = [], None
    for observation in rows.values():
        _, block, labels = sensitivity(scene, observation, modes, counts)
        data = observation.scattered.reshape(-1)
        blocks.append(real(block)*np.sqrt(2*len(data))/(e*np.linalg.norm(data)))
    stacked = np.vstack(blocks)
    return stacked.T@stacked+prior(labels), labels


def gain(new, hessian):
    """I + J_a H^-1 J_a^T for the new row's scaled sensitivity."""
    return np.eye(len(new))+new@np.linalg.solve(hessian, new.T)


def score_set(members, fits, seed=None):
    """Everything a cheap rule needs for the rows ``members``. Measured values are read for those rows only."""
    started = perf_counter()
    members = sorted(members)
    open_rows(members, seed)
    limit = differs_m()
    rows = {view: measured(view) for view in members}
    states, same = pool(members, fits)
    table, found = judge(states, rows, limit)
    counts = dict(forward_solves=2*len(members)*sum(row["crossing_free"] for row in table.values()),
                  reciprocal_batches=0, material_solves=0)
    out = dict(rows=members, differs_m=limit, states=table, same_scene=same, **found, candidates={})
    best, rival = found["object_1"], found["rival"]
    if best is None:
        return dict(out, counts=counts, seconds=perf_counter()-started)
    e = table[best]["misfit"]
    first = states[best]
    free = modes_for(first, None)
    hessian_1, labels_1 = curvature(first, rows, free, e, counts)
    out.update(e=e, labels=dict(object_1=[list(label) for label in labels_1]))
    if rival is not None:
        modes = modes_for(states[rival], held_wall(states[rival], found["dispute"]))
        hessian_2, labels_2 = curvature(states[rival], rows, modes, e, counts)
        out["labels"]["rival"] = [list(label) for label in labels_2]
        out["held_wall"] = held_wall(states[rival], found["dispute"])
    for view in (view for view in range(1, T.VIEWS+1) if view not in members):
        where = geometry(view)
        field, block, _ = sensitivity(first, where, free, counts)
        scale = np.sqrt(2*len(field))/(e*np.linalg.norm(field))
        row = dict(information_gain=float(.5*np.linalg.slogdet(gain(real(block)*scale, hessian_1))[1]))
        if rival is not None:
            other, block, _ = sensitivity(states[rival], where, modes, counts)
            d = real(other-field)*scale
            row.update(raw=float(d@d), quick=float(d@np.linalg.solve(gain(real(block)*scale, hessian_2), d)))
        out["candidates"][str(view)] = row
    return dict(out, counts=counts, seconds=perf_counter()-started)


def row_sets(largest=3):
    return [list(members) for size in range(1, largest+1) for members in combinations(range(1, T.VIEWS+1), size)]


def key(members):
    return "".join(str(view) for view in sorted(members))


def load_fits(folder):
    """What the picker may see of the tree: each fit's status, its end scene and, for one row, the warm-up's end."""
    fits = json.loads((Path(folder)/"tree_fits.json").read_text())["fits"]
    return {row["label"]: {name: row.get(name) for name in ("status", "scene", "warmup_scene")} for row in fits}


def no_truth():
    """The truth and scoring module must never have been loaded by a truth-free step."""
    if TRUTH_MODULE in sys.modules and sys.modules[TRUTH_MODULE] is not None:
        raise RuntimeError("The truth module is loaded in a truth-free step.")
    sys.modules[TRUTH_MODULE] = None                              # a later import now fails


def _job(job):
    members, folder, seed = job
    no_truth()
    return score_set(members, load_fits(folder), seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--masked", action="store_true", help="rerun with every unopened row's values replaced; writes scores_masked.json")
    args = parser.parse_args()
    no_truth()
    folder = T.run_folder(args.run_date, args.throwaway)
    seed = 20261223 if args.masked else None
    tasks = {key(members): (members, str(folder), seed) for members in row_sets()}
    results = run_tasks(_job, tasks, args.workers, on_done=lambda name, done: print(
        name, done["object_1"], done["rival"], done["dispute"], round(done["seconds"], 1), flush=True))
    out = dict(run=folder.name, module_sha256=hashlib.sha256((T.ROOT/MODULE).read_bytes()).hexdigest(), mask_seed=seed,
               settings=dict(nodes=NODES, fine_nodes=FINE, crossing_points=POINTS, data_check_factor=CHECK, factors=FACTORS,
                             wavelength_fraction=WAVELENGTH_FRACTION, prior_wall_m=PRIOR_WALL_M,
                             prior_log_permittivity=PRIOR_LOG, free_band=FREE_BAND, held_band=HELD_BAND),
               sets={name: results[name] for name in tasks})
    target = folder/("scores_masked.json" if args.masked else "scores.json")
    target.write_text(json.dumps(out, allow_nan=False)+"\n")
    print(f"{len(tasks)} row sets scored; wrote {folder.name}/{target.name}")


if __name__ == "__main__":
    main()
