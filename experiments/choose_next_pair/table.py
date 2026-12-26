"""The table of all pairs of one body, the measured data of a case, and the stand-in model of the rules.

Owner: investigator-pairs.

Data route: ``modal_muller`` in table mode (Fourier-Galerkin, no boundary nodes), one factorisation a frequency for all
72 x 72 pairs. A clean table is refused unless it agrees to 1e-8 with the same route at twice the resolution and with
nodal Kress at 256 nodes. The fits use investigator-fits' own nodal model at another node count.

Noise: ONE size for every shape, ``ETA``, like a receiver's noise floor (the coordinator's decision on Codex's review).
It is 5% of the typical echo: the median over development seeds 0 to 63 of the RMS of the clean real numbers of all pairs
i < j and frequencies (0.008890; shapes range from 0.0018 to 0.0172, so the relative noise of a shape is 2.6% to 25%).
So the noise size tells nothing about a shape's unopened pairs. The noise of a pair depends on the seed and the pair
alone, and is the same for (i, j) and (j, i).

``Case.truth``, ``Case.clean`` and ``Case.noisy`` are for the data and the scoring. A rule or a fit gets ``measure(pairs)``.

Stand-in model: ``modal_table`` and ``modal_jacobian`` give F(q) and its derivative for all pairs, 0.07 s a state on one
thread. The rules use them; ``model.py`` of investigator-fits is the fit's own model.
"""
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from bem_inverse import Execution, FourierCurve, Observation, PointSourceAcquisition
from bem_inverse.continuation import forward as K
from bem_inverse.forward_solvers import modal_muller

from experiments.quantify_shape_uncertainty import family as F

from . import scene as S

TOLERANCE, NODES = 1e-8, 256
ETA = 4.445e-4                                            # standard deviation of one real number, every shape
TRACE_CUTOFF, WORKSPACE = 24, 48                          # E2's fit resolution; ``fine`` doubles both
LOG_STEP = 1e-6                                           # central difference in log permittivity
EXECUTION = Execution(device='cpu', frequency_threads=1)
CACHE = Path('results/active_sensing/2026-12-26_next_pair_on_a_circle')/('cases' if S.SETTING == 'as now' else f'cases_{S.SETTING_TAG}')
_KEPT = {}


def acquisition():
    if 'antennas' not in _KEPT:
        at = S.positions()/S.LENGTH
        _KEPT['antennas'] = PointSourceAcquisition(at, at, paired=False, allow_coincident_scattered=True)
    return _KEPT['antennas']


def context(fine=False):
    """One modal context a process and resolution: it keeps prepared outlines."""
    if fine not in _KEPT:
        factor = 2 if fine else 1
        _KEPT[fine] = modal_muller.ModalMuller(EXECUTION, modal_muller.ModalSettings(
            trace_cutoff=factor*TRACE_CUTOFF, coefficient_workspace=factor*WORKSPACE, max_log_degree=None, table_mode=True))
    return _KEPT[fine]


def _curve(state):
    return FourierCurve(state.coefficients/S.LENGTH)


def _solves(state, fine=False, factor=1.):
    """The solver's forward results, one a frequency, with the permittivity times ``factor``."""
    now, curve, antennas = context(fine), _curve(state), acquisition()
    token, blank = now.resolution_profile(curve.band)['production'], np.ones(antennas.data_shape)
    contrast = factor*state.permittivity/S.BACKGROUND_PERMITTIVITY
    return [modal_muller.forward_solve(curve, Observation(S.wavenumber(f)*S.LENGTH, antennas, blank, f), contrast, token, context=now)
            for f in S.FREQUENCIES_HZ]


def modal_table(state, fine=False):
    """F of a state for all pairs: complex scattered field, axes (frequency, i, j)."""
    return np.array([solve.prediction for solve in _solves(state, fine)])


def modal_jacobian(q):
    """(table, J) at the fit numbers q: J has the axes (frequency, i, j, 8), per metre and per unit of log permittivity."""
    state = S.state(q)
    space = SimpleNamespace(curve=_curve(state), derivatives=F.directions(S.FAMILY)/S.LENGTH)
    solves = _solves(state)
    outline = np.array([context().derivative(solve, None, space) for solve in solves])
    up, down = (np.array([s.prediction for s in _solves(state, factor=np.exp(sign*LOG_STEP))]) for sign in (1, -1))
    return np.array([s.prediction for s in solves]), np.concatenate((outline, ((up-down)/(2*LOG_STEP))[..., None]), axis=-1)


