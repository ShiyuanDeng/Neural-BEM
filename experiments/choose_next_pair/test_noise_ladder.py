"""Exercise the stage controls without fitting a benchmark row."""
from collections import Counter
import unittest
from unittest.mock import patch

import numpy as np
from . import noise_ladder as N


class NoiseLadderTests(unittest.TestCase):
    def test_review_split(self):
        labels = Counter(N.cohort((s, r, n)) for s in N.W.SHAPES for r in N.W.DRAWS for n in N.W.COUNTS)
        assert labels == dict(reviewed=14, new=21, control=12, probed=1)

    def test_stop_at_entry_does_not_fake_a_drop_or_stop_the_last_stage(self):
        def check(q, pairs, data):
            step = N.L.stage_model(len(data)).step
            values = (1.21*2*data.size, 1000., None, None)
            drop = step(q, values, 0.)[1]
            return dict(stop='normal', first=drop, end=step(q, values, 0.)[1])

        self.enterContext(patch.object(N.L, 'continue_from', check))
        for n in range(1, 6):
            model = N.L.stage_model(n)
            def proposal(*args):
                return None, 2.
            self.enterContext(patch.object(model, 'step', proposal))
            fit = N.stage(None, None, np.zeros((n, 3)))
            assert fit['first'] == (0. if n < 5 else 2.)
            assert fit['stop'] == (N.NOISE_STOP if n < 5 else 'normal')
            assert fit['end'] == 2. and model.step is proposal

    def test_circle_holds_shape_and_singular_trial_counts_as_failed(self):
        model = N.L.stage_model(1)

        def trial(x, values, damping):
            if damping == .001:
                raise np.linalg.LinAlgError('Singular matrix')
            assert not values[2][3:-1].any()
            return np.ones(28), 1.

        def check(q, pairs, data):
            values = (100., 100., np.ones(28), np.eye(28))
            assert model.step(q, values, .001) == (None, np.inf)
            move, _ = model.step(q, values, .01)
            np.testing.assert_array_equal(move, np.r_[1., 1., 1., np.zeros(24), 1.])
            return {}

        self.enterContext(patch.object(model, 'step', trial))
        self.enterContext(patch.object(N.L, 'continue_from', check))
        fit = N.stage(None, None, np.zeros((1, 3)), circle_only=True)
        assert fit['singular'] == dict(trials=1, checks=0)
        assert model.step is trial

    def test_bad_field_rejects_only_a_trial(self):
        model = N.L.stage_model(1)

        def check(q, pairs, data):
            with self.assertRaises(FloatingPointError):
                model.evaluate(q)
            model.step(q, (100., 100., None, None), .001)
            assert model.evaluate(q)[1] == np.inf
            with self.assertRaises(FloatingPointError):
                model.evaluate(q, fine=True)
            return {}

        self.enterContext(patch.object(model, 'step', return_value=(np.zeros(28), 0.)))
        self.enterContext(patch.object(model, 'evaluate', side_effect=FloatingPointError('bad field')))
        self.enterContext(patch.object(N.L, 'continue_from', check))
        fit = N.stage(np.zeros(28), None, np.zeros((1, 3)))
        assert len(fit['failed_field_trials']) == 1
