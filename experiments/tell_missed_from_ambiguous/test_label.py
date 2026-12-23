"""Checks of the open pool and of which cases Part A searches, on made-up fits."""
import json
import random
import time
from pathlib import Path

import pytest

from experiments.tell_missed_from_ambiguous import label as L     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import pool as P

SIZES = L.Sizes(first_seed=0, block=12, blocks=3, cases=4, round=3, starts=6, middle=5)


def made_up(seed, layout, index, world):
    """A fake record. Every property of a case is drawn from the world, the case and the start alone."""
    case, fit = random.Random(f'{world} {seed} {layout}'), random.Random(f'{world} {seed} {layout} {index}')
    chance, spread = case.choice((0., .3, .9)), case.choice((1., 1.6))
    good, count = fit.random() < chance, 20 if layout == 'few' else 80
    misfit = (.5+.1*fit.random())*count if good else 1e4
    valid = index > 0 or case.random() < .7
    return dict(seed=seed, index=index, valid=valid, problem=None if valid else 'crosses itself', misfit=misfit, misfit_fine=misfit,
                count=count, area=fit.choice((1., spread)) if index else case.choice((1., 1.6)))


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
            for case in cases:
                records = [made_up(*case, i, world) for i in range(SIZES.starts)]
                assert C.end_kind(records[0]) in L.GROUP_KINDS[group]
                if group == 'missed':            # the scheduler counts what the label says
                    assert L.counted(group, case, tallies, SIZES)[0] == (C.label('many', records, starts=SIZES.starts)['label'] == 'missed')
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


def test_a_rare_group_opens_blocks_up_to_the_seed_limit():
    def tally(seed, layout, every):
        ended = L.Tally(done=200, default_kind=C.PASSES, default_area=1., best=(1., 1, 1.), passing=5, low=1., high=2. if layout == 'few' else 1.)
        if layout == 'many' and seed%5 < 2:
            ended.default_kind = C.INVALID if seed%5 else C.FAILS
            ended.default_area = 2. if seed%every == 0 else 1.
        return ended
    for every, blocks, status in ((50, 8, 'full'), (100, 10, 'short')):                   # 20 strictly missed cases need 1,000 or 2,000 seeds
        tallies = {(seed, layout): tally(seed, layout, every) for seed in range(100, 1300) for layout in L.BLOCK_LAYOUTS}
        assert L.schedule(tallies, L.Sizes())[::2] == (blocks, dict(few='full', missed=status, not_valid='full', control='full'))


def test_test_seeds_need_the_flag():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=Path('run'))
    L.add_sizes(parser)
    with pytest.raises(SystemExit):
        L.read_sizes(parser, parser.parse_args([]))
    assert L.read_sizes(parser, parser.parse_args(['--test-seeds'])) == L.Sizes() and L.Sizes().block*L.Sizes().blocks == 1200
    with pytest.raises(SystemExit):
        L.read_sizes(parser, parser.parse_args(['--test-seeds', '--out', 'x_throwaway/run']))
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


def no_memory(path):
    """Fails with a memory error until the file holds enough marks."""
    marks = Path(path).read_text() if Path(path).exists() else ''
    Path(path).write_text(marks+'x')
    if len(marks) < 2:
        raise MemoryError('made up')
    return len(marks)


def always_fails(argument):
    raise OSError('no space left')


def test_an_infrastructure_error_is_run_again_twice_and_then_ends_the_run(tmp_path):
    results = []

    def react(name, result):
        if name is None:
            return {'a': str(tmp_path/'marks')}
        results.append(result)
        return {}

    assert P.run_open(no_memory, react, 2, free=lambda: 99.) and results == [2]
    with pytest.raises(P.InfrastructureError, match='fit a failed 3 times, last with OSError: no space left'):
        P.run_part(always_fails, lambda name, result: {'a': 0} if name is None else {}, 1, tmp_path, 'part', lambda n: f'fit {n}')
    assert 'a relaunch runs the fit again' in json.loads((tmp_path/'part.state.json').read_text())['ended']


def finished(index, kind=C.PASSES, **changes):
    record = dict(seed=1, index=index, valid=True, problem=None, misfit=70., misfit_fine=70., count=80, area=1e-3, outcome='x', stop='y', stages=[],
                  seconds=2., fine_seconds=.5, cap_hits=0, state=dict(permittivity=8.), given_start=False, peak_memory_mb=500.,
                  work=dict(factorisations=100, forward_right_hand_sides=800, reciprocal_right_hand_sides=300))
    return dict(record, **changes)


def test_work_counts_the_fine_check_and_the_default_start_and_flags_the_unknown():
    invalid = finished(1, valid=False, problem='crosses itself')
    unchecked = finished(2, fine_problem='exception')
    del invalid['misfit_fine'], unchecked['misfit_fine']
    raised = dict(seed=1, index=3, valid=False, problem='exception')
    total = L.cost([finished(0), invalid, unchecked, raised])
    assert (total['factorisations'], total['fine_factorisations'], total['start_factorisations']) == (300, 5, 1)
    assert total['all_factorisations'] == 306 and total['all_forward_right_hand_sides'] == 2400+5*8+8
    assert (total['fits'], total['fits_with_unknown_work']) == (4, 2)
    assert L.cost([finished(0, given_start=True)])['start_factorisations'] == 0          # a finite change of start 0
    assert L.row('many', raised)['factorisations'] is None and L.row('many', raised)['kind'] == C.NO_END
    assert L.row('many', unchecked)['fine_factorisations'] is None and L.row('many', unchecked)['problem'] == 'exception'
