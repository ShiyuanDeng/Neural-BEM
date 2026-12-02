"""Activity 44: the forward model of the ellipse rows, and its three checks.

The release's kind of volume solve (NativeOperator of single_view_development_baselines, with activity
38's step limit) on a finer grid: each of the release's 64 x 64 pixels holds factor x factor cells. A
cell's contrast is the body's contrast times the share of the cell inside the body, from 4 x 4 points in
the cell. It shares no code and no discretisation with the boundary solver of the fits. It is the same
kind of solver as BIM's forward solve and the selector's replay, at a fraction of their step.

--validate     before the freeze. Two sizes are tried in order, 256 x 256 then 512 x 512; the first that passes
               all of this is used:
               1. open circles: activity 38's 72 development geometries in the control and at +1.0,
                  transmitter 0's clean row against the exact series. Per group the median relative
                  difference must be at most 0.005 and the largest at most 0.02;
               2. what a doubling of the grid reads: on the same circles, the row at this grid against the row
                  at twice the grid. The largest ratio of the true error (against the series) to that
                  difference is recorded. The ellipse limits are the circle limits divided by that ratio, or
                  halved, whichever is stricter: a doubling reads only a part of the error;
               3. hand-made ellipses: each converges inside the step limit, and its row at this grid differs
                  from the row at twice the grid within the ellipse limits;
               4. open ellipses, a rehearsal of --refine: 72 geometries drawn by the ellipse generator from the
                  throwaway seed, in both groups, this grid against twice the grid, within the ellipse limits
                  per group. No fit sees them and the main seed is not touched.
               If neither size passes, the ellipse set is not made.
--refine       after the freeze, on the ellipse rows, before any fit: transmitter 0's clean row as made
               against twice the grid, within the ellipse limits per group. If it fails, no method runs on
               the ellipse set.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/fine_solver.py --validate|--refine [--throwaway] [--workers N]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import argparse
import functools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_repaired_birth_blind import ellipses as EL  # noqa: E402
from experiments.test_repaired_birth_blind import pipeline as P  # noqa: E402
from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402  (configured by the caller; main() configures it here)

FACTORS = (4, 8)                                 # 256 x 256 cells, then 512 x 512
SUB = 4                                          # points per cell and axis, for the share of a cell inside a body
MEDIAN_LIMIT, LARGEST_LIMIT = 0.005, 0.02        # against the exact series; fixed in the plan, from the rows' 5% noise
LEAST_DIVISOR = 2.0                              # a doubling of the grid reads at most half of a first-order error
CHECK_GROUPS = dict(P.ELLIPSE_GROUPS)            # the two groups the ellipse set has: the control and +1.0
VALIDATION = P.RUN/"tests/fine_solver_validation.json"
WORST_CASES = P.RUN/"tests/fine_solver_worst_cases.json"
REFINEMENT = "refinement_check.json"             # in the ellipse set's run root


def axes(acq, factor):
    """Cell centres of the finer grid, centred on the box: x ascends and y descends, as the release's."""
    cells, step = 64*factor, acq["pixel_m"]/factor
    x = (np.arange(cells)-(cells-1)/2)*step
    return x, -x


def contrast_map(bodies, contrasts, x, y):
    """The solver's map: each body's contrast times the share of every cell inside it, from SUB x SUB points per cell."""
    step = float(x[1]-x[0])
    offsets = ((np.arange(SUB)+.5)/SUB-.5)*step
    out = np.zeros((len(y), len(x)))
    for body, contrast in zip(bodies, contrasts):
        reach = max(body[2], body[3])+step
        cols, rows = np.flatnonzero(np.abs(x-body[0]) <= reach), np.flatnonzero(np.abs(y-body[1]) <= reach)
        px, py = np.meshgrid((x[cols][:, None]+offsets).ravel(), (y[rows][:, None]+offsets).ravel())
        out[np.ix_(rows, cols)] += contrast*EL.inside(px, py, body).reshape(len(rows), SUB, len(cols), SUB).mean(axis=(1, 3))
    return out


def operator(acq, x, y, sources):
    """The release's kind of volume operator on the given grid, with activity 38's step limit."""
    from experiments.single_view_development_baselines.classical_geometry import NativeOperator
    return SC.limit(NativeOperator(dict(SC.native_fields(acq), grid_x_m=x, grid_y_m=y), sources=sources))


@functools.lru_cache(None)
def solver(factor, every_transmitter):
    acq = SC.acquisition()
    x, y = axes(acq, factor)
    return acq, x, y, operator(acq, x, y, acq["all_sources_m"] if every_transmitter else acq["all_sources_m"][[0]])


