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
