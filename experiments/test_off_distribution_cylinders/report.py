"""Activity 38: the plan's reading rules as code, on the scored rows.

"Ours" is the fit alone or the selector, and every summary line names both. Each group is read on its
own; nothing is pooled across groups. Advantage in a group: the data-format check passed; the
comparator's image error minus ours has a lower end above zero against the April network, the October
network and BIM, 10 updates; no comparator failed numerically on more than 3 rows of the group; and our
mean image error is below 0.5, in the control too. Keeps its image error: the change from the control,
paired by geometry, has an upper end of at most 0.10; loses: a lower end above 0.10. Intervals are the
95% percentile interval of 10,000 paired resamples of scenes.

Beside the rules, deciding nothing: the absolute error norm of every change; the gap to the April
network's clamp line; the twin-row difference of each network; the geometries with a pair closer than
the fit can draw; the control geometries with a near-invisible disc; the area error with every disc counted.

    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/report.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import csv

import numpy as np

from experiments.test_off_distribution_cylinders import scenes as SC
from experiments.test_off_distribution_cylinders.lock_outputs import require_lock

OURS, COMPARATORS = ("fit", "selector"), ("april", "october", "bim")
METHODS = (*OURS, *COMPARATORS)
SHIFTED = tuple(g for g in SC.GROUPS if g != "control")
NOISE_GROUPS = tuple(g for g, (shift, _) in SC.GROUPS.items() if g != "control" and shift == 0)
LABEL = {"fit": "boundary fit", "selector": "selector", "april": "April network", "october": "October network",
         "bim": "BIM, 10 updates", "empty": "empty map", "april_ceiling": "truth cut off at 1.6"}
RECOVERY, KEEPS = 0.5, 0.10
RESAMPLES, SEED = 10000, SC.SEED
# permittivity groups, then the noise group: there the release also has 30%-trained weights, so it is not "off the training distribution"
WORDING = {False: {("advantage", "keeps"): "Off the training distribution, ours leads and keeps its error",
                   ("advantage", "loses"): "Ours leads there, but its own error rises",
                   ("advantage", "unresolved"): "Ours leads there, but its own error rises"},
           True: {("advantage", "keeps"): "At 30% noise, ours leads the 5%-trained weights and keeps its error",
                  ("advantage", "loses"): "At 30% noise, ours leads the 5%-trained weights, but its own error rises",
                  ("advantage", "unresolved"): "At 30% noise, ours leads the 5%-trained weights, but its own error rises"}}
PLAIN = {"no advantage shown": "No advantage shown", "does not recover": "Ours does not recover these scenes"}
NOISE_NOTE = "against the 5%-trained weights; the release's 30%-trained weights were not run"
KEYS = ("image_error", "area_error", "area_error_every_cylinder", "absolute_error_norm")
EXTRA = ("truth_contrast_norm", "smallest_gap_m", "weakest_drawn_permittivity")


def read_rows(path):
    with open(path) as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["failed"], row["numerical_failure"] = row["failed"] == "True", row["numerical_failure"] == "True"
        row["discs"] = int(row["discs"])
        for key in (*KEYS, *EXTRA):
            row[key] = float(row[key]) if row[key] not in ("", None) else np.nan
    return rows


def table(rows, group, variant="main"):
    """method -> key -> array over the scenes, in scene order; and the scenes."""
    part = [r for r in rows if r["group"] == group and r["variant"] == variant]
    scenes = sorted({r["scene"] for r in part})
    out = {}
    for method in sorted({r["method"] for r in part}):
        by_scene = {r["scene"]: r for r in part if r["method"] == method}
        if sorted(by_scene) != scenes:
            raise SystemExit(f"{group}/{variant}/{method}: not one row per scene.")
        out[method] = {key: np.array([by_scene[s][key] for s in scenes], float) for key in (*KEYS, *EXTRA)}
        for key in ("failed", "numerical_failure", "discs"):
            out[method][key] = np.array([by_scene[s][key] for s in scenes])
    return out, scenes


def interval(values, index):
    """Mean of paired values over the scenes, with the 95% percentile interval of the paired resamples."""
    values = np.asarray(values, float)
    means = values[index].mean(axis=1)
    return dict(mean=float(values.mean()), low=float(np.percentile(means, 2.5)), high=float(np.percentile(means, 97.5)))


def mean_of(values, mask):
    return float(values[mask].mean()) if mask.any() else None


def summary(block):
    out = dict(rows=int(len(block["image_error"])), failed=int(block["failed"].sum()),
               numerical_failures=int(block["numerical_failure"].sum()),
               truth_contrast_norm_mean=float(block["truth_contrast_norm"].mean()))
    for key in KEYS:
        out[key] = dict(mean=float(block[key].mean()), median=float(np.median(block[key])))
    out["image_error_by_discs"] = {str(c): float(block["image_error"][block["discs"] == c].mean()) for c in sorted(set(block["discs"].tolist()))}
    return out


def keeps(change):
    return "keeps" if change["high"] <= KEEPS else "loses" if change["low"] > KEEPS else "unresolved"


def read_group(methods, ours, index, format_passed, ceiling=None):
    """The advantage rule for one of ours in one group. `ceiling` is the clamp line's image error per scene."""
    against, readings = {}, {}
    for c in COMPARATORS:
        against[c] = {key: interval(methods[c][key]-methods[ours][key], index) for key in ("image_error", "area_error")}
        failures = int(methods[c]["numerical_failure"].sum())
        lead = against[c]["image_error"]
        readings[c] = dict(numerical_failures=failures,
                           reading=("the comparator failed numerically" if failures > SC.FAILED_ROWS and lead["low"] > 0 else
                                    "ours leads" if lead["low"] > 0 else "the comparator leads" if lead["high"] < 0 else "no clear difference"))
    mean = float(methods[ours]["image_error"].mean())
    leads = all(readings[c]["reading"] == "ours leads" for c in COMPARATORS)
    verdict = "does not recover" if mean >= RECOVERY else "advantage" if format_passed and leads else "no advantage shown"
    return dict(verdict=verdict, mean_image_error=mean, own_numerical_failures=int(methods[ours]["numerical_failure"].sum()),
                comparator_minus_ours=against, against=readings,
                clamp_line_minus_ours=None if ceiling is None else interval(ceiling-methods[ours]["image_error"], index))