def block(bodies, permittivities, factor, every_transmitter=True):
    """The clean scattered field of the bodies, (32, transmitters), and the solver's steps per transmitter."""
    acq, x, y, op = solver(factor, every_transmitter)
    start = len(op.iterations)
    contrasts = np.asarray(permittivities, float)-acq["background_relative_permittivity"]
    return op.predict(contrast_map(bodies, contrasts, x, y))[1], [int(n) for n in op.iterations[start:]]


def difference(row, reference):
    return float(np.linalg.norm(row-reference)/np.linalg.norm(reference))


def verdict(rows, limits):
    """Per group: the median and the largest difference, and whether both limits hold."""
    out = {}
    for group in sorted({r["group"] for r in rows}):
        part = [r for r in rows if r["group"] == group]
        solved = [r["difference"] for r in part if r["difference"] is not None]
        found = dict(rows=len(part), not_converged=len(part)-len(solved), median=float(np.median(solved)) if solved else None,
                     largest=max(solved) if solved else None, most_steps=max((r["steps"] or 0) for r in part))
        found["passes"] = bool(solved and not found["not_converged"] and found["median"] <= limits["median"] and found["largest"] <= limits["largest"])
        out[group] = found
    return out


def circle_limits():
    return dict(median=MEDIAN_LIMIT, largest=LARGEST_LIMIT)


def ellipse_limits():
    """The limits of a doubling of the grid on ellipses, as the validation derived them."""
    return SC.read_json(VALIDATION)["ellipse_limits"]


def chosen_factor():
    """The grid the validation picked, or stop."""
    if not VALIDATION.exists():
        raise SystemExit("The finer solver has not been validated on circles.")
    factor = SC.read_json(VALIDATION)["chosen_factor"]
    if factor is None:
        raise SystemExit("No size of the finer grid passed the limits: the ellipse set is not made.")
    return int(factor)


# ---- jobs for a pool: each returns one row of a check ----

def _row(job):
    """Transmitter 0's clean row of some bodies on one grid; None if the solve did not converge."""
    bodies, permittivities, factor = job
    started = perf_counter()
    try:
        field, steps = block(bodies, permittivities, factor, every_transmitter=False)
        return field[:, 0], max(steps), perf_counter()-started
    except RuntimeError:
        return None, None, perf_counter()-started


def _series(job):
    scene, shift = job
    return SC.clean_block(scene, shift, SC.acquisition())[0][:, 0]


def hand_made(acq):
    """The worst cases: two and three ellipses of the largest size and ratio, two pixels apart; one of the smallest size."""
    ranges, gap = SC.control_ranges(), SC.MIN_GAP_PIXELS*acq["pixel_m"]
    (small, large), ratio = ranges["radius_m"], 2.0
    a, b = large*np.sqrt(ratio), large/np.sqrt(ratio)
    two = [(0., +(b+gap/2), a, b, 0.), (0., -(b+gap/2), a, b, 0.)]
    three = [(0., 0., a, b, 0.), (0., +(2*b+gap), a, b, 0.), (0., -(2*b+gap), a, b, 0.)]
    one = [(0.3, -0.2, small*np.sqrt(ratio), small/np.sqrt(ratio), 0.7)]
    return {"two largest": two, "three largest": three, "one smallest": one}


def workers_at(factor, workers):
    """A grid of 1,024 x 1,024 cells and more takes a few GiB per process."""
    return min(workers, 4) if factor > 8 else workers


def hand_made_check(factor, limits, workers):
    """Hand-made ellipses at the top of each group's range: this grid against twice the grid."""
    cases = [(name, found, top) for name, found in hand_made(SC.acquisition()).items() for top in (1.5, 2.5)]
    with ProcessPoolExecutor(max_workers=workers_at(2*factor, workers)) as pool:
        coarse = list(pool.map(_row, [(found, [top]*len(found), factor) for _, found, top in cases]))
        fine = list(pool.map(_row, [(found, [top]*len(found), 2*factor) for _, found, top in cases]))
    rows = [dict(group="hand-made", case=name, permittivity=top, bodies=len(found), steps=first[1], steps_at_twice=second[1],
                 difference=None if first[0] is None or second[0] is None else difference(first[0], second[0]))
            for (name, found, top), first, second in zip(cases, coarse, fine)]
    return dict(factor=factor, cells=64*factor, against_cells=128*factor, limits=limits, **verdict(rows, limits)["hand-made"], cases=rows)


