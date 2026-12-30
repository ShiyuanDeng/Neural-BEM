"""Checks for the modal placement fit on the TG-002 geometry."""
import unittest

import numpy as np

from bem_inverse.continuation.geometry import normal_basis, resize
from bem_inverse.geometry_update_methods import slider
from experiments.benchmark import scenes


class SliderComponents(unittest.TestCase):
    def test_restricted_solve_respects_holds_and_solves_active_equations(self):
        curve = resize(scenes.truth_fixture('kite'), 7)
        update = slider.SliderUpdate(scenes.LENGTH, device='cpu')
        mask = np.tile(np.abs(curve.modes) <= 2, 2)
        mask[len(curve.modes)+curve.band+1] = False  # real first harmonic
        space = update.prepare(curve, 4, 7, active_components=mask)
        nodes = curve.nodes(space.samples)
        sample = slider.Samples(nodes.parameters, curve.modes, curve.values(space.samples, 1)/nodes.speeds,
                                nodes.speeds, normal_basis(nodes, 4)/scenes.LENGTH)
        matrix, rhs = slider.normal_equations(np, sample, update.xi)
        dc = np.vstack((space.derivatives.real, space.derivatives.imag))
        np.testing.assert_array_equal(dc[~mask], 0.)
        np.testing.assert_allclose((matrix@dc)[mask], rhs[mask], rtol=1.e-10, atol=1.e-10)
        trial, _ = slider.geometry_update(np.full(9, 1.e-5), prepared=space, settings=update)
        delta = trial.coefficients-curve.coefficients
        np.testing.assert_array_equal(np.r_[delta.real, delta.imag][~mask], 0.)
        self.assertGreater(np.linalg.norm(delta), 0.)

    def test_full_mask_matches_default_and_bad_masks_are_rejected(self):
        curve = resize(scenes.start_fixture(), 7)
        update = slider.SliderUpdate(scenes.LENGTH, device='cpu')
        mask = np.ones(2*len(curve.coefficients), bool)
        full = update.prepare(curve, 2, 7)
        masked = update.prepare(curve, 2, 7, active_components=mask)
        np.testing.assert_allclose(masked.derivatives, full.derivatives, atol=1.e-12)
        for invalid in (~mask, mask[:-1], mask.astype(int)):
            with self.assertRaises(ValueError):
                update.prepare(curve, 2, 7, active_components=invalid)


