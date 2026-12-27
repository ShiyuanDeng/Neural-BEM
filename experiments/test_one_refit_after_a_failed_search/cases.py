"""Independently seeded shapes and observations for the MANY layout."""
from dataclasses import dataclass

import numpy as np

from experiments.tell_missed_from_ambiguous import line_data, line_scene as scene

COHORTS = ('within', 'outside')
SUBJECTS = 100
TRACES = scene.LAYOUTS['many']
ENTROPY = (20261227, 0xB3A691C7, 0xE05AF421)


@dataclass(frozen=True)
class Observations:
    data: np.ndarray
    eta: float
    traces: tuple = TRACES

    @property
    def count(self):
        return 2 * self.data.size

    @classmethod
    def from_record(cls, record):
        return cls(np.asarray(record['real']) + 1j * np.asarray(record['imag']), record['eta'])


def stream(cohort, ordinal, purpose):
    return np.random.default_rng(np.random.SeedSequence(
        ENTROPY, spawn_key=(COHORTS.index(cohort), ordinal, purpose)))


def geometry_problem(state):
    problem = scene.state_problem(state)
    if problem:
        return problem
    band = len(state.coefficients) // 2
    orders = np.arange(-band, band + 1)
    radius = abs(state.coefficients[band + 1])
    other = (orders != 0) & (orders != 1)
    # A positive lower speed bound holds over the continuous curve.
    if radius - np.sum(np.abs(orders[other] * state.coefficients[other])) < 0.10 * radius:
        return 'speed margin below 10% of radius'
    if state.coefficients[band].imag - np.abs(state.coefficients[orders != 0]).sum() < scene.MINIMUM_DEPTH:
        return 'depth margin below the scene minimum'
    return None


def draw_shape(cohort, ordinal):
    rng = stream(cohort, ordinal, 0)
    rejections = []
    for _ in range(1000):
        centre, radius, permittivity = scene.draw_circle(rng)
        ellipse, lobe = radius * np.array([0.25, 0.10]) * np.sqrt(rng.random(2))
        phases = np.exp(2j * np.pi * rng.random(2))
        coefficients = np.zeros(9, complex)
        coefficients[[4, 5, 3, 2]] = (centre, radius, ellipse * phases[0], lobe * phases[1])
        if cohort == 'outside':
            coefficients[0] = radius * rng.uniform(0.04, 0.10) * np.exp(2j * np.pi * rng.random())
        state = scene.State(coefficients, permittivity)
        problem = geometry_problem(state)
        if problem is None:
            return state, rejections
        rejections.append(problem)
    raise ValueError(f'1000 geometry proposals rejected: {rejections}')


def generate(cohort, ordinal, save_truth):
    state, rejected = draw_shape(cohort, ordinal)
    save_truth(dict(state=state.record(), rejected=rejected))
    clean, doubling = line_data.clean_fields(state, TRACES)
    eta = line_data.NOISE_FRACTION * float(np.sqrt(np.mean(np.abs(clean) ** 2) / 2))
    if not np.isfinite(eta) or eta <= 0:
        raise ValueError('Noise size must be positive and finite.')
    draws = stream(cohort, ordinal, 1).standard_normal((*clean.shape, 2))
    noisy = clean + eta * (draws[..., 0] + 1j * draws[..., 1])
    return dict(real=noisy.real.tolist(), imag=noisy.imag.tolist(), eta=eta, doubling=doubling)
