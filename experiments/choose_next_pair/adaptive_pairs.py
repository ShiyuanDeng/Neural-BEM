"""Modal slider placement with activity 24’s ordered search. Use one ordered, continuous placement rule inside each 28-number fit."""
import argparse
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import minimize
import shapely
import torch

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from experiments.quantify_shape_uncertainty import family as F
from . import continuous as C, continuous_data as D, cross_pair as X
from . import ladder_a as L, mixed_circle as M, modal_fit as MF, rules as R, scene as S, score, table as T
from .replay_fits import readings, utc

SHAPES = ('star', 'c_shape')
DRAW = 2
SIZE = MF.SIZE


def layout(stations, arm):
    if arm == 'C':
        return X.layout(stations)
    if arm != 'A':
        raise ValueError(arm)
    return X.Layout(stations, [(j, j) for j in range(len(stations))], stations, len(stations))


def map_change(model, q):
    """rules.map_change on the detailed basis, including the nonzero higher orders."""
    orders, basis = model.model(SIZE).shape_basis()
    state = model.state(q)
    waves = np.exp(2j*np.pi/F.NODES*np.outer(np.arange(F.NODES), orders))
    velocity = waves @ (1j*orders*state.coefficients)
    speed = abs(velocity)
    normal = -1j*velocity/np.maximum(speed, np.finfo(float).tiny)
    moves = (normal.conj()[:, None]*(waves @ basis)).real
    metric = np.zeros((SIZE, SIZE))
    metric[:-1, :-1] = moves.T @ (moves*(speed/speed.sum())[:, None])/(state.area/np.pi)
    metric[-1, -1] = (state.permittivity/(state.permittivity-S.BACKGROUND_PERMITTIVITY))**2
    return metric


def physical_move(q, step):
    """Add the full x/y displacement at matching labels. No normal projection or refit.

    Each complex coefficient carries both Cartesian components in metres.
    Evaluating the sum at any label gives the sum of the two physical points
    there, even with nonuniform spacing. Material changes separately.
    """
    basis = MF.basis()
    moved = basis @ q[:-1] + basis @ step[:-1]
    return np.r_[(basis.conj().T @ moved).real, q[-1]+step[-1]]


def neighbours(model, q, precision, misfit, count):
    """Original valley reach and joint halving with scene validity on the wide outline."""
    direction = eigh(map_change(model, q), precision)[1][:, -1]
    reach = np.sqrt(max(X.fitter.LINES['p95'](count)-misfit, 1.))
    for halves in range(13):
        ends = [physical_move(q, sign*reach*direction) for sign in (-1, 1)]
        problems = [S.state_problem(model.state(x)) if x[2] > 0 else 'radius not positive'
                    for x in ends]
        # Preserve both endpoints and their checks even at the halving limit.
        if not any(problems) or halves == 12:
            return ends, halves, problems
        reach *= .5


class Gain:
    """The same information gain for both layouts. Only the incoming link block differs."""

    def __init__(self, current, arm, end):
        model = L.stage_model(5)
        self.physics = D.context(MF.CUTOFFS[0])
        self.arm, self.current = arm, current
        self.prior = model.prior(SIZE)
        q = np.asarray(end['q'])
        if q.shape != (SIZE,) or not end['valid'] or end['N'] != 10*len(current.links):
            raise ValueError('Expected a valid full fit to the current readings')
        first = MF.jacobian_rows(self.physics, q, current.links).reshape(-1, SIZE)
        penalty = np.diag(1/self.prior**2)
        ends, self.halved, self.end_problems = neighbours(
            model, q, first.T@first+penalty, end['M'], len(first))
        self.states = np.stack([q, *ends])
        if any(self.end_problems):
            raise ValueError(f'Cannot score invalid neighbours after {self.halved} halvings: {self.end_problems}')
        other = MF.jacobian_rows(self.physics, ends, current.links).reshape(2, -1, SIZE)
        self.past = np.stack([first, *other])
        self.before = self.past.transpose(0, 2, 1) @ self.past + penalty
        self.base = X.log_volume(self.before)

    def additions(self, pair):
        stations = self.current.stations + [pair]
        return layout(stations, self.arm).links[len(self.current.links):]

    def __call__(self, candidates):
        # As in JointGain, cache reciprocal derivatives but count every ordered slot.
        blocks = [self.additions(p) for p in candidates]
        flat = np.asarray(blocks).reshape(-1, 2)
        links, index = np.unique(S.canonical_degrees(flat), axis=0, return_inverse=True)
        jac = MF.jacobian_rows(self.physics, self.states, links)
        grams = jac.swapaxes(-2, -1) @ jac
        added = grams[:, index.reshape(len(blocks), -1)].sum(axis=2)
        return (X.log_volume(self.before[:, None]+added)-self.base[:, None]).mean(0)

    def direct(self, pair):
        """Independent determinant in reading space, with no reciprocal compression."""
        rows = MF.jacobian_rows(self.physics, self.states, self.additions(pair))
        return np.mean([R.information(a, j.reshape(1, -1, SIZE), prior=self.prior)[0]
                        for a, j in zip(self.past, rows)])


