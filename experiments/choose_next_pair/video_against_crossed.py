"""Two films of our rule on a crossed start (arm X, right), against the Active EM rule (arm R) or six fixed pairs (arm F), left.

Everything drawn is read from activity 29's records, whose format is in that activity's plan. ``prepare`` checks them first: hashes,
starts, choices saved before their readings, unchanged earlier readings, the chain of stages, and score, misfit, limit, pass and area
error worked out again. It stops at the first difference. An arm that stopped early keeps its last outline. Arm R compares its fit with
one of 24 shapes sampled around it, which the records call its rival. It is no separate solution, so the film calls it a sample. The
panels, timing and controls come from activity 26's script. No fit is run.

    export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
    python -m experiments.choose_next_pair.video_against_crossed prepare --film fixed --work <folder>
    python -m experiments.choose_next_pair.video_against_crossed render --film fixed --work <folder> [--stills 6 29] [--out <page folder>]
    python -m experiments.choose_next_pair.video_against_crossed page --film fixed --work <folder> --out <page folder>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import video_adaptive_pairs as A, video_paired_and_mixed as V
from .video_grid_and_free import (AMBER, BLUE, DRAWN, FPS, GREEN, HIGH, INK, MUTED, NOW, ORANGE, SAME, SPINE, SURE,
                                  SURFACE, VIOLET, WAS, WIDE, crosses, px)

RUN = Path('results/active_sensing/2026-12-30_compare_adaptive_and_fixed_reception')
NAMES, DRAW, COUNTS, CROSS = V.NAMES, 2, A.COUNTS, A.CROSS
FILMS = dict(active='RX', fixed='FX')
ARMS = dict(R='Active EM rule', F='Six fixed pairs', X='Our rule')
SCENES, STARTS = A.SCENES['crossed'], A.STARTS['crossed']                # the shorter timing of activity 26
SPACED = [60.*k for k in range(6)]
words, spot, apart = A.words, A.spot, A.apart


# --- data -------------------------------------------------------------------------------------------------------------
def prepare_arm(job):
    shape, arm = job
    import shapely
    from scipy.spatial import cKDTree
    from bem_inverse.io import curve_from, digest, read
    from experiments.benchmark import campaign as B
    from . import adaptive_pairs as P, continuous_data as D, cross_pair as X, fitter, ladder_a as L, mixed_circle as M, modal_fit as MF
    from . import rules as R, scene as S, score, table as T
    from .replay_fits import readings

    def same(a, b, what, rtol=1e-8):
        if not np.allclose(a, b, rtol=rtol, atol=1e-12):
            raise ValueError(f'{shape} {arm}: {what} is {a} now and {b} in the saved run.')

    truth = S.State(curve_from(read(B.INPUTS/'inputs'/shape/'truth.json')).coefficients*S.LENGTH, 4.*S.BACKGROUND_PERMITTIVITY)
    polygon = lambda z: shapely.Polygon(np.column_stack((z.real, z.imag)))
    true, fine = 100*truth.points(DRAWN), 100*truth.points(SURE)
    tree, solid = cKDTree(np.column_stack((fine.real, fine.imag))), polygon(fine)
    arrays, states, stages, links, picks = dict(truth=true), [], [], {}, {}

    def keep(q):
        """One saved state as drawn: outline (cm), distance of the true outline from it (mm, + outside), order sizes (% of radius)."""
        state, name, overlap = MF.state(q), f'{arm}_{len(states)}', 0.
        z, dense = 100*state.points(DRAWN), 100*state.points(SURE)
        if crosses(z) or crosses(dense):
            overlap = 100*abs(polygon(dense).area-shapely.make_valid(polygon(dense)).area)
        far = 10*tree.query(np.column_stack((z.real, z.imag)))[0]
        c = np.asarray(state.coefficients)
        k0 = len(c)//2
        arrays[name+'_outline'] = z
        arrays[name+'_gap'] = np.where(shapely.contains_xy(solid, z.real, z.imag), far, -far)
        arrays[name+'_orders'] = np.array([100*abs(c[k0+k])/abs(c[k0+1]) if abs(k) <= k0 else 0. for k in V.ORDERS])
        states.append(dict(area=100*score.errors(state, truth)['area_error'], contrast=float(state.permittivity/S.BACKGROUND_PERMITTIVITY),
                           typical=float(np.median(far)), largest=float(far.max()), crosses=crosses(dense), overlap=overlap))

    def information(pick, end, n):
        """Our rule's score of the grid and of the pick, worked out again from the fit before the choice."""
        gain = P.Gain(P.layout([tuple(v) for v in heard], 'A'), 'A', end)  # one link a pair, so the crossed links count as three pairs
        np.testing.assert_allclose(gain.states, pick['states'], rtol=1e-8, atol=1e-12)
        grid = np.array(pick['grid_gains'])
        same(gain(X.GRID).reshape(grid.shape), grid, 'the score of the grid', 1e-7)
        same(gain(np.array([pick['pair']]))[0], pick['gain'], 'the score of the pick', 1e-7)
        if pick['gain'] < grid.max():
            raise ValueError(f'{shape} {arm} {n}: the pick is not the best score.')
        trials = [np.array(e) for e in pick['states'][1:]]               # stepped both ways from the fit along its least certain direction
        arrays[f'{arm}_{n}_ends'] = np.array([100*MF.state(e).points(DRAWN) for e in trials])
        around = arrays[f'{arm}_{len(states)-1}_outline']
        return dict(misfits=[float(MF.misfit(e, pairs, row)/end['N']) for e in trials], problems=pick['end_problems'], halved=pick['halved'],
                    reach=[float(10*max(np.abs(around-v).min() for v in z)) for z in arrays[f'{arm}_{n}_ends']],
                    crossing=[crosses(100*MF.state(e).points(SURE)) for e in trials])

    def sampled(pick, end, n):
        """The left rule: the 24 samples, the one used, and its score of the grid and the pick by activity 03's own function."""
        pool, limit = pick['pool'], fitter.LINES['p95'](end['N'])
        if len(pool) != 24 or pick['decision'] != 'rival':
            raise ValueError(f'{shape} {arm} {n}: {len(pool)} samples, {pick["decision"]}.')
        area = lambda state: polygon(1000*state.points(512))
        middle, ends = area(MF.state(q)), []
        for k, x in enumerate(pool):
            z = np.array(x['q'])
            m, finer = (float(MF.misfit(z, pairs, row, fine=f)) for f in (False, True))
            same([m, finer, limit], [x['misfit'], x['fine_misfit'], x['limit']], f'misfit of sample {k}', 1e-7)
            shape_ = area(MF.state(z))
            away = shape_.symmetric_difference(middle).area if shape_.is_valid else np.nan
            if x['passed']:
                same(away, x['distance'], f'distance of sample {k}', 1e-6)
                if max(m, finer) > limit or crosses(100*MF.state(z).points(SURE)):
                    raise ValueError(f'{shape} {arm} {n}: sample {k} should not have passed.')
            ends.append(away if x['passed'] and x['distinct'] else -1.)
        best = int(np.argmax(ends))
        if best != pick['rival'] or ends[best] <= 0 or not pick['main_passed'] or max(end['M'], end['M_fine']) > limit:
            raise ValueError(f'{shape} {arm} {n}: another sample should have been used.')
        other, physics = np.array(pool[best]['q']), D.context(MF.CUTOFFS[0])
        np.testing.assert_array_equal(other, pick['rival_q'])
        old = MF.jacobian_rows(physics, q, heard).reshape(-1, MF.SIZE)
        old = np.vstack((old, np.diag(1/L.stage_model(5).prior(MF.SIZE))))

        def left(links):
            some = S.AnglePairs(links, repeated=True)
            d = (MF.fields(other, some, physics=physics)[0]-MF.fields(q, some, physics=physics)[0]).T/T.ETA
            return R.profiled(old, MF.jacobian_rows(physics, q, links)[0], np.concatenate((d.real, d.imag), axis=1))
        grid = np.array(pick['grid_gains'])
        same(left(X.GRID).reshape(grid.shape), grid, 'the score of the grid', 1e-5)
        same(left(np.array([pick['pair']]))[0], pick['gain'], 'the score of the pick', 1e-5)
        if pick['gain'] < grid.max():
            raise ValueError(f'{shape} {arm} {n}: the pick is not the best score.')
        arrays[f'{arm}_{n}_ends'] = 100*MF.state(other).points(DRAWN)[None]
        usable = sum(v > 0 for v in ends)
        return dict(usable=usable, found=f'{usable} of 24 samples still fit, the furthest is drawn', away=ends[best], share=100*ends[best]/middle.area,
                    misfit=pool[best]['misfit']/end['N'], contrast=float(MF.state(other).permittivity/S.BACKGROUND_PERMITTIVITY),
                    reach=float(10*np.abs(arrays[f'{arm}_{n}_ends'][0][:, None]-arrays[f'{arm}_{len(states)-1}_outline'][None]).min(1).max()))

    q, past, row, heard, stopped = M.circle(), None, None, None, None
    counts = (6,) if arm == 'F' else COUNTS
    for n in counts:
        name = M.filename((shape, DRAW, n, arm))
        if not (RUN/'fits'/name).exists():
            failure = read(RUN/'failures'/name)
            stopped = dict(count=n, reason=failure['reason'])
            break
        fit, seen, scored = (read(RUN/part/name) for part in ('fits', 'observations', 'scores'))
        if fit['observations_sha256'] != digest(RUN/'observations'/name):
            raise ValueError(f'{name}: the fit used other readings.')
        stations, slots = [list(map(float, s)) for s in seen['stations']], [tuple(s) for s in seen['slots']]
        first = n == counts[0]
        if first:
            sites = SPACED if arm == 'F' else SPACED[::2]
            np.testing.assert_array_equal(stations, [(s, s) for s in sites])
        else:                                                            # the choice: from the last fit, before the new reading
            pick, before = read(RUN/'picks'/name), M.filename((shape, DRAW, n-1, arm))
            if pick['previous_fit'] != digest(RUN/'fits'/before) or pick['previous_observations'] != digest(RUN/'observations'/before):
                raise ValueError(f'{name}: the choice was made from another fit.')
            np.testing.assert_array_equal(stations, past+[pick['pair']])
            more = information(pick, end, n) if arm == 'X' else sampled(pick, end, n)
            grid = np.array(pick['grid_gains'], float)                   # transmitter, then receiver
            if np.any(np.array(pick['grid_sites']) != np.arange(0, 360, 10)):
                raise ValueError(f'{name}: another grid.')
            arrays[f'{arm}_{n}_scores'] = grid
            picks[n] = dict(pair=stations[-1], gap=apart(stations[-1]), gain=pick['gain'], low=float(grid.min()), high=float(grid.max()),
                            limit=fitter.LINES['p95'](end['N'])/end['N'], **more)
        if slots != (list(CROSS)+[(k, k) for k in range(3, n)] if arm != 'F' else [(k, k) for k in range(6)]):
            raise ValueError(f'{name}: unexpected links.')
        heard = [(stations[t][0], stations[r][1]) for t, r in slots]     # the angles of each link
        np.testing.assert_array_equal(seen['pairs'], S.canonical_degrees(heard))
        data = readings(seen)
        if row is not None:
            np.testing.assert_array_equal(data[:, :row.shape[1]], row)
        past, row, links[n] = stations, data, slots
        pairs = S.AnglePairs(seen['pairs'], repeated=True)
        np.testing.assert_array_equal(fit['start'], q)                   # the circle at first, then the last outline and material
        if first:
            keep(q)
            q = np.array(fit['warmup']['q'])
            if np.any(q[3:-1]):
                raise ValueError('The warm-up moved more than centre, radius and material.')
            keep(q)
            states[-1]['iterations'] = fit['warmup']['iterations']
        if len(fit['stages']) != (5 if first else 1):
            raise ValueError(f'{name}: {len(fit["stages"])} stages.')
        for j, end in enumerate(fit['stages'], 1 if first else 5):
            limit = fitter.LINES['p95'](end['N'])
            same(MF.misfit(q, pairs, data[:j]), end['start_M'], 'misfit at the start of a stage')
            held = M.held_indices(V.FREE[j-1])
            np.testing.assert_array_equal(np.array(end['q'])[held], q[held])
            q = np.array(end['q'])
            same(MF.misfit(q, pairs, data[:j]), end['M'], 'misfit')
            same(MF.misfit(q, pairs, data[:j], fine=True), end['M_fine'], 'misfit at the finer cutoff')
            if end['N'] != 2*j*len(slots) or end['free'] != V.FREE[j-1]:
                raise ValueError(f'{name} stage {j}: not the expected stage.')
            keep(q)
            stages.append(dict(pairs=n, frequencies=j, start=end['start_M']/end['N'], end=end['M']/end['N'], values=end['N'],
                               limit=limit/end['N'] if j == 5 else V.NOISE_STOP, iterations=end['steps'], stop=end['stop'], valid=bool(end['valid']),
                               passes=bool(end['valid'] and max(end['M'], end['M_fine']) <= limit) if j == 5 else None))
        if scored['valid']:
            same(states[-1]['area'], scored['area_pct'], 'area error')
        same(limit, scored['limit'], 'limit of the data check')
        if not stages[-1]['passes'] == end['passes'] == scored['passed']:
            raise ValueError(f'{name}: pass or fail differs from the saved run.')
    last = max(links)
    if arm == 'F':                                                       # the same six links at every moment of the film
        links = {n: links[6] for n in COUNTS}
    return arrays, dict(states=states, stages=stages, links=links, stations=past, measured=heard, picks=picks, last=last, stopped=stopped), row


