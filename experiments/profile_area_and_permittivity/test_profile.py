"""No-fit checks using fabricated geometry, residuals and work events."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from experiments.quantify_shape_uncertainty import family as F, refit as R

from . import profile as P
from .run import profile_side
from .worker import count_work


class ConstraintTests(unittest.TestCase):
    def test_maps_and_derivatives_in_both_families(self):
        for family in (F.A, F.D):
            q = np.array([0.01, 0.13, 0.03, 0.004, 0.002, 0.003, 0.001, *([0.002, 0.001] if family == F.D else []),
                          np.log(10.)])
            for quantity in ('area', 'permittivity'):
                with self.subTest(family=family, quantity=quantity):
                    target = P.log_value(q, family, quantity) + 0.1
                    constraint = P.Constraint(family, quantity, target)
                    free = constraint.start(q)
                    held, tangent = constraint.expand(free)
                    self.assertAlmostEqual(P.log_value(held, family, quantity), target, places=11)
                    differences = []
                    for step in np.eye(len(free)) * 1e-7:
                        up, _ = constraint.expand(free + step)
                        down, _ = constraint.expand(free - step)
                        differences.append((up - down) / 2e-7)
                    np.testing.assert_allclose(tangent, np.array(differences).T, atol=1e-8)

    def test_constrained_descent_on_fabricated_residual(self):
        q = np.array([0., 0.12, 0.03, 0.001, 0., 0., 0., np.log(9.)])
        optimum = q.copy()
        optimum[0] = 0.005
        constraint = P.Constraint(F.A, 'permittivity', np.log(10.))
        scales = np.diag([100.] * 7 + [1.])

        def evaluate(trial, jacobian):
            residual = scales @ (trial - optimum)
            return R.Point(F.state(trial, F.A), S=residual @ residual, r=residual,
                           J=scales if jacobian else None)

        result = P.minimize(constraint, q, evaluate, lambda *_: None)
        self.assertEqual(result['status'], 'converged')
        self.assertAlmostEqual(result['S'], (np.log(10.) - np.log(9.)) ** 2, places=6)
        self.assertEqual(result['q'][-1], constraint.target)
        capped = P.minimize(constraint, q, evaluate, lambda *_: None, max_steps=0)
        self.assertEqual(capped['status'], 'step limit')

    def test_invalid_initial_geometry_gets_no_score(self):
        q = np.array([0., 0.12, 0.03, 0., 0., 0., 0., np.log(9.)])
        constraint = P.Constraint(F.A, 'permittivity', np.log(61.))

        def evaluate(trial, jacobian):
            return R.Point(F.state(trial, F.A), problem=F.problem(trial, F.A))

        answer = P.minimize(constraint, q, evaluate, lambda *_: None)
        self.assertEqual(answer['status'], 'invalid')
        self.assertIsNone(answer['S'])


class ProfileTests(unittest.TestCase):
    def exercise_side(self, fail=None):
        origin = [0., 0.12, 0.03, 0., 0., 0., 0., np.log(9.)]
        centre = dict(q=origin, status='converged', S=20.)
        calls = []

        def task(name, resolution, mode, q, *, quantity, target):
            calls.append(name)
            offset = target - origin[-1]
            return dict(status='invalid' if name == fail else 'converged',
                        S=None if name == fail else centre['S'] + (offset / 0.01) ** 2,
                        q=None if name == fail else q[:-1] + [target])

        result = profile_side(task, F.A, 'permittivity', 'fit', 1, centre, origin, 0.01, 0.01)
        return result, calls

    def test_first_crossing_is_refined(self):
        result, calls = self.exercise_side()
        self.assertEqual(result['status'], 'bracketed')
        self.assertEqual(len(calls), 6 + 5)
        inner, outer = result['bracket']
        self.assertLess(inner['rise'], P.CUTOFF)
        self.assertGreaterEqual(outer['rise'], P.CUTOFF)
        self.assertLessEqual(outer['offset'] - inner['offset'], 0.0046 / 32 + 1e-12)
        self.assertEqual(P.width_bounds(result['bracket'], result['bracket']),
                         [2 * inner['offset'], 2 * outer['offset']])

    def test_grid_gap_blocks_bracket_even_with_later_values(self):
        result, calls = self.exercise_side('grid2')
        self.assertEqual(result['status'], 'gap before crossing')
        self.assertIsNone(result['bracket'])
        self.assertEqual(len(calls), 6)

    def test_bisection_gap_preserves_last_bracket(self):
        result, _ = self.exercise_side('bisect1')
        self.assertEqual(result['status'], 'gap during bisection')
        self.assertIsNotNone(result['bracket'])

    def test_work_distinguishes_failed_and_interrupted_calls(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'work.bin'
            path.write_bytes(b'afaxabrbyb')
            work = count_work(path, traces=4)
        self.assertEqual(work['factorisations'], 1)
        self.assertEqual(work['forward_right_hand_sides'], 4)
        self.assertEqual(work['reciprocal_right_hand_sides'], 4)
        self.assertEqual(work['failed_solves'], 1)
        self.assertEqual(work['failed_reciprocal_solves'], 1)
        self.assertEqual(work['unfinished_forward'], 1)
        self.assertEqual(work['unfinished_reciprocal'], 1)


if __name__ == '__main__':
    unittest.main()
