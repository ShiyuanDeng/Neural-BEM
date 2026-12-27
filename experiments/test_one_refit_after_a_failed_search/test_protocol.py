"""Tests use hand-written shapes and stubbed phases. They run no physics."""
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import unittest
from unittest.mock import Mock, patch

import numpy as np

from experiments.test_one_refit_after_a_failed_search import arms, budget, cases, run, scoring
from experiments.tell_missed_from_ambiguous import checks, line_scene


def receipt(decision, cpu=1.0, status='done', **fields):
    return dict(status=status, value=dict(decision=decision, **fields), cpu_seconds=cpu,
                cpu_is_lower_bound=False, work=dict.fromkeys(budget.WORK_KEYS, 0))


class ProtocolTests(unittest.TestCase):
    def test_e2_noise_scale_uses_both_components(self):
        clean = np.array([[1 + 7j, -1 - 7j]])
        draws = np.array([[[1.0, -2.0], [-3.0, 4.0]]])
        rng = Mock()
        rng.standard_normal.return_value = draws
        save_truth = Mock()
        state = line_scene.State.circle(0.12j, 0.03, 10)
        with patch.object(cases, 'draw_shape', return_value=(state, [])), patch.object(
                cases.line_data, 'clean_fields', return_value=(clean, 0.0)), patch.object(
                cases, 'stream', return_value=rng):
            generated = cases.generate('within', 0, save_truth)
        self.assertAlmostEqual(generated['eta'], 0.25)
        np.testing.assert_allclose(cases.Observations.from_record(generated).data,
                                   clean + 0.25 * (draws[..., 0] + 1j * draws[..., 1]))
        rng.standard_normal.assert_called_once_with((1, 2, 2))

    def test_hand_written_geometry_membership_and_margins(self):
        circle = line_scene.State([0, 0, 0, 0, 0.12j, 0.03, 0, 0, 0], 10)
        self.assertIsNone(cases.geometry_problem(circle))
        outside = circle.coefficients.copy()
        outside[0] = 0.002 + 0.001j
        self.assertIsNone(cases.geometry_problem(line_scene.State(outside, 10)))
        for name in ('A', 'C', 'D'):
            with self.assertRaisesRegex(ValueError, 'outside the family'):
                arms.family.numbers(line_scene.State(outside, 10), arms.family.FAMILIES[name])
        outside[0] = 0.012
        self.assertIsNotNone(cases.geometry_problem(line_scene.State(outside, 10)))

    def test_rescue_only_for_failed_default_with_state_and_time(self):
        endpoint = {'state': {}}
        self.assertTrue(arms.rescue_allowed(receipt(checks.FAILS, end=endpoint)))
        self.assertFalse(arms.rescue_allowed(receipt(checks.PASSES, end=endpoint)))
        self.assertFalse(arms.rescue_allowed(receipt(checks.FAILS)))
        self.assertFalse(arms.rescue_allowed(receipt(checks.FAILS, cpu=arms.CAP, end=endpoint)))
        self.assertFalse(arms.rescue_allowed(receipt(checks.FAILS, status='timeout', end=endpoint)))

    def test_single_projection_and_refit(self):
        start = line_scene.State.circle(0.12j, 0.03, 10)
        with patch.object(arms.family, 'nearest', return_value=([1], 0.001)) as nearest:
            with patch.object(arms, 'family_fit', return_value=dict(decision=checks.FAILS)) as fit:
                result = arms.rescue_fit('observations', {'state': start.record()})
        nearest.assert_called_once()
        fit.assert_called_once_with('observations', [1])
        self.assertEqual(result['projection_gap_m'], 0.001)

    def test_cold_start_outside_permittivity_support_is_counted_without_refit(self):
        start = line_scene.State.circle(0.12j, 0.03, 4.1)
        observations = cases.Observations(np.ones((5, 8), complex), 0.1)
        with patch.object(arms.many_starts, 'default_start', return_value=start), patch.object(
                arms.refit, 'refit', side_effect=AssertionError('invalid start must not fit')):
            cold = arms.cold_fit(observations)
        record = receipt(cold['decision'], problem=cold['problem'])
        scored = scoring.score([record], None)
        row = dict(data_status='done', data_cost=0.0, data_cost_lower_bound=False,
                   data_work=dict.fromkeys(budget.WORK_KEYS, 0),
                   arms={name: scored for name in arms.ARMS})
        summary = scoring.cohort_summary([row])
        self.assertEqual(scored['outcome'], scoring.ABSTENTION)
        self.assertEqual(scored['cpu_seconds'], 1.0)
        self.assertEqual(summary['arms']['cold']['invalid_start_problems'], {'permittivity out of range': 1})
        self.assertIn('Out-of-range A start permittivity', scoring.render({'within': summary}))

    def test_resume_reuses_default_and_leaves_only_the_remaining_rescue_budget(self):
        observed = []
        data = dict(status='done', value=dict(real=[[1.0]], imag=[[0.0]], eta=0.1))
        stored = receipt(checks.FAILS, cpu=85.5, end={'state': {}})

        def phase(_folder, name, cap, operation):
            observed.append((name, cap))
            return {'data': data, 'default': stored}.get(name)

        with TemporaryDirectory() as folder, patch.object(run, 'phase', side_effect=phase):
            with patch.object(cases, 'generate', side_effect=AssertionError('generation is forbidden')):
                run.subject((Path(folder), 'within', 0))
        self.assertEqual(observed, [('data', 120), ('default', 120), ('rescue', 34.5), ('cold', 120)])

    def test_resume_records_interrupted_call_and_does_not_repeat(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / 'default.started').touch()
            rows = [dict(event='start', call=1, kind='factorisation', columns=0, cpu=1.0),
                    dict(event='done', call=1, cpu=2.0),
                    dict(event='start', call=2, kind='forward_rhs', columns=8, cpu=2.1)]
            (path / 'default.work.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))
            with patch.object(budget, 'execute', side_effect=AssertionError('duplicate phase')):
                result = run.phase(path, 'default', 120, None)
                self.assertEqual(run.phase(path, 'default', 120, None), result)
            self.assertEqual(result['status'], 'interrupted')
            self.assertEqual(result['work']['factorisation_done'], 1)
            self.assertEqual(result['work']['forward_rhs_interrupted'], 8)
            self.assertTrue(result['cpu_is_lower_bound'])
            self.assertTrue((path / 'default.work.jsonl').exists())
            self.assertFalse((path / 'default.work.jsonl.gz').exists())

    def test_completed_journal_archives_losslessly_and_phase_resumes(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            journal = path / 'cold.work.jsonl'
            raw = b'{"event":"start","call":1,"kind":"factorisation","columns":0,"cpu":1}\n'
            raw += b'{"event":"done","call":1,"cpu":2}\n'

            def fake_execute(log, _seconds, _operation):
                log.write_bytes(raw)
                result = receipt(checks.PASSES)
                result['work'], _ = budget.work_summary(log)
                return result

            with patch.object(budget, 'execute', side_effect=fake_execute) as execute:
                result = run.phase(path, 'cold', 120, None)
                self.assertEqual(run.phase(path, 'cold', 120, None), result)
                execute.assert_called_once()
            self.assertFalse(journal.exists())
            self.assertEqual(gzip.decompress((path / 'cold.work.jsonl.gz').read_bytes()), raw)
            self.assertEqual(budget.work_summary(journal), (result['work'], 2.0))

    def test_manifest_pins_reused_scoring_modules(self):
        sources = run.manifest()['source']
        for file in ('truth.py', 'readings.py'):
            self.assertIn(f'experiments/refit_stuck_cases/{file}', sources)

    def test_cpu_expiry_is_an_abstention(self):
        def busy_cpu():
            end = monotonic() + 0.4
            while monotonic() < end:
                pass
            self.fail('CPU timer failed to interrupt the loop')

        with TemporaryDirectory() as folder:
            timed = budget.execute(Path(folder) / 'phase.work.jsonl', 0.03, busy_cpu)
        self.assertEqual(timed['status'], 'timeout')
        self.assertEqual(scoring.score([timed], None)['reason'], 'timeout')

    def test_ledger_keeps_failed_forward_and_interrupted_factorisation(self):
        def fail():
            raise ValueError('synthetic forward failure')

        with TemporaryDirectory() as folder:
            path = Path(folder) / 'phase.work.jsonl'
            with patch.object(budget.forward, 'solve', fail), patch.object(
                    budget.a4_fields, 'lu_factor', budget.limit_expired):
                def fake_operation():
                    with self.assertRaisesRegex(ValueError, 'synthetic forward failure'):
                        budget.forward.solve()
                    budget.a4_fields.lu_factor(None)

                result = budget.execute(path, 10, fake_operation)
            self.assertEqual(result['status'], 'timeout')
            self.assertEqual(result['work']['nodal_forward_failed'], 1)
            self.assertEqual(result['work']['factorisation_interrupted'], 1)
            self.assertIn('synthetic forward failure', path.read_text())

    def test_scoring_uses_identical_thresholds_and_charges_both_phases(self):
        state = line_scene.State.circle(0.12j, 0.03, 10)
        wrong = line_scene.State.circle(0.12j, 0.05, 10)
        old = receipt(checks.FAILS, cpu=110)
        good = receipt(checks.PASSES, cpu=9, end={'state': state.record()})
        bad = receipt(checks.PASSES, cpu=9, end={'state': wrong.record()})
        self.assertEqual(scoring.score([old, good], state)['outcome'], scoring.RECOVERED)
        self.assertEqual(scoring.score([old, good], state)['cpu_seconds'], 119)
        self.assertEqual(scoring.score([old, bad], state)['outcome'], scoring.WRONG)
        good['cpu_seconds'] = 10
        self.assertEqual(scoring.score([old, good], state)['reason'], 'timeout')

    def test_paired_claim_uses_discordance_and_wrong_return_bound(self):
        old = [scoring.ABSTENTION] * 100
        wrong = scoring.paired(old, old, scoring.WRONG)
        self.assertLess(wrong['decision_upper'], 0.05)
        self.assertGreater(wrong['interval'][1], 0)
        few = [scoring.RECOVERED] * 9 + old[9:]
        many = [scoring.RECOVERED] * 30 + old[30:]
        self.assertFalse(scoring.gain_supported(scoring.paired(old, few, scoring.RECOVERED), wrong))
        self.assertTrue(scoring.gain_supported(scoring.paired(old, many, scoring.RECOVERED), wrong))
        harmful = [scoring.WRONG] + old[1:]
        self.assertFalse(scoring.gain_supported(scoring.paired(old, many, scoring.RECOVERED),
                                                scoring.paired(old, harmful, scoring.WRONG)))


if __name__ == '__main__':
    unittest.main()
