"""Activity 39, step 3: the selection rule on the driver switches, from saved maps. No fit.

Guard, on the 120 one-disc rows: a change's mean image error is not above the committed fit's by more
than 0.01 over all 120, and not by more than 0.02 in any group. Gain, on all 360 rows: the committed
fit's image error minus the change's, with the 95% interval of 10,000 resamples of the 72 geometries,
each with its five rows, seed 20261202. A change passes if the guard holds and the lower end is above
zero. Among those that pass, the lowest mean over the 360 rows; within 0.005, the one listed first.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/find_why_the_fit_drops_discs/judge.py
Rules: docs/iterations/recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/plan.md.
"""
import csv

import numpy as np

from experiments.test_off_distribution_cylinders import scenes as SC
from experiments.test_off_distribution_cylinders.score import score_map

RUN = SC.ROOT/"results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs"
ORDER = ("more_work", "second_site", "look_ahead", "joint_gain")         # the plan's list, first listed first
GUARD_ALL, GUARD_GROUP, TIE = .01, .02, .005
RESAMPLES, SEED = 10000, 20261202


def main():
    with (RUN/"floors/per_row.csv").open() as handle:
        base = {(r["group"], r["scene"]): r for r in csv.DictReader(handle)}
    with (SC.RUN/"scores/per_row.csv").open() as handle:
        selector = {(r["group"], r["scene"]): float(r["image_error"]) for r in csv.DictReader(handle) if r["variant"] == "main" and r["method"] == "selector"}
    scenes = sorted({s for _, s in base})
    groups = list(SC.GROUPS)
    discs = np.array([int(base[groups[0], s]["discs"]) for s in scenes])

    def grid(value):                                              # (72 geometries, 5 groups)
        return np.array([[value(g, s) for g in groups] for s in scenes], float)
    committed = grid(lambda g, s: float(base[g, s]["fit_image_error"]))
    april, floor = grid(lambda g, s: float(base[g, s]["april_image_error"])), grid(lambda g, s: float(base[g, s]["floor_image_error"]))
    chosen = grid(lambda g, s: selector[g, s])
    index = np.random.default_rng(SEED).integers(0, len(scenes), (RESAMPLES, len(scenes)))
    rows, out = [], dict(schema="switch-judgement/1", rule=dict(guard_all=GUARD_ALL, guard_group=GUARD_GROUP, tie=TIE, resamples=RESAMPLES, seed=SEED),
                         reference=dict(committed=float(committed.mean()), april=float(april.mean()), selector=float(chosen.mean()), floor=float(floor.mean()),
                                        committed_by_group={g: float(committed[:, i].mean()) for i, g in enumerate(groups)},
                                        april_by_group={g: float(april[:, i].mean()) for i, g in enumerate(groups)},
                                        committed_one_disc=float(committed[discs == 1].mean())), switches={})
    for switch in ORDER:
        errors, bodies, work, failed, facts = np.ones_like(committed), np.zeros(committed.shape, int), np.zeros(committed.shape), 0, {}
        for i, sid in enumerate(scenes):
            for j, group in enumerate(groups):
                folder = RUN/"changes"/switch/group/sid
                record = SC.read_json(folder/"record.json")
                with np.load(SC.RUN/"truth_scoring_only"/group/f"{sid}.npz", allow_pickle=False) as z:
                    truth = z["relative_permittivity"].astype(float)
                if record["status"] != "ok":
                    failed += 1                                   # scored as the empty map
                else:
                    errors[i, j] = score_map(SC.load_map(folder/"prediction.npz"), truth)["image_error"]
                    bodies[i, j], work[i, j] = record["bodies"], record["work_units"]
                    for a in record["attempts"]:
                        for key in ("more_work", "second_site", "look_ahead"):
                            if key in a:
                                taken = a[key].get("taken") if isinstance(a[key], dict) else a[key] == "kept"
                                facts[key+"_tried"] = facts.get(key+"_tried", 0)+1
                                facts[key+"_taken"] = facts.get(key+"_taken", 0)+int(bool(taken))
                rows.append(dict(switch=switch, group=group, scene=sid, discs=int(discs[i]), image_error=errors[i, j], committed=committed[i, j],
                                 april=april[i, j], bodies=int(bodies[i, j]), work_units=float(work[i, j])))
        gain = committed-errors
        means = gain[index].mean(axis=(1, 2))
        one = discs == 1
        guard_all = float(errors[one].mean()-committed[one].mean())
        guard_groups = {g: float(errors[one, j].mean()-committed[one, j].mean()) for j, g in enumerate(groups)}
        guard = guard_all <= GUARD_ALL and max(guard_groups.values()) <= GUARD_GROUP
        low, high = float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))
        out["switches"][switch] = dict(
            mean_image_error=float(errors.mean()), gain=dict(mean=float(gain.mean()), low=low, high=high),
            guard=dict(holds=bool(guard), one_disc_change=guard_all, by_group=guard_groups), passes=bool(guard and low > 0), failed_rows=failed,
            by_group={g: dict(mean=float(errors[:, j].mean()), gain=float(gain[:, j].mean())) for j, g in enumerate(groups)},
            by_discs={str(c): dict(mean=float(errors[discs == c].mean()), committed=float(committed[discs == c].mean()), april=float(april[discs == c].mean())) for c in (1, 2, 3)},
            rows_better=int((gain > 1e-9).sum()), rows_worse=int((gain < -1e-9).sum()), rows_same=int((np.abs(gain) <= 1e-9).sum()),
            no_body_rows=int((bodies == 0).sum()), work_units=float(work.sum()), switch_events=facts)
    passing = [s for s in ORDER if out["switches"][s]["passes"]]
    best = min((out["switches"][s]["mean_image_error"] for s in passing), default=None)
    out["passing"] = passing
    out["named_for_activity_40"] = next((s for s in passing if out["switches"][s]["mean_image_error"] <= best+TIE), None)
    SC.write_json(RUN/"judge.json", out)
    with (RUN/"changes_per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    ref = out["reference"]
    print(f"committed {ref['committed']:.3f} | April {ref['april']:.3f} | selector {ref['selector']:.3f} | floor {ref['floor']:.3f} | committed, one disc {ref['committed_one_disc']:.3f}")
    for s, b in out["switches"].items():
        print(f"\n{s}: mean {b['mean_image_error']:.3f} | gain {b['gain']['mean']:+.3f} [{b['gain']['low']:+.3f}, {b['gain']['high']:+.3f}] | guard {b['guard']['holds']} "
              f"(one disc {b['guard']['one_disc_change']:+.3f}; by group {dict((g, round(v, 3)) for g, v in b['guard']['by_group'].items())}) | PASSES {b['passes']}")
        print(f"   by group: { {g: (round(v['mean'], 3), round(v['gain'], 3)) for g, v in b['by_group'].items()} }")
        print(f"   by discs (change, committed, April): { {c: (round(v['mean'], 3), round(v['committed'], 3), round(v['april'], 3)) for c, v in b['by_discs'].items()} }")
        print(f"   rows better {b['rows_better']} worse {b['rows_worse']} same {b['rows_same']} | no body {b['no_body_rows']} | work {b['work_units']:.0f} | failed {b['failed_rows']} | {b['switch_events']}")
    print("\npassing:", passing, "| named for activity 40:", out["named_for_activity_40"])


if __name__ == "__main__":
    main()