def wording(verdict, group):
    """The plan's sentence for a verdict; a comparator that failed numerically is named."""
    noise = group in NOISE_GROUPS
    text = (WORDING[noise][verdict["verdict"], verdict["keeps"]] if verdict["verdict"] == "advantage" and "keeps" in verdict
            else "Ours leads on separated discs under the wide bound" if verdict["verdict"] == "advantage" else PLAIN[verdict["verdict"]])
    failed = [f"{LABEL[c]} failed numerically on {r['numerical_failures']} rows" for c, r in verdict["against"].items()
              if r["reading"] == "the comparator failed numerically"]
    return text+("; "+"; ".join(failed) if failed else "")+(f" ({NOISE_NOTE})" if noise else "")


def split(methods, mask):
    """Mean image error of every method on the scenes of a mask, and on the others."""
    return {m: dict(these=mean_of(methods[m]["image_error"], mask), others=mean_of(methods[m]["image_error"], ~mask)) for m in METHODS}


def reading(rows, format_passed, twin=None):
    tables = {group: table(rows, group) for group in SC.GROUPS}
    scenes = tables["control"][1]
    if any(t[1] != scenes for t in tables.values()):
        raise SystemExit("The groups do not hold the same scenes.")
    index = np.random.default_rng(SEED).integers(0, len(scenes), (RESAMPLES, len(scenes)))
    out = dict(scenes=len(scenes), groups={}, change_from_control={}, verdicts={}, selector_adds_to_fit={}, references={}, summary_lines={})
    for group, (methods, _) in tables.items():
        lines = table(rows, group, "reference")[0]               # the empty map and the truth cut off at 1.6
        out["groups"][group] = {m: summary(methods[m]) for m in METHODS}
        out["references"][group] = {m: summary(block) for m, block in lines.items()}
        adds = interval(methods["fit"]["image_error"]-methods["selector"]["image_error"], index)
        out["selector_adds_to_fit"][group] = dict(fit_minus_selector=adds, adds=bool(adds["low"] > 0))
        ceiling = lines["april_ceiling"]["image_error"] if "april_ceiling" in lines else None
        out["verdicts"][group] = {ours: read_group(methods, ours, index, format_passed, ceiling) for ours in OURS}
    control = tables["control"][0]
    for group in SHIFTED:
        methods = tables[group][0]
        out["change_from_control"][group] = {}
        for m in METHODS:
            change = {key: interval(methods[m][key]-control[m][key], index) for key in KEYS}
            out["change_from_control"][group][m] = dict(verdict=keeps(change["image_error"]), **change)
        for ours in OURS:
            out["verdicts"][group][ours]["keeps"] = out["change_from_control"][group][ours]["verdict"]
    for group in SC.GROUPS:
        for ours in OURS:
            out["verdicts"][group][ours]["wording"] = wording(out["verdicts"][group][ours], group)
        # both of ours in one line, so that no headline comes from the better one alone
        out["summary_lines"][group] = "; ".join(f"{LABEL[ours]}: {out['verdicts'][group][ours]['wording']}" for ours in OURS)
    # ---- report items, outside every rule ----
    gap, weakest = control["fit"]["smallest_gap_m"], control["fit"]["weakest_drawn_permittivity"]
    close, several, weak = gap < SC.CLOSE_PAIR_M, np.isfinite(gap), weakest < SC.WEAK_DISC
    out["report_items"] = dict(
        twin_rows=dict(note="each network's image error on the series row minus on the pixel-solver row of the same control scene; "
                            "to be read beside every lead over a network", paired_difference=twin),
        clamp_line=dict(note="the truth cut off at 1.6 is the lowest error a map under the April network's clamp can have; "
                             "a lead over that network at +1.0 and +2.0 is largely this line",
                        mean={g: out["references"][g]["april_ceiling"]["image_error"]["mean"] for g in SC.GROUPS if "april_ceiling" in out["references"][g]}),
        close_pairs=dict(note=f"geometries with two discs closer than {SC.CLOSE_PAIR_M} m, which the fit cannot draw apart; 'others' are the other geometries of several discs",
                         geometries=int(close.sum()), of_several_discs=int(several.sum()),
                         image_error={g: {m: dict(these=mean_of(tables[g][0][m]["image_error"], close), others=mean_of(tables[g][0][m]["image_error"], several & ~close))
                                          for m in METHODS} for g in SC.GROUPS}),
        weak_discs=dict(note=f"control geometries with a disc drawn below {SC.WEAK_DISC}: the noise follows each scene's own field, so such a disc is seen at full signal-to-noise",
                        geometries=int(weak.sum()), image_error_in_the_control=split(control, weak)),
        area_error_every_cylinder=dict(note="area error with every disc counted, down to half the weakest disc's contrast; the truth-level support changes with the group",
                                       mean={g: {m: out["groups"][g][m]["area_error_every_cylinder"]["mean"] for m in METHODS} for g in SC.GROUPS}))
    # diagnostics on the control rows only
    locked, _ = table(rows, "control", "locked")
    twin_rows, _ = table(rows, "control", "twin")
    out["control_diagnostics"] = dict(
        note="the locked activity 12 package, which knows the range 1 to 1.5; and the networks on the twin rows. Outside every rule",
        locked={m: summary(block) for m, block in locked.items()},
        wide_minus_locked={m: interval(control[m]["image_error"]-locked[m]["image_error"], index) for m in locked},
        twin={m: summary(block) for m, block in twin_rows.items()})
    return out


