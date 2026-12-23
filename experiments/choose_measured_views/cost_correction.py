"""E1 of choose_measurements_actively: the run's costs counted again, from the fit receipts. No fit and no solve.

The results review found the tree's costs in ``summary.json`` too low, for two reasons:

- ``tree_fits.json`` took each fit's solves and reciprocal batches from its last completed stage. A fit that
  its work limit stopped inside a stage lost that stage's work. The receipt's final work record holds all of it.
- After each fit, ``candidates.run`` solves the start and the offered scene on all eight rows (``run.residuals``,
  twice) to choose the scene it returns. Those solves are in no receipt.

This reads the 744 receipts and records under ``tree/``, ``tree_fits.json``, the two score files, the two
full-gap summaries and the launch log, and writes ``cost_correction.json`` beside them. It changes no other file.
Review: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/review_results_codex.md.

    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.cost_correction --run-date 2026-12-23
"""
import argparse
import hashlib
import json
import re
from collections import Counter

from experiments.choose_measured_views import tree as T
from experiments.test_measured_fresnel_targets import fresnel_rows as R

RECEIVERS = R.RECEIVERS                                # right-hand sides of one reciprocal batch on kept factors
MODULE = "experiments/choose_measured_views/cost_correction.py"
GAPS = ("full_gap_summary.json", "full_gap_masked_summary.json")
INPUTS = ("tree_fits.json", "scores.json", "scores_masked.json", *GAPS, "launch.log")
STARTS = re.compile(r"=== (\w+) starts ")
ENDS = re.compile(r"=== (\w+) ends with exit (\d+) after (\d+) s, ")
FIT = re.compile(r"(?:hosted|lone)_tx\d+_rows\d+ (ok|kept) ")       # a fit the step made, or found with its record
COUNTING = ("A solve is one forward solve of one row: the matrix is built and factorised, and one right-hand side, the "
            "row's transmitter, is solved (region_forward.predict_regions). A material derivative is such a solve of the "
            "shifted scene. So factorisations = solves. A reciprocal batch solves one right-hand side per receiver on the "
            "factors its forward solve kept (region_forward._reciprocal_dirichlet). So right-hand sides = solves + "
            f"{RECEIVERS} x reciprocal batches. This is the counting of report.costs.")
ENDPOINT = ("candidates.run reads every row of the target, eight here, and calls run.residuals on them for the start and, "
            "when an accepted state passes the geometry limits, for the offered scene. residuals makes one forward solve "
            "per row and stores one misfit per row. They run after the fit has returned, so its work record does not "
            "count them. So a fit adds 8 solves for its start and 8 for its offered scene: 16, or 8 where no scene is "
            "offered. Counted per fit as the misfits stored in its record's relative_misfit_by_view, start plus offered.")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def total(rows, name):
    return sum(row[name] for row in rows)


def counters(work):
    """A work record's solves and reciprocal batches, summed over its categories."""
    return dict(solves=sum(work["solves"].values()), reciprocal_batches=sum(work["reciprocal_batches"].values()))


def spent(solves, batches):
    return dict(factorisations=solves, right_hand_sides=solves+RECEIVERS*batches)


def fits_of(folder):
    """Each fit of the tree: the compact record's two counters beside the receipt's final ones, and its endpoint checks."""
    compact = {row["label"]: row for row in load(folder/"tree_fits.json")["fits"]}
    out = []
    for item in T.slots():
        where, row = folder/T.folder_of(item), compact[item["label"]]
        receipt = load(where/"receipts/result.json")
        misfit = load(where/"record.json")["relative_misfit_by_view"]
        out.append(dict(label=item["label"], stop_reason=receipt["stop_reason"],
                        compact=dict(solves=row["solves"], reciprocal_batches=row["reciprocal_batches"]),
                        receipt=counters(receipt["work"]), work_units=row["work_units"],
                        receipt_work_units=receipt["work"]["work_units"], wall_seconds=row["wall_seconds"],
                        endpoint_solves=len(misfit["start"])+len(misfit["offered"] or [])))
    return out


def side(fits, name):
    """The two counters over all fits, as the compact records have them (``compact``) or the receipts (``receipt``)."""
    solves, batches = (sum(fit[name][key] for fit in fits) for key in ("solves", "reciprocal_batches"))
    return dict(solves=solves, reciprocal_batches=batches, units=solves+batches, **spent(solves, batches))


def units_check(fits):
    """Is each receipt's solves plus reciprocal batches its work units, and are those the compact record's?"""
    off = [fit["label"] for fit in fits if not sum(fit["receipt"].values()) == fit["receipt_work_units"] == fit["work_units"]]
    return dict(fits=len(fits), receipt_solves_plus_batches_equal_work_units=len(fits)-len(off), not_equal=off)


def checksum_check(folder, names):
    """Are the local files read here the ones whose checksums were committed with the run?"""
    listed = dict(reversed(line.split(maxsplit=1)) for line in (folder/"local_files.sha256").read_text().splitlines())
    return dict(files=len(names), same_as_local_files_sha256=sum(listed.get(name) == sha256(folder/name) for name in names))


def steps(folder):
    """The steps of the launch log in order: wall seconds, and the fits each one made or found with a record."""
    out, seen = [], Counter()
    for line in (folder/"launch.log").read_text().splitlines():
        if STARTS.match(line):
            seen = Counter()
        elif found := FIT.match(line):
            seen[found[1]] += 1
        elif found := ENDS.match(line):
            out.append(dict(step=found[1], exit=int(found[2]), wall_seconds=int(found[3]),
                            fits_made=seen["ok"], fits_kept=seen["kept"]))
    return out


