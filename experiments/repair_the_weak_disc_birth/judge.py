"""Activity 43: the five points on the repaired change, from saved maps. No fit.

Activity 42's four points against the committed fit's saved maps on the 360 development rows (dense
discs, all rows, the one-disc guard, the control guard), and a fifth against activity 42's chosen change:
over the 144 rows of +1.0 and +2.0 the repaired change's mean is not above it by more than 0.01.
Intervals: 95%, 10,000 resamples of the 72 geometries with all their rows, seed 20261202.
It also writes the description of geometries g015 and g007 on activity 40's rows, which chooses nothing.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/repair_the_weak_disc_birth/judge.py
Rules: docs/iterations/recover_multiple_interfaces/43_repair_the_weak_disc_birth/plan.md.
"""
import csv

import numpy as np

from experiments.repair_the_weak_disc_birth import repair as P

R = P.install()
from experiments.start_bodies_inside_dense_discs import judge as J  # noqa: E402
from experiments.test_off_distribution_cylinders.score import score_map  # noqa: E402

SC = R.SC
NO_LOSS = .01
GROUPS = J.GROUPS


def saved_change(path, name, scenes):
    """(geometries, groups) image and area errors of a change, from one of activity 42's per-row files."""
    with path.open() as handle:
        rows = {(r["group"], r["scene"]): r for r in csv.DictReader(handle) if r["change"] == name}
    return {key: np.array([[float(rows[g, s][key]) for g in GROUPS] for s in scenes]) for key in ("image_error", "area_error")}, rows


def scored_row(which, group, sid):
    """The repaired change's map of one row, scored, with what its record says."""
    folder = P.RUN/"changes"/P.CHANGE/which/group/sid
    record = SC.read_json(folder/"record.json")
    truth = R.truth(which, group, sid)
    image = SC.load_map(folder/"prediction.npz") if record["status"] == "ok" else np.ones_like(truth)
    return score_map(image, truth), record


