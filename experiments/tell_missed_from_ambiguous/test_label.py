"""Checks of the open pool and of which cases Part A searches, on made-up fits."""
import json
import os
import random
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from experiments.tell_missed_from_ambiguous import label as L     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import pool as P

ROOT = Path(__file__).resolve().parents[2]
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
            assert group not in L.FIXED_GROUPS or len(cases) <= SIZES.cases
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
        assert L.schedule(tallies, L.Sizes())[::2] == (
            blocks, dict(few='full', missed=status, not_valid='full', control='full', middle='searching'))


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


class CannotBePickled(Exception):
    def __init__(self, one, two):
        super().__init__(one+two)


def fails_if_told(argument):
    if argument == 'unknown':
        raise CannotBePickled('made ', 'up')
    if argument == 'killed':
        os._exit(1)
    return argument


def test_a_task_is_tried_three_times_and_then_parked_while_the_others_go_on(tmp_path):
    results = []

    def react(name, result):
        if name is None:
            return {'a': str(tmp_path/'marks')}
        results.append(result)
        return {}

    assert P.run_open(no_memory, react, 2, free=lambda: 99.) and results == [2]
    ended, first = [], {'bad': 'unknown', 'good': 1}

    def chain(name, result):
        ended.append(name)
        return dict(first) if name is None else {'later': 2} if name == 'good' else {}

    run = lambda: P.run_part(fails_if_told, chain, 1, tmp_path, 'part', lambda n: f'fit {n}', parked=lambda name: {'without': 3})
    with pytest.raises(P.Parked, match='1 raised 3 times.*fit bad'):
        run()
    assert ended == [None, 'good', 'later', 'without']
    error, state = tmp_path/'errors'/'part_fit_bad.json', json.loads((tmp_path/'part.state.json').read_text())
    kept = json.loads(error.read_text())
    assert (kept['kind'], kept['tries']) == ('unknown', 3) and 'made up' in kept['traceback']
    assert state['parked'] == ['fit bad'] and state['ended'] == 'all fits ended but the parked ones'
    first['bad'] = 0                                          # a relaunch, and the task ends
    with pytest.raises(SystemExit) as left:
        P.finish(run)
    assert left.value.code == 0 and not error.exists() and error.with_suffix('.resolved.json').exists()


def test_exit_codes_of_a_killed_worker_and_of_parked_tasks(tmp_path):
    for argument, code in (('killed', 7), ('unknown', 8)):
        with pytest.raises(SystemExit) as left:
            P.finish(lambda: P.run_part(fails_if_told, lambda name, result: {'a': argument} if name is None else {}, 1, tmp_path, 'part', str))
        assert left.value.code == code
    (tmp_path/'stop').touch()
    with pytest.raises(SystemExit) as left:
        P.finish(lambda: P.run_part(fails_if_told, lambda name, result: {'a': 1} if name is None else {}, 1, tmp_path, 'part', str))
    assert left.value.code == 3


def test_a_case_has_one_writer_also_after_a_relaunch(tmp_path):
    sizes = L.Sizes(first_seed=0, block=1, blocks=1, starts=4, middle=3)
    middle = lambda tasks: sorted((case[0], i) for case, i in tasks if case[1] == 'middle')
    search = L.Search(tmp_path, sizes)
    assert middle(search.react(None, None)) == [(0, 0), (1, 0), (2, 0)]
    # Start 0 releases the others, also when it failed numerically and when no round opens with it.
    raised = dict(seed=1, index=0, valid=False, problem='exception')
    assert middle(search.react(((1, 'middle'), 0), raised)) == [(1, 1), (1, 2), (1, 3)]
    assert middle(search.react(((1, 'middle'), 1), finished(1))) == []
    folder = L.case_folder(tmp_path, (1, 'middle'))
    folder.mkdir(parents=True)
    L.write_json(folder/'start_0000.json', raised)
    assert middle(L.Search(tmp_path, sizes).react(None, None)) == [(0, 0), (1, 1), (1, 2), (1, 3), (2, 0)]


def default_only(kind, **changes):
    return L.Tally(done=200, default_kind=kind, default_area=1., **changes)


