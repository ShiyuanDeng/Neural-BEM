"""Checks of the open pool and of which cases Part A searches, on made-up fits."""
import random
import time

import pytest

from experiments.tell_missed_from_ambiguous import label as L     # first: limits the threads
from experiments.tell_missed_from_ambiguous import pool as P

SIZES = L.Sizes(first_seed=0, block=12, blocks=3, cases=4, round=3, starts=6, middle=5)


def made_up(seed, layout, index, world):
    """A fake record. Every property of a case is drawn from the world, the case and the start alone."""
    case, fit = random.Random(f'{world} {seed} {layout}'), random.Random(f'{world} {seed} {layout} {index}')
    chance, spread = case.choice((0., .3, .9)), case.choice((1., 1.6))
    good, count = fit.random() < chance, 20 if layout == 'few' else 80
    misfit = .5*count if good else 1e4
    return dict(seed=seed, index=index, valid=True, problem=None, misfit=misfit, misfit_fine=misfit, count=count,
                area=fit.choice((1., spread)))


def play(world, order, tmp_path):
    """Run the whole search with fits ending in the given order; return the cases searched and the status."""
    search, waiting, chooser = L.Search(tmp_path, SIZES), {}, random.Random(order)
    waiting.update(search.react(None, None))
    while waiting:
        keys = list(waiting)
        key = keys[0] if order == 'first' else keys[-1] if order == 'last' else chooser.choice(keys)
        del waiting[key]
        waiting.update(search.react(key, made_up(*key[0], key[1], world)))
    return L.schedule(search.tallies, SIZES), search.issued


@pytest.mark.parametrize('world', range(12))
def test_the_cases_searched_do_not_depend_on_which_fit_ends_first(world, tmp_path):
    reference = play(world, 'first', tmp_path)
    for order in ('last', 1, 2, 3):
        assert play(world, order, tmp_path) == reference


def test_rounds_follow_the_plan(tmp_path):
    for world in range(12):
        (blocks, rounds, status), issued = play(world, 'first', tmp_path)
        tallies = {}
        for (case, index) in sorted(issued):
            tallies.setdefault(case, L.Tally()).add(made_up(*case, index, world))
        for group in L.GROUPS:
            cases = [case for one in rounds[group] for case in one]
            assert cases == sorted(cases) and all(tallies[case].done == SIZES.starts for case in cases)
            hits = [sum(L.counted(group, c, tallies, SIZES)[0] for one in rounds[group][:n] for c in one)
                    for n in range(len(rounds[group])+1)]
            # A round opened only while the earlier ones were short, and a group ends full or without cases.
            assert all(hit < SIZES.cases for hit in hits[:-1])
            assert status[group] == ('full' if hits[-1] >= SIZES.cases else 'short')
            assert status[group] == 'full' or blocks == SIZES.blocks
        defaults = {case for case, index in issued if index == 0}
        assert defaults == {(seed, layout) for seed in range(blocks*SIZES.block) for layout in ('few', 'many')} | {
            (seed, 'middle') for seed in range(5)}
        assert rounds['middle'] == [[(seed, 'middle') for seed in range(5)]]


def test_a_slow_fit_does_not_hold_back_a_round_that_is_needed_anyway(tmp_path):
    search = L.Search(tmp_path, SIZES)
    waiting = search.react(None, None)
    never = ((0, 'few'), 5)                        # this fit does not end; every FEW fit so far fails the check
    while any(key != never for key in waiting):
        key = next(k for k in waiting if k != never)
        del waiting[key]
        waiting.update(search.react(key, dict(made_up(*key[0], key[1], 0), misfit=1e4)))
    assert never in waiting and len(L.schedule(search.tallies, SIZES)[1]['few']) == 12


def test_test_seeds_need_the_flag():
    import argparse
    parser = argparse.ArgumentParser()
    L.add_sizes(parser)
    with pytest.raises(SystemExit):
        L.read_sizes(parser, parser.parse_args([]))
    assert L.read_sizes(parser, parser.parse_args(['--test-seeds'])) == L.Sizes()
    assert L.read_sizes(parser, parser.parse_args(['--first-seed', '0', '--block', '20', '--blocks', '5'])).block == 20


def work(argument):
    time.sleep(argument)
    return argument


def test_the_pool_adds_tasks_as_results_arrive_and_stops_on_request(tmp_path):
    seen = []

    def react(name, result):
        if name is None:
            return {'slow': .6, 'first': 0.}
        seen.append(name)
        return {'second': 0.} if name == 'first' else {'third': 0.} if name == 'second' else {}

    assert P.run_open(work, react, 2, free=lambda: 99.) and seen == ['first', 'second', 'third', 'slow']
    seen.clear()
    order = iter([{'low': 0., 'a': 0., 'b': 0.}])

    def once(name, result):
        seen.append(name)
        return next(order, {})

    assert P.run_open(work, once, 1, free=lambda: 99., filler=lambda name: name == 'low') and seen == [None, 'a', 'b', 'low']
    seen.clear()
    stop = tmp_path/'stop'
    stop.touch()
    assert not P.run_open(work, react, 2, free=lambda: 99., stopped=stop.exists) and seen == []
