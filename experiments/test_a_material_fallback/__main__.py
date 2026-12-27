"""Run only after launch approval, or report a completed run."""
import argparse
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    launch = commands.add_parser('run', help='Start or resume the frozen run')
    launch.add_argument('--workers', choices=range(1, 6), type=int, default=5)
    commands.add_parser('report', help='Score completed subjects with the frozen rule')
    args = parser.parse_args()
    expected = Path('/home/drdeng/miniconda3/envs/EMNerf/bin/python')
    if Path(sys.executable).resolve() != expected.resolve() or not sys.dont_write_bytecode:
        parser.error(f'Use {expected} -B.')
    from experiments.test_one_refit_after_a_failed_search.run import environment
    from . import run
    environment()
    if args.action == 'run':
        run.launch(args.workers)
    else:
        from . import scoring
        scoring.report()


if __name__ == '__main__':
    main()