def prepare(kind, work, workers):
    from bem_inverse.io import digest, read
    run = read(RUN/'state.json')
    changed = [path for path, value in run['sha256'].items() if digest(path) != value]
    if changed:
        raise ValueError(f'Changed since the run: {changed}')
    recorded = {Path(p) for p in run['sha256']}
    arms = FILMS[kind]
    loose = [p for part in ('fits', 'observations', 'picks', 'scores', 'failures') for p in (RUN/part).glob('*.json') if p not in recorded and p.stem[-1] in arms]
    if loose:
        raise ValueError(f'Files without a recorded hash: {loose}')
    print(f"{RUN.name}: {run['status']}, {len(recorded)} hashes match, failures {run['failures']}")
    work.mkdir(parents=True, exist_ok=True)
    jobs = [(s, a) for s in NAMES for a in arms]
    with ProcessPoolExecutor(workers) as pool:
        done = dict(zip(jobs, pool.map(prepare_arm, jobs)))
    facts = {}
    for shape in NAMES:
        arrays = {k: v for a in arms for k, v in done[shape, a][0].items()}
        facts[shape] = {a: done[shape, a][1] for a in arms}
        if kind == 'active':                                             # one fit on one set of readings until the first choice
            np.testing.assert_array_equal(done[shape, 'R'][2][:, :3], done[shape, 'X'][2][:, :3])
            for k in range(7):
                np.testing.assert_array_equal(arrays[f'R_{k}_outline'], arrays[f'X_{k}_outline'])
        np.savez_compressed(work/f'{shape}.npz', **arrays)
        for a in arms:
            f = facts[shape][a]
            print(f"{shape} {a}: {len(f['stages'])} stages and {len(f['picks'])} choices worked out again, stopped {f['stopped']}")
            for k, x in enumerate(f['states']):
                if x['crosses']:
                    print(f"  state {k}: the outline crosses itself, by {x['overlap']:.4f} mm2, drawn as saved")
    (work/'facts.json').write_text(json.dumps(facts, indent=1))


