"""The task runner: order, dependencies, and a memory guard that also holds the first submission."""
import time

import pytest

from experiments.fit_space_time_shapes.parallel import guarded_map, run_tasks


def stamp(name):
    return name, time.time()


def test_guarded_map_keeps_the_order():
    assert guarded_map(abs, [-3, 2, -1, 0], workers=2, minimum_free_gb=0.0) == [3, 2, 1, 0]


def test_a_task_starts_after_the_task_it_waits_for():
    results = run_tasks(stamp, dict(table='table', penalty='penalty', other='other'), 3,
                        after=dict(table='penalty'), minimum_free_gb=0.0, poll_seconds=0.01)
    assert results['table'][1] >= results['penalty'][1]
    assert set(results) == {'table', 'penalty', 'other'}


def test_the_guard_holds_the_first_task_until_memory_is_free():
    readings = iter([1.0, 1.0, 1.0])            # three readings below the limit, then plenty
    calls = []

    def free():
        calls.append(time.time())
        return next(readings, 100.0)

    messages = []
    results = run_tasks(stamp, dict(a='a'), 2, minimum_free_gb=8.0, poll_seconds=0.01, free=free, log=messages.append)
    assert len(calls) == 4 and results['a'][1] >= calls[3]
    assert len(messages) == 1 and 'memory guard' in messages[0]


def test_the_guard_holds_again_after_an_idle_period():
    state = dict(started=0)

    def free():                                 # free for the first task, then short twice, then free again
        state['started'] += 1
        return 100.0 if state['started'] in (1,) or state['started'] > 3 else 1.0

    results = run_tasks(stamp, dict(first='first', second='second'), 1, after=dict(second='first'),
                        minimum_free_gb=8.0, poll_seconds=0.01, free=free)
    assert state['started'] >= 4 and results['second'][1] >= results['first'][1]


def test_unknown_or_circular_waits_are_refused():
    with pytest.raises(ValueError):
        run_tasks(stamp, dict(a='a'), 1, after=dict(a='missing'), minimum_free_gb=0.0)
    with pytest.raises(RuntimeError):
        run_tasks(stamp, dict(a='a', b='b'), 1, after=dict(a='b', b='a'), minimum_free_gb=0.0, poll_seconds=0.01)