def open_ellipses(factor, limits, workers):
    """A rehearsal of --refine on ellipses nobody fits: 72 geometries from the throwaway seed, both groups, this grid against twice the grid."""
    acq = SC.acquisition()
    scenes = EL.geometries(P.THROWAWAY_SEED, SC.PER_COUNT, SC.control_ranges(), acq["pixel_m"])
    keys = [(group, scene) for group in CHECK_GROUPS for scene in scenes]
    jobs = [(EL.bodies(scene), np.asarray(scene["relative_permittivity"])+CHECK_GROUPS[group][0]) for group, scene in keys]
    with ProcessPoolExecutor(max_workers=workers_at(2*factor, workers)) as pool:
        coarse = list(pool.map(_row, [(*job, factor) for job in jobs]))
        fine = list(pool.map(_row, [(*job, 2*factor) for job in jobs]))
    rows = [dict(group=group, scene=SC.scene_id(scene["geometry"]), bodies=scene["discs"], steps=first[1],
                 difference=None if first[0] is None or second[0] is None else difference(first[0], second[0]))
            for (group, scene), first, second in zip(keys, coarse, fine)]
    groups = verdict(rows, limits)
    return dict(seed=P.THROWAWAY_SEED, geometries=len(scenes), against_cells=128*factor, limits=limits, by_group=groups,
                passes=all(g["passes"] for g in groups.values()), rows=rows)


def validate(workers):
    """Open circles against the exact series, what a doubling reads, hand-made ellipses and open ellipses: pick the first size that passes all four."""
    scenes = SC.read_json(P.RUN_38/"truth_scoring_only/scenes.json")["scenes"]
    keys = [(group, scene) for group in CHECK_GROUPS for scene in scenes]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        series = list(pool.map(_series, [(scene, CHECK_GROUPS[group][0]) for group, scene in keys]))
    made = {}

    def circles(factor):
        """Transmitter 0's clean row of every open circle scene at one grid, solved once."""
        if factor not in made:
            jobs = [(EL.bodies(scene), np.asarray(scene["relative_permittivity"])+CHECK_GROUPS[group][0], factor) for group, scene in keys]
            started = perf_counter()
            with ProcessPoolExecutor(max_workers=workers_at(factor, workers)) as pool:
                made[factor] = list(pool.map(_row, jobs)), perf_counter()-started
        return made[factor]

    out = dict(schema="fine-solver-validation/2", plan=P.PLAN,
               reference="the exact cylinder series on activity 38's 72 development geometries, transmitter 0's clean row",
               limits=circle_limits(), least_divisor=LEAST_DIVISOR, sub_points_per_cell=SUB, forward_limit=SC.GMRES, sizes_in_order=[64*f for f in FACTORS],
               sizes_tried=[], chosen_factor=None, chosen_cells=None, ellipse_limits=None, hand_made_ellipses=None, open_ellipses=None)
    for factor in (1, *FACTORS):                                   # 64 x 64 first, for scale only: it is never chosen
        found, wall = circles(factor)
        rows = [dict(group=group, scene=SC.scene_id(scene["geometry"]), difference=None if row is None else difference(row, reference),
                     steps=steps, seconds=seconds) for (group, scene), reference, (row, steps, seconds) in zip(keys, series, found)]
        groups = verdict(rows, circle_limits())
        tried = dict(factor=factor, cells=64*factor, for_scale_only=factor == 1, by_group=groups, passes_on_circles=all(g["passes"] for g in groups.values()),
                     passes=False, median_seconds_per_row=float(np.median([r["seconds"] for r in rows])), wall_seconds=wall, rows=rows)
        out["sizes_tried"].append(tried)
        print(f"{64*factor} x {64*factor}, against the series:", {g: (round(b["median"], 5), round(b["largest"], 5), b["most_steps"]) for g, b in groups.items()},
              "passes" if tried["passes_on_circles"] else "does not pass", "(for scale only)" if factor == 1 else "", flush=True)
        if factor == 1 or not tried["passes_on_circles"]:
            continue
        twice, _ = circles(2*factor)                               # what a doubling reads, where the true error is known
        for r, (row, _, _), (finer, _, _) in zip(rows, found, twice):
            r["doubling_difference"] = None if row is None or finer is None else difference(row, finer)
            r["error_over_doubling"] = None if not r["doubling_difference"] else r["difference"]/r["doubling_difference"]
        ratios = [r["error_over_doubling"] for r in rows if r["error_over_doubling"] is not None]
        if len(ratios) != len(rows):
            print("   a doubled grid did not converge on a circle: this size is not used", flush=True)
            continue
        divisor = max(LEAST_DIVISOR, max(ratios))
        limits = dict(median=MEDIAN_LIMIT/divisor, largest=LARGEST_LIMIT/divisor)
        hand = hand_made_check(factor, limits, workers)
        rehearsal = open_ellipses(factor, limits, workers) if hand["passes"] else None
        tried.update(doubling_on_open_circles=dict(against_cells=128*factor, largest_ratio_of_error_to_difference=max(ratios), median_ratio=float(np.median(ratios)),
                                                   smallest_ratio=min(ratios), divisor=divisor,
                                                   note="the true error against the series over the difference between this grid and twice the grid, per row"),
                     ellipse_limits=limits, hand_made_ellipses={k: v for k, v in hand.items() if k != "cases"}, open_ellipses=rehearsal,
                     passes=bool(hand["passes"] and rehearsal["passes"]))
        print(f"   a doubling reads: error over difference, largest {max(ratios):.3f}, median {np.median(ratios):.3f}; divisor {divisor:.3f}; "
              f"ellipse limits {limits['median']:.5f} and {limits['largest']:.5f}", flush=True)
        print(f"   hand-made ellipses: median {hand['median']}, largest {hand['largest']}, most steps {hand['most_steps']}:", "pass" if hand["passes"] else "DO NOT PASS", flush=True)
        if rehearsal is not None:
            print("   open ellipses from the throwaway seed:", {g: (round(b["median"], 5), round(b["largest"], 5), b["most_steps"]) for g, b in rehearsal["by_group"].items()},
                  "pass" if rehearsal["passes"] else "DO NOT PASS", flush=True)
        SC.write_json(WORST_CASES, dict(schema="fine-solver-worst-cases/2", plan=P.PLAN, forward_limit=SC.GMRES, **hand))
        if tried["passes"]:
            out.update(chosen_factor=factor, chosen_cells=64*factor, ellipse_limits=limits, hand_made_ellipses=tried["hand_made_ellipses"],
                       open_ellipses={k: v for k, v in rehearsal.items() if k != "rows"})
            break
    SC.write_json(VALIDATION, out)
    print("chosen:", f"{out['chosen_cells']} x {out['chosen_cells']}" if out["chosen_factor"] else "NONE: the ellipse set is not made")
    return 0 if out["chosen_factor"] else 1


