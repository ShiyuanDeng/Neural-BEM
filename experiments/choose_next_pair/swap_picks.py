"""The swapped-picks control (the coordinator, 26 December 05:30 UTC): each shape gets the pairs a rule picked for ANOTHER shape.

Owner: investigator-pairs. It reads the rows of a finished run and writes, for the arm ``given:<name>`` of ``run_round``,
the whole pair sequence of each seed: the sequence the rule's arm ended with on the seed ``shift`` places further on in the
run's seed list (round the end). Start pairs, noise, starts and the carried answer stay the shape's own. If the rule beats
the fixed layout but not its own swapped picks, its gain is a better spread of pairs and no adaptation to the shape.

    python -m experiments.choose_next_pair.swap_picks <run> <arm> [--shift 37] [--out <file>]
"""
import argparse
import json

from . import report as P
from .run_round import OUT


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('arm')
    parser.add_argument('--shift', type=int, default=37)
    parser.add_argument('--out')
    args = parser.parse_args()
    rows = [r for r in P.read(args.name) if r['arm'] == args.arm]
    last = max(r['step'] for r in rows)
    own = {r['seed']: r['pairs'] for r in rows if r['step'] == last}
    seeds = sorted(own)
    if args.shift % len(seeds) == 0:
        raise SystemExit('The shift gives every shape its own picks.')
    swapped = {seed: own[seeds[(k+args.shift) % len(seeds)]] for k, seed in enumerate(seeds)}
    same = sum(swapped[seed] == own[seed] for seed in seeds)
    out = args.out or str(OUT/args.name/f'swapped_{args.arm.replace("@", "_at_").replace("/", "_or_").replace(":", "_")}.json')
    open(out, 'w').write(json.dumps({str(seed): pairs for seed, pairs in swapped.items()}))
    print(f'{len(seeds)} shapes, shift {args.shift}, {same} with the same sequence as their own -> {out}')


if __name__ == '__main__':
    main()
