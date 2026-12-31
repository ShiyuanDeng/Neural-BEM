"""Activity 44 checks on the sealed activity 42 records. No new fits."""
import unittest
from unittest.mock import patch

import numpy as np

from . import replay_link_timing as T


class ReplayTests(unittest.TestCase):
    def test_arrivals_and_visible_rows(self):
        self.assertEqual(T.schedule(True), [(1, 3), (2, 3), (2, 4), (3, 4), (4, 4),
                                            (5, 4), (5, 5), (5, 6)])
        self.assertEqual(T.schedule(False), [(1, 3), (2, 3), (3, 3), (4, 3), (5, 3),
                                             (5, 4), (5, 5), (5, 6)])
        obs = T.read(T.observations('star', 'combined', 4))
        expected = T.R.readings(obs)[:2]
        obs['real'][2:] = obs['imag'][2:] = [None]*3
        pairs, data = T.prefix(obs, 2)
        np.testing.assert_array_equal(data, expected)
        np.testing.assert_array_equal(pairs.degrees, obs['pairs'])

    def test_ceiling_reuse(self):
        for shape in T.R.A.SHAPES:
            for arm in ('combined', 'measured_fixed'):
                pairs, data = T.prefix(T.read(T.observations(shape, arm, 4)), 2)
                end = T.read(T.R.OUT/shape/arm/'stage_3.json')
                self.assertEqual(T.same_first_release(end, pairs, data),
                                 (shape, arm) != ('star', 'measured_fixed'))
                end['trial_log'][0]['move'][0] += 1e-9
                self.assertFalse(T.same_first_release(end, pairs, data))

    def test_saved_cells_need_no_fit_or_choice(self):
        T.inputs()
        with patch.object(T.R, 'slider_stage', side_effect=AssertionError), \
             patch.object(T.R, 'choose', side_effect=AssertionError):
            for (design, cell), arm in T.SAVED.items():
                record = dict(shape='star', design=design, cell=cell)
                T.replay(None, record)
                self.assertEqual(record['saved_cell'], arm)
                self.assertEqual(record['choice_seconds'], 0.)
                self.assertEqual(record['iterations'], T.read(T.R.OUT/'star'/arm/'return.json')['iterations'])