@pytest.mark.parametrize('group, kind, first, per_block', (('control', C.PASSES, 11, (10, 1, 9)), ('not_valid', C.INVALID, 8, (8, 8, 4))))
def test_the_fixed_samples_end_at_exactly_twenty_across_blocks(group, kind, first, per_block):
    # The two examples of the review: 11 controls a block, and 8 defaults without a valid end a block.
    tallies = {(seed, layout): default_only(kind if layout == 'many' and seed%120 < first else C.FAILS)
               for seed in range(100, 1300) for layout in L.BLOCK_LAYOUTS}
    _, rounds, status = L.schedule(tallies, L.Sizes())
    cases = [case for one in rounds[group] for case in one]
    assert tuple(map(len, rounds[group])) == per_block and status[group] == 'full'
    assert cases == [(seed, 'many') for seed in range(100, 1300) if tallies[seed, 'many'].default_kind == kind][:20]


def write_run(out, sizes, record_of):
    """A finished run on disk, from ``record_of(case, start)``."""
    out.mkdir(parents=True, exist_ok=True)
    L.write_json(out/'part_a.json', dict(sizes=L.asdict(sizes)))
    search = L.Search(out, sizes)
    waiting = search.react(None, None)
    while waiting:
        (case, index), _ = waiting.popitem()
        folder, record = L.case_folder(out, case), record_of(case, index)
        folder.mkdir(parents=True, exist_ok=True)
        L.write_json(folder/'case.json', dict(data_seconds=1.))
        L.write_json(folder/f'start_{index:04d}.json', record)
        waiting.update(search.react((case, index), record))


def test_a_short_control_group_leaves_the_pass_line_complete_and_is_reported(tmp_path):
    sizes = L.Sizes(first_seed=0, block=4, blocks=1, cases=2, round=2, starts=3, middle=1)

    def record(case, index):
        """MANY: seeds 0 and 1 are missed, 2 passes, 3 has an invalid default. FEW: every case is ambiguous."""
        seed, layout = case
        fails = layout == 'many' and seed < 2 and index == 0
        area = (1e-3, 2e-3)[index%2] if layout == 'few' else 2e-3 if fails else 1e-3
        invalid = layout == 'many' and seed == 3 and index == 0
        return dict(finished(index, count=20 if layout == 'few' else 80, misfit=1e4 if fails else 9., misfit_fine=9.), seed=seed, area=area,
                    valid=not invalid, problem='crosses itself' if invalid else None, met_budget=layout == 'few' and index == 2 or fails)

    write_run(tmp_path, sizes, record)
    result = L.collect(tmp_path)
    assert result['complete'] and result['pass_line'] == dict(missed=[[0, 'many'], [1, 'many']], ambiguous=[[0, 'few'], [1, 'few']])
    assert result['groups'] == dict(few='full', missed='full', not_valid='short', control='short', middle='full')
    assert result['group_sizes']['control'] == dict(searched=1, counted=1, wanted=2, met_budget={})
    # The fits that met the budget, by group and by the kind of their end.
    assert result['group_sizes']['missed']['met_budget'] == {C.FAILS: 2} and result['group_sizes']['few']['met_budget'] == {C.PASSES: 2}
    # A fit without a record stops the collection, which names the parked ones.
    (L.case_folder(tmp_path, (0, 'many'))/'start_0002.json').unlink()
    (tmp_path/'errors').mkdir()
    L.write_json(tmp_path/'errors'/'part_a_seed_0_many_start_2.json', dict(task='seed 0 many start 2'))
    with pytest.raises(ValueError, match='1 fits have no record.*Parked: seed 0 many start 2'):
        L.collect(tmp_path)


def test_a_parked_default_is_passed_over_until_its_record_exists(tmp_path):
    tallies = {(seed, layout): default_only(C.PASSES) for seed in range(12) for layout in L.BLOCK_LAYOUTS}
    del tallies[1, 'many']
    held, passed = (L.schedule(tallies, SIZES, over)[1]['control'] for over in ((), {(1, 'many')}))
    assert held == [] and passed == [[(0, 'many'), (2, 'many'), (3, 'many')], [(4, 'many')]]
    search = L.Search(tmp_path, SIZES)
    search.react(None, None)
    search.park(((1, 'many'), 0))
    assert search.parked == {(1, 'many')} and search.park(((0, 'many'), 3)) == {} and len(search.parked) == 1