def refine(throwaway, workers):
    """The ellipse rows themselves: transmitter 0's clean row as made, against the row at twice the grid."""
    if not throwaway:
        SC.require_freeze(SC.root(False))
    root, factor, limits = P.run_root_of("ellipses", throwaway), chosen_factor(), ellipse_limits()
    made = SC.read_json(root/"truth_scoring_only/scenes.json")
    if made["forward"]["factor"] != factor or made["forward"]["validation_sha256"] != SC.file_sha(VALIDATION):
        raise SystemExit("The ellipse rows were not made at the validated grid.")
    keys = [(group, scene) for group in made["groups"] for scene in made["scenes"]]
    jobs = [(EL.bodies(scene), np.asarray(scene["relative_permittivity"])+made["groups"][group]["permittivity_shift"], 2*factor) for group, scene in keys]
    with ProcessPoolExecutor(max_workers=workers_at(2*factor, workers)) as pool:
        found = list(pool.map(_row, jobs))
    rows = []
    for (group, scene), (row, steps, seconds) in zip(keys, found):
        sid = SC.scene_id(scene["geometry"])
        with np.load(root/"truth_scoring_only"/group/f"{sid}.npz", allow_pickle=False) as z:
            as_made = z["clean_block"][:, 0]
        rows.append(dict(group=group, scene=sid, difference=None if row is None else difference(as_made, row), steps=steps, seconds=seconds))
    groups = verdict(rows, limits)
    out = dict(schema="refinement-check/2", plan=P.PLAN, throwaway=bool(throwaway), factor=factor, cells=64*factor, against_cells=128*factor,
               limits=limits, by_group=groups, passed=all(g["passes"] for g in groups.values()),
               decides=not throwaway, note="three throwaway geometries test the code and decide nothing" if throwaway else None, rows=rows)
    SC.write_json(root/REFINEMENT, out)
    print("refinement:", {g: (round(b["median"], 5), round(b["largest"], 5), b["most_steps"]) for g, b in groups.items()},
          f"limits {limits['median']:.5f} and {limits['largest']:.5f}:", "passed" if out["passed"] else "FAILED", "" if out["decides"] else "(throwaway: decides nothing)")
    return 0 if out["passed"] or throwaway else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--refine", action="store_true")
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    P.configure("discs")                                           # for the acquisition and the freeze; this script reads no group
    if args.validate:
        return validate(args.workers)
    if args.refine:
        return refine(args.throwaway, args.workers)
    parser.error("One of --validate, --refine.")


if __name__ == "__main__":
    sys.exit(main())
