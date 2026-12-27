"""Activity 05's shape and noise distributions with new independent streams."""
import numpy as np

from experiments.test_one_refit_after_a_failed_search import cases as prior

ENTROPY = (20261227, 0x7369F2AB, 0xD40C518E)


def stream(cohort, ordinal, purpose):
    return np.random.default_rng(np.random.SeedSequence(
        ENTROPY, spawn_key=(prior.COHORTS.index(cohort), ordinal, purpose)))


def draw_shape(cohort, ordinal):
    rng = stream(cohort, ordinal, 0)
    rejections = []
    for _ in range(1000):
        centre, radius, permittivity = prior.scene.draw_circle(rng)
        ellipse, lobe = radius * np.array([0.25, 0.10]) * np.sqrt(rng.random(2))
        phases = np.exp(2j * np.pi * rng.random(2))
        coefficients = np.zeros(9, complex)
        coefficients[[4, 5, 3, 2]] = (centre, radius, ellipse * phases[0], lobe * phases[1])
        if cohort == 'outside':
            coefficients[0] = radius * rng.uniform(0.04, 0.10) * np.exp(2j * np.pi * rng.random())
        state = prior.scene.State(coefficients, permittivity)
        problem = prior.geometry_problem(state)
        if problem is None:
            return state, rejections
        rejections.append(problem)
    raise ValueError(f'1000 geometry proposals rejected: {rejections}')


def generate(cohort, ordinal, save_truth):
    state, rejected = draw_shape(cohort, ordinal)
    save_truth(dict(state=state.record(), rejected=rejected))
    clean, doubling = prior.line_data.clean_fields(state, prior.TRACES)
    eta = prior.line_data.NOISE_FRACTION * float(np.sqrt(np.mean(np.abs(clean) ** 2) / 2))
    if not np.isfinite(eta) or eta <= 0:
        raise ValueError('Noise size must be positive and finite.')
    draws = stream(cohort, ordinal, 1).standard_normal((*clean.shape, 2))
    noisy = clean + eta * (draws[..., 0] + 1j * draws[..., 1])
    return dict(real=noisy.real.tolist(), imag=noisy.imag.tolist(), eta=eta, doubling=doubling)
