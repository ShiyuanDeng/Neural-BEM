"""Activity 38. Measured Fresnel replay, separate from all shared solver and placement defaults.

The selector receives only current links and calibrated readings. The score and fit use the
activity 35 nodal model in equivalent units. Scoring against withheld links and nominal geometry
is a separate pass over frozen records. Run from the repository root, on one CPU thread.
"""
from datetime import datetime, timezone
from functools import partial
import json
from pathlib import Path
import platform
import shutil
import sys
from time import perf_counter
import traceback

import numpy as np
from scipy.linalg import eigh
import shapely
import torch

from bem_inverse.io import FourierCurve, digest, portable, read, write
from experiments.bem_on_baseline_data import csi_data as rod
from experiments.compare_measured_circular_models import measured_rows as measured
from . import continuous_data as D, fitter, ladder_a as L, rules, scene as S
from .frozen_placement import adaptive_pairs as A, mixed_circle as M

OUT = Path('results/active_sensing/2026-12-30_choose_fresnel_pairs')
FAILED = Path('results/active_sensing/2026-12-30_choose_fresnel_pairs_failed_geometry')
PRIOR_CHECK = Path('results/multiple_interfaces/2026-12-01_compare_measured_circular_models/incident/summary.json')
PLAN = Path('docs/iterations/choose_measurements_actively/38_choose_fresnel_pairs/plan.md')
GHZ = (2, 3, 4, 5, 6)
FREQ = np.array(GHZ)*1e9
K = 2*np.pi*FREQ/rod.C0
SCALE = .4  # physical m per nodal length unit. k_phys * SCALE = k_nodal.
BACKGROUND = S.BACKGROUND_PERMITTIVITY
WORKING_SCALE = .20
START = ((1, 25), (13, 49), (25, 1))
PRESET = ((7, 37), (19, 61), (31, 13))
TX = rod.source_positions_m() @ [1, 1j]
RX = rod.receiver_positions_m() @ [1, 1j]
TX_DEG = (10*np.arange(36)-2.5) % 360
RX_DEG = 5*np.arange(72)
ALL = tuple((i, j) for i in range(1, 37) for j in range(1, 73)
            if 60 <= (5*(j-1)-10*(i-1)) % 360 <= 300)
HELD = tuple((i, j) for i, j in ALL if i % 6 == 2 and j % 2 == 0)
POOL = tuple(key for key in ALL if key not in HELD)


def utc():
    return datetime.now(timezone.utc).isoformat()


def link(key):
    i, j = key
    return dict(tx=i, rx=j, tx_deg=TX_DEG[i-1], rx_deg=RX_DEG[j-1],
                tx_label_deg=10*(i-1), rx_label_deg=5*(j-1))


def locations(keys):
    i, j = np.array(keys).T-1
    return np.column_stack((TX[i], RX[j]))


def pack(x):
    return np.stack((x.real, x.imag), axis=-1)


def unpack(x):
    return np.asarray(x) @ [1., 1j]


