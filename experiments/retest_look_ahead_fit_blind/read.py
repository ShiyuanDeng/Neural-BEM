"""Activity 40: the plan's reading rules as code, on the scored rows. No fit, no solve.

Primary: activity 39's rule on the committed fit against the look-ahead fit (gain.py).
Then activity 38's readings, by activity 38's own report.reading: the look-ahead fit and the selector on
its map take the places of the fit and the selector, and every rule, margin and wording is that code's.
One secondary line compares the two selectors. Beside the rules, deciding nothing: the committed fit and
its selector read by the same code (a repeat of activity 38 on fresh rows), what each fit drew, and the
identity check: where look-ahead kept no pair, its map must equal the committed fit's map. If a row
breaks that check, the rows are listed and the gain is also given with those rows set to the committed map.

How activity 38's import-time values are set, in order: configure() first (the run folder, the seeds,
the groups, the seven arms: see pipeline.py); then `report` is imported, which copies the scene seed
into report.SEED; then report.SEED is set back to 20261202, the rules' resampling seed. report.OURS and
report.METHODS are never changed: reading() is given rows in which the look-ahead fit is named "fit" and
the selector on its map "selector", with the committed pair's rows left out (views below).

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/retest_look_ahead_fit_blind/read.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md.
"""
import argparse

import numpy as np

from experiments.retest_look_ahead_fit_blind import gain as G
from experiments.retest_look_ahead_fit_blind import pipeline as P

SC = P.configure()
from experiments.test_off_distribution_cylinders import report as RP  # noqa: E402
from experiments.test_off_distribution_cylinders.lock_outputs import require_lock  # noqa: E402

RP.SEED = P.RESAMPLING_SEED                      # report.py takes its seed from the scene seed at import; the rule's is 20261202
PLACES = {"look_ahead": "fit", "selector_look_ahead": "selector"}       # this activity's "ours", in activity 38's places
LABEL = {"look_ahead": {"fit": "look-ahead fit", "selector": "selector on the look-ahead fit"},
         "committed": {"fit": "committed fit", "selector": "selector on the committed fit"}}
read_rows = RP.read_rows


def views(rows):
    """The scored rows as activity 38's report expects them, once per pair of ours."""
    look_ahead = [dict(r, method=PLACES.get(r["method"], r["method"])) for r in rows if r["method"] not in PLACES.values()]
    committed = [r for r in rows if r["method"] not in PLACES]
    return dict(look_ahead=look_ahead, committed=committed)


def summary_lines(reading, labels):
    """Both of ours in one line per group, under this activity's names."""
    return {group: "; ".join(f"{labels[ours]}: {verdicts[ours]['wording']}" for ours in RP.OURS)
            for group, verdicts in reading["verdicts"].items()}


def readings(rows, format_passed, twin=None):
    """The primary answer, the secondary line, and activity 38's readings for each pair of ours."""
    if RP.SEED != P.RESAMPLING_SEED or G.SEED != P.RESAMPLING_SEED:
        raise SystemExit("The resampling seed is not the rules' 20261202.")
    groups, out = list(SC.GROUPS), {}
    out["primary"] = G.read(rows, groups)
    out["under_selector"] = G.under_selector(rows, groups)
    for name, view in views(rows).items():
        out[name] = RP.reading(view, format_passed, twin)
        out[name]["summary_lines"] = summary_lines(out[name], LABEL[name])
        out[name]["labels"] = LABEL[name]
    out["committed"]["repeat_of_activity_38"] = "a repeat of activity 38 on these rows; it enters no headline of this activity"
    return out


def drawn(run_root, scenes):
    """What each fit drew, from its own records, and the identity check. Diagnostics."""
    out = {m: dict(rows=0, failed=0, no_body=0, bodies={}, work_units=0., seconds=0.) for m in P.FITS}
    pairs, different, checked = dict(tried=0, kept=0, rows_with_a_kept_pair=0), [], 0
    for group in SC.GROUPS:
        for sid in scenes:
            committed = SC.map_folder(run_root, "fit", group, sid)
            ahead = SC.map_folder(run_root, "look_ahead", group, sid)
            records = {"fit": committed/"result.json", "look_ahead": ahead/"record.json"}
            for method, path in records.items():
                block = out[method]
                block["rows"] += 1
                record = SC.read_json(path) if path.exists() else {}
                if record.get("status") in (None, "failed") or not SC.map_file(run_root, method, group, sid).exists():
                    block["failed"] += 1
                    continue
                count = record["bodies"] if method == "look_ahead" else (len(record["scene"]["interfaces"]) if record.get("scene") else 0)
                block["no_body"] += count == 0
                block["bodies"][str(count)] = block["bodies"].get(str(count), 0)+1
                block["work_units"] += float(record.get("work_units") or 0)
                block["seconds"] += float(record.get("seconds") or record.get("wall_seconds") or 0)
                if method == "look_ahead":
                    pairs["tried"] += record["pairs_tried"]
                    pairs["kept"] += record["pairs_kept"]
                    pairs["rows_with_a_kept_pair"] += record["pairs_kept"] > 0
                    if record["pairs_kept"] == 0 and SC.map_file(run_root, "fit", group, sid).exists():
                        checked += 1
                        if not np.array_equal(SC.load_map(SC.map_file(run_root, "fit", group, sid)), SC.load_map(SC.map_file(run_root, "look_ahead", group, sid))):
                            different.append(f"{group}/{sid}")
    return dict(note="from each fit's own records; diagnostics", fits=out, pairs=pairs,
                identity_check=dict(note="on every row where look-ahead kept no pair, its map must equal the committed fit's map",
                                    rows_checked=checked, rows_different=different, holds=not different))