def choose(current, arm, end):
    """cross_pair.choose's ordered grid and continuous refinement, recording all searches."""
    started = perf_counter()
    gain = Gain(current, arm, end)
    values = gain(X.GRID)
    if not np.isfinite(values).all():
        raise ArithmeticError('Nonfinite grid score')
    gaps = np.array([C.gap(pair) for pair in X.GRID])
    seeds = {}
    for name, mask in [('grid', gaps >= 0), ('close', gaps == 10), ('same', gaps == 0)]:
        seeds.setdefault(int(np.argmax(np.where(mask, values, -np.inf))), name)
    best = int(values.argmax())
    pair, value = X.GRID[best], values[best]
    step = 1.e-5*np.eye(2)
    refinements = []

    def objective(x):
        angles = np.rad2deg(np.vstack((x, x+step, x-step))) % 360.
        scores = gain(angles)
        trace.append(dict(angles=angles, gains=scores))
        high, low = np.split(scores[1:], 2)
        return -scores[0], (low-high)/(2*step[0, 0])

    for index, seed in seeds.items():
        trace = []
        opt = minimize(objective, np.deg2rad(X.GRID[index]), jac=True, method='BFGS',
                       options=dict(gtol=1.e-6, maxiter=20))
        angle = np.rad2deg(opt.x) % 360.
        refinements.append(dict(seed=seed, start=X.GRID[index], start_gain=values[index],
                                end=angle, gain=-opt.fun, status=opt.status, steps=opt.nit, trace=trace))
        if -opt.fun > value:
            pair, value = angle, -opt.fun
    if not np.isfinite(value) or value <= 0:
        raise ArithmeticError('No positive gain')
    direct = gain.direct(pair)
    np.testing.assert_allclose(direct, value, atol=1.e-7, rtol=1.e-8)
    return dict(pair=pair.tolist(), gap_deg=C.gap(pair), gain=value, direct_gain=direct,
                stations=current.stations, slots=current.slots, states=gain.states, prior=gain.prior,
                halved=gain.halved, end_problems=gain.end_problems, misfit=end['M'],
                values=end['N'], links_added=gain.additions(pair),
                grid_sites=C.SITES, grid_gains=values.reshape(len(C.SITES), -1),
                refinements=refinements, seconds=perf_counter()-started)


def continue_fit(pairs, data, previous, record):
    """Warm up once. Each added pair continues directly from the last modal stage."""
    tic = perf_counter()
    if previous is not None and (previous.get('solver'), previous.get('geometry_update')) != ('modal_muller', 'slider'):
        raise ValueError('Expected a previous modal slider fit.')
    q = M.circle() if previous is None else np.array(previous['stages'][-1]['q'])
    steps = 0 if previous is None else previous['iterations']
    elapsed = 0. if previous is None else previous['seconds']
    record.update(start=q, stages=[], **MF.METHOD)
    if previous is None:
        warm = M.warmup(M.initial(), pairs, data)
        warm['seconds'] = perf_counter()-tic
        record['warmup'] = warm
        q = warm['q']
        steps += warm['iterations']
    for count in (range(1, 6) if previous is None else (5,)):
        end = M.frequency_stage(q, pairs, data[:count])
        record['stages'].append(end)
        q = np.array(end['q'])
        steps += end['steps']
    increment = perf_counter()-tic
    record.update(increment_seconds=increment, seconds=elapsed+increment, iterations=steps,
                  complete=record['case'][2] == 6)