def page(kind, work, out):
    """The numbers behind the page, ``data.js``."""
    facts = json.loads((work/'facts.json').read_text())
    short = lambda v: round(v, 4) if isinstance(v, float) else [short(x) for x in v] if isinstance(v, list) else {k: short(x) for k, x in v.items()} if isinstance(v, dict) else v
    film = {s: {a: short(dict(states=f['states'], stages=[dict(x, stop=V.STOPS.get(x['stop'], x['stop'])) for x in f['stages']], stations=f['stations'], last=f['last'], stopped=f['stopped'],
                              picks={n: dict(p, words=words(p['pair'])) for n, p in f['picks'].items()})) for a, f in both.items()} for s, both in facts.items()}
    out.mkdir(parents=True, exist_ok=True)
    times = dict(length=round(float(STARTS[-1]), 2), scenes=[[name, k, round(float(t), 2)] for (name, k, _), t in zip(SCENES, STARTS)])
    (out/'data.js').write_text('const DATA='+json.dumps(dict(times=times, film=film), separators=(',', ':'), ensure_ascii=False)+';\n')


# --- drawing ----------------------------------------------------------------------------------------------------------
class Film:
    def __init__(self, kind, shape, work):
        self.kind, self.arms, self.shape, self.data = kind, FILMS[kind], shape, dict(np.load(work/f'{shape}.npz'))
        self.facts = json.loads((work/'facts.json').read_text())[shape]
        sizes = {a: len(self.facts[a]['states']) for a in self.arms}
        # Both sides always share the scale of the close-up. A side that is finished or stopped keeps its last outline.
        steps = (2, 3, 5, 10, 15, 20, 30, 40, 60, 80, 120)
        far = [max(self.facts[a]['states'][min(k, sizes[a]-1)]['largest'] for a in self.arms) for k in range(10)]
        self.window = [next(v for v in steps if v >= 1.08*max(far[k:])) for k in range(10)]
        short = min(sizes.values())
        self.window[short-1:] = [self.window[short-1]]*(11-short)          # no change of scale under an outline that stays
        self.most = 1.05*max(self.data[f'{a}_{k}_orders'].max() for a in self.arms for k in range(sizes[a]))
        self.still = {(a, k): np.array_equal(self.data[f'{a}_{k}_outline'], self.data[f'{a}_{k-1}_outline']) for a in self.arms for k in range(1, sizes[a])}


