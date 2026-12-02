"""Activity 39, step 3: the single-view loop with driver switches, written on the solver's own pieces.

With every switch off it is bem_inverse.single_view.reconstruct_single_view(arm="bounded_raw",
budget_endpoint="last_accepted"), and returns the saved activity 38 maps exactly. Each switch is a general
change to the driver; none reads a truth or a group, and nothing under solvers/ is changed.
  more_work    a body whose fit stops at the work limit gets one more allowance from its endpoint;
  second_site  after a refused body, the best site at least one birth diameter away is tried once;
  look_ahead   after a held-out refusal, one more body is born on the refused scene; both are kept if
               the pair passes the same rule against the last kept scene (activity 35's switch);
  joint_gain   a body is kept if the error over all eight held-out receivers falls by the required
               share, instead of each group of four alone.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/find_why_the_fit_drops_discs/driver.py --switch NAME --workers 6
Rules: docs/iterations/recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/plan.md.
"""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

RUN = SC.ROOT/"results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs"
SWITCHES = ("more_work", "second_site", "look_ahead", "joint_gain")
MAX_BODIES = 3
CHECK_ROWS = [(g, s) for g in ("control", "eps_plus_1.0", "noise_30") for s in ("g000", "g001", "g012", "g024", "g025", "g048", "g049", "g060")]


def reconstruct(observation, *, bounds_m, background, material_bounds, switch=None):
    """One row. `switch` is None or one name of SWITCHES."""
    from bem_inverse import single_view as SV
    if switch not in (None, *SWITCHES):
        raise ValueError("Unknown switch.")
    bounds = np.asarray(bounds_m, float)
    acq, receivers, data = SV._native_data(observation)
    rows = np.arange(len(data))
    train = SV._subset(observation, acq, receivers, data, rows[rows % 4 != 3])
    selection = SV._subset(observation, acq, receivers, data, rows[rows % 4 == 3])
    wavelength = 2*np.pi/float(observation.wavenumber)
    radius = min(wavelength/5, min(bounds[1]-bounds[0])/10)
    grid = np.stack(np.meshgrid(*[np.linspace(low, high, 49) for low, high in zip(*bounds)]), axis=-1).reshape(-1, 2)
    context, forward = SV.make_backend("nodal_kress", SV.EXECUTION)
    result = dict(arm="bounded_raw", budget_endpoint="last_accepted", switch=switch, background=float(background),
                  material_bounds=list(material_bounds), attempts=[], refit=None, scene=None, work_units=0, status="interface_limit")
    state = dict(scene=None, previous=[1., 1.], joint=1.)

    def refine(scene, rows_):
        return SV._refine(scene, rows_, bounds, wavelength, None, "last_accepted", material_bounds)

    def together(scene):
        observed = selection.scattered.reshape(-1)
        predicted = forward(scene, selection, contrast=None, resolution=SV.NODES).prediction.reshape(-1)
        return float(np.linalg.norm(predicted-observed)/np.linalg.norm(observed))

    def attempt(base, sites, note):
        """Birth on `base`, fit on the training receivers, and the held-out rule against the last kept scene."""
        row = dict(update=len(result["attempts"])+1, accepted=False, previous_selection_errors=state["previous"], born_on=note)
        result["attempts"].append(row)
        proposed, row["proposal"] = SV._proposal(base, train, forward, context, sites, bounds, wavelength, radius, background,
                                                 "bounded_raw", material_bounds)
        if proposed is None:
            return None, row, row["proposal"]["reason"]
        candidate, row["fit"] = refine(proposed, train)
        if switch == "more_work" and row["fit"]["stop_reason"] == SV.TrialSolveCap.code:
            again, record = refine(candidate, train)
            row["more_work"] = dict(ok=record["ok"], stop_reason=record["stop_reason"], work_units=record["work_units"], taken=bool(record["ok"]))
            if record["ok"]:                                       # the continuation stands only if it is eligible
                candidate, row["fit"] = again, dict(record, work_units=(row["fit"]["work_units"] or 0)+(record["work_units"] or 0))
            else:
                row["fit"]["work_units"] = (row["fit"]["work_units"] or 0)+(record["work_units"] or 0)
        if not row["fit"]["ok"]:
            return candidate, row, "ineligible_update"
        errors = SV._errors(candidate, selection, forward)
        row.update(selection_errors=errors, gains=[a-b for a, b in zip(state["previous"], errors)],
                   required_gains=[max(.02, .10*a) for a in state["previous"]])
        if switch == "joint_gain":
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
        if switch == "joint_gain":
            state["joint"] = rows_[-1]["joint_error"]

    def bodies():
        return 0 if state["scene"] is None else len(state["scene"].interfaces)

    try:
        while bodies() < MAX_BODIES:
            candidate, row, stop = attempt(state["scene"], grid, "last kept scene")
            if stop is None:
                keep(candidate, row)
                continue
            if switch == "second_site" and "center_m" in row["proposal"]:
                away = np.hypot(*(grid-np.asarray(row["proposal"]["center_m"])).T) >= 2*radius
                second, row2, stop2 = attempt(state["scene"], grid[away], "second site")
                row["second_site"] = "kept" if stop2 is None else stop2
                if stop2 is None:
                    keep(second, row2)
                    continue
            if switch == "look_ahead" and stop == "insufficient_receiver_gain" and bodies()+2 <= MAX_BODIES:
                pair, row2, stop2 = attempt(candidate, grid, "refused scene")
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