STAND_IN = """#!/usr/bin/env bash
# In place of Python: note the call, start a child that outlives this process if asked, leave with the next code of the list.
run=$(dirname "$0")
echo "$3" >> "$run/calls"
[ -e "$run/child" ] && { sleep "$(cat "$run/child")" & }
code=$(head -1 "$run/codes"); sed -i 1d "$run/codes"
exit "${code:-0}"
"""


@pytest.fixture
def launch(request):
    """Launch Part A in a throwaway folder with a stand-in for Python: launch(codes) gives the ended process."""
    run = ROOT/'results'/'active_sensing'/'pytest_throwaway'/f'{os.getpid()}_{abs(hash(request.node.name))}'
    run.mkdir(parents=True)
    (run/'python').write_text(STAND_IN)
    (run/'python').chmod(0o755)

    def start(*codes):
        (run/'codes').write_text(''.join(f'{c}\n' for c in codes))
        (run/'calls').write_text('')
        return subprocess.run(['bash', str(ROOT/'experiments/tell_missed_from_ambiguous/launch.sh'), 'x', '1', 'a'], capture_output=True, text=True,
                              env=dict(os.environ, RUN=str(run.relative_to(ROOT)), E2_PYTHON=str(run/'python'), RELAUNCH_WAIT='0'))
    start.run = run
    yield start
    shutil.rmtree(run)


def test_the_launcher_goes_on_twice_after_a_killed_worker(launch):
    state = lambda: (launch.run/'launch.state').read_text()
    calls = lambda: (launch.run/'calls').read_text().split()
    assert launch(7, 7, 0, 0).returncode == 0 and calls() == ['run']*3+['collect'] and state().startswith('Part A done')
    assert launch(7, 7, 7, 0).returncode == 7 and calls() == ['run']*3 and state().startswith('failed at part_a with exit 7')
    (launch.run/'errors').mkdir()
    for name in ('part_a_seed_1_many_start_2.json', 'part_a_old.resolved.json'):
        (launch.run/'errors'/name).touch()
    assert launch(8).returncode == 8 and calls() == ['run'] and 'part_a_seed_1_many_start_2.json' in state() and 'old' not in state()
    assert launch(1).returncode == 1 and calls() == ['run']


def test_the_lock_is_held_while_any_process_of_the_launch_lives(launch):
    (launch.run/'child').write_text('3')
    began = time.time()
    # The launcher ends at once; the child it left behind still holds the lock.
    process = subprocess.run(['bash', '-c', 'RUN="$1" E2_PYTHON="$2" "$3" x 1 a >/dev/null 2>&1; echo $?', '-', str(launch.run.relative_to(ROOT)),
                              str(launch.run/'python'), str(ROOT/'experiments/tell_missed_from_ambiguous/launch.sh')],
                             capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=ROOT)
    assert process.stdout.strip() == '0' and time.time()-began < 3
    refused = launch(0, 0)
    assert refused.returncode == 2 and 'do not relaunch' in refused.stderr and (launch.run/'calls').read_text() == ''
    time.sleep(3.5)
    (launch.run/'child').unlink()
    assert launch(0, 0).returncode == 0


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
    # What a failed check and a start that led to no end did complete is counted, and the fit stays flagged.
    partly = L.cost([dict(unchecked, fine_solves=2), dict(raised, index=0, count=80, start_solves=1, start_seconds=.25)])
    assert (partly['fine_factorisations'], partly['fine_right_hand_sides'], partly['start_factorisations'], partly['start_right_hand_sides']) == (2, 16, 1, 8)
    assert partly['fits_with_unknown_work'] == 2 and partly['start_seconds'] == .25
    assert (total['fits'], total['fits_with_unknown_work']) == (4, 2)
    assert L.cost([finished(0, given_start=True)])['start_factorisations'] == 0          # a finite change of start 0
    assert L.row('many', raised)['factorisations'] is None and L.row('many', raised)['kind'] == C.NO_END
    assert L.row('many', unchecked)['unknown_work'] == 1 and L.row('many', unchecked)['problem'] == 'exception'
