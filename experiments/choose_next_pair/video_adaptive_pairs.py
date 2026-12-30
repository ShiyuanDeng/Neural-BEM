"""Videos of two fits side by side that each choose their own pairs four to six, from the saved states of activities 24 and 26.

Left is always arm A: each receiver hears only its own transmitter. Right is arm C, where every receiver hears every transmitter, or
arm X, where the first three links cross from one site to the next. All start from one circle and the same three sites, then each
side places its next pair with one shared rule, scored on its own outline before the new readings exist. ``prepare`` checks the
saved runs: hashes, starts, choices, links, unchanged readings, the chain of stages, and score, misfit, limit, pass and area error
worked out again. It stops at the first difference. ``render`` draws only saved outlines and saved scores. The panels come from
activity 22's script. No fit is run. The films of activity 25 need this script as it was in commit eac9e094b.

The top right of each side shows the sensor grid while the first links are heard, then a map of the score of the new link until the end:
empty before the first choice, and after that always the map of the latest choice, with its pair named (activity 34).

    export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
    python -m experiments.choose_next_pair.video_adaptive_pairs prepare --work <folder>
    python -m experiments.choose_next_pair.video_adaptive_pairs render --work <folder> [--stills 6 9] [--out <page folder>]
    python -m experiments.choose_next_pair.video_adaptive_pairs page --work <folder> --out <page folder>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import video_paired_and_mixed as V
from .video_grid_and_free import (AMBER, BLUE, DRAWN, FPS, GREEN, HIGH, INK, MUTED, NOW, ORANGE, SAME, SPINE, SURE,
                                  SURFACE, VIOLET, WAS, WIDE, crosses, px)

RUN, CROSSED = (Path('results/active_sensing')/v for v in ('2026-12-30_choose_pairs_during_each_fit', '2026-12-30_start_with_crossed_pairs'))
NAMES, ARMS, DRAW, COUNTS = V.NAMES, dict(A='Paired', C='Mixed', X='Crossed'), 2, (3, 4, 5, 6)
RUNS, FILMS = dict(A=RUN, C=RUN, X=CROSSED), dict(mixed='AC', crossed='AX')
CROSS = [(0, 1), (1, 2), (2, 0)]                                      # arm X at the start: transmitter site, receiver site
GHZ, FREE, DPI = V.GHZ, V.FREE, V.DPI


def scenes(kind):
    """(name, index, seconds). An added pair is shorter where no older transmitter sends again."""
    pair = 5.7 if kind == 'mixed' else 4.3
    return ([('sites', 0, 1.7)]+[('fire', k, 1.3) for k in (1, 2, 3)]+[('count', 0, 2.4), ('start', 0, 2.), ('warm', 0, 2.1)]
            + [('stage', j, 3. if j < 5 else 4.2) for j in (1, 2, 3, 4, 5)]
            + [scene for n in COUNTS[1:] for scene in (('choose', n, 4.3), ('pair', n, pair))]+[('end', 0, 3.6)])


SCENES = {kind: scenes(kind) for kind in FILMS}
STARTS = {kind: np.append(0, np.cumsum([s[2] for s in v])) for kind, v in SCENES.items()}
INTRO = 'sites', 'fire', 'count'                                      # the scenes that explain who listens to whom
RAMP = ['#eef4fc', '#b3d1f3', '#5f9fe4', '#1f63b8', '#0a2f63']
CLOSE = .5                                                           # degrees: below this the two sensors of a pair are drawn and named as one spot


def apart(pair):
    d = abs(pair[0]-pair[1]) % 360
    return min(d, 360-d)


def spot(angle, other=None):
    """An angle in words, with a decimal where whole degrees would hide a small gap."""
    return f'{angle % 360:.1f}°' if other is not None and apart((angle, other)) < 2 else f'{round(angle) % 360}°'


def words(pair, short=False):
    tx, rx = pair
    if apart(pair) < CLOSE:
        return f'both at {spot(tx)}'
    return f'{spot(tx, rx)} → {spot(rx, tx)}' if short else f'transmitter {spot(tx, rx)}, receiver {spot(rx, tx)}'


# --- data -------------------------------------------------------------------------------------------------------------
def prepare_arm(job):
    shape, arm = job
    run, rule = RUNS[arm], 'C' if arm == 'C' else 'A'                    # a crossed start is one link a pair, as in arm A
    import shapely
    from scipy.spatial import cKDTree
    from bem_inverse.io import curve_from, digest, read
    from experiments.benchmark import campaign as B
    from .frozen_placement import adaptive_pairs as P, mixed_circle as M
    from . import continuous as C, cross_pair as X, fitter, ladder_a as L, scene as S, score, table as T
    from .replay_fits import readings

    def same(a, b, what, rtol=1e-8):
        if not np.allclose(a, b, rtol=rtol, atol=0):
            raise ValueError(f'{shape} {arm}: {what} is {a} now and {b} in the saved run.')

    truth = S.State(curve_from(read(B.INPUTS/'inputs'/shape/'truth.json')).coefficients*S.LENGTH, 4.*S.BACKGROUND_PERMITTIVITY)
    polygon = lambda z: shapely.Polygon(np.column_stack((z.real, z.imag)))
    true, fine = 100*truth.points(DRAWN), 100*truth.points(SURE)
    tree, solid = cKDTree(np.column_stack((fine.real, fine.imag))), polygon(fine)
    arrays, states, stages, links, picks, model = dict(truth=true), [], [], {}, {}, L.stage_model(5)

    def keep(q):
        """One saved state as drawn: outline (cm), distance of the true outline from it (mm, + outside), order sizes (% of radius)."""
        state, name, overlap = model.state(q), f'{arm}_{len(states)}', 0.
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

    q, past, row = M.circle(), None, None
    for n in COUNTS:
        name = M.filename((shape, DRAW, n, arm))
        fit, seen, scored = (read(run/part/name) for part in ('fits', 'observations', 'scores'))
        if fit['observations_sha256'] != digest(run/'observations'/name):
            raise ValueError(f'{name}: the fit used other readings.')
        stations = [list(map(float, s)) for s in seen['stations']]
        if n == 3:
            sites = [s for s, _ in C.INITIAL]
            np.testing.assert_array_equal(stations, [(sites[t], sites[r]) for t, r in (CROSS if arm == 'X' else [(k, k) for k in range(3)])])
        else:                                                            # the choice: from the last outline, before the new readings
            pick = read(run/'picks'/name)
            before = M.filename((shape, DRAW, n-1, arm))
            if pick['previous_fit'] != digest(run/'fits'/before) or pick['previous_observations'] != digest(run/'observations'/before):
                raise ValueError(f'{name}: the choice was made from another fit.')
            np.testing.assert_array_equal(pick['states'][0], q)
            np.testing.assert_array_equal(stations, past+[pick['pair']])
            gain = P.Gain(P.layout([tuple(s) for s in past], rule), rule, end)
            np.testing.assert_allclose(gain.states, pick['states'], rtol=1e-8, atol=1e-12)
            grid = np.array(pick['grid_gains'])                          # transmitter, then receiver
            same(gain(X.GRID).reshape(grid.shape), grid, 'the score of the grid', 1e-7)
            same(gain(np.array([pick['pair']]))[0], pick['gain'], 'the score of the pick', 1e-7)
            if pick['gain'] < grid.max() or np.any(np.array(pick['grid_sites']) != np.arange(0, 360, 10)):
                raise ValueError(f'{name}: the pick is not the best score.')
            if 'end_problems' not in pick and pick['halved'] >= 12:       # saved before the run was resumed, when flagged shapes stopped it
                raise ValueError(f'{name}: trial shapes of unknown quality.')
            arrays[f'{arm}_{n}_scores'] = grid
            arrays[f'{arm}_{n}_ends'] = np.array([100*model.state(np.array(e)).points(DRAWN) for e in pick['states'][1:]])
            trials = [np.array(e) for e in pick['states'][1:]]           # stepped both ways from the fit along its least certain direction
            around, spread = arrays[f'{arm}_{len(states)-1}_outline'], arrays[f'{arm}_{n}_ends']
            reach = [float(10*max(np.abs(around-v).min() for v in z)) for z in spread]
            misfits = [float(model.evaluate(e, pairs, data, T.ETA)[0]/end['N']) for e in trials]   # on the readings held at the choice
            t, r = np.unravel_index(grid.argmax(), grid.shape)
            picks[n] = dict(pair=stations[-1], gap=apart(stations[-1]), gain=pick['gain'], low=float(grid.min()), high=float(grid.max()),
                            cell=[10*int(t), 10*int(r)], links=len(pick['links_added']), halved=pick['halved'], problems=pick.get('end_problems', [None, None]), reach=reach, misfits=misfits,
                            limit=fitter.LINES['p95'](end['N'])/end['N'], crossing=[crosses(100*model.state(e).points(SURE)) for e in trials],
                            contrasts=[float(model.state(np.array(e)).permittivity/S.BACKGROUND_PERMITTIVITY) for e in pick['states'][1:]])
        slots = [tuple(s) for s in seen['slots']]
        if set(slots) != {(t, r) for t in range(n) for r in range(n) if arm == 'C' or t == r} or len(slots) != (n*n if arm == 'C' else n):
            raise ValueError(f'{name}: unexpected links.')
        np.testing.assert_array_equal(seen['pairs'], S.canonical_degrees([(stations[t][0], stations[r][1]) for t, r in slots]))
        data = readings(seen)
        if row is not None:
            np.testing.assert_array_equal(data[:, :row.shape[1]], row)
        past, row = stations, data
        links[n] = [CROSS[t] if arm == 'X' and t < 3 else (t, r) for t, r in slots]
        pairs = S.AnglePairs(seen['pairs'], repeated=True)
        np.testing.assert_array_equal(fit['start'], q)                   # the circle at three pairs, then the last outline and material
        if n == 3:
            keep(q)
            q = np.array(fit['warmup']['q'])
            if np.any(q[3:-1]):
                raise ValueError('The warm-up moved more than centre, radius and material.')
            keep(q)
            states[-1]['iterations'] = fit['warmup']['iterations']
        if len(fit['stages']) != (5 if n == 3 else 1):
            raise ValueError(f'{name}: {len(fit["stages"])} stages.')
        for j, end in enumerate(fit['stages'], 1 if n == 3 else 5):
            stage, limit = L.stage_model(j), fitter.LINES['p95'](end['N'])
            same(stage.evaluate(q, pairs, data[:j], T.ETA)[0], end['start_M'], 'misfit at the start of a stage')
            held = M.held_indices(FREE[j-1])
            np.testing.assert_array_equal(np.array(end['q'])[held], q[held])
            q = np.array(end['q'])
            same(stage.evaluate(q, pairs, data[:j], T.ETA)[0], end['M'], 'misfit')
            same(stage.evaluate(q, pairs, data[:j], T.ETA, fine=True)[0], end['M_fine'], 'misfit at 96 nodes')
            if end['N'] != 2*j*len(slots) or end['free'] != FREE[j-1]:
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
    placed = [(a, a) for a in sites]+stations[3:] if arm == 'X' else stations   # as drawn: three sites, then the chosen pairs
    first = {link: row[:, k] for k, link in enumerate(links[6]) if max(link) < 3}
    return arrays, dict(states=states, stages=stages, links=links, stations=placed, measured=stations, picks=picks), first


def prepare(work, workers):
    from bem_inverse.io import digest, read
    from .frozen_placement import recorded_path
    for folder in (RUN, CROSSED):
        run = read(folder/'state.json')
        if run['status'] != 'complete' or run['failures']:
            raise ValueError(f"{folder} is {run['status']}, with failures {run['failures']}.")
        changed = [path for path, value in run['sha256'].items() if digest(recorded_path(path)) != value]
        if changed:
            raise ValueError(f'Changed since the run: {changed}')
        recorded = {Path(p) for p in run['sha256']}
        if any(p not in recorded for part in ('fits', 'observations', 'picks', 'scores') for p in (folder/part).glob('*.json')):
            raise ValueError('A saved file has no recorded hash.')
    work.mkdir(parents=True, exist_ok=True)
    jobs = [(s, a) for s in NAMES for a in ARMS]
    with ProcessPoolExecutor(workers) as pool:
        done = dict(zip(jobs, pool.map(prepare_arm, jobs)))
    facts = {}
    for shape in NAMES:
        every = done[shape, 'C'][2]                                      # all nine ordered links between the three sites
        for arm in 'AX':                                                 # the other two arms had three of these nine readings, noise included
            for link, values in done[shape, arm][2].items():
                np.testing.assert_allclose(values, every[link], rtol=0, atol=1e-12)
        np.savez_compressed(work/f'{shape}.npz', **{k: v for arm in ARMS for k, v in done[shape, arm][0].items()})
        facts[shape] = {arm: done[shape, arm][1] for arm in ARMS}
        for arm in ARMS:
            print(f"{shape} {arm}: {len(facts[shape][arm]['stages'])} stages and {len(facts[shape][arm]['picks'])} choices worked out again")
            for k, x in enumerate(facts[shape][arm]['states']):
                if x['crosses']:
                    print(f"  state {k}: the outline crosses itself, by {x['overlap']:.4f} mm2, drawn as saved")
    (work/'facts.json').write_text(json.dumps(facts, indent=1))


def page(work, out):
    """The numbers behind the page, ``data.js``."""
    facts = json.loads((work/'facts.json').read_text())
    near = lambda v, k: None if v is None else round(v, k)
    film = {s: {a: dict(states=[{k: v if isinstance(v, bool) else near(v, 1 if k == 'area' else 4 if k == 'overlap' else 2) for k, v in x.items()} for x in f[a]['states']],
                        stages=[dict(x, start=near(x['start'], 2), end=near(x['end'], 2), limit=near(x['limit'], 2), stop=V.STOPS.get(x['stop'], x['stop'])) for x in f[a]['stages']],
                        picks={n: dict(pair=[near(v % 360, 1) for v in p['pair']], words=words(p['pair']), gap=near(p['gap'], 1), gain=near(p['gain'], 2), low=near(p['low'], 2), links=p['links'], flawed=all(p['crossing']), reach=[near(v, 0) for v in p['reach']], misfits=[near(v, 1) for v in p['misfits']], limit=near(p['limit'], 2))
                               for n, p in f[a]['picks'].items()})
                for a in ARMS} for s, f in facts.items()}
    out.mkdir(parents=True, exist_ok=True)
    times = {kind: dict(length=round(float(STARTS[kind][-1]), 2), scenes=[[name, k, round(float(t), 2)] for (name, k, _), t in zip(SCENES[kind], STARTS[kind])]) for kind in FILMS}
    (out/'data.js').write_text('const DATA='+json.dumps(dict(times=times, film=film), separators=(',', ':'), ensure_ascii=False)+';\n')


# --- time -------------------------------------------------------------------------------------------------------------
def moment(kind, t):
    """(scene, index, five progress values from 0 to 1). Still moments repeat, so they are drawn once."""
    k = min(int(np.searchsorted(STARTS[kind], t, 'right'))-1, len(SCENES[kind])-1)
    (name, index, _), s = SCENES[kind][k], t-STARTS[kind][k]
    ease, part = V.ease, V.part
    if name == 'choose':                                                 # the scores of the outline on screen, then the pick
        return name, index, (ease(s/.7), ease((s-2.1)/.5), 0., 0., 0.)
    if name == 'pair':                                                   # the new pair sends, the older ones send again, loss, new outline
        wait = 1.6 if kind == 'mixed' else .2
        return name, index, (ease(s/.4), part(s, .4, 1.4), part(s, 1.4, 1.4+wait), ease((s-1.4-wait)/.4), ease((s-1.8-wait)/.8))
    early = {'sites': (ease(s/.4), ease((s-.3)/.4), ease((s-.6)/.4), 0., 0.), 'fire': (part(s, .05, 1.2), 0., 0., 0., 0.), 'count': (ease(s/.5), 0., 0., 0., 0.),
             'start': (ease(s/.6), 0., 0., 0., 0.), 'warm': (0., 0., 0., 0., ease((s-.4)/.8)), 'stage': (ease(s/.4), 0., 0., ease((s-.2)/.4), ease((s-.9)/.8))}
    return name, index, early.get(name, (0.,)*5)


# --- drawing ----------------------------------------------------------------------------------------------------------
class Film:
    def __init__(self, kind, shape, work):
        self.kind, self.arms, self.shape, self.data = kind, FILMS[kind], shape, dict(np.load(work/f'{shape}.npz'))
        self.facts = json.loads((work/'facts.json').read_text())[shape]
        self.sites = [a for a, _ in self.facts['A']['stations'][:3]]     # the start only; every later position belongs to one side
        count = len(self.facts['A']['states'])
        # Both sides always share the scale of the close-up. It is as wide as the largest gap still to come on either side needs.
        steps = (2, 3, 5, 10, 15, 20, 30, 40, 60, 80, 120)
        far = [max(self.facts[a]['states'][k]['largest'] for a in self.arms) for k in range(count)]
        self.window = [next(v for v in steps if v >= 1.08*max(far[k:])) for k in range(count)]
        self.most = 1.05*max(self.data[f'{a}_{k}_orders'].max() for a in self.arms for k in range(count))
        self.still = {(a, k): np.array_equal(self.data[f'{a}_{k}_outline'], self.data[f'{a}_{k-1}_outline']) for a in self.arms for k in range(1, count)}


def heading(film, scene, k, p):
    """Title and the line under it."""
    name, both, (_, right) = NAMES[film.shape], film.facts, film.arms
    crossed, other = film.kind == 'crossed', ARMS[right].lower()
    word = lambda a, j: 'passes' if both[a]['stages'][j]['passes'] else 'fails'
    area = lambda a, j: f"{both[a]['states'][j+2]['area']:.1f}%"
    told = lambda j: f"Data check: paired {word('A', j)}, {other} {word(right, j)}. Area error: {area('A', j)} against {area(right, j)}."
    if scene == 'sites':
        return f'{name}: the same three sites to start', 'Each site holds a transmitter and a receiver. Top right is the sensor grid: transmitters across, receivers up. A filled cell is a link heard.'
    if scene == 'fire':
        return f'{name}: transmitter {k} sends', (f'Left: only receiver {k}, at the same site, listens. Right: only receiver {k%3+1}, at the next site, listens. Each link fills one cell.' if crossed else
                                                 f'Left: only receiver {k}, at the same site, listens. Right: receivers 1, 2 and 3 all listen. Each link fills one cell.')
    if scene == 'count':
        if crossed:
            return f'{name}: 3 links on each side', 'The same number of readings, from different paths. Left: out and back to one site. Right: from each site to the next.'
        return f'{name}: 3 links against 9', 'The six extra links join two different sites, once in each direction: 1 to 2, and also 2 to 1.'
    if scene == 'start':
        return f'{name}: one start', 'Each side starts once, from the same centred 65 mm circle with contrast 2. The score of the new link takes the place of the grid.'
    if scene == 'warm':
        return f'{name}: warm-up at 0.4 GHz', 'The warm-up moves only the centre, the radius and the material.'
    if scene == 'stage':
        title = f'{name}: frequency stage {k} of 5'
        if k == 5 and p[4] >= .5:
            return title, told(4)
        return title, (f'Fit the {GHZ[0]} GHz readings with {FREE[0]} of the 28 numbers free.' if k == 1 else
                       f'Add {GHZ[k-1]:.1f} GHz, now with {FREE[k-1]} of the 28 numbers free. Keep every earlier frequency and go on from the outline on screen.')
    if scene == 'choose':
        title = f'{name}: each fit chooses its pair {k}'
        if p[1] == 0:
            return title, 'No new reading yet. From its own outline, each side scores every pair of angles: how much would the new link'+('' if crossed else 's')+' shrink the doubt?'
        return title, f"Each side takes its own best score. Left: {words(both['A']['picks'][str(k)]['pair'])}. Right: {words(both[right]['picks'][str(k)]['pair'])}."
    if scene == 'pair':
        title = f'{name}: adding pair {k}'
        if p[4] >= .5:
            return title, told(k+1)
        return title, (f'Now the reading. On each side, transmitter {k} sends and only receiver {k} listens.' if crossed and p[3] == 0 else
                       f'Now the readings. Transmitter {k} sends. Left: only receiver {k} listens. Right: all {k} receivers listen.' if p[2] == 0 else
                       f'Right only: transmitters 1 to {k-1} send again, one at a time, so that receiver {k} hears them too.' if p[3] == 0 else
                       'Go on from the outline on screen, with no restart. All five frequencies and all 28 numbers stay in use.')
    return f'{name}: after six pairs', f'Three shared sites, then three pairs that each fit chose for itself. {told(7)}'


def marks(key, scene, trials, measured):
    """The part of the key that changes: the sensor grid at the beginning, then the score map with the loss, or with the trial shapes."""
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    if scene in INTRO:
        return [('link within a pair', 188, dot('s', ms=11, color=SAME)), ('link between two pairs', 0, dot('s', ms=11, color=BLUE))]
    return [(measured, 230, dot('o', ms=7, color=SURFACE, mec=INK, mew=1.2)),
            ('chosen pair', 148, lambda x: [key.plot([x+13], [15], 'o', ms=11, color='none', mec=c, mew=w) for c, w in ((INK, 4), ('white', 1.8))]),
            (trials, 0, lambda x: key.plot([x, x+26], [15, 15], color=VIOLET, lw=1.8)) if scene == 'choose' else
            ('loss at start, end of a stage', 0, lambda x: key.plot([x+4, x+22], [15, 15], 'o', ms=8, color=SURFACE, mec=NOW, mew=1.6) and key.plot([x+22], [15], 'o', ms=8, color=NOW))]


def frame(figure, film, state):
    import matplotlib.pyplot as plt
    figure.clear()
    scene, index, p = state
    place = lambda x, y, w, h: figure.add_axes([x/WIDE, y/HIGH, w/WIDE, h/HIGH])
    say = lambda x, y, text, size, **k: figure.text(x/WIDE, y/HIGH, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    title, line = heading(film, scene, index, p)
    say(28, 956, title, 30, fontweight='bold')
    say(28, 925, line, 20, color=MUTED)
    say(1572, 958, 'one noise draw'+(', star is left unranked' if film.shape == 'star' else ''), 17, color=MUTED, ha='right')
    for arm, left in zip(film.arms, (0, WIDE//2)):
        half = Half(film, arm, left, state, place, say, plt)
        half.ring()
        if scene in INTRO:
            half.matrix(), half.who_hears_whom()
        else:
            half.scores(), half.gap(), half.loss(), half.orders(), half.errors()
    figure.add_artist(plt.Line2D([.5, .5], [.06, .9], color=SPINE, lw=1))
    key = place(28, 8, 1560, 30)
    key.axis('off'), key.set_xlim(0, 1560), key.set_ylim(0, 30)
    line = lambda **k: lambda x: key.plot([x, x+26], [15, 15], **k)
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    items = [('fitted shape', 146, line(color=AMBER, lw=3.5)), ('true shape', 136, line(color=INK, lw=1.8, ls=(0, (3, 2)))),
             ('missing or added area', 226, line(color=WAS, lw=11, solid_capstyle='butt')), ('transmitter', 134, dot('o', ms=10, color=ORANGE)),
             ('receiver', 112, dot('s', ms=9, color=GREEN))]
    items += marks(key, scene, 'two trial shapes, also scored', 'link already measured' if film.kind == 'crossed' else 'pair already measured')
    x = 0
    for text, wide, draw_ in items:
        draw_(x)
        key.text(x+34, 15, text, fontsize=px(16), color=MUTED, va='center')
        x += wide


class Half(V.Half):
    """One side at one moment. The lower panels, the link matrix and the opening are those of activity 22."""

    def __init__(self, film, arm, left, state, place, say, plt):
        scene, index, p = state
        self.choice = (index, *p[:2]) if scene == 'choose' else None
        # The saved score map on screen: its pair, how visible it is, and how far the pick is marked. None before the first choice.
        self.map = dict(pair=(index, 1., 1.), end=(6, 1., 1.)).get(scene)
        if self.choice and p[0] >= .5:
            self.map = index, 2*p[0]-1, p[1]
        elif self.choice and index > 4:                                  # the map of the choice before fades out first
            self.map = index-1, 1-2*p[0], 1.
        if self.choice:                                                  # a choice changes no reading and no outline: the finished last scene stays
            state = (*(('stage', 5) if index == 4 else ('pair', index-1)), (1.,)*5)
        # Later pairs may have two sites, so a link is within a pair or between two pairs, also in the opening.
        plain = lambda x, y, text, size, **k: say(x, y, text.replace('within a site', 'within a pair').replace('between two sites', 'between two pairs'), size, **k)
        super().__init__(film, arm, left, state, place, plain, plt)
        self.stations = self.facts['stations']

    def sending(self):
        """The transmitter that sends now, the receivers that listen, and how far the wave has come."""
        if self.scene == 'pair' and 0 < self.p[2] < 1:                   # on the left nobody listens to the older ones again, so they do not send
            if self.arm != 'C':
                return None
            old = self.index-1
            t = min(int(self.p[2]*old), old-1)
            return t, [r for s, r in self.links if s == t and r == old], self.p[2]*old-t
        return super().sending()

    def ring(self):
        import shapely.affinity
        left, say, plt, data = self.left, self.say, self.plt, self.data
        about = dict(A=(144, 'each receiver hears only its own transmitter'), C=(136, 'every receiver hears every transmitter'),
                     X=(162, 'the first three receivers hear another site'))[self.arm]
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
        if self.choice:
            for z in data[f'{self.arm}_{self.choice[0]}_ends']:
                z = V.ZOOM*np.append(z, z[0])
                ax.plot(z.real, z.imag, color=VIOLET, lw=1.5, alpha=.9*self.choice[1], zorder=4.5)
        self.sensors(ax)
        if self.scene == 'count':
            self.network(ax, self.p[0])
        now = self.sending()
        if now:
            self.beams(ax, *now)
        if self.shown:
            fact = self.facts['states'][self.done]
            flawed = self.choice and all(self.facts['picks'][str(self.choice[0])]['crossing'])
            say(left+212, 484, 'its two trial shapes cross themselves' if flawed else f"contrast {fact['contrast']:.2f}, true 4.00", 15.5, color=V.FAIL if flawed else MUTED, ha='center')
        else:
            say(left+212, 484, f'object drawn {V.ZOOM} times larger than the ring', 15.5, color=MUTED, ha='center')

    def sensors(self, ax):
        """This side's own pairs, each sensor at its own angle. Where the two are apart, the transmitter and its number stand just outside
        the ring line and the receiver and its number just inside, so that sensors of different pairs at nearly one angle stay readable."""
        turn = lambda at, r: (r*np.cos(np.deg2rad(at)), r*np.sin(np.deg2rad(at)))
        count = self.pairs+(1 if self.choice and self.choice[2] > 0 else 0)
        marks = {'out': [], 'in': []}
        for k, (tx, rx) in enumerate(self.stations[:count]):
            last = k == count-1
            alpha = self.p[k] if self.scene == 'sites' else self.choice[2] if self.choice and k == self.pairs else 1
            new = (self.choice and k == self.pairs) or (self.scene == 'pair' and last and not self.choice) or self.scene in ('sites', 'fire', 'count')
            one = apart((tx, rx)) < CLOSE
            ax.plot(*turn(tx, V.RING+(0 if one else 1.4)), 'o', ms=(16 if new else 13) if one else (12.5 if new else 11), color=ORANGE, mec=INK if new else SURFACE, mew=1.4, alpha=alpha, zorder=8)
            ax.plot(*turn(rx, V.RING-(0 if one else 1.4)), 's', ms=(7 if new else 6) if one else (10.5 if new else 9), color=GREEN, mec=INK if new and not one else SURFACE, mew=1.4 if new and not one else 1.1, alpha=alpha, zorder=9)
            marks['out'].append((tx % 360, str(k+1), alpha, new))
            if not one:
                marks['in'].append((rx % 360, str(k+1), alpha, new))
        for side, radius in (('out', 35.8), ('in', 24.8)):
            groups = []                                                  # numbers that would touch share one label
            for mark in sorted(marks[side]):
                if groups and mark[0]-groups[-1][-1][0] < 6:
                    groups[-1].append(mark)
                else:
                    groups.append([mark])
            if len(groups) > 1 and groups[0][0][0]+360-groups[-1][-1][0] < 6:
                groups[0] = [(m[0]-360, *m[1:]) for m in groups.pop()]+groups[0]
            for group in groups:
                old = [m for m in group if m[2] >= .5] or group
                ax.text(*turn(np.mean([m[0] for m in old]), radius), ','.join(sorted(m[1] for m in old)), fontsize=px(20 if len(old) == 1 else 18), ha='center', va='center',
                        fontweight='bold' if any(m[3] for m in old) else 'normal', color=INK, alpha=max(m[2] for m in old), zorder=10)

    def beams(self, ax, t, receivers, u):
        """Out from the transmitter to the object, then back to every receiver that listens, each at its own angle."""
        at = lambda angle: V.RING*np.exp(1j*np.deg2rad(angle))
        aim = V.ZOOM*self.data['truth'].mean()
        out, back, fade = min(1, u/.4), float(np.clip((u-.4)/.42, 0, 1)), 1-V.ease((u-.9)/.1)
        a = at(self.stations[t][0])
        side = .75j*(a-aim)/abs(a-aim)
        if out > .06 and fade > 0:
            self.arrow(ax, a+.07*(aim-a)+side, a+max(.09, out*.93)*(aim-a)+side, ORANGE, fade*(1 if back == 0 else .55), 3.4, size=17)
        for r in receivers if back > .06 and fade > 0 else ():
            b = at(self.stations[r][1])
            move = -side if apart((self.stations[t][0], self.stations[r][1])) < 6 else 0
            self.arrow(ax, aim+.07*(b-aim)+move, aim+max(.09, back*.93)*(b-aim)+move, GREEN, fade, 3.4, size=17)

    def loss(self):
        """Activity 22's panel. A stage that ends below the chart gets an arrow at its lower edge."""
        super().loss()
        ax, now = self.plt.gcf().axes[-1], self.new-1
        for j, stage in enumerate(self.facts['stages'], 1):
            end = 1 if j < now or self.scene == 'end' else max(0, 2*self.p[4]-1) if j == now else 0
            if stage['end'] < ax.get_ylim()[0] and end > 0:
                ax.plot(j, 1.22*ax.get_ylim()[0], 'v', ms=8, color=NOW, alpha=end, zorder=5)

    def unscored(self):
        """Why there is no map: the line under the heading, then what stands in the empty map."""
        return 'empty until the first choice, pair 4', ('No score yet', 'The first map comes with', 'the choice of pair 4')

    def scores(self):
        """The saved score of every transmitter and receiver angle, 10 degrees apart, and the pair taken after refining between them.
        It stays until the next choice, under the name of the pair that it chose. A side without a map says why."""
        from matplotlib.colors import LinearSegmentedColormap
        left, say, (n, shown, picked) = self.left, self.say, self.map or (None, 0., 0.)
        heard = sum(v >= .5 for v in self.fresh.values())
        say(left+28, 846, f"{heard} link{'s' if heard != 1 else ''}", 18, fontweight='bold')
        ax = self.place(left+486, 548, 264, 264)
        ax.set_facecolor(SURFACE), ax.set_aspect('equal'), ax.set_xlim(-5, 355), ax.set_ylim(-5, 355)
        ticks = (0, 90, 180, 270)
        ax.set_xticks(ticks), ax.set_yticks(ticks), ax.set_xticklabels([f'{v}°' for v in ticks]), ax.set_yticklabels([f'{v}°' for v in ticks])
        ax.tick_params(colors=MUTED, labelsize=px(15), length=3, color=SPINE, pad=4)
        for side, spine in ax.spines.items():
            spine.set(color=SPINE, visible=side in ('left', 'bottom') or n is None)
        say(left+618, 508, 'transmitter angle', 15, color=MUTED, ha='center'), say(left+427, 680, 'receiver angle', 15, color=MUTED, rotation=90, ha='center', va='center')
        wrap = lambda a: (a+5) % 360-5
        for tx, rx in self.facts['measured'][:n-1 if n else self.pairs]:
            ax.plot(wrap(tx), wrap(rx), 'o', ms=7, color=SURFACE, mec=INK, mew=1.2, zorder=3, clip_on=False)
        title = f"Score of the new link{'s' if self.arm == 'C' else ''}"
        if n is None:
            note, lines = self.unscored()
            for k, line in enumerate(lines):                             # the upper left corner, clear of the links on the diagonal
                ax.text(6, 326-27*k, line, fontsize=px(18 if k == 0 else 15.5), color=INK if k == 0 else MUTED, fontweight='bold' if k == 0 else 'normal', zorder=4)
        else:
            pick, grid = self.facts['picks'][str(n)], self.data[f'{self.arm}_{n}_scores']
            ramp, links = LinearSegmentedColormap.from_list('score', RAMP), pick.get('links', 1)
            title = title if links == 1 else f'Score of {links} new links'
            note = (f'latest map: it chose pair {n}'+(', the last one' if n == 6 else '') if not self.choice or n != self.choice[0] else
                    f'the best place for pair {n} is marked' if picked > 0 else f'scoring every place for pair {n}')
            ax.imshow(grid.T, extent=(-5, 355, -5, 355), origin='lower', cmap=ramp, vmin=pick['low'], vmax=pick['high'], alpha=shown, interpolation='nearest', zorder=1)
            if picked > 0:
                tx, rx = map(wrap, pick['pair'])
                ax.plot([tx, tx, -5], [-5, rx, rx], color=INK, lw=1, ls=(0, (2, 2)), alpha=.8*picked*shown, zorder=3)
                for colour, wide in ((INK, 5), ('white', 2.2)):
                    ax.plot(tx, rx, 'o', ms=15, color='none', mec=colour, mew=wide, alpha=picked*shown, zorder=5, clip_on=False)
                ax.plot(tx, -5, 'o', ms=10, color=ORANGE, mec=SURFACE, mew=1, alpha=picked*shown, zorder=6, clip_on=False)
                ax.plot(-5, rx, 's', ms=9, color=GREEN, mec=SURFACE, mew=1, alpha=picked*shown, zorder=6, clip_on=False)
            bar = self.place(left+560, 486, 116, 9)                      # each map has its own scale: one link cannot score what eleven do
            bar.imshow(np.linspace(0, 1, 64)[None], cmap=ramp, aspect='auto', alpha=shown), bar.axis('off')
            say(left+552, 485, f"lowest {pick['low']:.1f}", 14, color=MUTED, ha='right', alpha=shown), say(left+684, 485, f"{pick['high']:.1f} highest", 14, color=MUTED, alpha=shown)
            say(left+750, 848, f'Pair {n}', 26, fontweight='bold', ha='right')
        say(left+436, 852, title, 18, fontweight='bold')
        say(left+436, 831, note, 15.5, color=MUTED if n is None else INK)

    def errors(self):
        left, say = self.left, self.say
        say(left+28, 112, 'Area error', 18, color=MUTED), say(left+28, 50, 'Data check', 16, color=MUTED)
        states, stages = self.facts['states'], self.facts['stages']
        for k, n in enumerate(COUNTS):
            x, end = left+150+104*k, 6+k                                 # the last state of each pair count
            last = self.done == end or k == 0 and self.done < 6
            say(x, 112, f'{n} pairs', 17, color=INK if last else MUTED)
            if self.done >= end:
                passes = stages[4+k]['passes']
                say(x, 78, f"{states[end]['area']:.1f}%", 25 if last else 21, color=INK if last else MUTED, fontweight='bold' if last else 'normal')
                say(x, 50, 'passes' if passes else 'fails', 16, color=V.PASS if passes else V.FAIL, fontweight='bold')
            elif k == 0:
                say(x, 78, f"{states[self.done]['area']:.1f}%", 21), say(x, 50, 'not yet', 16, color=MUTED)
        if self.choice or self.scene == 'pair':
            n = self.choice[0] if self.choice else self.index
            head, body = f'Pair {n}', words(self.stations[n-1], short=True) if not self.choice or self.choice[2] > 0 else 'choosing'
        elif self.scene == 'stage':
            head, body = f'Up to {GHZ[self.index-1]:.1f} GHz', f'{FREE[self.index-1]} numbers'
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
    figure = plt.figure(figsize=(WIDE/100, HIGH/100), dpi=DPI, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{WIDE*DPI//100}x{HIGH*DPI//100}', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for k in frames:
        state = moment(kind, k/FPS)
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


def render(work, out, films, shapes, stills, workers):
    if stills:
        with ProcessPoolExecutor(workers) as pool:
            list(pool.map(draw, [(f, s, [round(t*FPS)], work, work, True) for f in films for s in shapes for t in stills]))
        return
    jobs = [(f, s, piece.tolist(), work/f'{f}_{s}_{k:02d}.mp4', work, False) for f in films for s in shapes
            for k, piece in enumerate(np.array_split(np.arange(round(STARTS[f][-1]*FPS)), 12))]
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(draw, jobs, chunksize=1))
    (out/'video').mkdir(parents=True, exist_ok=True)

    def join(job):                                                       # join the parts, compress once more, and take the poster from the film
        f, s = job
        listing, film = work/f'{f}_{s}.txt', out/'video'/f'{f}_{s}.mp4'
        listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p, job in zip(done, jobs) if job[:2] == (f, s)))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c:v', 'libx264', '-crf', '23',
                        '-preset', 'slow', '-tune', 'animation', '-g', '120', '-threads', '5', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(film)], check=True)
        chosen = STARTS[f][[x[:2] for x in SCENES[f]].index(('choose', 4))]+3.6
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(chosen), '-i', str(film), '-frames:v', '1', '-vf', 'scale=1600:-2:flags=lanczos', '-q:v', '3',
                        str(out/'video'/f'{f}_{s}.jpg')], check=True)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(join, [(f, s) for f in films for s in shapes]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', choices=('prepare', 'render', 'page'))
    parser.add_argument('--work', type=Path, required=True, help='a folder for the prepared states, the parts and the stills')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--shapes', nargs='+', choices=tuple(NAMES), default=tuple(NAMES))
    parser.add_argument('--films', nargs='+', choices=tuple(FILMS), default=tuple(FILMS))
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.what == 'prepare':
        prepare(args.work, args.workers)
    elif args.what == 'page':
        page(args.work, args.out or args.work)
    else:
        render(args.work, args.out or args.work, args.films, args.shapes, args.stills, args.workers)
