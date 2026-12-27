"""Cap, read-through and interruption checks with a fake worker."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Barrier, Event
import unittest
from unittest.mock import patch

from . import run

FIT = 'few124-A-fit-centre'
FINE = 'few124-A-fine-centre'
EDGE = 'few124-A-fit-edge'
SPEC = dict(case='few124', family='A', resolution='fit', mode='centre', q=[0.])
OUTCOME = dict(status='step limit', S=24., q=[0.])


class StoreTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.new = self.root / 'new'
        self.new.mkdir()
        self.starts = []

    def fake_worker(self, folder, _fd):
        self.starts.append(folder.parent.name)
        run.worker.atomic_json(folder / 'outcome.json', OUTCOME)
        return 'no result'

    def store(self, history=None):
        return run.TaskStore(self.new, history or {}, {FIT, FINE, EDGE}, 1, self.fake_worker)

    def test_read_through_preserves_bytes_and_terminal_outcome(self):
        old = self.root / 'old' / FIT / run.ATTEMPT
        old.mkdir(parents=True)
        run.worker.atomic_json(old / 'spec.json', SPEC)
        run.worker.atomic_json(old / 'receipt.json', OUTCOME)
        before = {p.name: p.read_bytes() for p in old.iterdir()}
        store = self.store({FIT: old})
        self.assertEqual(store.task(FIT, SPEC, -1, Event()), dict(OUTCOME, task=FIT))
        self.assertEqual(store.visited, {FIT})
        self.assertEqual(list(self.new.iterdir()), [])
        self.assertEqual({p.name: p.read_bytes() for p in old.iterdir()}, before)
        stop = Event()
        with self.assertRaisesRegex(ValueError, 'Historical input mismatch'):
            store.task(FIT, dict(SPEC, q=[1.]), -1, stop)
        self.assertTrue(stop.is_set())
        self.assertEqual(self.starts, [])

    def test_concurrent_requests_share_one_persisted_new_slot(self):
        store = self.store()
        barrier = Barrier(2)

        def request(name, spec):
            barrier.wait()
            return store.task(name, spec, -1, Event())

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {name: pool.submit(request, name, spec) for name, spec in (
                (FIT, SPEC), (FINE, dict(SPEC, resolution='fine')))}
            succeeded = []
            for name, future in futures.items():
                try:
                    self.assertEqual(future.result()['status'], 'step limit')
                    succeeded.append(name)
                except ValueError as error:
                    self.assertIn('New attempt limit', str(error))
        self.assertEqual(self.starts, succeeded)
        self.assertEqual(len(succeeded), 1)
        reopened = self.store()
        stop = Event()
        with self.assertRaisesRegex(ValueError, 'New attempt limit'):
            reopened.task(EDGE, dict(SPEC, mode='witness'), -1, stop)
        self.assertEqual(len(list(self.new.iterdir())), 1)

    def test_interrupted_reservation_counts_and_is_never_retried(self):
        (self.new / FIT).mkdir()
        store = self.store()
        for _ in range(2):
            result = store.task(FIT, SPEC, -1, Event())
            self.assertEqual(result['status'], run.INTERRUPTED)
        with self.assertRaisesRegex(ValueError, 'New attempt limit'):
            store.task(FINE, dict(SPEC, resolution='fine'), -1, Event())
        self.assertEqual(list((self.new / FIT).iterdir()), [self.new / FIT / run.ATTEMPT])
        self.assertEqual(self.starts, [])

    def test_schedule_maximum_and_launch_argument(self):
        self.assertEqual(len(run.schedule()), 288)
        self.assertEqual(run.HISTORICAL_ATTEMPTS + run.NEW_LIMIT, 288)
        with patch.object(sys, 'argv', ['run', '--launch', '--workers', '2']), patch.object(run, 'launch') as launch:
            run.main()
        launch.assert_called_once_with(2)


if __name__ == '__main__':
    unittest.main()
