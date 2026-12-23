"""Data of one case: clean nodal fields of the exact truth curve, then seeded noise.

Generator: the nodal Kress solver (CPU reference kernels) at two node counts that must agree; the
finer one is kept. The fits use another route (modal Muller), so data and fits never share settings.

A case is (seed, traces). The noise size eta is one real number, 5% of the RMS of the clean real
data of the case's own traces. The noise of a trace depends on the seed and the trace alone, so a
trace added later (``Case.measure``) keeps the old data unchanged, and it uses the case's own eta.
"""
from dataclasses import dataclass

import numpy as np

from bem_inverse.continuation import forward as F

from . import line_scene as S
from .line_fit import acquisition, package_curve, package_wavenumber

NODES, TOLERANCE, NOISE_FRACTION = (128, 256), 1e-8, 0.05


def clean_fields(state, traces):
    """Nodal scattered field, axes (frequency, trace), and the doubling difference. Refuses a failed check."""
    fields = [np.array([F.solve(package_curve(state), package_wavenumber(f), state.permittivity/S.BACKGROUND_PERMITTIVITY,
                                acquisition(traces), nodes, execution_backend='cpu').prediction
                        for f in S.FREQUENCIES_HZ]) for nodes in NODES]
    difference = float(np.max(np.linalg.norm(fields[0]-fields[1], axis=1)/np.linalg.norm(fields[1], axis=1)))
    if not difference <= TOLERANCE:
        raise ValueError(f'The clean data failed the doubling check: {difference:.2e} > {TOLERANCE:.0e}.')
    return fields[1], difference


def unit_noise(seed, traces):
    """Standard normal real and imaginary parts, axes (frequency, trace), fixed by the seed and each trace."""
    draws = np.random.default_rng([20261223, 2, seed]).standard_normal(
        (len(S.TRANSMITTER_X), len(S.RECEIVER_X), len(S.FREQUENCIES_HZ), 2))
    chosen = np.array([draws[t, r] for t, r in S.check_traces(traces)])
    return (chosen[..., 0]+1j*chosen[..., 1]).T


@dataclass(frozen=True, eq=False)
class Case:
    """One case. The search may read ``traces``, ``data`` and ``eta``; ``truth`` and ``clean`` are for scoring."""
    seed: int
    traces: tuple
    data: np.ndarray            # y: complex, (frequency, trace)
    eta: float                  # standard deviation of one real number
    truth: S.State
    clean: np.ndarray
    doubling: float
    rejected_draws: int

    def measure(self, traces):
        """Noisy data of any traces of this scene, at this case's eta."""
        return clean_fields(self.truth, traces)[0]+self.eta*unit_noise(self.seed, traces)


def make_case(seed, traces):
    traces = S.check_traces(traces)
    truth, rejected = S.draw_truth(seed)
    clean, doubling = clean_fields(truth, traces)
    eta = NOISE_FRACTION*float(np.sqrt(np.mean(np.abs(clean)**2)/2))
    return Case(seed, traces, clean+eta*unit_noise(seed, traces), eta, truth, clean, doubling, rejected)
