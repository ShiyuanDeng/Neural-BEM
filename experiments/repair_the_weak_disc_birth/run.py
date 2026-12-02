"""Activity 43: run the repaired change with activity 42's driver.

Default: the 360 development rows (activity 38's). --describe: geometries g015 and g007 of activity 40's
rows in all five groups, as a description only; those rows showed the fault and cannot check its repair.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/repair_the_weak_disc_birth/run.py [--describe] [--check] --workers 6
Rules: docs/iterations/recover_multiple_interfaces/43_repair_the_weak_disc_birth/plan.md.
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

from experiments.repair_the_weak_disc_birth import repair as P  # noqa: E402

R = P.install()
from experiments.start_bodies_inside_dense_discs import driver as D  # noqa: E402

DESCRIBED = ("g015", "g007")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--describe", action="store_true")
    parser.add_argument("--check", action="store_true", help="activity 39's 24 check rows only, as a code test; they are part of the 360")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.describe:
        jobs = [("check", g, s, P.RULE, P.ACCEPT, None) for s in DESCRIBED for g in R.GROUPS]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for done in pool.map(D.one, jobs):
                print(*done, flush=True)
        return
    sys.argv = [D.__file__, "--birth", P.RULE, "--accept", P.ACCEPT, "--workers", str(args.workers), *(["--check"] if args.check else [])]
    D.main()


if __name__ == "__main__":
    main()