def heading(film, scene, k, p):
    """Title and the line under it."""
    name, both, left, fixed = NAMES[film.shape], film.facts, film.arms[0], film.kind == 'fixed'
    at = lambda a, n: min(n, both[a]['last'])-3 if a != 'F' else 0       # the last fit of a side at n pairs
    word = lambda a, n: 'passes' if both[a]['stages'][4+at(a, n)]['passes'] else 'fails'
    area = lambda a, n: f"{both[a]['states'][6+at(a, n)]['area']:.1f}%"
    halted = lambda n: both[left]['last'] < n
    def told(n):
        if fixed:
            return f"Data check: left {word(left, n)} with 6 links, right {word('X', n)} with {n}. Area error: {area(left, n)} against {area('X', n)}."
        if n == 3:
            return f"Still one and the same fit on both sides. Data check: {word('X', 3)}. Area error: {area('X', 3)}."
        return f"Data check: left {word(left, n)}, right {word('X', n)}. Area error: {area(left, n)} against {area('X', n)}."+(' Left has stopped.' if halted(n) else '')
    if scene == 'sites':
        return ((f'{name}: six fixed pairs against three sites', 'Left: all six pairs, 60° apart, are measured before the fit starts. Right: three sites to start, the rest to be chosen.') if fixed else
                (f'{name}: the same three sites to start', 'Each site, at 0°, 120° and 240°, holds a transmitter and a receiver. Only the rule for the later pairs differs.'))
    if scene == 'fire':
        return ((f'{name}: right, transmitter {k} sends', f'Right: only receiver {k%3+1}, at the next site, listens. Left: each receiver has already heard its own transmitter.') if fixed else
                (f'{name}: transmitter {k} sends', f'On both sides only receiver {k%3+1}, at the next site, listens.'))
    if scene == 'count':
        return ((f'{name}: 6 links against 3', 'Left has all its readings. Right has half as many, and will choose where the other three come from.') if fixed else
                (f'{name}: the same 3 links on each side', 'The same three readings, noise included. Any difference later comes from the rule.'))
    if scene == 'start':
        return f'{name}: one start', 'Each side starts once, from the same centred 65 mm circle with contrast 2.'
    if scene == 'warm':
        return f'{name}: warm-up at 0.4 GHz', 'The warm-up moves only the centre, the radius and the material.'
    if scene == 'stage':
        title = f'{name}: frequency stage {k} of 5'
        if k == 5 and p[4] >= .5:
            return title, told(3)
        return title, (f'Fit the {V.GHZ[0]} GHz readings with {V.FREE[0]} of the 28 numbers free.'+(' Left uses all six links in every stage.' if fixed else ' Both sides are still one and the same fit.') if k == 1 else
                       f'Add {V.GHZ[k-1]:.1f} GHz, now with {V.FREE[k-1]} of the 28 numbers free. Keep every earlier frequency and go on from the outline on screen.')
    pick = lambda a: both[a]['picks'].get(str(k))
    if scene == 'choose':
        title = f"{name}: {'right' if fixed or halted(k) else 'each fit'} chooses its pair {k}"
        if fixed:
            return title, ('No new reading yet. The right fit scores every pair of angles: how much would the new link shrink the doubt? Left is finished.' if p[1] == 0 else
                           f"The best score wins: {words(pick('X')['pair'])}. Left keeps its six links.")
        if p[1] == 0:
            return title, 'No new reading yet. '+('Left has stopped.' if halted(k) else 'Left: where would the fit and a nearby shape that still fits differ most?')+' Right: what shrinks the doubt most?'
        mine = 'Left has stopped.' if halted(k) else f"Each side takes its own best score. Left: {words(pick(left)['pair'], short=True)}."
        return title, f"{mine} Right: {words(pick('X')['pair'], short=True)}."
    if scene == 'pair':
        title = f"{name}: {'right adds' if fixed or halted(k) else 'adding'} pair {k}"
        if p[4] >= .5:
            return title, told(k)
        if p[3] == 0:
            return title, (f'Now the reading. Right: transmitter {k} sends and only receiver {k} listens.'+(' Left: no new reading, the fit is finished.' if fixed else ' Left has stopped.') if fixed or halted(k) else
                           f'Now the reading. On each side, transmitter {k} sends and only receiver {k} listens.')
        return title, ('Right goes' if fixed or halted(k) else 'Go')+' on from the outline on screen, with no restart. All five frequencies and all 28 numbers stay in use.'
    return f"{name}: {'six links each' if fixed or not halted(6) else 'at the end'}", ('' if fixed else 'One start, one set of first readings, two rules. ')+told(6)


