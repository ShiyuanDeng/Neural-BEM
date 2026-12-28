"""Scattered readings at arbitrary angles. Clean predictions and noise stay outside the picker."""
from functools import partial

import numpy as np

from bem_inverse import Execution, Observation, PointSourceAcquisition, Problem, fit
from bem_inverse.continuation import forward as nodal
from bem_inverse.forward_solvers import modal_muller
from bem_inverse.io import curve_from
from bem_inverse.material import MaterialUnknown
from bem_inverse.real_only_policy import RealOnlyPolicy

from . import fitter as X
from . import scene as S
from . import table as T

CPU = Execution(device='cpu', frequency_threads=1)
FIT = X.Settings(device='cpu')
TRACE, REFINED, NODAL = 64, 96, 512


def acquisition(pairs):
    """The A3–A4 point-source path with only the scattered signal, in package units."""
    tx, rx = pairs.positions().T / S.LENGTH
    return PointSourceAcquisition(np.column_stack((tx.real, tx.imag)), np.column_stack((rx.real, rx.imag)),
                                  paired=True, allow_coincident_scattered=True)


def context(cutoff):
    return modal_muller.ModalMuller(CPU, modal_muller.ModalSettings(
        trace_cutoff=cutoff, coefficient_workspace=2*cutoff))


def fields(curve, contrast, pairs, physics):
    """Modal predictions at exactly these Tx and Rx positions. Shape (frequencies, pairs)."""
    antennas = acquisition(pairs)
    blank = np.ones(antennas.data_shape)
    token = physics.resolution_profile(curve.band)['production']
    return np.array([modal_muller.forward_solve(
        curve, Observation(S.wavenumber(f)*S.LENGTH, antennas, blank, f), contrast, token, context=physics
    ).prediction for f in S.FREQUENCIES_HZ])


def noise(scene_index, repeat, count=6):
    """A common random draw by measurement number for the three arms, including same-site readings."""
    generator = np.random.default_rng([20261228, scene_index, repeat])
    real, imag = generator.standard_normal((count, 2, len(S.FREQUENCIES_HZ))).transpose(1, 2, 0)
    return T.ETA*(real + 1j*imag)


class Ring:
    """Simulate only readings requested so far. Cache clean values, never the noise of another draw."""

    def __init__(self, curve, contrast):
        self.curve, self.contrast = curve, contrast
        self.physics = context(TRACE)
        self.clean = {}

    def signal(self, pairs):
        keys = list(map(tuple, pairs.degrees))
        new = [key for key in keys if key not in self.clean]
        if new:
            values = fields(self.curve, self.contrast, S.AnglePairs(new), self.physics)
            self.clean.update(zip(new, values.T))
        return np.column_stack([self.clean[key] for key in keys])

    def measure(self, pairs, draw):
        return self.signal(pairs) + draw[:, :len(pairs.degrees)]

    def check(self):
        """Compare every used pair and explicit coincidence, near-site and off-grid probes."""
        selected = list(self.clean)
        probes = [(27.25, 27.25), (0.000001, 359.999999), (12.375, 14.203125)]
        pairs = S.AnglePairs(list(dict.fromkeys(selected + probes)))
        coarse = self.signal(pairs)
        refined = fields(self.curve, self.contrast, pairs, context(REFINED))
        antennas = acquisition(pairs)
        reference = np.array([nodal.solve(self.curve, S.wavenumber(f)*S.LENGTH, self.contrast,
                                          antennas, NODAL, execution_backend='cpu').prediction
                              for f in S.FREQUENCIES_HZ])

        def errors(mask):
            def relative(other):
                norms = np.linalg.norm(other[:, mask], axis=1)
                return float(np.max(np.linalg.norm((coarse-other)[:, mask], axis=1)/norms))
            return dict(count=int(np.sum(mask)), refinement=relative(refined), nodal=relative(reference))

        distance = np.diff(pairs.degrees, axis=1).ravel()
        gap = np.minimum(distance, 360.-distance)
        groups = dict(selected=errors(np.arange(len(gap)) < len(selected)), same_site=errors(gap == 0),
                      near=errors((gap > 0) & (gap < 10)), all_pairs=errors(np.ones(len(gap), bool)))
        ok = all(max(d['refinement'], d['nodal']) <= T.TOLERANCE for d in groups.values())
        return dict(passed=ok, groups=groups, probes=probes, tolerance=T.TOLERANCE)


class _Warmup(RealOnlyPolicy):
    """Retain just the standard lowest-frequency band-1 stage before the study's ten-parameter fit."""

    def operations(self, problem, physics):
        return super().operations(problem, physics)[:1]


def fit_measured(initial, pairs, data, eta=T.ETA):
    """One centred start. Only measured values reach the warm-up and the original ring fitter."""
    antennas = acquisition(pairs)
    lowest = S.FREQUENCIES_HZ[0]
    first = Observation(S.wavenumber(lowest)*S.LENGTH, antennas, data[0], lowest, sigma_real_imag=eta)
    physics = context(T.TRACE_CUTOFF)
    warm = fit(Problem(initial, (first,), None, 2., length_unit_m=S.LENGTH),
               solver='modal_muller', execution=CPU, physics=physics,
               forward_solve=partial(modal_muller.forward_solve, context=physics),
               geometry_update='slider', material=MaterialUnknown(),
               policy=_Warmup(prefix_frequencies_hz=(), prefix_quotas=()))
    if warm['outcome'] not in ('COMPLETED_SCHEDULE', 'NOISE_DISCREPANCY_REACHED'):
        raise RuntimeError(f"Warm-up failed: {warm['outcome']} {warm['detail']}")
    state = S.State(curve_from(warm['final_curve']).coefficients*S.LENGTH,
                    S.BACKGROUND_PERMITTIVITY*warm['final_contrast'])
    start = S.numbers(state)
    start[-1] = np.clip(start[-1], X.LOW+X.INSIDE, X.HIGH-X.INSIDE)
    record, = X.fit(pairs, data, eta, start[None], FIT)
    stage = warm['stages'][0]
    record['warmup'] = dict(contrast=warm['final_contrast'], stop=stage['stop'], steps=stage['accepted_steps'],
                            seconds=stage['seconds'], initial_q=start)
    return record