def main():
    which = "development"
    scored, scenes = R.scored(which), sorted(R.scenes(which))
    discs = np.array([R.scenes(which)[s]["discs"] for s in scenes])
    index = np.random.default_rng(J.SEED).integers(0, len(scenes), (J.RESAMPLES, len(scenes)))
    committed = {key: np.array([[float(scored["fit", g, s][key]) for g in GROUPS] for s in scenes]) for key in ("image_error", "area_error")}
    chosen, _ = saved_change(P.RUN_42/"changes_per_row.csv", P.CHOSEN_42, scenes)
    image, area = np.ones_like(committed["image_error"]), np.ones_like(committed["image_error"])
    facts = dict(failed=0, no_body=0, worse_than_empty=0, first_body_inside=0, work_units=0., births_by_the_exact_scan=0, births_by_the_first_born_disc=0)
    rows = []
    for i, sid in enumerate(scenes):
        for j, group in enumerate(GROUPS):
            score, record = scored_row(which, group, sid)
            image[i, j], area[i, j] = score["image_error"], score["area_error"]
            attempts = record.get("attempts") or []
            born = attempts[0].get("proposal", {}).get("center_m") if attempts else None
            facts["failed"] += record["status"] != "ok"
            facts["no_body"] += record.get("bodies", 0) == 0
            facts["worse_than_empty"] += image[i, j] > 1+1e-9
            facts["first_body_inside"] += bool(born is not None and min(np.hypot(*(np.asarray(born)-c))-r for c, r, _ in R.discs(which, group, sid)) < 0)
            facts["work_units"] += float(record.get("work_units") or 0)
            took = [a["proposal"].get("took") for a in attempts]
            facts["births_by_the_exact_scan"] += took.count("exact_sizes")
            facts["births_by_the_first_born_disc"] += took.count("bounded_disc")
            rows.append(dict(group=group, scene=sid, discs=int(discs[i]), image_error=image[i, j], area_error=area[i, j], committed=committed["image_error"][i, j],
                             activity_42_change=chosen["image_error"][i, j], bodies=record.get("bodies"), work_units=record.get("work_units"),
                             first_birth_took=took[0] if took else None))
    gain, one = committed["image_error"]-image, discs == 1
    dense, everything = J.interval(gain, index, J.DENSE), J.interval(gain, index)
    guard_all = float(image[one].mean()-committed["image_error"][one].mean())
    guard_groups = {g: float(image[one, j].mean()-committed["image_error"][one, j].mean()) for j, g in enumerate(GROUPS)}
    control = float(image[:, 0].mean()-committed["image_error"][:, 0].mean())
    over = chosen["image_error"]-image                              # positive: the repaired change is better than activity 42's
    dense_change = float(image[:, J.DENSE].mean()-chosen["image_error"][:, J.DENSE].mean())
    points = dict(dense_discs=bool(dense["low"] > 0), all_rows=bool(everything["low"] > 0),
                  one_disc_guard=bool(guard_all <= J.GUARD_ALL and max(guard_groups.values()) <= J.GUARD_GROUP),
                  control_guard=bool(control <= J.GUARD_CONTROL), no_loss_against_activity_42=bool(dense_change <= NO_LOSS))
    differ = np.abs(over) > 1e-9
    out = dict(
        schema="repair-judgement/1", plan=P.PLAN, change=P.CHANGE, against=P.CHOSEN_42,
        rule=dict(guard_all=J.GUARD_ALL, guard_group=J.GUARD_GROUP, guard_control=J.GUARD_CONTROL, no_loss=NO_LOSS, resamples=J.RESAMPLES, seed=J.SEED, dense_groups=list(R.DENSE)),
        mean_image_error=float(image.mean()), committed=float(committed["image_error"].mean()), activity_42_change=float(chosen["image_error"].mean()),
        dense_gain=dense, all_rows_gain=everything, one_disc_change=guard_all, one_disc_change_by_group=guard_groups, control_change=control,
        against_activity_42=dict(dense_change_of_the_mean=dense_change, dense=J.interval(over, index, J.DENSE), all_rows=J.interval(over, index),
                                 by_group={g: J.interval(over, index, [j]) for j, g in enumerate(GROUPS)},
                                 by_discs={str(c): float(over[discs == c].mean()) for c in (1, 2, 3)},
                                 rows_that_differ=int(differ.sum()), rows_that_differ_by_group={g: int(differ[:, j].sum()) for j, g in enumerate(GROUPS)},
                                 rows_better=int((over > 1e-9).sum()), rows_worse=int((over < -1e-9).sum())),
        points=points, goes_on=all(points.values()),
        area_error=dict(note="reported; it enters no rule", dense_gain=J.interval(committed["area_error"]-area, index, J.DENSE),
                        all_rows_gain=J.interval(committed["area_error"]-area, index), against_activity_42_all_rows=J.interval(chosen["area_error"]-area, index)),
        by_group={g: dict(mean=float(image[:, j].mean()), committed=float(committed["image_error"][:, j].mean()), activity_42_change=float(chosen["image_error"][:, j].mean()))
                  for j, g in enumerate(GROUPS)},
        by_discs={str(c): dict(mean=float(image[discs == c].mean()), committed=float(committed["image_error"][discs == c].mean()),
                               activity_42_change=float(chosen["image_error"][discs == c].mean())) for c in (1, 2, 3)},
        **{k: (float(v) if k == "work_units" else int(v)) for k, v in facts.items()})
    SC.write_json(P.RUN/"judge.json", out)
    with (P.RUN/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    e = J.ends
    print(f"repaired change: mean {out['mean_image_error']:.3f} | committed {out['committed']:.3f} | activity 42's change {out['activity_42_change']:.3f}")
    print(f"   1 dense {e(dense)} | 2 all {e(everything)} | 3 one disc {guard_all:+.4f} (worst group {max(guard_groups.values()):+.4f}) | 4 control {control:+.4f}"
          f" | 5 dense mean against activity 42's {dense_change:+.4f}, interval of the difference {e(out['against_activity_42']['dense'])}")
    print("  ", points, "| GOES ON", out["goes_on"])
    a = out["against_activity_42"]
    print(f"   against activity 42's change: all rows {e(a['all_rows'])} | rows that differ {a['rows_that_differ']} {a['rows_that_differ_by_group']} | better {a['rows_better']} worse {a['rows_worse']} | by discs {a['by_discs']}")
    print("   by group:", {g: (round(v["mean"], 3), round(v["activity_42_change"], 3)) for g, v in out["by_group"].items()},
          "| by discs:", {c: (round(v["mean"], 3), round(v["activity_42_change"], 3)) for c, v in out["by_discs"].items()})
    print(f"   no body {out['no_body']} | worse than empty {out['worse_than_empty']} | first body inside {out['first_body_inside']} | work {out['work_units']:.0f} | failed {out['failed']}"
          f" | births: exact scan {out['births_by_the_exact_scan']}, first-Born disc {out['births_by_the_first_born_disc']}")
    # the description on activity 40's rows: it chooses nothing
    folder = P.RUN/"changes"/P.CHANGE/"check"
    if folder.exists():
        check, theirs = R.scored("check"), saved_change(P.RUN_42/"check/changes_per_row.csv", P.CHOSEN_42, sorted(R.scenes("check")))[1]
        described = []
        for path in sorted(folder.glob("*/*/record.json")):
            group, sid = path.parent.parent.name, path.parent.name
            score, record = scored_row("check", group, sid)
            described.append(dict(group=group, scene=sid, strongest_true_material=R.discs("check", group, sid)[0][2], committed=float(check["fit", group, sid]["image_error"]),
                                  activity_42_change=float(theirs[group, sid]["image_error"]), repaired=score["image_error"], bodies=record.get("bodies"),
                                  first_birth_took=(record.get("attempts") or [{}])[0].get("proposal", {}).get("took")))
        SC.write_json(P.RUN/"description.json", dict(schema="repair-description/1", plan=P.PLAN,
                                                     note="activity 40's rows showed the fault and cannot check its repair: a description, choosing nothing", rows=described))
        print("\ndescription on activity 40's rows (committed, activity 42's change, repaired):")
        for d in described:
            print(f"   {d['scene']} {d['group']:13s} {d['committed']:.3f}  {d['activity_42_change']:.3f}  {d['repaired']:.3f} | bodies {d['bodies']} | first birth by {d['first_birth_took']}")


if __name__ == "__main__":
    main()