def acquire(out, shape, arm, ring, noise, resume_after=None):
    stations, previous, past = list(C.INITIAL), None, None
    if resume_after:
        prior_name = M.filename((shape, DRAW, resume_after, arm))
        previous = read(out/'fits'/prior_name)
        past = read(out/'observations'/prior_name)
        stations = past['stations']
        design = layout(stations, arm)
    for n in range(resume_after+1 if resume_after else 3, 7):
        key = shape, DRAW, n, arm
        name = M.filename(key)
        if previous:
            pick = choose(design, arm, previous['stages'][-1])
            pick.update(case=key, previous_fit=digest(out/'fits'/prior_name),
                        previous_observations=digest(out/'observations'/prior_name))
            write(out/'picks'/name, pick)  # commit the decision before observing any new value
            stations = stations+[pick['pair']]
        design = layout(stations, arm)
        pairs, data = X.measure(ring, design, noise, past)
        past = dict(case=key, stations=stations, slots=design.slots, pairs=pairs.degrees,
                    real=data.real, imag=data.imag)
        write(out/'observations'/name, past)
        record = dict(case=key, observations_sha256=digest(out/'observations'/name))
        try:
            continue_fit(pairs, data, previous, record)
        finally:
            write(out/'fits'/name, record)
        previous, prior_name = record, name
        print(name, 'angles', stations[-1], 'pass', record['stages'][-1]['passes'], flush=True)


def outline(model, q, truth):
    state = model.state(np.asarray(q))
    checks = {}
    for count in (512, 1024, 16384):
        z = 1000*state.points(count)
        poly = shapely.Polygon(np.column_stack((z.real, z.imag)))
        checks[count] = dict(simple=poly.is_valid, reason=shapely.is_valid_reason(poly),
                             area_difference_mm2=abs(poly.area-shapely.make_valid(poly).area)
                             if not poly.is_valid else 0.)
    return dict(errors=score.errors(state, truth), contrast=state.permittivity/S.BACKGROUND_PERMITTIVITY,
                outline_checks=checks)


def check_path(out, shape, arm, curve):
    """Reconstruct the saved path independently, after all four fits finish."""
    truth = S.State(curve.coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)
    noise = X.noise(M.W.SHAPES.index(shape), DRAW)
    sites, q = list(C.INITIAL), M.circle()
    model = L.stage_model(5)
    prior_data = None
    for n in range(3, 7):
        key = shape, DRAW, n, arm
        name = M.filename(key)
        row = read(out/'observations'/name)
        fit = read(out/'fits'/name)
        assert row['case'] == fit['case'] == list(key)
        assert fit['observations_sha256'] == digest(out/'observations'/name)
        np.testing.assert_array_equal(q, fit['start'])
        if n > 3:
            pick = read(out/'picks'/name)
            assert pick['previous_fit'] == digest(out/'fits'/previous_name)
            assert pick['previous_observations'] == digest(out/'observations'/previous_name)
            assert pick['stations'] == prior_row['stations'] and pick['slots'] == prior_row['slots']
            np.testing.assert_array_equal(q, pick['states'][0])
            assert pick['misfit'] == end['M'] and pick['values'] == end['N']
            gains = np.array(pick['grid_gains'])
            best = np.unravel_index(gains.argmax(), gains.shape)
            candidates = [(gains[best], C.SITES[list(best)].tolist())]
            candidates += [(r['gain'], r['end']) for r in pick['refinements']]
            assert max(candidates, key=lambda x: x[0]) == (pick['gain'], pick['pair'])
            sites.append(pick['pair'])
            assert 'warmup' not in fit
        else:
            np.testing.assert_array_equal(q, M.circle())
        np.testing.assert_array_equal(row['stations'], sites)
        slots = [tuple(x) for x in row['slots']]
        expected = {(i, j) for i in range(n) for j in range(n) if arm == 'C' or i == j}
        assert set(slots) == expected and len(slots) == len(expected)
        links = [(sites[t][0], sites[r][1]) for t, r in slots]
        pairs = S.AnglePairs(links, repeated=True)
        np.testing.assert_array_equal(pairs.degrees, row['pairs'])
        data = readings(row)
        if n > 3:
            assert row['slots'][:len(prior_row['slots'])] == prior_row['slots']
            np.testing.assert_array_equal(links[prior_data.shape[1]:], pick['links_added'])
            np.testing.assert_array_equal(data[:, :prior_data.shape[1]], prior_data)
        elif arm == 'C':
            other = read(out/'observations'/M.filename((shape, DRAW, 3, 'A')))
            np.testing.assert_array_equal(data[:, [slots.index((i, i)) for i in range(3)]], readings(other))
        clean = D.fields(curve, 4., pairs, D.context(D.TRACE))
        expected_data = clean + np.column_stack([noise[slot] for slot in slots])
        np.testing.assert_allclose(data, expected_data, atol=1.e-12, rtol=0.)
        checks = dict(start=outline(model, q, truth))
        if n == 3:
            q = np.array(fit['warmup']['q'])
            assert not q[3:-1].any()
            checks['warmup'] = outline(model, q, truth)
        counts = range(1, 6) if n == 3 else (5,)
        assert len(fit['stages']) == len(counts)
        for j, end in zip(counts, fit['stages']):
            held = M.held_indices(M.BANDS[j-1])
            assert end['N'] == 2*j*len(links) and end['free'] == M.BANDS[j-1]
            assert end['held'] == held.tolist()
            assert end['valid'] and end['steps'] <= 120 and end['trials'] <= 300
            start_m = MF.misfit(q, pairs, data[:j])
            after = np.array(end['q'])
            np.testing.assert_array_equal(q[held], after[held])
            q = after
            m, fine = [MF.misfit(q, pairs, data[:j], fine=f) for f in (False, True)]
            np.testing.assert_allclose([start_m, m, fine], [end['start_M'], end['M'], end['M_fine']],
                                       rtol=1.e-8, atol=1.e-9)
            limit = X.fitter.LINES['p95'](end['N'])
            assert end['passes'] == (max(m, fine) <= limit)
            checks[f'stage_{j}'] = outline(model, q, truth)
        final = checks['stage_5']
        write(out/'scores'/name, dict(case=key, area_pct=100*min(2., final['errors']['area_error']),
              **final, states=checks, passed=end['passes'], valid=end['valid'], limit=limit,
              values=end['N'], misfit=end['M'], fine_misfit=end['M_fine'], settled=end['stationary'],
              iterations=fit['iterations'], seconds=fit['seconds'], complete=n == 6,
              max_reading_error=np.max(abs(data-expected_data))))
        prior_data, prior_row, previous_name = data, row, name