def show(out):
    def ends(i):
        return f"{i['mean']:+.3f} [{i['low']:+.3f}, {i['high']:+.3f}]"
    for group in SC.GROUPS:
        print(f"\n{group}: mean image error (median) | mean absolute error norm; truth's contrast norm {out['groups'][group]['fit']['truth_contrast_norm_mean']:.2f}")
        for m in METHODS:
            s = out["groups"][group][m]
            print(f"   {LABEL[m]:18s} {s['image_error']['mean']:.3f} ({s['image_error']['median']:.3f}) | {s['absolute_error_norm']['mean']:6.2f} "
                  f"| area {s['area_error']['mean']:.3f} | failed {s['failed']}, numerically {s['numerical_failures']} "
                  f"| by discs {dict((k, round(v, 3)) for k, v in s['image_error_by_discs'].items())}")
        for m, s in out["references"][group].items():
            print(f"   {LABEL[m]:18s} {s['image_error']['mean']:.3f}")
        print("   SUMMARY:", out["summary_lines"][group])
        for ours in OURS:
            v = out["verdicts"][group][ours]
            print(f"   {LABEL[ours]}, comparator minus ours:", {LABEL[c]: f"{ends(v['comparator_minus_ours'][c]['image_error'])} {v['against'][c]['reading']}" for c in COMPARATORS},
                  "| clamp line minus ours", ends(v["clamp_line_minus_ours"]) if v["clamp_line_minus_ours"] else None)
        if group != "control":
            for m in METHODS:
                c = out["change_from_control"][group][m]
                print(f"   change from control, {LABEL[m]:18s} image error {ends(c['image_error'])} {c['verdict']:10s} | absolute norm {c['absolute_error_norm']['mean']:+.2f}")
    items, d = out["report_items"], out["control_diagnostics"]
    print("\ncontrol, locked range (diagnostic):", {LABEL[m]: round(s["image_error"]["mean"], 3) for m, s in d["locked"].items()},
          "| twin rows:", {LABEL[m]: round(s["image_error"]["mean"], 3) for m, s in d["twin"].items()})
    print("close pairs:", items["close_pairs"]["geometries"], "of", items["close_pairs"]["of_several_discs"], "geometries of several discs",
          "| weak discs in the control:", items["weak_discs"]["geometries"], "geometries")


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
    out = reading(read_rows(run_root/"scores/per_row.csv"), bool(check["passed"]), twin)
    out = dict(schema="off-distribution-reading/2", plan=SC.PLAN, throwaway=bool(args.throwaway),
               note="three throwaway geometries: the code runs, the numbers are not results" if args.throwaway else None,
               freeze_sha256=SC.file_sha(SC.RUN/"freeze.json") if freeze else None,
               rules=dict(recovery_line=RECOVERY, keeps_margin=KEEPS, resamples=RESAMPLES, seed=SEED, comparators=list(COMPARATORS),
                          failed_rows_limit=SC.FAILED_ROWS, labels=LABEL, comparisons_not_corrected=len(SHIFTED)*len(OURS),
                          noise_group_note=NOISE_NOTE),
               format_check=dict(passed=check["passed"], field_control_median=check["field"]["control_median"]["as_stated"],
                                 field_numerical_failures={g: f["numerical_failures"] for g, f in check["field"]["by_group"].items()},
                                 networks={k: dict(difference=v["difference"], passes=v["passes"]) for k, v in check["networks"].items()}),
               **out)
    SC.write_json(run_root/"scores/reading.json", out)
    show(out)


if __name__ == "__main__":
    main()