class PlacementTests(unittest.TestCase):
    def setUp(self):
        from . import adaptive_pairs as A
        self.q = A.M.circle()
        self.q[3:9] = [.003, .001, -.002, .001, .001, -.003]
        self.q[9:-1] = np.linspace(-.00025, .00025, 18)
        self.pairs = A.S.AnglePairs([(0., 0.), (40., 75.), (75., 40.)], repeated=True)

    def test_signed_physical_moves_follow_the_same_uneven_labels(self):
        from . import adaptive_pairs as A
        q = self.q
        step = np.r_[.0002*np.arange(-13, 14), .17]
        t = np.linspace(0., 2*np.pi, 241, endpoint=False)
        t += .6*np.sin(t)

        def points(v):
            # Evaluate the x and y orders independently of the fitter's basis.
            z = v[0]+1j*v[1]+v[2]*np.exp(1j*t)
            for k, (x, y) in zip((-1, -2, 2, -7, -6, -5, -4, -3, 3, 4, 5, 6), v[3:-1].reshape(-1, 2)):
                z += (x+1j*y)*np.exp(1j*k*t)
            return z

        for sign in (-1, 1):
            moved = A.physical_move(q, sign*step)
            shape = A.MF.curve(moved)
            z = np.exp(1j*np.outer(t, shape.modes)) @ shape.coefficients * A.S.LENGTH
            np.testing.assert_allclose(z, points(q)+sign*points(step), atol=1.e-16, rtol=0.)
            self.assertEqual(moved[-1], q[-1]+sign*step[-1])

    def test_trial_and_material_preserve_all_holds_including_nonzero_entries(self):
        from . import adaptive_pairs as A
        update = slider.SliderUpdate(A.S.LENGTH, device='cpu')
        for free in A.M.BANDS:
            held = A.M.held_indices(free)
            space, mapping = A.MF.prepare(self.q, held, update)
            self.assertEqual(mapping.shape, (28, free))
            np.testing.assert_array_equal(mapping[held], 0.)
            move = np.r_[np.linspace(-.0001, .0001, free-1), .02]
            after, info = A.MF.trial(self.q, move, held, space, update)
            np.testing.assert_array_equal(after[held], self.q[held])
            np.testing.assert_allclose(after, self.q+mapping@move, rtol=0., atol=2.e-17)
            self.assertGreater(info['maximum_normal_m'], 0.)
            self.assertEqual(after[-1], self.q[-1]+move[-1])
            move[-1] = -3.
            after, _ = A.MF.trial(self.q, move, held, space, update)
            self.assertEqual(after[-1], A.X.fitter.LOW+A.X.fitter.INSIDE)

    def test_modal_slider_and_log_columns_and_cost(self):
        from . import adaptive_pairs as A
        q, pairs = self.q, self.pairs
        update = slider.SliderUpdate(A.S.LENGTH, device='cpu')
        held = A.M.held_indices(16)
        space, mapping = A.MF.prepare(q, held, update)
        data, jac = A.MF.fields(q, pairs, jacobian=True, count=2, space=space)
        _, cartesian = A.MF.fields(q, pairs, jacobian=True, count=2)
        np.testing.assert_allclose(jac, cartesian@mapping, atol=1.e-12)
        np.testing.assert_array_equal(data[:, 1], data[:, 2])
        measured = data+A.T.ETA*(1.-2j)
        local = A.MF.linearize(q, pairs, measured, space, mapping)
        scales = A.L.stage_model(5).SCALES
        self.assertAlmostEqual(local.misfit, 5*data.size)
        self.assertAlmostEqual(local.penalty, np.sum((q[9:-1]/scales)**2))
        for v in (np.r_[np.linspace(-.02, .02, 15), 0.], np.eye(16)[-1]):
            def probe(h):
                moved, _ = A.MF.trial(q, h*v, held, space, update)
                y = A.MF.fields(moved, pairs, count=2)[0]
                cost = np.sum(abs((y-measured)/A.T.ETA)**2)+np.sum((moved[9:-1]/scales)**2)
                return y, cost

            h = 2.e-6
            up, plus = probe(h)
            down, minus = probe(-h)
            np.testing.assert_allclose((up-down)/(2*h), jac@v, rtol=2.e-5, atol=1.e-9)
            np.testing.assert_allclose((plus-minus)/(4*h), local.gradient@v, rtol=2.e-5)
        direction, drop = A.MF.step(q, local, mapping, .001)
        self.assertGreater(drop, 0.)
        slack, derivative = A.L.stage_model(5).speed_limits(q)
        self.assertGreaterEqual(np.min(slack+derivative@mapping@direction), -1.e-12)

    def test_early_noise_stop_still_checks_both_resolutions(self):
        from . import adaptive_pairs as A
        data = A.MF.fields(self.q, self.pairs, count=1)[0]
        result = A.M.frequency_stage(self.q, self.pairs, data)
        self.assertEqual(result['stop'], A.M.N.NOISE_STOP)
        self.assertEqual(result['trials'], 0)
        np.testing.assert_array_equal(result['q'], self.q)
        self.assertTrue(np.isfinite([result['M'], result['M_fine'], result['predicted_drop_fine']]).all())

    def test_frozen_replay_sources_match_saved_manifests(self):
        from pathlib import Path
        from bem_inverse.io import digest, read
        from .frozen_placement import adaptive_pairs, mixed_circle, recorded_path
        self.assertIs(adaptive_pairs.M, mixed_circle)
        for run in ('choose_pairs_during_each_fit', 'start_with_crossed_pairs'):
            manifest = read(Path('results/active_sensing')/('2026-12-30_'+run)/'state.json')
            for path, expected in manifest['sha256'].items():
                self.assertEqual(digest(recorded_path(path)), expected, path)