def run(out, resume):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    out.mkdir(parents=True, exist_ok=resume)
    targets = {s: B.INPUTS/'inputs'/s/'truth.json' for s in SHAPES}
    modules = [C, X, M, R, score, F]
    paths = [Path(__file__), *M.fit_sources(), B.start_path(), *targets.values(), *(Path(m.__file__) for m in modules)]
    info = dict(started=utc(), status='running', failures=[], shapes=SHAPES, draw=DRAW,
                arms='AC', frequencies=S.FREQUENCIES_HZ, bands=M.BANDS, noise=T.ETA,
                initial=C.INITIAL, circle=M.circle(), contrast=4., **MF.METHOD,
                sha256={str(p.relative_to(B.ROOT)): digest(p) for p in paths})
    if resume:
        failed = out/'failed_before_pair_5.json'
        saved = read(failed)
        assert saved == read(out/'state.json') and saved['status'] == 'failed'
        if saved.get('solver') != 'modal_muller' or saved.get('geometry_update') != 'slider':
            raise ValueError('The nodal activity 24 prefix belongs to frozen_placement.')
        assert saved['current'] == ['star', 'A']
        assert not (out/'picks/star_2_5_A.json').exists()
        for path, expected in saved['sha256'].items():
            if Path(path).resolve() != Path(__file__):
                assert digest(path) == expected
        info.update(resumed_from=failed.name, prefix_started=saved['started'])
        info['sha256'][str(failed.relative_to(B.ROOT))] = digest(failed)
    write(out/'state.json', info)
    try:
        for shape in SHAPES:
            for arm in 'AC':
                info['current'] = [shape, arm]
                write(out/'state.json', info)
                ring = D.Ring(curve_from(read(targets[shape])), 4.)
                # Identical initial diagonal fields even at machine precision.
                ring.signal(S.AnglePairs(C.INITIAL))
                after = 4 if resume and (shape, arm) == ('star', 'A') else None
                acquire(out, shape, arm, ring, X.noise(M.W.SHAPES.index(shape), DRAW), after)
        info.update(fits_finished=utc(), status='scoring')
        write(out/'state.json', info)
        for shape in SHAPES:
            for arm in 'AC':
                info['current'] = [shape, arm]
                check_path(out, shape, arm, curve_from(read(targets[shape])))
        assert all(digest(p) == h for p, h in info['sha256'].items())
        info.update(status='complete', current=None)
    except Exception:
        info.update(status='failed')
        info['failures'].append(traceback.format_exc())
        raise
    finally:
        info['sha256'].update({str(p.relative_to(B.ROOT)): digest(p) for p in sorted(out.glob('*/*.json'))})
        write(out/'state.json', dict(info, ended=utc()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--resume', action='store_true', help='Continue the interrupted paired star at pair five')
    args = parser.parse_args()
    run(args.out.resolve(), args.resume)
