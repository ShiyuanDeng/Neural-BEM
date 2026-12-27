"""Verify routing, scores and frozen inputs without drawing shapes or fitting."""
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import numpy as np

from experiments.tell_missed_from_ambiguous import checks, line_scene
from experiments.test_one_refit_after_a_failed_search import budget, cases as prior_cases

from experiments.test_a_material_fallback import arms, cases, run, scoring


def receipt(decision, seconds, status='done', **fields):
    return dict(status=status, cpu_seconds=seconds, cpu_is_lower_bound=False,
                value=dict(decision=decision, **fields), work=dict.fromkeys(budget.WORK_KEYS, 0))


class ProtocolTests(unittest.TestCase):
    def test_new_seed_streams_do_not_use_prior_entropy(self):
        self.assertNotEqual(cases.ENTROPY, prior_cases.ENTROPY)
        with patch.object(cases.np.random, 'SeedSequence') as seed, patch.object(
                cases.np.random, 'default_rng'):
            cases.stream('outside', 11, 1)
        seed.assert_called_once_with(cases.ENTROPY, spawn_key=(1, 11, 1))

    def test_noise_matches_e2_component_scale_using_stub_fields(self):
        clean = np.array([[1 + 7j, -1 - 7j]])
        draws = np.array([[[1.0, -2.0], [-3.0, 4.0]]])
        rng = Mock()
        rng.standard_normal.return_value = draws
        save_truth = Mock()
        state = line_scene.State.circle(0.12j, 0.03, 10)
        with patch.object(cases, 'draw_shape', return_value=(state, [])), patch.object(
                cases.prior.line_data, 'clean_fields', return_value=(clean, 0.0)), patch.object(
                cases, 'stream', return_value=rng) as stream:
            data = cases.generate('within', 1, save_truth)
        self.assertAlmostEqual(data['eta'], 0.25)
        np.testing.assert_allclose(prior_cases.Observations.from_record(data).data,
                                   clean + 0.25 * (draws[..., 0] + 1j * draws[..., 1]))
        self.assertNotIn('state', data)
        save_truth.assert_called_once_with(dict(state=state.record(), rejected=[]))
        stream.assert_called_once_with('within', 1, 1)

    def test_trigger_at_either_side_and_no_trigger_at_limits(self):
        state = line_scene.State.circle(0.12j, 0.03, 10).record()
        for material, trigger in ((4.1, True), (4.2, False), (8., False), (60., False), (61., True)):
            with self.subTest(material=material):
                q = np.array([0, 0.12, 0.03, 0., 0., 0., 0., np.log(material)])
                with patch.object(arms.family, 'nearest', return_value=(q, 0.001)) as nearest:
                    projection = arms.project(dict(state=state))
                nearest.assert_called_once()
                self.assertEqual(projection['material_trigger'], trigger)
                if trigger:
                    self.assertEqual(projection['problem'], 'permittivity out of range')

    def test_repair_changes_only_start_material_and_checks_other_constraints(self):
        q = [0, 0.12, 0.03, 0., 0., 0., 0., np.log(70.)]
        with patch.object(arms.prior, 'family_fit', return_value={'decision': checks.FAILS}) as fit:
            arms.fit_projected('observed', dict(q=q), 'fallback')
        fitted_q = fit.call_args.args[1]
        self.assertEqual(fitted_q[:-1], q[:-1])
        self.assertTrue(isclose(np.exp(fitted_q[-1]), 8.0))
        self.assertTrue(isclose(np.exp(q[-1]), 70.0))
        invalid_q = [*q[:2], -0.03, *q[3:]]
        with patch.object(arms.prior.refit, 'refit', side_effect=AssertionError('invalid geometry must not fit')):
            result = arms.fit_projected('observed', dict(q=invalid_q), 'fallback')
        self.assertEqual(result['problem'], 'radius not positive')

    def test_runner_executes_one_eligible_phase_with_remaining_cpu(self):
        state = line_scene.State.circle(0.12j, 0.03, 10).record()
        generated = receipt('data', 2, real=[[1.]], imag=[[0.]], eta=.1)
        failed = receipt(checks.FAILS, 85.0, end=dict(state=state))
        scenarios = [
            (receipt(checks.PASSES, 85.0, end=dict(state=state)), None, []),
            (failed, receipt('projection ready', 4, material_trigger=False), [('projection', 35), ('rescue', 31)]),
            (failed, receipt('invalid A start', 4, material_trigger=True), [('projection', 35), ('fallback', 31)]),
            (failed, receipt('projection ready', 35, status='timeout'), [('projection', 35)]),
        ]
        for default, projection, expected in scenarios:
            with self.subTest(expected=expected):
                seen = []

                def fake_phase(_folder, name, limit, _operation):
                    seen.append((name, limit))
                    return dict(data=generated, default=default, projection=projection).get(name)

                with TemporaryDirectory() as tmp, patch.object(run.prior, 'phase', side_effect=fake_phase):
                    run.subject((Path(tmp), 'within', 0))
                self.assertEqual(seen, [('data', 120), ('default', 120), *expected])

    def test_scoring_keeps_shared_receipts_and_exposes_new_wrong_returns(self):
        shape = line_scene.State.circle(0.12j, .03, 10)
        wrong = line_scene.State.circle(0.12j, .05, 10)
        default = receipt(checks.FAILS, 60, end=dict(state=shape.record()))
        projection = receipt('invalid A start', 2, material_trigger=True, problem='permittivity out of range')
        repaired = receipt(checks.PASSES, 8, end=dict(state=wrong.record()))
        phases = {'projection.json': projection, 'fallback.json': repaired, 'truth.json': {'state': shape.record()}}
        with patch.object(scoring.storage, 'read_record', side_effect=lambda path: phases[path.name]) as reader:
            routes, trigger = scoring.load_routes(Path('fixture'), default)
            row = scoring.subject_scores(Path('fixture'), (receipt('data', 3), routes, trigger))
        self.assertEqual([call.args[0].name for call in reader.call_args_list],
                         ['projection.json', 'fallback.json', 'truth.json'])
        self.assertIs(routes['hybrid'][0], routes['material_fallback'][0])
        self.assertIs(routes['hybrid'][1], routes['material_fallback'][1])
        summary = scoring.cohort_summary([row])
        self.assertEqual(summary['triggers'], {'triggered': 1})
        self.assertEqual(summary['new_returns'], dict(recovered=0, wrong=1, total=1))
        self.assertEqual(summary['new_return_rates']['new returns'],
                         {scoring.prior.RECOVERED: 0., scoring.prior.WRONG: 1.})
        self.assertEqual(summary['arms']['hybrid']['cpu_seconds'], 62)
        self.assertEqual(summary['arms']['material_fallback']['cpu_seconds'], 70)
        self.assertFalse(summary['comparisons']['material_fallback vs hybrid']['supports_gain'])

    def test_passing_default_needs_no_projection_or_fit_for_scoring(self):
        default = receipt(checks.PASSES, 2, end=dict(state={}))
        with patch.object(scoring.storage, 'read_record', side_effect=AssertionError('unexpected phase read')):
            routes, trigger = scoring.load_routes(Path('fixture'), default)
        self.assertEqual(trigger, 'no eligible failed default')
        self.assertTrue(all(route[0] is default and len(route) == 1 for route in routes.values()))


if __name__ == '__main__':
    unittest.main()
