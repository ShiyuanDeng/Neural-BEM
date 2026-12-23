"""E1 of choose_measurements_actively: the masking test, then the locked picks. Truth-free; no fit, no solve.

The masking test compares the run with its rerun in which every unopened row held random values
(``scores --masked``, ``full_gap --masked``): the states that pass, object 1, the rival, the scales,
every score and every pick must be the same. Only then are the picks written, with their hash, to
``picks.json``. The report refuses to score anything else.
Plan: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.picks --run-date 2026-12-23
"""
import argparse
import hashlib
import json

from experiments.choose_measured_views import full_gap as G
from experiments.choose_measured_views import rules as U
from experiments.choose_measured_views import scores as S
from experiments.choose_measured_views import tree as T

RTOL = 1e-9                                            # the two runs do the same arithmetic; this allows no real change
IGNORED = ("seconds", "fit_seconds", "mask_seed")
MODULE = "experiments/choose_measured_views/picks.py"


def differences(a, b, where="", rtol=RTOL):
    """Where two JSON values differ, beyond ``rtol`` for numbers; wall times and the seed are left out."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = [f"{where}: keys differ" ] if set(a) != set(b) else []
        for name in sorted(set(a) & set(b)):
            if name not in IGNORED:
                out.extend(differences(a[name], b[name], f"{where}/{name}", rtol))
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{where}: lengths differ"]
        return [text for index, (x, y) in enumerate(zip(a, b)) for text in differences(x, y, f"{where}[{index}]", rtol)]
    if isinstance(a, float) and isinstance(b, float):
        return [] if abs(a-b) <= rtol*max(abs(a), abs(b)) else [f"{where}: {a!r} against {b!r}"]
    return [] if a == b else [f"{where}: {a!r} against {b!r}"]


def all_paths(sets, full):
    return {rule: {str(first): U.path(rule, first, sets, full) for first in range(1, T.VIEWS+1)} for rule in U.RULES}


def masking_test(folder):
    plain = json.loads((folder/"scores.json").read_text())["sets"]
    masked = json.loads((folder/"scores_masked.json").read_text())["sets"]
    full, full_masked = G.load(folder), G.load(folder, masked=True)
    found = differences(plain, masked, "scores")
    found += differences({name: {key: value for key, value in record.items() if key not in ("fits", "refusals")}
                          for name, record in full.items()},
                         {name: {key: value for key, value in record.items() if key not in ("fits", "refusals")}
                          for name, record in full_masked.items()}, "full_gap")
    paths, paths_masked = all_paths(plain, full), all_paths(masked, full_masked)
    found += differences(paths, paths_masked, "picks")
    return dict(passed=not found, differences=found[:50], difference_count=len(found), rtol=RTOL,
                sets_compared=len(plain), searches_compared=len(full), searches_masked=len(full_masked)), paths


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    S.no_truth()
    folder = T.run_folder(args.run_date, args.throwaway)
    test, paths = masking_test(folder)
    (folder/"masking_test.json").write_text(json.dumps(test, indent=1)+"\n")
    print(f"masking test: {'passed' if test['passed'] else 'FAILED'}; {test['sets_compared']} row sets, "
          f"{test['searches_compared']} searches, {test['difference_count']} differences")
    if not test["passed"]:
        for text in test["differences"]:
            print("  ", text)
        raise SystemExit(1)
    body = json.dumps(dict(run=folder.name, paths=paths), sort_keys=True)
    record = dict(run=folder.name, module_sha256=hashlib.sha256((T.ROOT/MODULE).read_bytes()).hexdigest(),
                  paths_sha256=hashlib.sha256(body.encode()).hexdigest(), masking_test=test, paths=paths)
    (folder/"picks.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"picks locked: {record['paths_sha256']}; wrote {folder.name}/picks.json")


if __name__ == "__main__":
    main()