def frame(figure, film, state):
    import matplotlib.pyplot as plt
    figure.clear()
    scene, index, p = state
    place = lambda x, y, w, h: figure.add_axes([x/WIDE, y/HIGH, w/WIDE, h/HIGH])
    say = lambda x, y, text, size, **k: figure.text(x/WIDE, y/HIGH, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    title, line = heading(film, scene, index, p)
    say(28, 956, title, 30, fontweight='bold')
    say(28, 925, line, 20, color=MUTED)
    say(1572, 958, 'one noise draw, no ranking', 17, color=MUTED, ha='right')
    for arm, left in zip(film.arms, (0, WIDE//2)):
        half = Half(film, arm, left, state, place, say, plt)
        half.ring()
        half.scores() if half.choice else half.matrix()
        if scene in ('sites', 'fire', 'count'):
            half.who_hears_whom()
        else:
            half.gap(), half.misfit(), half.orders(), half.errors()
    figure.add_artist(plt.Line2D([.5, .5], [.06, .9], color=SPINE, lw=1))
    key = place(28, 8, 1560, 30)
    key.axis('off'), key.set_xlim(0, 1560), key.set_ylim(0, 30)
    line = lambda **k: lambda x: key.plot([x, x+26], [15, 15], **k)
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    items = [('fitted shape', 146, line(color=AMBER, lw=3.5)), ('true shape', 136, line(color=INK, lw=1.8, ls=(0, (3, 2)))),
             ('missing or added area', 226, line(color=WAS, lw=11, solid_capstyle='butt')), ('transmitter', 134, dot('o', ms=10, color=ORANGE)),
             ('receiver', 112, dot('s', ms=9, color=GREEN))]
    items += ([('trial shapes, also scored' if film.kind == 'fixed' else 'sampled or trial shapes', 262, line(color=VIOLET, lw=1.8)), ('link already measured', 220, dot('o', ms=7, color=SURFACE, mec=INK, mew=1.2)),
               ('chosen pair', 0, lambda x: [key.plot([x+13], [15], 'o', ms=11, color='none', mec=c, mew=w) for c, w in ((INK, 4), ('white', 1.8))])] if scene == 'choose' else
              [('link within a pair', 188, dot('s', ms=11, color=SAME)), ('link between two pairs', 238, dot('s', ms=11, color=BLUE)),
               ('misfit at start, end of a stage', 0, lambda x: key.plot([x+4, x+22], [15, 15], 'o', ms=8, color=SURFACE, mec=NOW, mew=1.6) and key.plot([x+22], [15], 'o', ms=8, color=NOW))])
    x = 0
    for text, wide, draw_ in items:
        draw_(x)
        key.text(x+34, 15, text, fontsize=px(16), color=MUTED, va='center')
        x += wide


class Half(A.Half):
    """One side at one moment. ``over``: why this side takes no part in the later pairs, or None."""

    def __init__(self, film, arm, left, state, place, say, plt):
        scene, index, p = state
        last = film.facts[arm]['last']
        self.over = None
        if arm == 'F':
            if scene in ('choose', 'pair', 'end'):                       # the fit ended with the fifth frequency
                self.over, state = 'finished', ('stage', 5, (1.,)*5)
            elif scene == 'sites':
                state = scene, index, (p[0],)*6
        elif scene in ('choose', 'pair') and index > last or scene == 'end' and last < 6:
            self.over, state = 'stopped', (*(('stage', 5) if last == 3 else ('pair', last)), (1.,)*5)
        super().__init__(film, arm, left, state, place, say, plt)
        if arm == 'F':
            self.pairs = 6

    def arrival(self):
        return {s: 1. for s in self.links} if self.arm == 'F' else super().arrival()   # all six were measured before the film's first scene

    def sending(self):
        return None if self.arm == 'F' else super().sending()

    def ring(self):
        import shapely.affinity
        left, say, plt, data = self.left, self.say, self.plt, self.data
        about = dict(R=(262, 'asks where two shapes that still fit differ'), F=(272, '60° apart, all measured from the start'),
                     X=(168, 'asks which link shrinks the doubt most') if self.film.kind == 'active' else (168, 'three crossed links, then one at a time'))[self.arm]
        say(left+28, 878, ARMS[self.arm], 28, fontweight='bold')
        say(left+about[0], 878, about[1], 18, color=MUTED)
        ax = self.place(left+20, 494, 384, 384)
        ax.axis('off'), ax.set_aspect('equal'), ax.set_xlim(-V.REACH, V.REACH), ax.set_ylim(-V.REACH, V.REACH)
        ax.add_patch(plt.Circle((0, 0), V.RING, fill=False, ec=SPINE, lw=1.6, zorder=1))
        for k, alpha in self.shown:
            self.fill(ax, shapely.affinity.scale(self.difference(k), V.ZOOM, V.ZOOM, origin=(0, 0)), color=WAS, alpha=.8*alpha, zorder=2)
        curves = [('truth', 1, dict(color=INK, lw=1.7, ls=(0, (3, 2)), zorder=5))]+[(f'{self.arm}_{k}_outline', a, dict(color=AMBER, lw=3, zorder=4)) for k, a in self.shown]
        for name, alpha, look in curves:
            z = V.ZOOM*np.append(data[name], data[name][0])
            ax.plot(z.real, z.imag, alpha=alpha, solid_joinstyle='round', **look)
        for z in data.get(f'{self.arm}_{self.choice[0]}_ends', ()) if self.choice else ():   # our rule's two trial shapes, or the left rule's sample
            z = V.ZOOM*np.append(z, z[0])
            ax.plot(z.real, z.imag, color=VIOLET, lw=1.5, alpha=.9*self.choice[1], zorder=4.5)
        self.sensors(ax)
        if self.scene == 'count' or self.arm == 'F' and self.scene in ('sites', 'fire'):
            self.network(ax, self.p[0] if self.scene in ('sites', 'count') and self.arm != 'F' or self.scene == 'sites' else 1.)
        now = self.sending()
        if now:
            self.beams(ax, *now)
        colour = MUTED
        if self.choice and self.arm == 'R':
            text = self.facts['picks'][str(self.choice[0])]['found']
        elif self.shown:
            text = f"contrast {self.facts['states'][self.done]['contrast']:.2f}, true 4.00"
            if self.facts['states'][self.done]['crosses']:
                text, colour = text.split(',')[0]+', the outline touches itself', V.FAIL
            elif self.choice and all(self.facts['picks'][str(self.choice[0])]['crossing']):
                text, colour = 'its two trial shapes cross themselves', V.FAIL
        else:
            text = f'object drawn {V.ZOOM} times larger than the ring'
        say(left+212, 484, text, 15.5, color=colour, ha='center')

    def network(self, ax, alpha):
        """Every link of this side at once, as arrows between its own sites."""
        at = lambda angle: V.RING*np.exp(1j*np.deg2rad(angle))
        for t, r in self.links:
            a, b = at(self.stations[t][0]), at(self.stations[r][1])
            if t == r:                                                   # out to the object and back to the same site
                side, aim = .8j*a/abs(a), .58*a
                self.arrow(ax, .92*a+side, aim+side, SAME, alpha, 2.6), self.arrow(ax, aim-side, .92*a-side, SAME, alpha, 2.6)
            else:
                way = (b-a)/abs(b-a)
                self.arrow(ax, a+3.2*way, b-3.2*way, BLUE, alpha, 2.6, bend=.42 if ((b-a).conjugate()*(-a)).imag > 0 else -.22)

    def who_hears_whom(self):
        if self.arm != 'F':
            return super().who_hears_whom()
        left, say, seen = self.left, self.say, self.p[0] if self.scene == 'sites' else 1.
        say(left+28, 440, 'Who hears whom', 18, fontweight='bold')
        say(left+28, 419, 'one arrow for each link', 15.5, color=MUTED)
        ax = self.place(left+28, 76, 450, 330)
        ax.axis('off'), ax.set_xlim(0, 450), ax.set_ylim(0, 330)
        for k, y in enumerate(np.linspace(282, 22, 6)):
            ax.plot(70, y, 'o', ms=20, color=ORANGE, alpha=seen), ax.plot(380, y, 's', ms=18, color=GREEN, alpha=seen)
            for x in (70, 380):
                ax.text(x, y-1, str(k+1), color='white', ha='center', va='center', fontsize=px(18), fontweight='bold', alpha=seen)
            self.arrow(ax, 92+1j*y, 358+1j*y, SAME, seen, 3, size=17)
        ax.text(70, 316, 'transmitters', color=MUTED, ha='center', fontsize=px(16)), ax.text(380, 316, 'receivers', color=MUTED, ha='center', fontsize=px(16))
        say(left+520, 280, '6', 110, fontweight='bold'), say(left+520, 238, 'links', 26, fontweight='bold')
        say(left+520, 200, '6 within a pair', 18, color=SAME, fontweight='bold'), say(left+520, 174, '0 between two pairs', 18, color=BLUE, fontweight='bold')
        if self.scene == 'count':
            say(left+520, 128, '60 values in all. Each link gives', 15.5, color=MUTED, alpha=self.p[0])
            say(left+520, 107, '2 values at each of 5 frequencies', 15.5, color=MUTED, alpha=self.p[0])

    def misfit(self):
        """The panel of activity 26. A stage that starts above the chart gets an arrow, and a side with fewer stages says why."""
        super().misfit()
        ax, count, now = self.plt.gcf().axes[-1], len(self.facts['stages']), self.new-1
        high = ax.get_ylim()[1]
        for j, stage in enumerate(self.facts['stages'], 1):
            if stage['start'] > high and (j < now or j == now and self.p[3] > 0):
                ax.plot(j, .8*high, '^', ms=8, color=SURFACE, mec=NOW, mew=1.5, alpha=1 if j < now else self.p[3], zorder=5)
        if self.arm == 'F' or self.over:
            ax.text((count+.5+8.6)/2, 6, 'no later\npairs' if self.arm == 'F' else 'stopped', color=MUTED, fontsize=px(15), ha='center', va='center', linespacing=1.3)

    def scores(self):
        """The saved score of every transmitter and receiver angle, 10 degrees apart, and the pair taken after refining between them."""
        from matplotlib.colors import LinearSegmentedColormap
        left, say, (n, shown, picked) = self.left, self.say, self.choice
        pick, grid = self.facts['picks'][str(n)], self.data[f'{self.arm}_{n}_scores']
        ramp = LinearSegmentedColormap.from_list('score', A.RAMP)
        ax = self.place(left+480, 532, 276, 276)
        ax.set_facecolor(SURFACE), ax.set_aspect('equal'), ax.set_xlim(-5, 355), ax.set_ylim(-5, 355)
        ax.imshow(grid.T, extent=(-5, 355, -5, 355), origin='lower', cmap=ramp, vmin=pick['low'], vmax=pick['high'], alpha=shown, interpolation='nearest', zorder=1)
        ticks = (0, 90, 180, 270)
        ax.set_xticks(ticks), ax.set_yticks(ticks), ax.set_xticklabels([f'{v}°' for v in ticks]), ax.set_yticklabels([f'{v}°' for v in ticks])
        ax.tick_params(colors=MUTED, labelsize=px(15), length=3, color=SPINE, pad=4)
        for side, spine in ax.spines.items():
            spine.set(color=SPINE, visible=side in ('left', 'bottom'))
        wrap = lambda a: (a+5) % 360-5
        for tx, rx in self.facts['measured'][:n-1]:
            ax.plot(wrap(tx), wrap(rx), 'o', ms=7, color=SURFACE, mec=INK, mew=1.2, zorder=3, clip_on=False)
        if picked > 0:
            tx, rx = map(wrap, pick['pair'])
            ax.plot([tx, tx, -5], [-5, rx, rx], color=INK, lw=1, ls=(0, (2, 2)), alpha=.8*picked, zorder=3)
            for colour, wide in ((INK, 5), ('white', 2.2)):
                ax.plot(tx, rx, 'o', ms=15, color='none', mec=colour, mew=wide, alpha=picked, zorder=5, clip_on=False)
            ax.plot(tx, -5, 'o', ms=10, color=ORANGE, mec=SURFACE, mew=1, alpha=picked, zorder=6, clip_on=False)
            ax.plot(-5, rx, 's', ms=9, color=GREEN, mec=SURFACE, mew=1, alpha=picked, zorder=6, clip_on=False)
        say(left+436, 852, 'Score of the new link', 18, fontweight='bold')
        say(left+436, 831, 'transmitter across, receiver up', 15.5, color=MUTED)
        bar = self.place(left+560, 486, 116, 9)                          # each side has its own scale: the two rules score different things
        bar.imshow(np.linspace(0, 1, 64)[None], cmap=ramp, aspect='auto', alpha=shown), bar.axis('off')
        say(left+552, 485, f"lowest {pick['low']:.1f}", 14, color=MUTED, ha='right', alpha=shown), say(left+684, 485, f"{pick['high']:.1f} highest", 14, color=MUTED, alpha=shown)

    def errors(self):
        left, say = self.left, self.say
        states, stages, fixed = self.facts['states'], self.facts['stages'], self.arm == 'F'
        say(left+28, 112, 'Area error', 18, color=MUTED), say(left+28, 50, 'Data check', 16, color=MUTED)
        for k, n in enumerate(COUNTS):
            x, end = left+150+104*k, 6 if fixed else 6+k                 # the last state of each pair count
            if fixed and n < 6:
                continue
            last = fixed or self.done == end or k == 0 and self.done < 6
            say(x, 112, f'{n} pairs', 17, color=INK if last else MUTED)
            if end < len(states) and self.done >= end:
                passes = stages[end-2]['passes']
                say(x, 78, f"{states[end]['area']:.1f}%", 25 if last else 21, color=INK if last else MUTED, fontweight='bold' if last else 'normal')
                say(x, 50, 'passes' if passes else 'fails', 16, color=V.PASS if passes else V.FAIL, fontweight='bold')
            elif k == 0 or fixed:
                say(x, 78, f"{states[self.done]['area']:.1f}%", 21), say(x, 50, 'not yet', 16, color=MUTED)
        if fixed:
            say(left+150, 78, 'all six from the start', 18, color=MUTED)
        if self.over:
            head, body = ('Finished', '6 links') if fixed else ('Stopped', f"after pair {self.facts['last']}")
        elif self.choice or self.scene == 'pair':
            n = self.choice[0] if self.choice else self.index
            head, body = f'Pair {n}', words(self.stations[n-1], short=True) if not self.choice or self.choice[2] > 0 else 'choosing'
        elif self.scene == 'stage':
            head, body = f'Up to {V.GHZ[self.index-1]:.1f} GHz', f'{V.FREE[self.index-1]} numbers'
        else:
            head, body = dict(start=('Start', '65 mm circle'), warm=('Warm-up', '0.4 GHz'), end=('Six pairs', f'{len(self.links)} links'))[self.scene]
        say(left+590, 112, head, 18, color=MUTED), say(left+590, 78, body, 23 if len(body) < 15 else 20, fontweight='bold')


def draw(job):
    os.environ['OMP_NUM_THREADS'] = '1'
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    kind, shape, frames, path, work, still = job
    film, last, picture = Film(kind, shape, work), None, None
    figure = plt.figure(figsize=(WIDE/100, HIGH/100), dpi=V.DPI, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{WIDE*V.DPI//100}x{HIGH*V.DPI//100}', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for k in frames:
        state = A.moment('crossed', k/FPS)
        if state != last:
            frame(figure, film, state)
            figure.canvas.draw()
            last, picture = state, np.asarray(figure.canvas.buffer_rgba()).tobytes()
        if still:
            figure.savefig(path/f'{kind}_{shape}_{k/FPS:04.1f}.png', facecolor=SURFACE)
        else:
            pipe.stdin.write(picture)
    if pipe:
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError('ffmpeg failed.')
    return path


def render(kind, work, out, stills, workers):
    if stills:
        with ProcessPoolExecutor(workers) as pool:
            list(pool.map(draw, [(kind, s, [round(t*FPS)], work, work, True) for s in NAMES for t in stills]))
        return
    jobs = [(kind, s, piece.tolist(), work/f'{kind}_{s}_{k:02d}.mp4', work, False) for s in NAMES for k, piece in enumerate(np.array_split(np.arange(round(STARTS[-1]*FPS)), 12))]
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(draw, jobs, chunksize=1))
    (out/'video').mkdir(parents=True, exist_ok=True)

    def join(s):                                                         # join the parts, compress once more, and take the poster from the film
        listing, film = work/f'{kind}_{s}.txt', out/'video'/f'{s}.mp4'
        listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p, job in zip(done, jobs) if job[1] == s))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c:v', 'libx264', '-crf', '23',
                        '-preset', 'slow', '-tune', 'animation', '-g', '120', '-threads', '5', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(film)], check=True)
        chosen = STARTS[[x[:2] for x in SCENES].index(('choose', 4))]+3.6
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(chosen), '-i', str(film), '-frames:v', '1', '-vf', 'scale=1600:-2:flags=lanczos', '-q:v', '3',
                        str(out/'video'/f'{s}.jpg')], check=True)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(join, NAMES))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', choices=('prepare', 'render', 'page'))
    parser.add_argument('--film', choices=tuple(FILMS), required=True)
    parser.add_argument('--work', type=Path, required=True, help='a folder for the prepared states, the parts and the stills')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.what == 'prepare':
        prepare(args.film, args.work, args.workers)
    elif args.what == 'page':
        page(args.film, args.work, args.out or args.work)
    else:
        render(args.film, args.work, args.out or args.work, args.stills, args.workers)
