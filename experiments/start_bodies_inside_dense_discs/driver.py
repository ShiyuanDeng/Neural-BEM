"""Activity 42: the single-view loop with a birth rule, an acceptance rule or a floor, on the solver's own pieces.

With nothing switched it is bem_inverse.single_view.reconstruct_single_view(arm="bounded_raw",
budget_endpoint="last_accepted") and returns the saved activity 38 maps exactly. Nothing under solvers/ changes.

--birth   bounded_disc | exact_disc | exact_sizes        where and with what material a body is born (births.py)
--accept  look_ahead        activity 39's switch: after a held-out refusal one more body is born on the refused
                            scene; both are kept if the pair passes the same rule against the last kept scene;
          look_ahead_no_top the same, but a pair is refused if a material of the fitted scene ends at the top of the bound;
          joint_gain        activity 39's switch: the error over all eight held-out receivers must fall by the share.
--floor   site | site_material   the first body is born at the centre of the strongest true disc, with the committed
                            size and material start, or with that disc's true material. It uses the truth: never a method.
--rows    development (activity 38's 360 rows) | check (activity 40's 360 rows, run once and never to choose)

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/start_bodies_inside_dense_discs/driver.py [--birth B] [--accept A] [--floor F] --workers 6
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.start_bodies_inside_dense_discs import births as B  # noqa: E402
from experiments.start_bodies_inside_dense_discs import rows as R  # noqa: E402

SC = R.SC
ACCEPT = ("look_ahead", "look_ahead_no_top", "joint_gain")
FLOORS = ("site", "site_material")
MAX_BODIES = 3
TOP = 0.005                                     # a material this close to the top of the bound has ended on it
CHECK_ROWS = [(g, s) for g in ("control", "eps_plus_1.0", "noise_30") for s in ("g000", "g001", "g012", "g024", "g025", "g048", "g049", "g060")]


def name_of(birth=None, accept=None, floor=None):
    """The folder name of a run."""
    if floor:
        return f"floor_{floor}"
    return "+".join(part for part in (birth, accept) if part) or "none"


def reconstruct(observation, *, bounds_m, background, material_bounds, birth=None, accept=None, floor=None, true_disc=None):
    """One row. `true_disc` (centre, material) is read only by a floor, and only for the first body."""
    from bem_inverse import single_view as SV
    from bem_inverse.inclusion_score import inclusion_score
    if birth not in (None, *B.RULES) or accept not in (None, *ACCEPT) or floor not in (None, *FLOORS):
        raise ValueError("Unknown switch.")
    bounds = np.asarray(bounds_m, float)
    train, selection = R.fitting_rows(observation)
    grid, wavelength, radius = R.birth_grid(observation, bounds)
    context, forward = SV.make_backend("nodal_kress", SV.EXECUTION)
    result = dict(arm="bounded_raw", budget_endpoint="last_accepted", birth=birth, accept=accept, floor=floor, background=float(background),
                  material_bounds=list(material_bounds), attempts=[], refit=None, scene=None, work_units=0, status="interface_limit")
    state = dict(scene=None, previous=[1., 1.], joint=1.)

    def refine(scene, rows_):
        return SV._refine(scene, rows_, bounds, wavelength, None, "last_accepted", material_bounds)

    def together(scene):
        observed = selection.scattered.reshape(-1)
        predicted = forward(scene, selection, contrast=None, resolution=SV.NODES).prediction.reshape(-1)
        return float(np.linalg.norm(predicted-observed)/np.linalg.norm(observed))

    def propose(base):
        if floor and base is None:                                # the truth's site, for the first body only
            centre, material = np.asarray(true_disc[0], float), float(true_disc[1])
            amplitude = float(inclusion_score(train, centre[None, :], train.scattered.reshape(-1)).raw_amplitude[0])
            jump = material-background if floor == "site_material" else None
            born = SV._birth(None, "exterior", centre, radius, amplitude, background, material_bounds, fitted_jump=jump)
            record = dict(floor=floor, center_m=centre.tolist(), radius_m=float(radius), signed_amplitude_m2=amplitude)
            if born is None:                                      # the committed start asks for a material below air: no body can start here
                record["reason"] = "no_feasible_material_jump"
            return born, record
        if birth:
            return B.propose(birth, base, train, forward, grid, bounds, wavelength, radius, background, material_bounds)
        return SV._proposal(base, train, forward, context, grid, bounds, wavelength, radius, background, "bounded_raw", material_bounds)

    def attempt(base, note):
        """Birth on `base`, fit on the fitting receivers, and the held-out rule against the last kept scene."""
        row = dict(update=len(result["attempts"])+1, accepted=False, previous_selection_errors=state["previous"], born_on=note)
        result["attempts"].append(row)
        proposed, row["proposal"] = propose(base)
        if proposed is None:
            return None, row, row["proposal"]["reason"]
        candidate, row["fit"] = refine(proposed, train)
        if not row["fit"]["ok"]:
            return candidate, row, "ineligible_update"
        errors = SV._errors(candidate, selection, forward)
        row.update(selection_errors=errors, gains=[a-b for a, b in zip(state["previous"], errors)],
                   required_gains=[max(.02, .10*a) for a in state["previous"]])
        if accept == "joint_gain":
            row.update(joint_error=together(candidate), joint_previous=state["joint"])
            passes = state["joint"]-row["joint_error"] > max(.02, .10*state["joint"])
        else:
            passes = all(g > limit for g, limit in zip(row["gains"], row["required_gains"]))
        return candidate, row, None if passes else "insufficient_receiver_gain"

    def keep(candidate, *rows_):
        for row in rows_:
            row["accepted"] = True
            row["fit"]["capped_endpoint_accepted"] = row["fit"]["capped_endpoint_offered"]
        state.update(scene=candidate, previous=rows_[-1]["selection_errors"])
        if accept == "joint_gain":
            state["joint"] = rows_[-1]["joint_error"]

    def bodies():
        return 0 if state["scene"] is None else len(state["scene"].interfaces)

    try:
        while bodies() < MAX_BODIES:
            candidate, row, stop = attempt(state["scene"], "last kept scene")
            if stop is None:
                keep(candidate, row)
                continue
            if accept in ("look_ahead", "look_ahead_no_top") and stop == "insufficient_receiver_gain" and bodies()+2 <= MAX_BODIES:
                pair, row2, stop2 = attempt(candidate, "refused scene")
                if stop2 is None and accept == "look_ahead_no_top":
                    largest = max(pair.materials[name] for name in SV._materials(pair))
                    row2["largest_material"] = float(largest)
                    if largest >= material_bounds[1]-TOP:
                        stop2 = "pair_at_the_top_of_the_bound"
                row["look_ahead"] = "kept" if stop2 is None else stop2
                if stop2 is None:
                    keep(pair, row, row2)
                    continue
            result["status"] = stop
            break
        if state["scene"] is not None:
            refined, result["refit"] = refine(state["scene"], observation)
            if result["refit"]["ok"]:
                result["refit"]["capped_endpoint_accepted"] = result["refit"]["capped_endpoint_offered"]
                state["scene"] = refined
            result["scene"] = state["scene"].to_record()
    finally:
        context.close()
    fits = [row["fit"] for row in result["attempts"] if "fit" in row]+([result["refit"]] if result["refit"] is not None else [])
    result["work_units"] = sum(f["work_units"] or 0 for f in fits)
    return result, state["scene"]


def folder_of(which, birth, accept, floor):
    return R.RUN/("floors" if floor else "changes")/name_of(birth, accept, floor)/which


def one(job):
    from bem_inverse import single_view as SV
    which, group, sid, birth, accept, floor = job
    out = folder_of(which, birth, accept, floor)/group/sid
    if (out/"record.json").exists():
        return name_of(birth, accept, floor), group, sid, "kept", 0.0
    out.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    try:
        obs, bounds, background, x, y, material_bounds = R.observation(which, group, sid)
        strongest = R.discs(which, group, sid)[0] if floor else None
        result, scene = reconstruct(obs, bounds_m=bounds, background=background, material_bounds=material_bounds, birth=birth, accept=accept,
                                    floor=floor, true_disc=None if strongest is None else (strongest[0], strongest[2]))
        image = np.asarray(SV.rasterize_scene(scene, x, y, background), float)
        np.savez_compressed(out/"prediction.npz", relative_permittivity=image, case_id=sid)
        record = dict(result, status="ok", fit_status=result["status"], bodies=0 if scene is None else len(scene.interfaces))
    except Exception as error:
        record = dict(status="failed", error=f"{type(error).__name__}: {error}")
    record.update(set=which, group=group, scene_id=sid, seconds=perf_counter()-started)
    SC.write_json(out/"record.json", record)
    return name_of(birth, accept, floor), group, sid, record["status"], round(record["seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--birth", choices=B.RULES)
    parser.add_argument("--accept", choices=ACCEPT)
    parser.add_argument("--floor", choices=FLOORS)
    parser.add_argument("--rows", choices=tuple(R.SETS), default="development")
    parser.add_argument("--groups", nargs="*", choices=tuple(R.GROUPS))
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--check", action="store_true", help="the 24 check rows of activity 39 only; with nothing switched they are compared with the saved maps")
    args = parser.parse_args()
    if args.floor and (args.birth or args.accept):
        parser.error("A floor runs the committed loop after the first body.")
    name = name_of(args.birth, args.accept, args.floor)
    rows = CHECK_ROWS if args.check else R.every_row(args.rows, args.groups or (R.DENSE if args.floor else None))
    R.RUN.mkdir(parents=True, exist_ok=True)
    with (R.RUN/"state.jsonl").open("a") as log, ProcessPoolExecutor(max_workers=args.workers) as pool:
        log.write(json.dumps(dict(event="start", pid=os.getpid(), run=name, set=args.rows, rows=len(rows), workers=args.workers))+"\n")
        log.flush()
        for count, done in enumerate(pool.map(one, [(args.rows, g, s, args.birth, args.accept, args.floor) for g, s in rows]), 1):
            print(*done, flush=True)
            log.write(json.dumps(dict(event="row", run=name, set=args.rows, done=count, of=len(rows), row=done))+"\n")
            log.flush()
        log.write(json.dumps(dict(event="end", run=name, set=args.rows, rows=len(rows)))+"\n")
    if name == "none":
        same = [np.array_equal(SC.load_map(folder_of(args.rows, None, None, None)/g/s/"prediction.npz"), R.saved_map(args.rows, "fit", g, s)) for g, s in rows]
        print(f"nothing switched: {sum(same)} of {len(same)} maps identical to the saved committed-fit maps")
        if not all(same):
            raise SystemExit("The driver with nothing switched does not return the saved maps.")


if __name__ == "__main__":
    main()