class Table:
    """Only parse total columns on a recorded reveal. The index holds byte offsets, not fields."""

    def __init__(self):
        self.path = rod.MEASURED
        self.sha = digest(self.path)
        assert self.sha == measured.DATASETS['rod']['sha256']
        self.offsets, self.parsed = {}, []
        reference = np.zeros((len(GHZ), len(TX)), complex)
        with self.path.open('rb') as f:
            for num, raw in enumerate(f, 1):
                if not raw.strip():
                    continue
                src, rec, freq, _ = raw.split(None, 3)
                i, j, g = int(src), int(rec), int(freq)
                if g not in GHZ:
                    continue
                key = (i, j, g)
                assert key not in self.offsets
                self.offsets[key] = (f.tell()-len(raw), num)
                if (5*(j-1)-10*(i-1)) % 360 == 180:
                    _, re, im = raw.rsplit(None, 2)
                    reference[GHZ.index(g), i-1] = complex(float(re), -float(im))
        assert self.offsets.keys() == {(i, j, g) for i, j in ALL for g in GHZ}
        assert len(HELD) == 144 and len(POOL) == 1620 and set(START+PRESET) <= set(POOL)
        opposite = (2*np.arange(36)+36) % 72
        self.factors = reference/rod.unit_field(K[:, None], abs(TX-RX[opposite]))
        assert np.isfinite(self.factors).all() and np.all(abs(self.factors) > 0)
        self.factors.setflags(write=False)
        self.calibration = dict(raw_sha256=self.sha, path=self.path, frequencies_ghz=GHZ,
            tx_m=pack(TX), rx_m=pack(RX), tx_deg=TX_DEG, rx_deg=RX_DEG, opposite_rx=opposite+1,
            incident=pack(reference), factors=pack(self.factors), time='negative exponential',
            format='[real, imaginary], conjugated once. Factors and incident by frequency then Tx.',
            calibrated='conjugated (total minus incident) divided by frozen factor',
            measured=ALL, withheld=HELD, start=START, preset=PRESET, frozen=utc())

    def _read(self, keys, authorization):
        out = np.empty((len(GHZ), len(keys)), complex)
        lines = np.empty_like(out, dtype=int)
        with self.path.open('rb') as f:
            for col, (i, j) in enumerate(keys):
                for row, g in enumerate(GHZ):
                    pos, lines[row, col] = self.offsets[i, j, g]
                    f.seek(pos)
                    a, b, c, re, im, inc_re, inc_im = f.readline().split()
                    assert (int(a), int(b), int(c)) == (i, j, g)
                    out[row, col] = (complex(float(re), -float(im)) -
                                     complex(float(inc_re), -float(inc_im)))/self.factors[row, i-1]
        assert np.isfinite(out).all()
        self.parsed.append(dict(at=utc(), authorization=authorization, keys=keys, lines=lines))
        return out

    def reveal(self, decision):
        keys = tuple(map(tuple, read(decision)['reveal']))
        assert set(keys) <= set(POOL)
        return self._read(keys, digest(decision))

    def holdout(self, freeze):
        assert read(freeze)['closed']
        return self._read(HELD, digest(freeze))


def xy(z):
    return np.column_stack((z.real, z.imag))*1000


def polygon(z):
    return shapely.Polygon(xy(z))


def outline(q, n=192):
    return SCALE*L.stage_model(5).state(q).points(n)


def eps(q):
    return np.exp(q[-1])/BACKGROUND


def fields(q, keys, count=5, *, fine=False, derivative=False):
    """Use actual ordered positions. Matching k*r and interior/exterior ratio preserves
    the 2D unit line-source field. Derivatives act on the same q as the nodal step."""
    base = L.stage_model(count).model(28, fine)
    sites, index = np.unique(locations(keys)/SCALE, return_inverse=True)
    tx, rx = index.reshape(-1, 2).T
    solved = base.solve(base.tensor(q), sites, derivative=derivative)
    value, jac = base.rows(solved, tx, rx, jacobian=derivative)
    return value[0].numpy(), None if jac is None else jac[0].numpy()


def relative(pred, data):
    return np.linalg.norm(pred-data, axis=1)/np.linalg.norm(data, axis=1)


def working(data):
    """Absolute operating scale per real or imaginary component. No candidate response."""
    return WORKING_SCALE*np.linalg.norm(data, axis=1)/np.sqrt(2*data.shape[1])