def one(job):
    from bem_inverse import single_view as SV
    from experiments.reconstruct_single_view.run import read_observation
    switch, group, sid = job
    out = RUN/"changes"/(switch or "none")/group/sid
    if (out/"record.json").exists():
        return switch, group, sid, "kept", 0.0
    out.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    try:
        with np.load(SC.RUN/"inputs"/group/f"{sid}.npz", allow_pickle=False) as archive:
            _, obs, bounds, background, x, y = read_observation(archive)
            material_bounds = tuple(float(v) for v in archive["dataset_relative_permittivity_range"])
        result, scene = reconstruct(obs, bounds_m=bounds, background=background, material_bounds=material_bounds, switch=switch)
        image = np.asarray(SV.rasterize_scene(scene, x, y, background), float)
        np.savez_compressed(out/"prediction.npz", relative_permittivity=image, case_id=sid)
        record = dict(result, status="ok", fit_status=result["status"], bodies=0 if scene is None else len(scene.interfaces))
    except Exception as error:
        record = dict(status="failed", error=f"{type(error).__name__}: {error}")
    record.update(switch=switch, group=group, scene_id=sid, seconds=perf_counter()-started)
    SC.write_json(out/"record.json", record)
    return switch, group, sid, record["status"], round(record["seconds"], 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--switch", choices=("none", *SWITCHES), required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--check", action="store_true", help="the 24 check rows only (with --switch none: compared with the saved maps)")
    args = parser.parse_args()
    switch = None if args.switch == "none" else args.switch
    rows = CHECK_ROWS if args.check else [(g, p.stem) for g in SC.GROUPS for p in SC.input_files(SC.RUN, g)]
    with (RUN/"changes_state.jsonl").open("a") as log, ProcessPoolExecutor(max_workers=args.workers) as pool:
        log.write(json.dumps(dict(event="start", pid=os.getpid(), switch=args.switch, rows=len(rows), workers=args.workers))+"\n")
        log.flush()
        for count, done in enumerate(pool.map(one, [(switch, g, s) for g, s in rows]), 1):
            print(*done, flush=True)
            log.write(json.dumps(dict(event="row", done=count, of=len(rows), row=done))+"\n")
            log.flush()
        log.write(json.dumps(dict(event="end", switch=args.switch, rows=len(rows)))+"\n")
    if switch is None:
        same = [np.array_equal(SC.load_map(RUN/"changes/none"/g/s/"prediction.npz"), SC.load_map(SC.map_file(SC.RUN, "fit", g, s))) for g, s in rows]
        print(f"every switch off: {sum(same)} of {len(same)} maps identical to the saved activity 38 maps")
        if not all(same):
            raise SystemExit("The driver with every switch off does not return the saved maps.")


if __name__ == "__main__":
    main()