def nodal_table(state, nodes=NODES):
    return np.array([K.solve(_curve(state), S.wavenumber(f)*S.LENGTH, state.permittivity/S.BACKGROUND_PERMITTIVITY, acquisition(), nodes,
                             execution_backend='cpu').prediction for f in S.FREQUENCIES_HZ])


def _difference(a, b):
    """The largest relative difference of a frequency's off-diagonal table."""
    off = ~np.eye(S.ANGLES, dtype=bool)
    return float(max(np.linalg.norm((x-y)[off])/np.linalg.norm(y[off]) for x, y in zip(a, b)))


def clean_table(state):
    """(table, checks). Refused unless the two resolutions and the nodal route agree to 1e-8."""
    table = modal_table(state)
    checks = dict(doubling=_difference(table, modal_table(state, fine=True)), nodal=_difference(table, nodal_table(state)))
    if not max(checks.values()) <= TOLERANCE:
        raise ValueError(f'The clean table failed its checks: {checks}.')
    return table, checks


def unit_noise(seed):
    """Standard normal real and imaginary parts, axes (frequency, i, j), the same at (i, j) and (j, i)."""
    draws = np.random.default_rng([20261226, 2, seed]).standard_normal((len(S.FREQUENCIES_HZ), S.ANGLES, S.ANGLES, 2))
    upper = np.triu(draws[..., 0]+1j*draws[..., 1], 1)
    return upper+upper.transpose(0, 2, 1)


def echo(clean):
    """The RMS of the clean real numbers of all pairs i < j and frequencies. For the report only: ETA/echo is the shape's relative noise."""
    i, j = S.all_pairs().T
    return float(np.sqrt(np.mean(np.abs(clean[:, i, j])**2)/2))


@dataclass(frozen=True, eq=False)
class Case:
    seed: int
    truth: S.State
    eta: float                                            # standard deviation of one real number: ``ETA``
    clean: np.ndarray                                     # (frequency, i, j)
    noisy: np.ndarray
    checks: dict

    def measure(self, pairs):
        """Noisy data of the pairs, axes (frequency, pair). The only reading of a case that a rule or a fit gets."""
        i, j = S.check_pairs(pairs).T
        return self.noisy[:, i, j]

    def count(self, pairs):
        """N: the number of real data of the pairs."""
        return 2*len(S.FREQUENCIES_HZ)*len(S.check_pairs(pairs))


def make_case(seed, cache=CACHE):
    """The case of a seed. The clean table is kept in ``cache`` (not committed): it is the same for every run."""
    truth = S.draw_truth(seed)
    path = None if cache is None else Path(cache)/f'seed_{seed:04d}.npz'
    if path is not None and path.exists():
        kept = np.load(path)
        clean, checks = kept['clean'], dict(doubling=float(kept['doubling']), nodal=float(kept['nodal']))
        if not np.array_equal(kept['coefficients'], truth.coefficients) or kept['permittivity'] != truth.permittivity:
            raise ValueError(f'{path} holds another truth.')
    else:
        clean, checks = clean_table(truth)
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(f'.{np.random.default_rng().integers(1 << 30)}.npz')
            np.savez(part, clean=clean, coefficients=truth.coefficients, permittivity=truth.permittivity, **checks)
            part.replace(path)
    return Case(seed, truth, ETA, clean, clean+ETA*unit_noise(seed), checks)


def _make(seed):
    make_case(seed)
    return seed


def main():
    """Make and keep the clean tables of seeds before a run, on CPU workers of one thread each:

        OMP_NUM_THREADS=1 python -m experiments.choose_next_pair.table 200-263 --workers 6
    """
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    from time import perf_counter
    parser = argparse.ArgumentParser()
    parser.add_argument('seeds')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--allow-confirmation', action='store_true', help='seeds from 1000 on: only after the coordinator said go')
    args = parser.parse_args()
    seeds = [seed for part in args.seeds.split(',') for seed in range(int(part.partition('-')[0]), int(part.partition('-')[2] or part.partition('-')[0])+1)]
    if max(seeds) >= S.CONFIRMATION_1[0] and not args.allow_confirmation:
        raise SystemExit('Seeds from 1000 on are confirmation blocks.')
    started = perf_counter()
    with ProcessPoolExecutor(args.workers) as pool:
        done = list(pool.map(_make, seeds))
    print(f'{len(done)} cases in {perf_counter()-started:.0f} s')


if __name__ == '__main__':
    main()