def wall(log, *names):
    """Wall seconds of the named steps, and where they are read."""
    rows = [row for row in log if row["step"] in names]
    listed = " + ".join(f"{row['step']} {row['wall_seconds']} s" for row in rows)
    return total(rows, "wall_seconds"), f"launch.log, step end lines: {listed}"


def scoring(path):
    """One scoring pass: solves, reciprocal batches and worker seconds over its row sets, as ``report.costs`` counts them."""
    sets = list(load(path)["sets"].values())
    return dict(solves=sum(row["counts"]["forward_solves"]+row["counts"]["material_solves"] for row in sets),
                reciprocal_batches=sum(row["counts"]["reciprocal_batches"] for row in sets), seconds=total(sets, "seconds"))


def searching(folder, names):
    """The held refits of the full-gap passes, as ``report.costs`` counts them, and how many searches were recorded."""
    searches = [record for name in names for record in load(folder/name)["searches"].values()]
    done = [record["totals"] for record in searches if record.get("totals")]
    return dict(searches=len(searches), solves=total(done, "solves"), reciprocal_batches=total(done, "reciprocal_batches"),
                seconds=total(done, "fit_seconds"))


def line(work, done, wall, **where):
    """One line of the table. ``where`` says where each number is read; ``wall`` is (seconds, where)."""
    seconds = done.get("seconds")
    return dict(work=work, **spent(done["solves"], done["reciprocal_batches"]),
                worker_seconds=None if seconds is None else round(seconds, 3), wall_seconds=wall[0],
                where=dict(where, wall_seconds=wall[1]))


def scored(work, folder, name, log, step):
    return line(work, scoring(folder/name), wall(log, step),
                factorisations=f"{name}: forward_solves + material_solves of every row set",
                right_hand_sides=f"those solves + {RECEIVERS} x the reciprocal_batches of every row set",
                worker_seconds=f"{name}: seconds of every row set")


def table(folder, fits, log):
    """The review's cost table: the tree from the receipts, then the passes after it, then their sum."""
    receipts, checks = side(fits, "receipt"), total(fits, "endpoint_solves")
    final, held = "the final work record of every tree/*/*/receipts/result.json", searching(folder, GAPS)
    whole = dict(receipts, solves=receipts["solves"]+checks, seconds=total(fits, "wall_seconds"))
    rows = [line("fit receipts alone", receipts, (None, "not separated, as the worker seconds"),
                 factorisations=f"{final}: solves", right_hand_sides=f"{final}: solves + {RECEIVERS} x reciprocal batches",
                 worker_seconds="not separated: a fit's wall time includes its endpoint checks"),
            line("tree including endpoint checks", whole, wall(log, "base_check", "tree"),
                 factorisations=f"fit receipts alone + the {checks} endpoint-check solves",
                 right_hand_sides=f"fit receipts alone + the {checks} endpoint-check solves",
                 worker_seconds="tree_fits.json: wall_seconds of every fit, which runs from its start to its record"),
            scored("scores", folder, "scores.json", log, "scores"),
            scored("masked repeat", folder, "scores_masked.json", log, "scores_masked"),
            line("full gap", held, wall(log, "full_gap", "full_gap_masked"),
                 **{name: f"{' and '.join(GAPS)}: {held['searches']} searches recorded"
                    for name in ("factorisations", "right_hand_sides", "worker_seconds")})]
    names = ("factorisations", "right_hand_sides", "worker_seconds", "wall_seconds")
    return rows+[dict(work="total including masked repeat", **{name: round(total(rows[1:], name), 3) for name in names},
                      where={name: "the sum of the four lines above" for name in names})]


def correction(folder):
    fits, log = fits_of(folder), steps(folder)
    compact, receipts = side(fits, "compact"), side(fits, "receipt")
    local = [str(T.folder_of(item)/name) for item in T.slots() for name in ("receipts/result.json", "record.json")]
    return dict(run=folder.name, module_sha256=sha256(T.ROOT/MODULE),
                inputs_sha256={name: sha256(folder/name) for name in INPUTS},
                local_files=checksum_check(folder, local+["scores_masked.json"]),
                receivers_per_reciprocal_batch=RECEIVERS, counting=COUNTING, table=table(folder, fits, log),
                wall_note="Wall seconds are step times of the launch log. The pause between the two launches is not in them.",
                compact_totals_that_were_wrong=dict(compact, work_units=total(fits, "work_units")),
                receipt_totals=dict(receipts, work_units=total(fits, "receipt_work_units"),
                                    receipts=len(list(folder.glob("tree/*/*/receipts/result.json")))),
                missing_from_the_compact_totals={name: receipts[name]-compact[name] for name in receipts},
                units_check=units_check(fits),
                endpoint_checks=dict(solves=total(fits, "endpoint_solves"), rows=T.VIEWS,
                                     fits_by_solves=dict(Counter(str(fit["endpoint_solves"]) for fit in fits)), note=ENDPOINT),
                launch_steps=log, stop_reasons=dict(Counter(fit["stop_reason"] for fit in fits)),
                fits_that_differ=[{name: fit[name] for name in ("label", "stop_reason", "compact", "receipt", "work_units")}
                                  for fit in fits if fit["compact"] != fit["receipt"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    args = parser.parse_args()
    folder = T.run_folder(args.run_date)
    out = correction(folder)
    (folder/"cost_correction.json").write_text(json.dumps(out, indent=1, allow_nan=False)+"\n")
    for row in out["table"]:
        print(row["work"], row["factorisations"], row["right_hand_sides"], row["worker_seconds"], row["wall_seconds"], sep=" | ")
    print(f"{len(out['fits_that_differ'])} fits differ from their receipt; wrote {folder.name}/cost_correction.json")


if __name__ == "__main__":
    main()