def ends(i):
    return f"{i['mean']:+.3f} [{i['low']:+.3f}, {i['high']:+.3f}]"


def show(out):
    p, s = out["primary"], out["under_selector"]
    print(f"PRIMARY: {p['wording']}. Gain {ends(p['gain'])} over {p['rows']} rows; committed {p['committed_mean']:.3f}, look-ahead {p['look_ahead_mean']:.3f}")
    print(f"   guard {'holds' if p['guard']['holds'] else 'FAILS'}: one-disc change {p['guard']['one_disc_change']:+.4f}; by group "
          f"{ {g: round(v, 4) for g, v in p['guard']['by_group'].items()} }")
    print(f"   rows better {p['rows_better']}, worse {p['rows_worse']}, same {p['rows_same']} | area error gain {ends(p['area_error']['gain'])}")
    print("   by group:", {g: ends(v["gain"]) for g, v in p["by_group"].items()})
    print("   by discs:", {c: round(v["gain"], 3) for c, v in p["by_discs"].items()})
    print(f"SECONDARY: {s['wording']}. {ends(s['gain'])}; selector on committed {s['selector_on_committed_mean']:.3f}, on look-ahead {s['selector_on_look_ahead_mean']:.3f}")
    for name in ("look_ahead", "committed"):
        block, labels = out[name], out[name]["labels"]
        print(f"\n===== activity 38's readings, {name.replace('_', '-')} pair" + (" (a repeat of activity 38; no headline)" if name == "committed" else ""))
        for group in SC.GROUPS:
            means = {(labels.get(m) or RP.LABEL[m]): round(block["groups"][group][m]["image_error"]["mean"], 3) for m in RP.METHODS}
            print(f"{group}: {means}")
            print("   SUMMARY:", block["summary_lines"][group])
            for ours in RP.OURS:
                v = block["verdicts"][group][ours]
                print(f"   {labels[ours]}, comparator minus ours:",
                      {RP.LABEL[c]: f"{ends(v['comparator_minus_ours'][c]['image_error'])} {v['against'][c]['reading']}" for c in RP.COMPARATORS})
            if group != "control":
                print("   change from control:", {(labels.get(m) or RP.LABEL[m]): f"{ends(c['image_error'])} {c['verdict']}"
                                                  for m, c in block["change_from_control"][group].items()})
            adds = block["selector_adds_to_fit"][group]
            print(f"   selector adds to its fit: {ends(adds['fit_minus_selector'])} {'yes' if adds['adds'] else 'not shown'}")
    if "drawn" in out:
        d = out["drawn"]
        print("\nwhat the fits drew:", {m: dict(no_body=b["no_body"], bodies=b["bodies"], failed=b["failed"], work=round(b["work_units"])) for m, b in d["fits"].items()},
              "| pairs", d["pairs"], "| identity check:", d["identity_check"]["rows_checked"], "rows,", len(d["identity_check"]["rows_different"]), "different",
              d["identity_check"]["rows_different"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    freeze = SC.require_freeze(run_root)
    require_lock(run_root)
    check = SC.read_json(run_root/"format_check.json")
    if not args.throwaway and not check["passed"]:
        raise SystemExit("The data-format check failed: nothing is read.")
    twin = {name: block["twin"]["paired_difference"] for name, block in check["networks"].items()}
    rows = read_rows(run_root/"scores/per_row.csv")
    out = readings(rows, bool(check["passed"]), twin)
    out["drawn"] = drawn(run_root, sorted({r["scene"] for r in rows}))
    broken = out["drawn"]["identity_check"]["rows_different"]
    if broken:                                                    # beside the primary, never instead of it
        again = G.read(rows, list(SC.GROUPS), as_committed=broken)
        out["drawn"]["identity_check"]["gain_with_those_rows_set_to_the_committed_map"] = {k: again[k] for k in ("gain", "guard", "holds", "wording")}
    head = dict(plan=P.PLAN, throwaway=bool(args.throwaway),
                note="three throwaway geometries: the code runs, the numbers are not results" if args.throwaway else None,
                freeze_sha256=SC.file_sha(P.RUN/"freeze.json") if freeze else None,
                format_check=dict(passed=check["passed"], field_control_median=check["field"]["control_median"]["as_stated"],
                                  networks={k: dict(difference=v["difference"], passes=v["passes"]) for k, v in check["networks"].items()}))
    rules = dict(recovery_line=RP.RECOVERY, keeps_margin=RP.KEEPS, resamples=RP.RESAMPLES, seed=RP.SEED, comparators=list(RP.COMPARATORS),
                 failed_rows_limit=SC.FAILED_ROWS, noise_group_note=RP.NOISE_NOTE)
    SC.write_json(run_root/"scores/primary.json", dict(
        schema="retest-primary/1", **head, rule=dict(resamples=G.RESAMPLES, seed=G.SEED, guard_all=G.GUARD_ALL, guard_group=G.GUARD_GROUP),
        primary=out["primary"], under_selector=out["under_selector"], drawn=out["drawn"]))
    SC.write_json(run_root/"scores/reading.json", dict(schema="retest-reading/1", **head, ours=out["look_ahead"]["labels"], rules=rules, **out["look_ahead"]))
    SC.write_json(run_root/"scores/reading_committed.json", dict(schema="retest-reading/1", **head, ours=out["committed"]["labels"], rules=rules, **out["committed"]))
    show(out)


if __name__ == "__main__":
    main()
