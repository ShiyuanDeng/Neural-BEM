"""Videos of one fit on same-location readings beside one on mixed readings, from the saved states of activity 21.

Left is setup A: each receiver hears only the transmitter at its own site. Right is setup B: every receiver hears every
transmitter, at the same sites. ``prepare`` reads the saved states and checks them: hashes, sites, links, the chain of
stages, and misfit, limit, pass and area error worked out again from each saved outline. It stops at the first
difference. ``render`` draws only those saved outlines: one fades out before the next fades in. No fit is run.

On screen the misfit per value is called the loss since activity 34. The published films of activity 22 need this script as it was in
commit d6691e966.

    export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
    python -m experiments.choose_next_pair.video_paired_and_mixed prepare --work <folder>
    python -m experiments.choose_next_pair.video_paired_and_mixed render --work <folder> [--stills 6 9] [--out <page folder>]
    python -m experiments.choose_next_pair.video_paired_and_mixed page --work <folder> --out <page folder>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

from .video_grid_and_free import (AMBER, BLUE, DRAWN, FPS, GREEN, HIGH, INK, MUTED, NOW, ORANGE, SAME, SPINE, SURE,
                                  SURFACE, WAS, WIDE, crosses, px)

RUN = Path('results/active_sensing/2026-12-30_continue_one_fit_to_six_pairs')
NAMES = dict(star='Star', c_shape='C shape')
ARMS, DRAW, COUNTS = dict(A='Same location', B='Mixed'), 2, (3, 4, 5, 6)
GHZ, FREE = (.4, .6, .8, 1., 1.2), (6, 12, 16, 22, 28)
ORDERS = (-1, -2, 2, -3, 3, -4, 4, -5, 5, -6, 6, -7)                 # in the order of release, after centre and radius
OPENS = (0, 1, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4)                         # the frequency stage that frees each of them
NOISE_STOP = 1.21
SCENES = [('sites', 0, 3.6)]+[('fire', k, 3.) for k in (1, 2, 3)]+[('count', 0, 4.4), ('start', 0, 2.6), ('warm', 0, 2.8)]
SCENES += [('stage', j, 4. if j < 5 else 5.6) for j in (1, 2, 3, 4, 5)]+[('pair', n, 8.) for n in COUNTS[1:]]+[('end', 0, 4.4)]
STARTS = np.append(0, np.cumsum([s[2] for s in SCENES]))
LENGTH = float(STARTS[-1])
PASS, FAIL, EMPTY = '#0f7a54', '#b3261e', '#e9ebee'
ZOOM, RING, REACH = 2.2, 30., 37.5                                   # the object is drawn 2.2 times larger than the ring
DPI = 160
STOPS = {'misfit at most 1.21 per value': 'reached the noise line', 'no decreasing step': 'no trial step was better',
         'predicted drop below 1e-8': 'nothing left to gain', 'step limit': 'reached the step limit'}


# --- data -------------------------------------------------------------------------------------------------------------
def prepare_shape(shape):
    import shapely
    from scipy.spatial import cKDTree
    from bem_inverse.io import curve_from, digest, read
    from experiments.benchmark import campaign as B
    from . import fitter, ladder_a as L, mixed_circle as M, replay_wider_a as W, scene as S, score, table as T

    def same(a, b, what, rtol=1e-8):
        if not np.allclose(a, b, rtol=rtol, atol=0):
            raise ValueError(f'{shape}: {what} is {a} now and {b} in the saved run.')

    meta, run = W.verify_source(), read(RUN/'state.json')
    if run['status'] != 'complete' or run['failures']:
        raise ValueError('The saved run is not complete.')
    target = B.INPUTS/'inputs'/shape/'truth.json'
    if digest(target) != meta['sha256'][str(target.relative_to(B.ROOT))]:
        raise ValueError('The true shape changed.')
    truth = S.State(curve_from(read(target)).coefficients*S.LENGTH, 4.*S.BACKGROUND_PERMITTIVITY)
    polygon = lambda z: shapely.Polygon(np.column_stack((z.real, z.imag)))
    true, fine = 100*truth.points(DRAWN), 100*truth.points(SURE)
    tree, solid = cKDTree(np.column_stack((fine.real, fine.imag))), polygon(fine)
    arrays, facts, sites, checked = dict(truth=true), {}, {}, 0

    def keep(name, state):
        """One saved state as drawn: outline (cm), distance of the true outline from it (mm, + outside), order sizes (% of radius)."""
        z, overlap = 100*state.points(DRAWN), 0.
        if crosses(z) or crosses(100*state.points(SURE)):                # a pinched neck: its two sides overlap by a sliver, seen with enough points
            whole = polygon(100*state.points(SURE))
            overlap = 100*abs(whole.area-shapely.make_valid(whole).area)
            if overlap > .01:
                raise ValueError(f'{shape} {name}: the outline crosses itself, by {overlap} mm2.')
        far = 10*tree.query(np.column_stack((z.real, z.imag)))[0]
        c = np.asarray(state.coefficients)
        k0 = len(c)//2
        arrays[name+'_outline'] = z
        arrays[name+'_gap'] = np.where(shapely.contains_xy(solid, z.real, z.imag), far, -far)
        arrays[name+'_orders'] = np.array([100*abs(c[k0+k])/abs(c[k0+1]) if abs(k) <= k0 else 0. for k in ORDERS])
        return dict(area=100*score.errors(state, truth)['area_error'], contrast=float(state.permittivity/S.BACKGROUND_PERMITTIVITY),
                    typical=float(np.median(far)), largest=float(far.max()), overlap=overlap)

    for arm in ARMS:
        states, stages, links, q = [], [], {}, M.circle()
        for n in COUNTS:
            key = shape, DRAW, n, arm
            src = M.source(meta, key)
            if digest(src) != run['sha256'][str(src)]:
                raise ValueError(f'{src} changed since the run.')
            row, fit, scored = read(src), read(RUN/'fits'/M.filename(key)), read(RUN/'scores'/M.filename(key))
            links[n] = [tuple(s) for s in row['slots']]
            if set(links[n]) != {(t, r) for t in range(n) for r in range(n) if arm == 'B' or t == r} or len(links[n]) != (n if arm == 'A' else n*n):
                raise ValueError(f'{key}: unexpected links.')
            if sites.setdefault(n, row['stations']) != row['stations'] or max(abs(a-b) for a, b in row['stations']) > 1e-5:
                raise ValueError(f'{key}: the two sides do not share their sites, or a pair is split.')
            pairs, data = M.observation(meta, key)
            np.testing.assert_array_equal(fit['start'], q)               # the circle at three pairs, then the last outline and material
            if n == 3:
                states.append(keep(f'{arm}_0', L.stage_model(5).state(q)))
                q = np.array(fit['warmup']['q'])
                if np.any(q[3:-1]):
                    raise ValueError('The warm-up moved more than centre, radius and material.')
                states.append(keep(f'{arm}_1', L.stage_model(5).state(q))|dict(iterations=fit['warmup']['iterations']))
            for j, end in enumerate(fit['stages'], 1 if n == 3 else 5):
                model, limit = L.stage_model(j), fitter.LINES['p95'](end['N'])
                same(model.evaluate(q, pairs, data[:j], T.ETA)[0], end['start_M'], 'misfit at the start of a stage')
                held = M.held_indices(FREE[j-1])
                np.testing.assert_array_equal(np.array(end['q'])[held], q[held])
                q = np.array(end['q'])
                same(model.evaluate(q, pairs, data[:j], T.ETA)[0], end['M'], 'misfit')
                same(model.evaluate(q, pairs, data[:j], T.ETA, fine=True)[0], end['M_fine'], 'misfit at 96 nodes')
                if not end['valid'] or end['N'] != 2*j*len(links[n]) or end['free'] != FREE[j-1]:
                    raise ValueError(f'{key} stage {j}: not the expected stage.')
                states.append(keep(f'{arm}_{len(states)}', model.state(q)))
                stages.append(dict(pairs=n, frequencies=j, start=end['start_M']/end['N'], end=end['M']/end['N'], values=end['N'],
                                   limit=limit/end['N'] if j == 5 else NOISE_STOP, iterations=end['steps'], stop=end['stop'],
                                   passes=bool(max(end['M'], end['M_fine']) <= limit) if j == 5 else None))
                checked += 1
            same(states[-1]['area'], scored['area_pct'], 'area error')
            same(limit, scored['limit'], 'limit of the data check')
            if not stages[-1]['passes'] == end['passes'] == scored['passed']:
                raise ValueError(f'{key}: pass or fail differs from the saved run.')
        facts[arm] = dict(states=states, stages=stages, links={n: v for n, v in links.items()})
    facts['sites'] = [float(a) for a, _ in sites[6]]
    return shape, arrays, facts, checked


def prepare(work):
    work.mkdir(parents=True, exist_ok=True)
    facts = {}
    for shape in NAMES:
        _, arrays, facts[shape], checked = prepare_shape(shape)
        np.savez_compressed(work/f'{shape}.npz', **arrays)
        print(f'{shape}: {checked} saved stages recomputed')
        for arm in ARMS:
            for k, x in enumerate(facts[shape][arm]['states']):
                if x['overlap']:
                    print(f'  {arm} state {k}: the sides of a neck overlap by {x["overlap"]:.4f} mm2, drawn as saved')
    (work/'facts.json').write_text(json.dumps(facts, indent=1))


def page(work, out):
    """The numbers behind the page, ``data.js``."""
    facts = json.loads((work/'facts.json').read_text())
    near = lambda v, k: None if v is None else round(v, k)
    film = {s: {a: dict(states=[{k: near(v, 1 if k == 'area' else 4 if k == 'overlap' else 2) for k, v in x.items()} for x in f[a]['states']],
                        stages=[dict(x, start=near(x['start'], 2), end=near(x['end'], 2), limit=near(x['limit'], 2), stop=STOPS[x['stop']]) for x in f[a]['stages']])
                for a in ARMS}|dict(sites=[round(v, 1) for v in f['sites']]) for s, f in facts.items()}
    import csv
    with (RUN/'measurements.csv').open() as stream:                      # both draws and the repeated-reading control, for the tables
        rows = [r for r in csv.DictReader(stream) if r['shape'] in NAMES and r['setup'] in 'ABR']
    table = [[r['shape'], int(r['draw']), int(r['pairs']), r['setup'], round(float(r['area_pct']), 1), int(r['passed'] == 'True')] for r in rows]
    out.mkdir(parents=True, exist_ok=True)
    scenes = [[name, k, round(float(t), 2)] for (name, k, _), t in zip(SCENES, STARTS)]
    (out/'data.js').write_text('const DATA='+json.dumps(dict(length=LENGTH, scenes=scenes, film=film, runs=table), separators=(',', ':'))+';\n')


# --- time -------------------------------------------------------------------------------------------------------------
def ease(x):
    x = float(np.clip(x, 0, 1))
    return round(x*x*(3-2*x), 3)


def part(t, a, b):
    return round(float(np.clip((t-a)/(b-a), 0, 1)), 3)


def moment(t):
    """(scene, index, five progress values from 0 to 1). Still moments repeat, so they are drawn once."""
    k = min(int(np.searchsorted(STARTS, t, 'right'))-1, len(SCENES)-1)
    (name, index, _), s = SCENES[k], t-STARTS[k]
    if name == 'sites':
        return name, index, (ease(s/.6), ease((s-.5)/.6), ease((s-1.)/.6), 0., 0.)
    if name == 'fire':
        return name, index, (part(s, .2, 2.4), 0., 0., 0., 0.)
    if name == 'count':
        return name, index, (ease(s/.8), 0., 0., 0., 0.)
    if name == 'start':
        return name, index, (ease(s/.8), 0., 0., 0., 0.)
    if name == 'warm':
        return name, index, (0., 0., 0., 0., ease((s-.5)/1.))
    if name == 'stage':                                                  # numbers open, the loss at the start of the stage, then the new outline
        return name, index, (ease(s/.5), 0., 0., ease((s-.3)/.5), ease((s-1.3)/1.))
    if name == 'pair':                                                   # place, the new site sends, the older sites send again, loss, new outline
        return name, index, (ease(s/.6), part(s, .7, 2.), part(s, 2., 4.2), ease((s-4.3)/.5), ease((s-5.1)/1.))
    return name, index, (0.,)*5


# --- drawing ----------------------------------------------------------------------------------------------------------
class Film:
    def __init__(self, shape, work):
        self.shape, self.data = shape, dict(np.load(work/f'{shape}.npz'))
        self.facts = json.loads((work/'facts.json').read_text())[shape]
        self.sites = self.facts['sites']
        count = len(self.facts['A']['states'])
        # Both sides always share the scale of the close-up. It is as wide as the largest gap still to come on either side needs.
        steps = (2, 3, 5, 10, 15, 20, 30, 40, 60)
        far = [max(self.facts[a]['states'][k]['largest'] for a in ARMS) for k in range(count)]
        self.window = [next(v for v in steps if v >= 1.08*max(far[k:])) for k in range(count)]
        self.most = 1.05*max(self.data[f'{a}_{k}_orders'].max() for a in ARMS for k in range(count))
        self.still = {(a, k): np.array_equal(self.data[f'{a}_{k}_outline'], self.data[f'{a}_{k-1}_outline']) for a in ARMS for k in range(1, count)}


def place_name(film, n):
    return f'both at {film.sites[n-1]:.0f}°'


def heading(film, scene, k, p):
    """Title, the line under it, and whether the check of the data can be told."""
    name, both = NAMES[film.shape], {a: film.facts[a] for a in ARMS}
    word = lambda a, j: 'passes' if both[a]['stages'][j]['passes'] else 'fails'
    area = lambda a, j: f"{both[a]['states'][j+2]['area']:.1f}%"
    told = lambda j: f"Data check: same location {word('A', j)}, mixed {word('B', j)}. Area error: {area('A', j)} against {area('B', j)}."
    if scene == 'sites':
        return f'{name}: three shared sites', 'Both sides use the same three sites, at 0°, 120° and 240°. Each site holds one transmitter and one receiver.'
    if scene == 'fire':
        return f'{name}: transmitter {k} sends', f'Left: only receiver {k}, at the same site, listens. Right: receivers 1, 2 and 3 all listen.'
    if scene == 'count':
        return f'{name}: 3 links against 9', 'The six extra links join two different sites, once in each direction: 1 to 2, and also 2 to 1.'
    if scene == 'start':
        return f'{name}: one start', 'Each side starts once, from the same centred 65 mm circle with contrast 2.'
    if scene == 'warm':
        return f'{name}: warm-up at 0.4 GHz', 'The warm-up moves only the centre, the radius and the material.'
    if scene == 'stage':
        title = f'{name}: frequency stage {k} of 5'
        if k == 5 and p[4] >= .5:
            return title, told(4)
        return title, (f'Fit the {GHZ[0]} GHz readings with {FREE[0]} of the 28 numbers free.' if k == 1 else
                       f'Add {GHZ[k-1]:.1f} GHz, now with {FREE[k-1]} of the 28 numbers free. Keep every earlier frequency and go on from the outline on screen.')
    if scene == 'pair':
        title = f'{name}: adding pair {k}'
        if p[4] >= .5:
            return title, told(k+1)
        return title, (f'Pair {k} goes to the same place on both sides, transmitter and receiver {place_name(film, k)}.' if p[1] == 0 else
                       f'Transmitter {k} sends. Left: only receiver {k} listens. Right: all {k} receivers listen.' if p[2] == 0 else
                       f'Right only: transmitters 1 to {k-1} send again, one at a time, so that receiver {k} hears them too.' if p[3] == 0 else
                       'Go on from the outline on screen, with no restart. All five frequencies and all 28 numbers stay in use.')
    if film.shape == 'star':
        return f'{name}: after six pairs', 'Left failed the data check at every count and right passed. The left search got stuck, so star is left unranked.'
    return f'{name}: after six pairs', f"Both sides passed the data check at every count. Area error at six pairs: {area('A', 7)} on the left, {area('B', 7)} on the right."


def frame(figure, film, state):
    import matplotlib.pyplot as plt
    figure.clear()
    scene, index, p = state
    place = lambda x, y, w, h: figure.add_axes([x/WIDE, y/HIGH, w/WIDE, h/HIGH])
    say = lambda x, y, text, size, **k: figure.text(x/WIDE, y/HIGH, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    title, line = heading(film, scene, index, p)
    say(28, 956, title, 30, fontweight='bold')
    say(28, 925, line, 20, color=MUTED)
    say(1572, 958, 'first noise draw'+(', star is left unranked' if film.shape == 'star' else ''), 17, color=MUTED, ha='right')
    for arm, left in zip(ARMS, (0, WIDE//2)):
        half = Half(film, arm, left, state, place, say, plt)
        half.ring(), half.matrix()
        if scene in ('sites', 'fire', 'count'):
            half.who_hears_whom()
        else:
            half.gap(), half.loss(), half.orders(), half.errors()
    figure.add_artist(plt.Line2D([.5, .5], [.06, .9], color=SPINE, lw=1))
    key = place(28, 8, 1560, 30)
    key.axis('off'), key.set_xlim(0, 1560), key.set_ylim(0, 30)
    line = lambda **k: lambda x: key.plot([x, x+26], [15, 15], **k)
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    items = [('fitted shape', 146, line(color=AMBER, lw=3.5)), ('true shape', 136, line(color=INK, lw=1.8, ls=(0, (3, 2)))),
             ('missing or added area', 226, line(color=WAS, lw=11, solid_capstyle='butt')), ('transmitter', 134, dot('o', ms=10, color=ORANGE)),
             ('receiver', 112, dot('s', ms=9, color=GREEN)), ('link within a site', 188, dot('s', ms=11, color=SAME)),
             ('link between two sites', 238, dot('s', ms=11, color=BLUE)), ('loss at start, end of a stage', 0, lambda x: key.plot([x+4, x+22], [15, 15], 'o', ms=8, color=SURFACE, mec=NOW, mew=1.6) and key.plot([x+22], [15], 'o', ms=8, color=NOW))]
    x = 0
    for text, wide, draw in items:
        draw(x)
        key.text(x+34, 15, text, fontsize=px(16), color=MUTED, va='center')
        x += wide


class Half:
    """One side of the film at one moment."""

    def __init__(self, film, arm, left, state, place, say, plt):
        self.film, self.arm, self.left, self.place, self.say, self.plt = film, arm, left, place, say, plt
        self.scene, self.index, self.p = state
        self.facts, self.data = film.facts[arm], film.data
        n = self.pairs = self.index if self.scene == 'pair' else 6 if self.scene == 'end' else 3
        self.links = [tuple(v) for v in self.facts['links'][str(n)]]
        # The saved state on screen: the old one fades out, then the new one fades in. A state that did not move stays.
        new = dict(start=0, warm=1, stage=self.index+1, pair=self.index+3, end=9).get(self.scene, -1)
        self.new, refit = new, self.p[4]
        if new < 0:
            self.shown = []
        elif self.scene == 'start':
            self.shown = [(0, self.p[0])]
        elif self.scene == 'end' or film.still[arm, new]:
            self.shown = [(new, 1.)]
        else:
            self.shown = [(k, a) for k, a in ((new-1, 1-2*refit), (new, 2*refit-1)) if a > 0]
        self.done = new if self.scene in ('start', 'end') or refit >= .5 else new-1
        self.fresh = self.arrival()

    def arrival(self):
        """How far each link of the current pair count has been heard, 0 to 1, in the order the transmitters send."""
        heard = lambda u: ease((u-.78)/.16)
        if self.scene == 'sites':
            return {s: 0. for s in self.links}
        if self.scene == 'fire':
            return {(t, r): 1. if t+1 < self.index else heard(self.p[0]) if t+1 == self.index else 0. for t, r in self.links}
        if self.scene == 'pair':
            new, old = self.index-1, self.index-1
            return {(t, r): heard(self.p[1]) if t == new else heard(self.p[2]*old-t) if r == new else 1. for t, r in self.links}
        return {s: 1. for s in self.links}

    def sending(self):
        """The transmitter that sends now, the receivers that listen, and how far the wave has come."""
        if self.scene == 'fire':
            t, u = self.index-1, self.p[0]
        elif self.scene == 'pair' and 0 < self.p[1] < 1:
            t, u = self.index-1, self.p[1]
        elif self.scene == 'pair' and 0 < self.p[2] < 1 and self.arm == 'B':     # on the left nobody listens to them again, so they do not send
            t = min(int(self.p[2]*(self.index-1)), self.index-2)
            return t, [r for s, r in self.links if s == t and r == self.index-1], self.p[2]*(self.index-1)-t
        else:
            return None
        return t, [r for s, r in self.links if s == t], u

    def fill(self, ax, region, **k):
        from matplotlib.patches import PathPatch
        from matplotlib.path import Path as Line
        from shapely.geometry.polygon import orient
        for piece in getattr(region, 'geoms', [region]):
            if piece.geom_type == 'Polygon' and not piece.is_empty:
                piece = orient(piece)
                ax.add_patch(PathPatch(Line.make_compound_path(*(Line(np.asarray(r.coords), closed=True) for r in (piece.exterior, *piece.interiors))), lw=0, **k))

    def difference(self, k):
        """The area that is missing from the outline of state k, or added to it."""
        import shapely
        solid = lambda z: shapely.make_valid(shapely.Polygon(np.column_stack((z.real, z.imag))))
        return solid(self.data[f'{self.arm}_{k}_outline']).symmetric_difference(solid(self.data['truth']))

    def ring(self):
        import shapely.affinity
        left, say, plt, film = self.left, self.say, self.plt, self.film
        say(left+28, 878, ARMS[self.arm], 28, fontweight='bold')
        say(left+(262 if self.arm == 'A' else 136), 878, 'each receiver hears only its own transmitter' if self.arm == 'A' else 'every receiver hears every transmitter', 18, color=MUTED)
        ax = self.place(left+20, 494, 384, 384)
        ax.axis('off'), ax.set_aspect('equal'), ax.set_xlim(-REACH, REACH), ax.set_ylim(-REACH, REACH)
        ax.add_patch(plt.Circle((0, 0), RING, fill=False, ec=SPINE, lw=1.6, zorder=1))
        for k, alpha in self.shown:
            self.fill(ax, shapely.affinity.scale(self.difference(k), ZOOM, ZOOM, origin=(0, 0)), color=WAS, alpha=.8*alpha, zorder=2)
        for name, alpha, look in [('truth', 1, dict(color=INK, lw=1.7, ls=(0, (3, 2)), zorder=5))]+[(f'{self.arm}_{k}_outline', a, dict(color=AMBER, lw=3, zorder=4)) for k, a in self.shown]:
            z = ZOOM*np.append(self.data[name], self.data[name][0])
            ax.plot(z.real, z.imag, alpha=alpha, solid_joinstyle='round', **look)
        for k, at in enumerate(film.sites[:self.pairs]):
            alpha = self.p[k] if self.scene == 'sites' else self.p[0] if self.scene == 'pair' and k == self.pairs-1 else 1
            new = self.scene == 'pair' and k == self.pairs-1 or self.scene in ('sites', 'fire', 'count')
            turn = np.exp(1j*np.deg2rad(at))
            z, w = RING*turn, 34.8*turn
            ax.plot(z.real, z.imag, 'o', ms=16 if new else 13, color=ORANGE, mec=INK if new else SURFACE, mew=1.4, alpha=alpha, zorder=8)
            ax.plot(z.real, z.imag, 's', ms=7 if new else 6, color=GREEN, mec=SURFACE, mew=1.1, alpha=alpha, zorder=9)
            ax.text(w.real, w.imag, str(k+1), fontsize=px(20), ha='center', va='center', fontweight='bold' if new else 'normal', color=INK, alpha=alpha, zorder=10)
        if self.scene == 'count':                                        # every link at once, as arrows from transmitter to receiver
            self.network(ax, self.p[0])
        now = self.sending()
        if now:
            self.beams(ax, *now)
        if self.shown:
            fact = self.facts['states'][self.done]
            say(left+212, 484, f"contrast {fact['contrast']:.2f}, true 4.00", 15.5, color=MUTED, ha='center')
        else:
            say(left+212, 484, f'object drawn {ZOOM} times larger than the ring', 15.5, color=MUTED, ha='center')

    def arrow(self, ax, a, b, colour, alpha, wide=3., bend=0., size=15, order=7):
        from matplotlib.patches import FancyArrowPatch
        ax.add_patch(FancyArrowPatch((a.real, a.imag), (b.real, b.imag), arrowstyle='-|>', mutation_scale=size, color=colour, lw=wide, alpha=alpha,
                                     connectionstyle=f'arc3,rad={bend}', shrinkA=0, shrinkB=0, zorder=order))

    def network(self, ax, alpha):
        spots = RING*np.exp(1j*np.deg2rad(self.film.sites))
        for t, r in self.links:
            a, b = spots[t], spots[r]
            if t == r:                                                   # out to the object and back to the same site
                side, aim = .8j*a/abs(a), .58*a
                self.arrow(ax, .92*a+side, aim+side, SAME, alpha, 2.6), self.arrow(ax, aim-side, .92*a-side, SAME, alpha, 2.6)
            else:
                way = (b-a)/abs(b-a)
                turns = ((b-a).conjugate()*(-a)).imag > 0                # the two directions run side by side, both outside the object
                self.arrow(ax, a+3.2*way, b-3.2*way, BLUE, alpha, 2.6, bend=.42 if turns else -.22)

    def beams(self, ax, t, receivers, u):
        """Out from the transmitter to the object, then back to every receiver that listens."""
        spots, aim = RING*np.exp(1j*np.deg2rad(self.film.sites)), ZOOM*self.data['truth'].mean()
        out, back, fade = min(1, u/.4), float(np.clip((u-.4)/.42, 0, 1)), 1-ease((u-.9)/.1)
        a = spots[t]
        side = .75j*(a-aim)/abs(a-aim)
        if out > .06 and fade > 0:
            self.arrow(ax, a+.07*(aim-a)+side, a+max(.09, out*.93)*(aim-a)+side, ORANGE, fade*(1 if back == 0 else .55), 3.4, size=17)
        for r in receivers if back > .06 and fade > 0 else ():
            b, move = spots[r], -side if r == t else 0
            self.arrow(ax, aim+.07*(b-aim)+move, aim+max(.09, back*.93)*(b-aim)+move, GREEN, fade, 3.4, size=17)

    def matrix(self):
        """The sensor grid, from the saved list of links: transmitter across, receiver up."""
        left, say, plt, n = self.left, self.say, self.plt, self.pairs
        ax = self.place(left+470, 536, 282, 282)
        wide = n-1+self.p[0] if self.scene == 'pair' else n
        ax.axis('off'), ax.set_xlim(0, wide), ax.set_ylim(0, wide)
        dots = self.place(left+434, 500, 318, 318)                       # numbers of transmitters below, receivers at the side
        dots.axis('off'), dots.set_xlim(-36, 282), dots.set_ylim(-36, 282)
        cell = 282/wide
        total = 0
        for t in range(n):
            strong = self.p[t] if self.scene == 'sites' else self.p[0] if self.scene == 'pair' and t == n-1 else 1
            at = (t+.5)*cell
            if strong > 0 and at < 282:
                dots.plot(at, -17, 'o', ms=15, color=ORANGE, alpha=strong), dots.plot(-17, at, 's', ms=14, color=GREEN, alpha=strong)
                dots.text(at, -17.8, str(t+1), color='white', ha='center', va='center', fontsize=px(15), fontweight='bold', alpha=strong)
                dots.text(-17, at-.8, str(t+1), color='white', ha='center', va='center', fontsize=px(15), fontweight='bold', alpha=strong)
            for r in range(n):
                heard = self.fresh.get((t, r), 0.)
                total += heard >= .5
                ax.add_patch(plt.Rectangle((t+.035, r+.035), .93, .93, color=EMPTY, lw=0, alpha=strong if self.scene == 'sites' else 1, zorder=1))
                if heard > 0:
                    ax.add_patch(plt.Rectangle((t+.035, r+.035), .93, .93, color=SAME if t == r else BLUE, lw=0, alpha=heard, zorder=2))
                    ax.text(t+.5, r+.48, f'{t+1}→{r+1}', color='white', ha='center', va='center', fontsize=px(min(24, .3*cell)), fontweight='bold', alpha=heard, zorder=3, clip_on=True)
        say(left+436, 852, 'Sensor grid', 18, fontweight='bold')
        say(left+436, 831, 'column sends, row listens', 15.5, color=MUTED)
        say(left+752, 848, f"{total} link{'s' if total != 1 else ''}", 26, fontweight='bold', ha='right')

    def who_hears_whom(self):
        """The start of the film: every transmitter on the left, every receiver on the right, one arrow for each link heard."""
        left, say = self.left, self.say
        say(left+28, 440, 'Who listens to whom', 18, fontweight='bold')
        say(left+28, 419, 'one arrow for each link', 15.5, color=MUTED)
        ax = self.place(left+28, 76, 450, 330)
        ax.axis('off'), ax.set_xlim(0, 450), ax.set_ylim(0, 330)
        rows = [270, 165, 60]
        for k, y in enumerate(rows):
            alpha = self.p[k] if self.scene == 'sites' else 1
            ax.plot(70, y, 'o', ms=27, color=ORANGE, alpha=alpha), ax.plot(380, y, 's', ms=25, color=GREEN, alpha=alpha)
            for x in (70, 380):
                ax.text(x, y-1.5, str(k+1), color='white', ha='center', va='center', fontsize=px(22), fontweight='bold', alpha=alpha)
        for (t, r), heard in self.fresh.items():
            if heard > 0:
                a, b = 70+1j*rows[t], 380+1j*rows[r]
                way = (b-a)/abs(b-a)
                self.arrow(ax, a+26*way, a+26*way+max(.06, heard)*(b-a-52*way), SAME if t == r else BLUE, 1, 3, size=17)
        ax.text(70, 316, 'transmitters', color=MUTED, ha='center', fontsize=px(16)), ax.text(380, 316, 'receivers', color=MUTED, ha='center', fontsize=px(16))
        total = sum(v >= .5 for v in self.fresh.values())
        if self.scene != 'sites':
            within = sum(v >= .5 for (t, r), v in self.fresh.items() if t == r)
            say(left+520, 280, str(total), 110, fontweight='bold')
            say(left+520, 238, 'link' if total == 1 else 'links', 26, fontweight='bold')
            say(left+520, 200, f'{within} within a site', 18, color=SAME, fontweight='bold')
            say(left+520, 174, f'{total-within} between two sites', 18, color=BLUE, fontweight='bold')
            if self.scene == 'count':
                say(left+520, 128, f'{10*total} values in all. Each link gives', 15.5, color=MUTED, alpha=self.p[0])
                say(left+520, 107, '2 values at each of 5 frequencies', 15.5, color=MUTED, alpha=self.p[0])

    def gap(self):
        """The distance between the fitted and the true outline: a close-up, where it is, and all the way round. Nothing is stretched."""
        import shapely, shapely.affinity
        from matplotlib.patches import Rectangle
        left, say, data, film = self.left, self.say, self.data, self.film
        near, whole, strip = self.place(left+28, 276, 156, 156), self.place(left+204, 336, 96, 96), self.place(left+62, 170, 238, 74)
        size = film.window[self.done]/10
        for ax in (near, whole):
            ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([]), ax.set_facecolor(SURFACE)
            for spine in ax.spines.values():
                spine.set(color=INK, lw=.9)
        whole.axis('off'), near.set_xlim(-size, size), near.set_ylim(-size, size)
        far = 10*size
        strip.set_xlim(0, 1), strip.set_ylim(-far, far), strip.set_xticks([]), strip.set_facecolor(SURFACE)
        tick = max(v for v in (1, 2, 5, 10, 20, 50) if v < .85*far)
        strip.set_yticks((-tick, 0, tick)), strip.set_yticklabels((f'\u2212{tick:g}', '0', f'+{tick:g}'))
        strip.tick_params(colors=MUTED, labelsize=px(14), length=3, color=SPINE, pad=2)
        for side, spine in strip.spines.items():
            spine.set(color=SPINE, visible=side == 'left')
        closed = lambda z: np.append(z, z[0])
        for k, alpha in self.shown:
            if film.window[k] != film.window[self.done]:                 # the scale changes only while nothing is shown
                continue
            z, away = data[f'{self.arm}_{k}_outline'], data[f'{self.arm}_{k}_gap']
            most = int(np.argmax(np.abs(away)))
            centre, region = z[most], self.difference(k)
            z, true = closed(z-centre), closed(data['truth']-centre)
            region = shapely.affinity.translate(region, -centre.real, -centre.imag)
            steps = np.abs(np.diff(z))
            way = np.append(0, np.cumsum(steps[:-1]))
            way = (way-way[most])/steps.sum() % 1                        # the largest gap is in the middle of the plot
            order = np.argsort((way+.5) % 1)
            way, turned = ((way+.5) % 1)[order], away[order]
            self.fill(near, region.intersection(shapely.box(-size, -size, size, size)), color=WAS, alpha=alpha, zorder=1), self.fill(whole, region, color=WAS, alpha=alpha, zorder=1)
            near.plot(z.real, z.imag, color=AMBER, lw=2.4, alpha=alpha, zorder=4), near.plot(true.real, true.imag, color=INK, lw=1.6, ls=(0, (3, 2)), alpha=alpha, zorder=5)
            whole.plot(z.real, z.imag, color=AMBER, lw=1.6, alpha=alpha, zorder=2), whole.plot(true.real, true.imag, color=INK, lw=.9, ls=(0, (3, 2)), alpha=alpha, zorder=3)
            whole.add_patch(Rectangle((-size, -size), 2*size, 2*size, fill=False, ec=INK, lw=1.1, alpha=alpha, zorder=4))
            strip.fill_between(way, 0, turned, color=WAS, lw=0, alpha=alpha, zorder=1)
            strip.plot(way, turned, color=INK, lw=1.2, alpha=alpha, zorder=3)
        strip.plot([0, 1], [0, 0], color=AMBER, lw=2, zorder=4)
        bar = max(v for v in (1, 2, 5, 10, 20, 50) if v < 1.15*10*size)
        ruler = self.place(left+204, 276, 96, 40)
        ruler.axis('off'), ruler.set_xlim(0, 96), ruler.set_ylim(0, 40)
        long = 156*bar/(20*size)
        ruler.plot([0, 0, 0, long, long, long], [10, 2, 6, 6, 2, 10], color=INK, lw=1.4)
        ruler.text(0, 16, f'{bar:g} mm', fontsize=px(15), color=MUTED)
        fact = self.facts['states'][self.done]
        say(left+28, 456, 'Gap to the true outline', 18, fontweight='bold')
        say(left+28, 437, 'close-up where it is largest', 15.5, color=MUTED)
        say(left+28, 253, 'mm out or in, all the way round', 15.5, color=MUTED)
        say(left+28, 146, f"median {fact['typical']:.1f} mm, largest {fact['largest']:.1f} mm", 15.5, color=MUTED)

    def loss(self):
        """The loss at the start and end of every stage so far, with the line that stage has to reach.

        It is the saved misfit per value: the squared gap between prediction and reading, in units of the noise, averaged over all values."""
        left, say = self.left, self.say
        say(left+330, 456, 'Loss', 18, fontweight='bold')
        say(left+384, 456, 'noise alone gives about 1', 15.5, color=MUTED)
        say(left+330, 437, 'how far the predictions are', 15.5, color=MUTED)
        say(left+330, 419, 'from the readings, smaller is better', 15.5, color=MUTED)
        say(left+324, 314, 'Loss', 16, rotation=90, ha='center', va='center')
        ax = self.place(left+366, 220, 226, 188)
        ax.set_yscale('log'), ax.set_xlim(.4, 8.6), ax.set_ylim(.1, 300), ax.set_facecolor(SURFACE), ax.minorticks_off()
        ax.set_yticks((.1, 1, 10, 100)), ax.set_yticklabels(('0.1', '1', '10', '100'))
        ax.set_xticks(range(1, 9)), ax.set_xticklabels(('.4', '.6', '.8', '1.0', '1.2', '4', '5', '6'))
        ax.tick_params(colors=MUTED, labelsize=px(14), length=3, color=SPINE, pad=3)
        for side, spine in ax.spines.items():
            spine.set(color=SPINE, visible=side in ('left', 'bottom'))
        for v in (1, 10, 100):
            ax.plot([.4, 8.6], [v, v], color=SPINE, lw=.6, alpha=.7, zorder=0)
        ax.axvline(5.5, color=SPINE, lw=1, zorder=0)
        now = self.new-1                                                 # the stage on screen, 1 to 8
        for j, stage in enumerate(self.facts['stages'], 1):
            check = stage['passes'] is not None
            ax.plot([j-.42, j+.42], [stage['limit']]*2, color=INK if check else MUTED, lw=2 if check else 1.4, ls='-' if check else (0, (2, 1.2)), alpha=1 if j <= now else .35, zorder=2)
            seen, end = (1, 1) if j < now or self.scene == 'end' else (self.p[3], max(0, 2*self.p[4]-1)) if j == now else (0, 0)
            if seen > 0:
                if end > 0:
                    ax.plot([j, j], [stage['start'], stage['end']], color=WAS, lw=3.4, alpha=end, zorder=1)
                ax.plot(j, stage['start'], 'o', ms=6.5, color=SURFACE, mec=NOW, mew=1.5, alpha=seen, zorder=3)
            if end > 0:
                look = dict(marker='o', ms=7.5, color=NOW) if not check else dict(marker='o', ms=8.5, color=PASS) if stage['passes'] else dict(marker='X', ms=9.5, color=FAIL, mec=SURFACE, mew=.6)
                ax.plot(j, stage['end'], alpha=end, zorder=4, ls='', **look)
        say(left+366+226*2.6/8.2, 186, 'GHz added', 14, color=MUTED, ha='center')
        say(left+366+226*6.6/8.2, 186, 'pairs', 14, color=MUTED, ha='center')
        if self.scene == 'warm' and self.p[4] >= .5:
            say(left+330, 160, f"{self.facts['states'][1]['iterations']} iterations in the warm-up", 15.5, color=MUTED)
        elif now >= 1:
            stage = self.facts['stages'][now-1]
            known = self.p[4] >= .5 or self.scene == 'end'
            say(left+330, 163, f"data check: loss at most {stage['limit']:.2f}" if stage['passes'] is not None else f"stops early at {stage['limit']:.2f} or less", 15.5, color=MUTED)
            if known:
                say(left+330, 142, f"loss ends at {stage['end']:.2f}, {stage['iterations']} iteration{'' if stage['iterations'] == 1 else 's'}", 15.5)

    def orders(self):
        """The size of each outline order. Two numbers belong to each; the other four are the centre, the radius and the material."""
        left, say, film = self.left, self.say, self.film
        stage = self.index if self.scene == 'stage' else 5 if self.scene in ('pair', 'end') else 0
        say(left+630, 456, 'Outline detail', 18, fontweight='bold')
        say(left+630, 437, 'orders, % of radius', 15.5, color=MUTED)
        ax = self.place(left+664, 178, 82, 248)
        ax.axis('off'), ax.set_xlim(0, 1), ax.set_ylim(11.5, -.5)
        size = self.data[f'{self.arm}_{self.done}_orders']
        for row, (order, opens) in enumerate(zip(ORDERS, OPENS)):
            y = 426-248*(row+.5)/12-5
            free = 1. if stage > opens+1 else self.p[0] if stage == opens+1 and self.scene == 'stage' else 1. if stage == 5 else 0.
            if row == 0 and self.scene in ('start', 'warm'):
                free = 0.
            say(left+656, y, f'{order:+d}'.replace('-', '\u2212'), 14, color=INK if free else MUTED, ha='right')
            ax.barh(row, 1, height=.7, color=WAS if free else SURFACE, ec=SPINE, lw=.8, alpha=1, zorder=1)
            if free:
                ax.barh(row, size[row]/film.most, height=.7, color=NOW, lw=0, zorder=2, alpha=free)
                say(left+784, y, f'{size[row]:.0f}', 14, color=INK, ha='right', alpha=free)
            else:
                say(left+705, y, f'at {GHZ[opens]:.1f} GHz', 12, color=MUTED, ha='center')
        count = FREE[stage-1] if stage else 4
        say(left+630, 146, f'{count} of 28 free', 15.5)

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
                say(x, 50, 'passes' if passes else 'fails', 16, color=PASS if passes else FAIL, fontweight='bold')
            elif k == 0:
                say(x, 78, f"{states[self.done]['area']:.1f}%", 21), say(x, 50, 'not yet', 16, color=MUTED)
        head, body = dict(start=('Start', '65 mm circle'), warm=('Warm-up', '0.4 GHz'), stage=(f'Up to {GHZ[max(self.index, 1)-1 if self.scene == "stage" else 0]:.1f} GHz', f'{FREE[max(self.index, 1)-1 if self.scene == "stage" else 0]} numbers'),
                          pair=(f'Pair {self.index}', place_name(self.film, self.index) if self.scene == 'pair' else ''), end=('Six pairs', f'{len(self.links)} links'))[self.scene]
        say(left+590, 112, head, 18, color=MUTED), say(left+590, 78, body, 23, fontweight='bold')


def draw(job):
    os.environ['OMP_NUM_THREADS'] = '1'
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    shape, frames, path, work, still = job
    film, last, picture = Film(shape, work), None, None
    figure = plt.figure(figsize=(WIDE/100, HIGH/100), dpi=DPI, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{WIDE*DPI//100}x{HIGH*DPI//100}', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for k in frames:
        state = moment(k/FPS)
        if state != last:
            frame(figure, film, state)
            figure.canvas.draw()
            last, picture = state, np.asarray(figure.canvas.buffer_rgba()).tobytes()
        if still:
            figure.savefig(path/f'{shape}_{k/FPS:04.1f}.png', facecolor=SURFACE)
        else:
            pipe.stdin.write(picture)
    if pipe:
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError('ffmpeg failed.')
    return path


def render(work, out, shapes, stills, workers):
    if stills:
        with ProcessPoolExecutor(workers) as pool:
            list(pool.map(draw, [(s, [round(t*FPS)], work, work, True) for s in shapes for t in stills]))
        return
    parts = np.array_split(np.arange(round(LENGTH*FPS)), 6)
    jobs = [(s, part.tolist(), work/f'{s}_{k:02d}.mp4', work, False) for s in shapes for k, part in enumerate(parts)]
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(draw, jobs))
    (out/'video').mkdir(parents=True, exist_ok=True)

    def join(s):                                                         # join the parts, compress once more, and take the poster from the film
        listing, film = work/f'{s}.txt', out/'video'/f'paired_and_mixed_{s}.mp4'
        listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p, job in zip(done, jobs) if job[0] == s))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c:v', 'libx264', '-crf', '23',
                        '-preset', 'slow', '-tune', 'animation', '-g', '120', '-threads', '4', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(film)], check=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(STARTS[4]+2), '-i', str(film), '-frames:v', '1', '-vf', 'scale=1600:-2:flags=lanczos', '-q:v', '3',
                        str(out/'video'/f'{s}.jpg')], check=True)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(join, shapes))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', choices=('prepare', 'render', 'page'))
    parser.add_argument('--work', type=Path, required=True, help='a folder for the prepared states, the parts and the stills')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--shapes', nargs='+', choices=tuple(NAMES), default=tuple(NAMES))
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.what == 'prepare':
        prepare(args.work)
    elif args.what == 'page':
        page(args.work, args.out or args.work)
    else:
        render(args.work, args.out or args.work, args.shapes, args.stills, args.workers)