def warm(data):
    """Activity 35 initial call in physical units, without any declared noise."""
    start = perf_counter()
    ctx = D.context(D.T.TRACE_CUTOFF)
    pos = locations(START)/S.LENGTH
    acq = D.PointSourceAcquisition(np.c_[pos[:, 0].real, pos[:, 0].imag],
                                   np.c_[pos[:, 1].real, pos[:, 1].imag], paired=True)
    first = D.Observation(K[0]*S.LENGTH, acq, data[0], FREQ[0])
    initial = FourierCurve.circle(.065*SCALE/S.LENGTH, 0j)
    history = []

    def observe(kind, record):
        if kind == 'accepted_history':
            row = record['row']
            history.append(dict(elapsed_seconds=perf_counter()-start, iteration=row['iteration'],
                                coefficients=record['evaluation'].curve.coefficients.copy()*S.LENGTH,
                                permittivity=row['contrast'], loss=2*row['loss']))

    ctx.observer = observe
    result = D.fit(D.Problem(initial, (first,), None, 2., length_unit_m=S.LENGTH),
                   solver='modal_muller', execution=D.CPU, physics=ctx,
                   forward_solve=partial(D.modal_muller.forward_solve, context=ctx),
                   geometry_update='slider', material=D.MaterialUnknown(),
                   policy=D._Warmup(prefix_frequencies_hz=(), prefix_quotas=()))
    seconds = perf_counter()-start
    write(OUT/'warm.json', result)
    if result['outcome'] != 'COMPLETED_SCHEDULE':
        raise RuntimeError(f"Warm-up stopped: {result['outcome']} {result.get('detail')}")
    raw = D.curve_from(result['final_curve']).coefficients*S.LENGTH
    centre, radius = raw[len(raw)//2:len(raw)//2+2]
    q = M.circle()
    q[:3] = centre.real/SCALE, centre.imag/SCALE, abs(radius)/SCALE
    q[-1] = max(np.log(BACKGROUND*result['final_contrast']), fitter.LOW+fitter.INSIDE)
    frames = []
    for row in history:
        c = row.pop('coefficients')
        z = np.exp(2j*np.pi*np.outer(np.arange(192)/192, np.arange(len(c))-len(c)//2)) @ c
        frames.append(dict(row, xy_mm=xy(z), coefficients_m=pack(c)))
    stage = result['stages'][0]
    assert len(frames) == stage['accepted_steps']+1
    assert np.isclose(frames[-1]['permittivity'], result['final_contrast'])
    # Check against the nodal model without projecting the warm result onto a circle.
    test = np.array(M.circle())
    coarse = fields(test, START, 1)[0]
    fine = fields(test, START, 1, fine=True)[0]
    np.testing.assert_allclose(coarse, fine, atol=1e-10, rtol=1e-6)
    np.testing.assert_allclose(relative(fine, data[:1])**2, frames[0]['loss'], rtol=1e-5)
    return q, dict(name='warm', seconds=seconds, frames=frames, steps=len(frames)-1,
                   free=4, stop=stage['stop'], valid=True, frequencies_ghz=GHZ[:1],
                   transfer='Centre, positive first-mode radius and recovered contrast, as in 35.',
                   q=q, initial_nodal_loss=relative(fine, data[:1])[0]**2)


def evaluate(q, keys, data, fine=False):
    m = L.stage_model(len(data))
    pred, jac = fields(q, keys, len(data), fine=fine, derivative=True)
    scale = working(data)
    r = S.rows((pred-data)/scale[:, None])
    jac = jac/scale[:, None, None]
    a = np.concatenate((jac.real, jac.imag)).reshape(-1, len(q))
    p = np.zeros(len(q))
    p[S.NUMBERS-1:-1] = 1/m.SCALES**2
    return r@r, r@r+q@(p*q), a.T@r+p*q, a.T@a+np.diag(p)


def stage(initial, keys, data, resume=None):
    """The wider nodal step and strict descent of checked_fit, with no noise stop."""
    tic = perf_counter()
    count = len(data)
    model = L.stage_model(count)
    free = M.BANDS[count-1]
    held = M.held_indices(free)
    trials, frames = [], []
    damping = fitter.FIRST_DAMPING
    if resume is not None:
        assert count == 2 and keys == START
        assert next(f['iteration'] for f in resume['frames'] if not f['simple']) == 26
        frames = resume['frames'][:26]
        trials = resume['trials'][:43]
        assert len([r for r in trials if r['status'] == 'accepted']) == 25
        np.testing.assert_array_equal(initial, frames[0]['q'])
        damping = .3*trials[-1]['damping']
        assert damping == resume['trials'][43]['damping'] == 84.72886094429997
        tic -= frames[-1]['elapsed_seconds']
    q = np.array(frames[-1]['q']) if frames else initial.copy()
    if model.problem(q):
        raise ValueError(model.problem(q))
    values = evaluate(q, keys, data)

    def step(x, v, damping):
        m, cost, g, h = v
        g, h = g.copy(), h.copy()
        g[held] = h[held, :] = h[:, held] = 0.
        h[held, held] = 1.e40
        try:
            move, drop = model.step(x, (m, cost, g, h), damping)
        except np.linalg.LinAlgError:
            return None, np.inf
        if move is not None:
            move[held] = 0.
        return move, drop

    def record():
        frames.append(dict(iteration=len(frames), q=q.copy(), elapsed_seconds=perf_counter()-tic,
                           loss=values[0]*WORKING_SCALE**2/(2*data.size), objective=values[1],
                           permittivity=eps(q)))

    if frames:
        np.testing.assert_allclose(values[1], frames[-1]['objective'], rtol=1e-12)
    else:
        record()
    while len(frames)-1 < 120 and len(trials) < 300:
        if step(q, values, 0.)[1] <= fitter.STOP_DROP:
            stop = fitter.CONVERGED
            break
        if damping >= fitter.MOST_DAMPING:
            stop = fitter.STALLED
            break
        move, _ = step(q, values, damping)
        item = dict(damping=damping, move=move, elapsed_seconds=perf_counter()-tic)
        trials.append(item)
        if resume is not None and len(trials) == 44:
            assert item["damping"] == resume["trials"][43]["damping"]
        if move is None:
            item['status'] = 'local solve failed'
        else:
            trial = q+move
            trial[-1] = max(trial[-1], fitter.LOW+fitter.INSIDE)
            problem = model.problem(trial)
            if not problem and not polygon(outline(trial, 16384)).is_valid:
                problem = 'crosses at 16384 points'
            if problem:
                item['status'] = problem
            else:
                try:
                    candidate = evaluate(trial, keys, data)
                except (RuntimeError, FloatingPointError, np.linalg.LinAlgError) as error:
                    item['status'] = str(error)
                else:
                    item['objective'] = candidate[1]
                    if candidate[1] < values[1]:
                        q, values = trial, candidate
                        item['status'] = 'accepted'
                        record()
                        damping = max(fitter.LEAST_DAMPING, .3*damping)
                        continue
                    item['status'] = 'no decrease'
        damping *= 10.
    else:
        stop = 'accepted step limit' if len(frames)-1 == 120 else 'trial limit'
    fine = evaluate(q, keys, data, fine=True)
    drops = [step(q, v, 0.)[1] for v in (values, fine)]
    seconds = perf_counter()-tic
    np.testing.assert_array_equal(q[held], initial[held])
    for frame in frames:
        frame['xy_mm'] = xy(outline(np.asarray(frame['q'])))
        frame['simple'] = bool(polygon(outline(np.asarray(frame['q']), 16384)).is_valid)
    valid = bool(frames[-1]['simple'] and not model.problem(q))
    return dict(name=f'{GHZ[count-1]} GHz' if count == 1 else f'2–{GHZ[count-1]} GHz',
                frequencies_ghz=GHZ[:count], free=free, q=q, frames=frames, seconds=seconds,
                steps=len(frames)-1, trials=trials, stop=stop, valid=valid,
                loss=frames[-1]['loss'], fine_loss=fine[0]*WORKING_SCALE**2/(2*data.size),
                scale=working(data), predicted_drops=drops, settled=bool(max(drops) <= fitter.MINIMUM_DROP))


def jac_rows(q, keys, scale):
    jac = fields(q, keys, derivative=True)[1]/scale[:, None, None]
    return np.concatenate((jac.real, jac.imag)).transpose(1, 0, 2)


def choose(q, keys, data):
    """Activity 35 X. Use discrete ordered rows and unit reach in place of a noise test."""
    start = perf_counter()
    m = L.stage_model(5)
    scale = working(data)
    prior = m.prior(28)
    penalty = np.diag(1/prior**2)
    past = jac_rows(q, keys, scale).reshape(-1, 28)
    precision = past.T@past+penalty
    direction = eigh(A.map_change(m, q), precision)[1][:, -1]
    for halves in range(32):
        ends = (q-direction*2.**(-halves), q+direction*2.**(-halves))
        if all(not m.problem(x) and polygon(outline(x, 16384)).is_valid for x in ends):
            break
    else:
        raise ValueError('Could not form valid local shapes')
    candidates = tuple(key for key in POOL if key not in keys)
    values, checks = [], []
    for x in (q, *ends):
        old = jac_rows(x, keys, scale).reshape(-1, 28)
        added = jac_rows(x, candidates, scale)
        before = old.T@old+penalty
        after = before[None]+added.swapaxes(1, 2)@added
        values.append(A.X.log_volume(after)-A.X.log_volume(before))
        checks.append((old, added))
    gains = np.mean(values, axis=0)
    assert np.isfinite(gains).all() and len(gains) == len(POOL)-len(keys)
    best = int(gains.argmax())
    winner = candidates[best]
    grid = np.full((len(TX), len(RX)), np.nan)
    grid[tuple(np.array(candidates).T-1)] = gains
    seconds = perf_counter()-start
    # Independent determinant in the 10-dimensional measurement space.
    direct = np.mean([rules.information(p, j, prior=prior) for p, j in checks], axis=0)
    np.testing.assert_allclose(gains, direct, atol=1.e-7, rtol=1.e-8)
    assert direct.argmax() == best and gains[best] > 0
    result = link(winner)
    return dict(pair=[result['tx_deg'], result['rx_deg']], link=result, tx_axis_deg=TX_DEG,
                rx_axis_deg=RX_DEG, grid_gains=grid, candidate_count=len(gains),
                seconds=seconds, gain=gains[best], direct_gain=direct[best],
                max_check_error=np.max(abs(direct-gains)), halved=halves,
                trial_xy_mm=[xy(outline(x)) for x in ends], states=[q, *ends], prior=prior,
                scale=scale, reveal=[winner], decision='information gain')


def stem(arm, n):
    return 'shared_3' if n == 3 else f'{arm}_{n}'


def path(kind, arm, n):
    return OUT/kind/(stem(arm, n)+'.json')


def resume_shared(table):
    """Use the exact pushed prefixes and reveal receipt. No new target fields."""
    previous = read(FAILED/'state.json')
    assert previous['status'] == 'failed'
    for file, checksum in previous['sha256'].items():
        assert digest(FAILED/file) == checksum
    for file in ('calibration.json', 'warm.json', 'picks/shared_3.json', 'observations/shared_3.json'):
        (OUT/file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(FAILED/file, OUT/file)
    table.parsed = read(FAILED/'reveals.json')
    for entry in table.parsed:
        entry['keys'] = tuple(map(tuple, entry['keys']))
    assert len(table.parsed) == 1 and table.parsed[0]['keys'] == START
    record = read(FAILED/'fits/shared_3.json')
    failed = record['stages'].pop()
    record['resumed'] = utc()
    obs = unpack(read(OUT/'observations/shared_3.json')['values'])
    q = np.array(record['stages'][-1]['q'])
    for count in range(2, 6):
        end = stage(q, START, obs[:count], failed if count == 2 else None)
        record['stages'].append(end)
        write(OUT/'fits/shared_3.json', record)
        if not end['valid']:
            raise ValueError('Invalid shared stage with fine trial rejection')
        q = end['q']
    record.update(valid=True, finished=utc())
    write(OUT/'fits/shared_3.json', record)


def acquire(table, arm, n):
    """Record the grid and chosen key on disk before asking the reader for its response."""
    if n == 3:
        pick = dict(decision='shared crossed start', reveal=START, seconds=0.)
        keys, data = (), np.empty((len(GHZ), 0), dtype=complex)
    else:
        prev = path('fits', arm, n-1)
        obs = path('observations', arm, n-1)
        old = read(prev)
        assert old['observations_sha256'] == digest(obs) and old['valid']
        keys = tuple(map(tuple, read(obs)['keys']))
        data = unpack(read(obs)['values'])
        q = np.asarray(old['stages'][-1]['q'])
        if arm == 'active':
            pick = choose(q, keys, data)
        else:
            pick = dict(decision='preset', seconds=0., reveal=[PRESET[n-4]])
        pick.update(previous_fit=digest(prev), previous_observations=digest(obs))
    decision = path('picks', arm, n)
    pick.update(chosen=utc(), calibration_sha256=digest(OUT/'calibration.json'))
    write(decision, pick)
    values = table.reveal(decision)
    keys += tuple(pick['reveal'])
    assert len(set(keys)) == n and set(keys) <= set(POOL)
    data = np.column_stack((data, values))
    obs = path('observations', arm, n)
    write(obs, dict(acquired=utc(), keys=keys, links=list(map(link, keys)), values=pack(data),
                    frequencies_ghz=GHZ, pick_sha256=digest(decision), reveal=table.parsed[-1]))
    record = dict(started=utc(), observations_sha256=digest(obs), stages=[], valid=False)
    target = path('fits', arm, n)
    if n == 3:
        q, first = warm(data)
        record['stages'].append(first)
        write(target, record)
    for count in range(1 if n == 3 else 5, 6):
        end = stage(q, keys, data[:count])
        record['stages'].append(end)
        write(target, record)
        if not end['valid']:
            raise ValueError(f'Invalid final geometry at {stem(arm,n)}, {count} frequencies')
        q = end['q']
    record.update(valid=True, finished=utc())
    write(target, record)
    print(stem(arm, n), keys[-1], 'loss', round(end['loss'], 6), 'steps',
          [s['steps'] for s in record['stages']], end['stop'], flush=True)


def hashes():
    return {str(p.relative_to(OUT)): digest(p) for p in sorted(OUT.rglob('*'))
            if p.is_file() and p.name != 'state.json'}


def verify(arms, table):
    """Independently check raw rows for the acquired keys, including the calibration convention."""
    report = {}
    cal = read(OUT/'calibration.json')
    np.testing.assert_array_equal(unpack(cal['factors']), table.factors)
    assert digest(table.path) == cal['raw_sha256']
    assert all(not set(entry['keys']).intersection(HELD) for entry in table.parsed)
    for arm, counts in arms.items():
        prefix = ()
        old_data = old_q = None
        for n in counts:
            p, o, f = (path(kind, arm, n) for kind in ('picks', 'observations', 'fits'))
            pick, obs, fit = map(read, (p, o, f))
            assert fit['observations_sha256'] == digest(o)
            assert digest(p) == obs['pick_sha256'] == obs['reveal']['authorization']
            assert pick['chosen'] <= obs['reveal']['at'] <= obs['acquired'] <= fit['started']
            assert pick['calibration_sha256'] == digest(OUT/'calibration.json')
            keys = tuple(map(tuple, obs['keys']))
            assert keys == prefix+tuple(map(tuple, pick['reveal'])) and set(keys) <= set(POOL)
            assert len(set(keys)) == n and keys[:3] == START
            data = unpack(obs['values'])
            if n > 3:
                assert pick['previous_fit'] == digest(path('fits', arm, n-1))
                assert pick['previous_observations'] == digest(path('observations', arm, n-1))
                np.testing.assert_array_equal(old_data, data[:, :-1])
                if arm == 'preset':
                    assert keys == START+PRESET[:n-3]
                else:
                    grid = np.array(pick['grid_gains'], dtype=float)
                    mask = set(map(tuple, np.argwhere(np.isfinite(grid))+1))
                    assert mask == set(POOL)-set(prefix)
                    assert tuple(np.array(np.unravel_index(np.nanargmax(grid), grid.shape))+1) == keys[-1]
                    np.testing.assert_array_equal(pick['states'][0], old_q)
            expected = []
            with table.path.open('rb') as raw:
                for i, j in keys:
                    column = []
                    for g in GHZ:
                        def pair(r):
                            raw.seek(table.offsets[i, r, g][0])
                            return np.array(list(map(float, raw.readline().split()[3:]))).view(complex)
                        total, incident = pair(j)
                        opposite = (2*(i-1)+36) % 72+1
                        # Read only the empty-scene columns at this calibration key.
                        raw.seek(table.offsets[i, opposite, g][0])
                        re, im = raw.readline().split()[-2:]
                        c = complex(float(re), -float(im))/rod.unit_field(
                            measured.wavenumber(g), abs(TX[i-1]-RX[opposite-1]))
                        column.append((total-incident).conjugate()/c)
                    expected.append(column)
            np.testing.assert_allclose(data, np.array(expected).T, atol=1e-14, rtol=1e-12)
            simple = True
            for s in fit['stages']:
                frames = s['frames']
                assert len(frames) == s['steps']+1
                assert [r['iteration'] for r in frames] == list(range(len(frames)))
                t = [r['elapsed_seconds'] for r in frames]
                assert t == sorted(t) and 0 <= t[0] <= t[-1] <= s['seconds']
                if s['name'] != 'warm':
                    np.testing.assert_array_equal(old_q, frames[0]['q'])
                    np.testing.assert_array_equal(s['q'], frames[-1]['q'])
                    assert np.all(np.diff([r['objective'] for r in frames]) < 0)
                    simple &= all(r['simple'] for r in frames)
                    count = len(s['frequencies_ghz'])
                    loss = np.mean(relative(fields(np.array(s['q']), keys, count, fine=True)[0],
                                            data[:count])**2)
                    np.testing.assert_allclose(loss, s['fine_loss'], rtol=1e-10, atol=1e-14)
                old_q = np.asarray(s['q'])
            prefix, old_data = keys, data
            report[stem(arm, n)] = dict(links=n, raw_calibration_and_carry=True, ordered=True,
                                         all_accepted_simple=simple, timing=True, masked=True)
    return report


def save_film(obj):
    target = OUT/'film.json'
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(portable(obj), allow_nan=False, separators=(',', ':'))+'\n')
    temporary.replace(target)


def score(arms, table, failures):
    """Scoring only, after closing both paths. Neither truth nor hidden fields are fit inputs."""
    freeze = OUT/'closed.json'
    locked = read(freeze)['sha256']
    assert all(digest(OUT/file) == checksum for file, checksum in locked.items())
    hidden = table.holdout(freeze)
    truth = dict(center_mm=[0, 30], radius_mm=15, permittivity=3,
                 reference='Nominal paper geometry in the registered Cartesian frame, approximate position.')
    reference = polygon(.030j+.015*np.exp(2j*np.pi*np.arange(16384)/16384))
    definitions = dict(
        loss='Mean squared relative complex field error across active frequencies, without the shape penalty.',
        heldout_relative_error='Root mean square of the five relative complex norm errors on 144 withheld links, 2–6 GHz, 96 nodes.',
        area_error='Missing plus excess area divided by the nominal disk area, with no fitted alignment.',
        score='Mean information gain in nats over the current fit and two local shapes, higher is better.',
        noise='A 20% relative working scale splits the current field norm across real and imaginary components per frequency, without a noise test.',
        timing='Fit clocks include the warm-up, nodal stages and their 96-node checks, choice clocks cover ranking, excluding file I/O, reading, independent verification, scoring and rendering.')
    film = dict(frequencies_ghz=GHZ, truth=truth, tx_radius_mm=720, rx_radius_mm=760, threads=1,
                shared_start=True, start=dict(center_mm=[0, 0], radius_mm=26, permittivity=2),
                solver='Nodal 48, checked at 96, with modal Müller and slider warm-up',
                definitions=definitions, arms={}, failures=failures,
                heldout=dict(links=[link(k) for k in HELD], count=len(HELD),
                             rule='Nominal Tx 10° then every 60°, with all measured Rx ending in 5°. Excluded from fitting and selection.'))
    if '--resume' in sys.argv:
        bad = read(FAILED/'fits/shared_3.json')['stages'][-1]
        film['restart'] = dict(stage='2–3 GHz', reason='The 512-point check missed a crossing at step 26.',
            change='Reject every trial with a crossing at 16,384 points, resuming after step 25.',
            iterations_lost=bad['steps']-25, seconds_lost=bad['seconds']-bad['frames'][25]['elapsed_seconds'],
            lost_work_in_totals=False, next_damping=bad['trials'][43]['damping'])
    summary = {}
    for arm, counts in arms.items():
        film['arms'][arm] = []
        elapsed = selection = iterations = 0
        for n in counts:
            stages = read(path('fits', arm, n))['stages']
            pick = read(path('picks', arm, n)) if arm == 'active' and n > 3 else None
            links = read(path('observations', arm, n))['links']
            elapsed += sum(s['seconds'] for s in stages)
            selection += pick['seconds'] if pick else 0
            iterations += sum(s['steps'] for s in stages)
            q = np.array(stages[-1]['q'])
            pred = fields(q, HELD, fine=True)[0]
            coarse = fields(q, HELD)[0]
            by_f = relative(pred, hidden)
            error = np.sqrt(np.mean(by_f**2))
            shape = polygon(outline(q, 16384))
            area = shape.symmetric_difference(reference).area/reference.area
            stats = dict(n=n, iterations=iterations, fit_seconds=elapsed, choice_seconds=selection,
                         loss=stages[-1]['loss'], fine_loss=stages[-1]['fine_loss'],
                         heldout_relative_error=error, heldout_by_frequency=by_f,
                         heldout_coarse=np.sqrt(np.mean(relative(coarse, hidden)**2)),
                         prediction_resolution_gap=np.linalg.norm(pred-coarse)/np.linalg.norm(pred),
                         area_error=area, permittivity=eps(q), settled=stages[-1]['settled'],
                         radius_mm=np.sqrt(shape.area/np.pi), centroid_mm=list(shape.centroid.coords[0]),
                         stop=stages[-1]['stop'], failure=None)
            record = dict(stats, links=links, stages=stages, pick=pick)
            if n == 6:
                record.update(heldout_measured=pack(hidden), heldout_predicted=pack(pred))
            film['arms'][arm].append(record)
            summary[stem(arm, n)] = dict(stats, links=links)
            write(path('scores', arm, n), dict(stats, predicted=pack(pred), coarse=pack(coarse)))
    assert all(digest(OUT/file) == checksum for file, checksum in locked.items())
    write(OUT/'heldout.json', dict(values=pack(hidden), keys=HELD, access=table.parsed[-1]))
    write(OUT/'summary.json', summary)
    save_film(film)


def physical_check():
    """Independent modal prediction in metres using the actual air wavenumbers. No target data."""
    np.testing.assert_allclose(K*SCALE, [S.wavenumber(f) for f in S.FREQUENCIES_HZ], rtol=1e-14)
    q = M.circle()
    ctx = D.context(48)
    z = locations(START+PRESET)/S.LENGTH
    acq = D.PointSourceAcquisition(np.column_stack((z[:, 0].real, z[:, 0].imag)),
                                   np.column_stack((z[:, 1].real, z[:, 1].imag)), paired=True)
    circle = FourierCurve.circle(.026/S.LENGTH, 0j)
    token = ctx.resolution_profile(circle.band)['production']
    independent = np.array([D.modal_muller.forward_solve(
        circle, D.Observation(k*S.LENGTH, acq, np.ones(acq.data_shape), f), 2., token,
        context=ctx).prediction for k, f in zip(K, FREQ)])
    pred, jac = fields(q, START+PRESET, derivative=True)
    err = np.linalg.norm(pred-independent)/np.linalg.norm(independent)
    assert err < 1.e-5, err
    cols = []
    for ix in (0, 2, 3, 27):
        d = np.eye(28)[ix]*1e-7
        delta = fields(q+d, START+PRESET)[0]-fields(q-d, START+PRESET)[0]
        cols.append(np.linalg.norm(delta/2e-7-jac[..., ix])/np.linalg.norm(jac[..., ix]))
    assert max(cols) < .001, cols
    return dict(physical_modal_vs_nodal=err, derivative_relative_errors=cols, columns=[0, 2, 3, 27])


def high_material_check(table):
    """Check the previous calibration and physical air model without analysing any withheld total."""
    previous = read(PRIOR_CHECK)['calibration']['rod']['factors']['cc_csi']
    ref = unpack([[previous[str(g)][str(i)] for i in range(1, 37)] for g in GHZ])
    np.testing.assert_allclose(ref, table.factors, rtol=1e-12)
    q = np.array(read(FAILED/'fits/shared_3.json')['stages'][0]['q'])
    curve = FourierCurve.circle(q[2]*SCALE/S.LENGTH, complex(*q[:2])*SCALE/S.LENGTH)
    ctx = D.context(48)
    z = locations(START)/S.LENGTH
    acq = D.PointSourceAcquisition(np.c_[z[:, 0].real, z[:, 0].imag],
                                   np.c_[z[:, 1].real, z[:, 1].imag], paired=True)
    token = ctx.resolution_profile(curve.band)['production']
    independent = np.array([D.modal_muller.forward_solve(curve,
        D.Observation(k*S.LENGTH, acq, np.ones(acq.data_shape), f), eps(q), token,
        context=ctx).prediction for k, f in zip(K, FREQ)])
    err = np.linalg.norm(fields(q, START, fine=True)[0]-independent)/np.linalg.norm(independent)
    assert err < 1.e-6
    return dict(saved_calibration_sha256=digest(PRIOR_CHECK), factors_checked=ref.size,
                max_relative_factor_error=np.max(abs(table.factors/ref-1)), warm_permittivity=eps(q),
                physical_modal_vs_nodal_96=err, warm_radius_mm=q[2]*SCALE*1000)


def main():
    torch.set_num_threads(1)
    OUT.mkdir(parents=True, exist_ok=False)
    arms = dict(active=[], preset=[])
    failures = {}
    state = dict(started=utc(), status='running', python=platform.python_version(),
                 numpy=np.__version__, torch=torch.__version__, threads=torch.get_num_threads(),
                 source_sha256={str(p):digest(p) for p in [PLAN, Path(__file__).relative_to(Path.cwd()),
                     *[Path(m.__file__).relative_to(Path.cwd()) for m in
                       (M, A, L, S, fitter, L.W, L.W.checked_fit, L.W.checked_fit.M, D,
                        rules, rod, measured)]]}, scale=SCALE, working_relative=WORKING_SCALE,
                 coordinates='Internal q lengths multiply by 0.4 for metres. exp(q[-1])/4 gives relative permittivity in air.',
                 arms=arms, failures=failures)
    write(OUT/'state.json', state)
    table = None
    try:
        table = Table()
        write(OUT/'calibration.json', table.calibration)
        state['checks'] = physical_check()
        if '--resume' in sys.argv:
            state['checks']['before_resume'] = high_material_check(table)
            state['resumed_from'] = str(FAILED)
            resume_shared(table)
        else:
            acquire(table, 'shared', 3)
        for arm in arms:
            arms[arm].append(3)
            for n in range(4, 7):
                try:
                    acquire(table, arm, n)
                    arms[arm].append(n)
                except Exception:
                    failures[arm] = dict(n=n, error=traceback.format_exc())
                    traceback.print_exc()
                    break
        write(OUT/'closed.json', dict(closed=utc(), arms=arms, failures=failures, sha256=hashes()))
        state['checks']['records'] = verify(arms, table)
        score(arms, table, failures)
        state['status'] = 'incomplete' if failures else 'complete'
    except Exception:
        state.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        if table is not None:
            write(OUT/'reveals.json', table.parsed)
        state.update(finished=utc(), sha256=hashes())
        write(OUT/'state.json', state)
    if failures:
        sys.exit(1)


if __name__ == '__main__':
    main()
