"""Videos of the placement rule on the 10 degree grid and with free angles, side by side, from the saved six-shape run.

``prepare`` reads results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl, scores every pair again on the saved
fits and stops if a recorded pick does not get its recorded score. It also scores each arm's saved answer on the other
arm's saved readings. ``render`` draws the videos. No new reading and no new fit is made. The scores need the code of the
run: commit 7edd73431 with ``source.patch`` from the run folder. Another limit on the contrast changes the nearby shapes.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_grid_and_free prepare --work <folder>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_grid_and_free render --work <folder> [--stills 6 9]
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_grid_and_free page --work <folder> --out <page folder>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SHAPES = ('circle', 'kite', 'peanut', 'star', 'asymmetric', 'c_shape')
NAMES = dict(circle='Circle', kite='Kite', peanut='Peanut', star='Star', asymmetric='Asymmetric', c_shape='C shape')
RUN = Path('results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl')
LIMITED = Path('results/active_sensing/2026-12-28_checked_ring_pairs/steps.jsonl')   # the same run with the contrast held at 4 or below
DRAW, COUNTS, ARMS = 2, (4, 5, 6), ('grid', 'free')
ANGLE = np.arange(0, 360, 4)                                   # the map: the angle of one sensor against the angle of the other
FPS, INTRO, SCORE, PICK, SEND, REFIT, END = 24, 4.5, 3.0, 2.2, 1.4, 2.4, 3.5
STEP = SCORE+PICK+SEND+REFIT
LENGTH = INTRO+len(COUNTS)*STEP+END
SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE, GREEN, AMBER, VIOLET, SAME = '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#8a5cd1', '#d6246e'
WAS, NOW = '#cdd5df', '#4b5f78'                                   # the doubt before a pair and expected after it
ZOOM, RING, REACH, WIDER = 2.2, 30., 47., 6                    # WIDER: the doubt and the nearby shapes are drawn this many times larger
WIDE, HIGH, DPI = 1600, 1000, 140                             # the layout; text sizes and positions are in its pixels


def middle(pair):
    """(direction of the middle, opening) of a pair in degrees, opening 0 to 180."""
    a, b = pair
    d = (b-a) % 360
    return ((a+d/2) % 360, d) if d <= 180 else ((b+(360-d)/2) % 360, 360-d)


# --- data -------------------------------------------------------------------------------------------------------------
def prepare_shape(job):
    shape, run = job
    import torch
    from scipy.linalg import eigh
    torch.set_num_threads(2)
    from experiments.benchmark import scenes
    from experiments.quantify_shape_uncertainty import family as F
    from . import checked_fit as K, continuous as C, rules as R, scene as S, table as T

    rows = [json.loads(line) for line in Path(run).read_text().splitlines()]
    index = {(r['repeat'], r['policy'], r['n']): r for r in rows if r['shape'] == shape}
    model, arrays, steps, answers, endings = K.model(S.NUMBERS), {}, [], [], []
    one, two = np.triu_indices(len(ANGLE))                                # swapping the sensors changes nothing: half the map is enough
    dense = np.column_stack((ANGLE[one], ANGLE[two])).astype(float)
    site = np.arange(0, 360, 2.)

    def curve(q):
        return 100*S.state(np.asarray(q)).points(256)

    def doubt(q, A):
        cov = np.linalg.inv(A.T@A+np.diag(1/R.PRIOR**2))
        moves = F.normal_moves(q, S.FAMILY)[0]
        return [float(1e3*np.median(np.sqrt(np.einsum('sp,pq,sq->s', moves, cov[:-1, :-1], moves)))), float(100*np.sqrt(cov[-1, -1]))]

    def outline(q, A):
        """The fit in cm at 512 points, its outward normals, and the doubt (one sd, cm) along them."""
        speed = F._velocity(q, S.FAMILY, F.NODES)
        cov = np.linalg.inv(A.T@A+np.diag(1/R.PRIOR**2))
        moves = F.normal_moves(q, S.FAMILY)[0]
        return 100*S.state(q).points(F.NODES), -1j*speed/np.abs(speed), 100*np.sqrt(np.einsum('sp,pq,sq->s', moves, cov[:-1, :-1], moves))

    def off(z):
        """Median distance in mm from the points z of a fit to the true outline."""
        return float(10*np.median(np.abs(z[:, None]-fine[None]).min(1)))

    def misfit(q, row):
        y = np.array(row['real'])+1j*np.array(row['imag'])
        return float(np.sum(np.abs((K.fields(np.array(q), S.AnglePairs(row['pairs']))[0]-y)/T.ETA)**2))

    arrays['truth'] = 100*S.LENGTH*np.exp(1j*np.outer(2*np.pi*np.arange(256)/256, np.arange(-(b := (len(
        z := scenes.truth_fixture(shape).coefficients)-1)//2), b+1)))@z
    fine = np.interp(np.arange(2048)/8, np.arange(257), np.append(arrays['truth'], arrays['truth'][0]))
    for repeat in (2, 3):
        for n in COUNTS:
            own = {arm: index[repeat, 'old_'+arm, n] for arm in ARMS}
            answers.append(dict(shape=shape, repeat=repeat, n=n, **{f'{a}_on_{b}': misfit(own[a]['fit']['q'], own[b]) for a in ARMS for b in ARMS}))
        for arm in ARMS:
            before = index[repeat, 'shared', 3]
            for n in COUNTS:
                after = index[repeat, 'old_'+arm, n]
                pick, q = after['pick'], np.array(before['fit']['q'])
                gain = C.Gain(model, before['pairs'], q, before['fit']['M'], T.ETA)
                again = float(gain([pick['pair']])[0])
                if abs(again-pick['gain']) > 1e-6:
                    raise ValueError(f'{shape} {repeat} {arm} {n}: score {again} now, {pick["gain"]} recorded. Use the code of the run.')
                extra = C.jacobian_rows(model, q, [pick['pair']], T.ETA)[0, 0]
                close = gain(np.column_stack((site, site)))
                past = [middle(p)[0] for p in before['pairs'] if middle(p)[1] <= 90]
                # The ellipsoid of doubt before and after: axes that the new pair shrinks independently, most first.
                H = gain.past[0].T@gain.past[0]+np.diag(1/R.PRIOR**2)
                cut, axes = eigh(extra.T@extra, H)
                cut, axes = cut[::-1].clip(0), axes[:, ::-1]
                alone = float(.5*np.log1p(cut).sum())
                if abs(alone-float(R.information(gain.past[0], extra[None])[0])) > 1e-6:
                    raise ValueError('The ten axes do not add up to the score of the fit.')
                z, normal, sd = outline(q, gain.past[0])
                # How far each nearby shape moves the outline outwards, in cm, to first order like the band; and its true largest distance.
                ends = np.array([100*F.normal_moves(q, S.FAMILY)[0]@(e-q)[:-1] for e in gain.states[1:]])
                away = max(np.abs(100*S.state(e).points(4096)-z[:, None]).min(1).max() for e in gain.states[1:])
                steps.append(dict(shape=shape, repeat=repeat, arm=arm, n=n, pair=pick['pair'], score=pick['gain'], gap=abs(again-pick['gain']),
                                  doubt=[doubt(q, gain.past[0]), doubt(q, np.vstack((gain.past[0], extra)))],
                                  left=float(np.exp(-alone)), alone=alone, near=float(10*away), contrast=[float(np.exp(e[-1])/S.BACKGROUND_PERMITTIVITY) for e in gain.states], halved=int(gain.halved),
                                  sd=float(10*np.median(sd)), off=off(z),
                                  error=[100*before['errors']['area_error'], 100*after['errors']['area_error']],
                                  passes=[before['fit']['passes'], after['fit']['passes']], misfit=before['fit']['M'],
                                  site=np.round(close, 3).tolist(), seen=float(np.mean(np.interp(past, site, close, period=360)))))
                if repeat == DRAW:
                    key = f'{arm}_{n}'
                    whole = np.zeros((len(ANGLE), len(ANGLE)))
                    whole[one, two] = whole[two, one] = gain(dense)
                    arrays[key+'_grid'], arrays[key+'_dense'] = gain(C.GRID), whole
                    arrays[key+'_site'] = close
                    arrays[key+'_near'] = np.array([gain([[a, a+10]])[0] for a in range(0, 360, 10)])
                    arrays[key+'_before'], arrays[key+'_after'] = curve(q), curve(after['fit']['q'])
                    arrays[key+'_ends'] = np.array([curve(e) for e in gain.states[1:]])
                    arrays[key+'_pairs'] = np.array(before['pairs']+[pick['pair']])
                    arrays[key+'_width'] = 1/np.sqrt(1+cut)
                    arrays[key+'_axes'] = (F.normal_moves(q, S.FAMILY)[0]@axes[:-1, :2]).T
                    arrays[key+'_line'], arrays[key+'_normal'], arrays[key+'_sd'], arrays[key+'_ends_move'] = z, normal, sd, ends
                    arrays[key+'_sd_next'] = outline(q, np.vstack((gain.past[0], extra)))[2]
                    if n == COUNTS[-1]:                                  # the doubt left around the last fit
                        last = np.array(after['fit']['q'])
                        A = C.jacobian_rows(model, last, after['pairs'], T.ETA).reshape(-1, S.NUMBERS)
                        arrays[f'{arm}_{n+1}_line'], arrays[f'{arm}_{n+1}_normal'], arrays[f'{arm}_{n+1}_sd'] = z, normal, sd = outline(last, A)
                        ending = dict(shape=shape, repeat=repeat, arm=arm, sd=float(10*np.median(sd)), off=off(z))
                        endings.append(ending)
                before = after
    arrays['grid_pairs'] = C.GRID
    return shape, arrays, steps, answers, endings


def prepare(run, work):
    work.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(SHAPES)) as pool:
        done = list(pool.map(prepare_shape, [(s, str(run)) for s in SHAPES]))
    for shape, arrays, *_ in done:
        np.savez_compressed(work/f'{shape}.npz', **arrays)
    steps, answers = [x for d in done for x in d[2]], [x for d in done for x in d[3]]
    endings = [x for d in done for x in d[4]]
    (work/'steps.json').write_text(json.dumps(dict(steps=steps, answers=answers, endings=endings)))
    print(len(steps), 'picks scored again; largest difference', max(s['gap'] for s in steps))


def page(run, work, out):
    """The numbers behind the page, ``data.js``: the steps of the filmed draw, and grid against free with and without the contrast limit."""
    load = lambda path: {(r['shape'], r['repeat'], r['policy'], r['n']): r for r in map(json.loads, path.read_text().splitlines())}
    now, limited = load(run), load(LIMITED)
    saved = json.loads((work/'steps.json').read_text())
    film = {s: {n: {} for n in COUNTS} for s in SHAPES}
    for t in saved['steps']:
        if t['repeat'] != DRAW:
            continue
        data, key = np.load(work/f"{t['shape']}.npz"), f"{t['arm']}_{t['n']}"
        curve = data[key+'_near'] if t['arm'] == 'grid' else data[key+'_site'][::2]
        film[t['shape']][t['n']][t['arm']] = dict(
            pair=[round(v, 1) for v in t['pair']], score=round(t['score'], 2), left=round(100*t['left'], 1), near=round(t['near'], 2), sd=round(t['sd'], 2), off=round(t['off'], 1),
            contrast=[round(v, 2) for v in t['contrast']], doubt=[[round(v, 2) for v in w] for w in t['doubt']],
            err=[round(v, 1) for v in t['error']], ok=t['passes'], seen=round(t['seen'], 1),
            past=[round(middle(p)[0]) for p in data[key+'_pairs'][:-1].tolist() if middle(p)[1] <= 90], curve=[round(float(v), 2) for v in curve])
    area = lambda index, p, s: round(100*float(np.mean([index[s, i, p, n]['capped_area'] for i in (2, 3) for n in COUNTS])), 4)
    runs = [[[s]+[area(index, p, s) for p in ('old_grid', 'old_free')] for s in SHAPES] for index in (now, limited)]
    four = [[s, i-1, round(now[s, i, 'old_free', 4]['pick']['gain']-now[s, i, 'old_grid', 4]['pick']['gain'], 3),
             round(100*(now[s, i, 'old_free', 4]['capped_area']-now[s, i, 'old_grid', 4]['capped_area']), 2)] for s in SHAPES for i in (2, 3)]
    collapsed = [sum(index[s, i, p, n]['pick'].get('halved') == 12 for s in SHAPES for i in (2, 3) for p in ('old_grid', 'old_free') for n in COUNTS) for index in (now, limited)]
    out.mkdir(parents=True, exist_ok=True)
    (out/'data.js').write_text('const DATA='+json.dumps(dict(film=film, runs=runs, four=four, collapsed=collapsed, answers=saved['answers']), separators=(',', ':'))+';\n')


# --- drawing ----------------------------------------------------------------------------------------------------------
def px(size):
    return .72*size                                                      # text size in pixels of the layout


class Film:
    def __init__(self, shape, work):
        self.shape, self.data = shape, dict(np.load(work/f'{shape}.npz'))
        steps = [s for s in json.loads((work/'steps.json').read_text())['steps'] if s['shape'] == shape and s['repeat'] == DRAW]
        self.steps = {(s['arm'], s['n']): s for s in steps}
        self.endings = {e['arm']: e for e in json.loads((work/'steps.json').read_text())['endings'] if e['shape'] == shape}
        around = []                                                      # one window for the close-ups of the whole film
        for name in (f'{a}_{n}' for a in ARMS for n in (*COUNTS, 7)):
            line, move = self.data[name+'_line'], WIDER*self.data[name+'_sd']*self.data[name+'_normal']
            around += [line+move, line-move]+[line+WIDER*e*self.data[name+'_normal'] for e in self.data.get(name+'_ends_move', [])]
        around = np.concatenate(around)
        low, high = (f(around.real)+1j*f(around.imag) for f in (np.min, np.max))
        self.window = (low+high)/2, .52*max((high-low).real, (high-low).imag)
        maps = {n: [self.data[f'{a}_{n}_dense'] for a in ARMS] for n in COUNTS}
        self.top, self.low = ({n: float(f([f(m) for m in maps[n]])) for n in COUNTS} for f in (np.max, np.min))

    def moment(self, t):
        """(count, score shown, pick placed, wave, refit shown, final), each part 0 to 1 and rounded, so that still moments repeat."""
        ease = lambda x: round(float((lambda c: c*c*(3-2*c))(np.clip(x, 0, 1))), 3)
        since = t-INTRO
        if since < 0:
            return 4, 0., 0., 0., 0., False
        n = min(6, 4+int(since/STEP))
        inside = since-(n-4)*STEP
        final = since >= 3*STEP
        return n, max(ease(inside/1.4), .001), ease((inside-SCORE)/.7), round(float(np.clip((inside-SCORE-PICK)/SEND, 0, 1)), 3), ease((inside-SCORE-PICK-SEND)/.9), final


def words(pair):
    a, b = pair
    return f'both at {a:.0f}°' if middle(pair)[1] < .1 else f'{a:.0f}° and {b:.0f}°'


def frame(figure, film, state):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    ramp = LinearSegmentedColormap.from_list('score', ['#eef4fc', '#b3d1f3', '#5f9fe4', '#1f63b8', '#0a2f63'])
    figure.clear()
    n, scored, placed, wave, refit, final = state
    place = lambda x, y, w, h: figure.add_axes([x/WIDE, y/HIGH, w/WIDE, h/HIGH])
    say = lambda x, y, text, size, **k: figure.text(x/WIDE, y/HIGH, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    picks = {a: film.steps[a, n]['pair'] for a in ARMS}
    if scored == 0:
        head, line = 'the shared start', 'Pairs 1 to 3 are fixed and the same on both sides, so both sides start from this fit and this doubt.'
    elif final:
        head, line = 'after six pairs', 'Three fixed pairs, then three chosen by the rule. Every reading was kept.'
    else:
        head = f'choosing pair {n}'
        line = ('Score every pair of angles: how much would a reading there shrink the doubt?' if placed == 0 else
                f"Take the pair that shrinks it most{', here a wide pair' if middle(picks['free'])[1] > 90 else ''}. Grid: {words(picks['grid'])}. Free: {words(picks['free'])}." if wave == 0 else
                'Measure there and keep every earlier reading.' if refit == 0 else
                f'Fit all {n} pairs together, again from the one starting circle. The doubt is worked out afresh around the new fit.')
    say(28, 956, f'{NAMES[film.shape]}, {head}', 30, fontweight='bold')
    say(28, 925, line, 20, color=MUTED)
    for arm, left in zip(ARMS, (0, WIDE//2)):
        half(film, arm, left, state, ramp, place, say, plt)
        doubts(film, arm, left, state, place, say, plt)
    figure.add_artist(plt.Line2D([.5, .5], [.06, .9], color=SPINE, lw=1))
    key = place(28, 8, 1560, 30)
    key.axis('off'), key.set_xlim(0, 1560), key.set_ylim(0, 30)
    x = 0
    line = lambda **k: lambda x: key.plot([x, x+26], [15, 15], **k)
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    for text, wide, draw in (('fitted shape', 150, line(color=AMBER, lw=3.5)), ('true shape', 138, line(color=INK, lw=1.8, ls=(0, (3, 2)))),
                             ('two nearby shapes', 196, line(color=VIOLET, lw=1.8)), ('doubt now', 128, line(color=WAS, lw=11, solid_capstyle='butt')),
                             ('doubt expected after', 212, line(color=NOW, lw=11, solid_capstyle='butt')), ('transmitter', 136, dot('o', ms=10, color=ORANGE)),
                             ('receiver', 114, dot('s', ms=9, color=GREEN)), ('already measured', 190, dot('o', ms=8, color=SURFACE, mec=INK, mew=1.4)),
                             ('both at the same angle', 0, line(color=SAME, lw=2.4))):
        draw(x)
        key.text(x+34, 15, text, fontsize=px(16), color=MUTED, va='center')
        x += wide


def doubts(film, arm, left, state, place, say, plt):
    """The lower row: the doubt on the outline in physical size, its ellipsoid on the two axes that shrink most, and all ten axes."""
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import to_rgb
    n, scored, placed, wave, refit, final = state
    data, key, step = film.data, f'{arm}_{n}', film.steps[arm, n]
    old, fade = 1-refit, scored*(1-refit)
    closed = lambda z: np.append(z, z[0])

    def band(ax, name, sd, color, alpha, order):
        z, move = data[name+'_line'], WIDER*sd*data[name+'_normal']
        out, back = closed(z+move), closed(z-move)
        quads = np.stack((out[:-1], out[1:], back[1:], back[:-1]), axis=1)       # piece by piece: no holes where the band folds over a corner
        under = np.array(to_rgb(SURFACE if order == 1 else WAS))
        ax.add_collection(PolyCollection(np.stack((quads.real, quads.imag), -1), color=under+alpha*(np.array(to_rgb(color))-under), lw=.6, zorder=order))

    near = place(left+20, 158, 270, 270)
    centre, size = film.window
    near.axis('off'), near.set_aspect('equal'), near.set_xlim(centre.real-size, centre.real+size), near.set_ylim(centre.imag-size, centre.imag+size)
    if old > 0:
        band(near, key, data[key+'_sd'], WAS, old, 1)
        if placed > 0:
            band(near, key, data[key+'_sd']+placed*(data[key+'_sd_next']-data[key+'_sd']), NOW, placed*old, 2)
        for end in data[key+'_ends_move']:
            z = closed(data[key+'_line']+WIDER*end*data[key+'_normal'])
            near.plot(z.real, z.imag, color=VIOLET, lw=1.6, alpha=.95*fade, zorder=3)
        z = closed(data[key+'_line'])
        near.plot(z.real, z.imag, color=AMBER, lw=2.4, alpha=old, zorder=4)
    if refit > 0:
        band(near, f'{arm}_{n+1}', data[f'{arm}_{n+1}_sd'], WAS, refit, 1)
        z = closed(data[f'{arm}_{n+1}_line'])
        near.plot(z.real, z.imag, color=AMBER, lw=2.4, alpha=refit, zorder=4)
    say(left+28, 462, 'Doubt on the outline', 18, fontweight='bold')
    say(left+28, 441, f'drawn {WIDER} times larger', 15.5, color=MUTED)
    now = (film.steps[arm, n+1] if n < 6 else film.endings[arm]) if refit >= .5 else step
    say(left+28, 146, f"doubt {now['sd']:.1f} mm, real miss {now['off']:.1f} mm", 15.5, color=MUTED)

    if final:
        say(left+330, 462, 'What each pair was expected to do', 18, fontweight='bold')
        for k, m in enumerate(COUNTS):
            say(left+330, 400-62*k, f'Pair {m}', 18, color=MUTED)
            say(left+410, 400-62*k, f"cut the doubt volume to {100*film.steps[arm, m]['left']:.0f}%", 18)
            say(left+410, 378-62*k, words(film.steps[arm, m]['pair']), 15.5, color=MUTED)
        return
    width = 1+placed*old*(data[key+'_width']-1)
    say(left+330, 462, 'Doubt ellipsoid', 18, fontweight='bold')
    say(left+330, 441, 'the two axes cut most', 15.5, color=MUTED)
    ball = place(left+322, 146, 200, 200)
    ball.axis('off'), ball.set_aspect('equal'), ball.set_xlim(-1.12, 1.12), ball.set_ylim(-1.12, 1.12)
    ball.add_patch(plt.Circle((0, 0), 1, color=WAS, lw=0, zorder=1))
    if placed > 0:
        ball.add_patch(plt.matplotlib.patches.Ellipse((0, 0), 2*width[0], 2*width[1], color=NOW, lw=0, alpha=placed*old, zorder=2))
    ball.plot([-1.08, 1.08], [0, 0], color=INK, lw=.8, alpha=.5, zorder=3), ball.plot([0, 0], [-1.08, 1.08], color=INK, lw=.8, alpha=.5, zorder=3)
    if fade > 0:                                                         # what each axis does to the outline, at a readable size
        for k, (x, y) in enumerate(((left+526, 212), (left+388, 348))):
            glyph = place(x, y, 68, 68)
            z, move = data[key+'_line'], data[key+'_axes'][k]
            move = move/np.abs(move).max()*.28*np.abs(z-z.mean()).max()*data[key+'_normal']
            glyph.axis('off'), glyph.set_aspect('equal')
            for side, look in ((1, '-'), (-1, (0, (2, 1.5)))):
                w = closed(z+side*move)
                glyph.plot(w.real, w.imag, color=NOW, lw=1.3, ls=look, alpha=fade)
            w = closed(z)
            glyph.plot(w.real, w.imag, color=AMBER, lw=1.5, alpha=fade)
        say(left+560, 196, 'axis 1', 15, color=MUTED, ha='center', alpha=fade)
        say(left+462, 376, 'axis 2', 15, color=MUTED, alpha=fade)
    say(left+622, 462, 'All ten axes', 18, fontweight='bold')
    say(left+622, 441, 'width left, multiplied', 15.5, color=MUTED)
    bars = place(left+622, 196, 150, 232)
    bars.axis('off'), bars.set_xlim(0, 1), bars.set_ylim(9.5, -.5)
    bars.barh(range(10), 1, height=.72, color=WAS, lw=0, zorder=1)
    if placed > 0:
        bars.barh(range(10), width, height=.72, color=NOW, lw=0, alpha=placed*old, zorder=2)
        say(left+622, 172, f"volume left: {100*step['left']:.0f}%", 15.5, color=INK, alpha=placed*old)
        say(left+622, 151, f"score {step['score']:.2f}, mean of 3", 15.5, color=MUTED, alpha=placed*old)


def half(film, arm, left, state, ramp, place, say, plt):
    """The upper row: the ring, the score of every pair, and the error so far."""
    n, scored, placed, wave, refit, final = state
    data, key, step = film.data, f'{arm}_{n}', film.steps[arm, n]
    pairs, top, low = data[key+'_pairs'], film.top[n], film.low[n]
    shade = lambda v: ramp((v-low)/(top-low))
    fade = scored*(1-refit)                                              # the scores belong to the old fit
    say(left+28, 878, 'Grid' if arm == 'grid' else 'Free', 28, fontweight='bold')
    say(left+106, 878, 'sites every 10°' if arm == 'grid' else 'any two angles', 18, color=MUTED)

    ring = place(left+20, 496, 384, 384)
    ring.axis('off'), ring.set_aspect('equal'), ring.set_xlim(-REACH, REACH), ring.set_ylim(-REACH, REACH)
    ring.add_patch(plt.Circle((0, 0), RING, fill=False, ec=SPINE, lw=1.6, zorder=1))
    if fade > 0:                                                         # around the ring: the best score with one sensor there and any partner
        base, tall, grid = 33.5, 11.5, arm == 'grid'
        if grid:
            sites, best = np.arange(0, 360, 10), np.zeros(36)
            for (a, b), v in zip(np.rint(data['grid_pairs']/10).astype(int), data[key+'_grid']):
                best[a], best[b] = max(best[a], v), max(best[b], v)
        else:
            sites, best = ANGLE, data[key+'_dense'].max(1)
        reach = 3.8 if grid else 2.1
        for at, v in zip(sites, best):
            ring.add_patch(plt.matplotlib.patches.Wedge((0, 0), base+scored*tall*v/top, at-reach, at+reach, width=scored*tall*v/top,
                                                        color=shade(v), lw=0, alpha=fade, zorder=2))
    draw = lambda z, **k: ring.plot(ZOOM*np.append(z, z[0]).real, ZOOM*np.append(z, z[0]).imag, solid_joinstyle='round', **k)
    draw(data['truth'], color=INK, lw=1.6, ls=(0, (3, 2)), zorder=5)
    if refit < 1:
        draw(data[key+'_before'], color=AMBER, lw=3, alpha=1-refit, zorder=4)
        if fade > 0:
            for end in data[key+'_ends']:
                draw(end, color=VIOLET, lw=1.6, alpha=.9*fade, zorder=3)
    if refit > 0:
        draw(data[key+'_after'], color=AMBER, lw=3, alpha=refit, zorder=4)
    shown = len(pairs) if placed > 0 else len(pairs)-1
    for k, pair in enumerate(pairs[:shown], 1):
        new = k == len(pairs) and not final
        size, alpha = (1.2-.2*wave if new else .8), (placed if new else 1)
        spots = RING*np.exp(1j*np.deg2rad(pair))
        same = middle(pair)[1] < .5
        ring.plot(spots[0].real, spots[0].imag, 'o', ms=(15 if same else 11)*size, color=ORANGE, mec=INK if new else SURFACE, mew=1.5, alpha=alpha, zorder=8)
        ring.plot(spots[1].real, spots[1].imag, 's', ms=(6.5 if same else 10)*size, color=GREEN, mec=SURFACE if same or not new else INK, mew=1.2, alpha=alpha, zorder=9)
        where, opening = middle(pair)
        for at in ([where] if opening < 60 else pair):
            z = 24.8*np.exp(1j*np.deg2rad(at))
            ring.text(z.real, z.imag, str(k), fontsize=px(19), ha='center', va='center', color=INK, fontweight='bold' if new else 'normal', alpha=alpha, zorder=10)
    if 0 < wave < 1:
        a, b = RING*np.exp(1j*np.deg2rad(pairs[-1]))
        aim = ZOOM*data[key+'_before'].mean()
        out, back = min(1, 2*wave), max(0, 2*wave-1)
        ring.plot([a.real, (a+out*(aim-a)).real], [a.imag, (a+out*(aim-a)).imag], color=ORANGE, lw=3, alpha=.9 if back == 0 else .4, zorder=7)
        if back:
            ring.plot([aim.real, (aim+back*(b-aim)).real], [aim.imag, (aim+back*(b-aim)).imag], color=GREEN, lw=3, zorder=7)

    if not final and scored > 0:
        fit, *ends = step['contrast']
        say(left+212, 490, f"contrast {fit:.2f}, nearby shapes {min(ends):.2f} and {max(ends):.2f}", 15.5, color=MUTED, ha='center', alpha=1-refit)

    say(left+28, 108, 'Area error', 18, color=MUTED)
    errors = [film.steps[arm, 4]['error'][0]]+[film.steps[arm, k]['error'][1] for k in COUNTS]
    known = n-3+(refit >= .5)
    for k, error in enumerate(errors):
        last = k == known-1
        say(left+150+104*k, 108, f'{k+3} pairs', 17, color=INK if last else MUTED)
        if k < known:
            say(left+150+104*k, 72, f'{error:.1f}%', 25 if last else 21, color=INK if last else MUTED, fontweight='bold' if last else 'normal')
    if placed > 0 and not final:
        say(left+590, 108, f'Pair {n}', 18, color=MUTED, alpha=placed)
        say(left+590, 72, words(pairs[-1]), 23, fontweight='bold', alpha=placed)

    chart = place(left+470, 530, 288, 288)                               # every pair: one sensor across, the other up
    chart.set_facecolor(SURFACE), chart.set_aspect('equal')
    for side in ('top', 'right'):
        chart.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        chart.spines[side].set_color(SPINE)
    chart.set_xlim(-8, 366), chart.set_ylim(-8, 366)
    ticks = (0, 90, 180, 270, 360)
    chart.set_xticks(ticks), chart.set_yticks(ticks)
    chart.set_xticklabels([f'{v}°' for v in ticks]), chart.set_yticklabels([f'{v}°' for v in ticks])
    chart.tick_params(colors=MUTED, labelsize=px(15.5), length=3, color=SPINE, pad=3)
    say(left+470, 852, 'Score of every pair', 18, fontweight='bold')
    say(left+470, 831, 'one sensor across, the other up', 15.5, color=MUTED)
    if fade > 0 and arm == 'free':
        turn = np.append(np.arange(len(ANGLE)), 0)                       # 360 degrees is 0 degrees again
        chart.imshow(data[key+'_dense'][np.ix_(turn, turn)], extent=(-2, 362, -2, 362), origin='lower', cmap=ramp, vmin=low, vmax=top, alpha=fade, zorder=1, interpolation='bilinear')
    elif fade > 0:
        a, b = data['grid_pairs'].T
        chart.scatter(np.r_[a, b], np.r_[b, a], c=np.tile(data[key+'_grid'], 2), cmap=ramp, vmin=low, vmax=top, s=15, lw=0, alpha=fade, zorder=1)
    chart.plot([0, 360], [0, 360], color='white', lw=3.4, alpha=.8, zorder=2)
    chart.plot([0, 360], [0, 360], color=SAME, lw=1.7, zorder=2)         # both sensors at the same angle
    both = lambda pair: [pair] if middle(pair)[1] < 40 else [pair, pair[::-1]]
    for k, pair in enumerate(pairs, 1):                                  # measured pairs stay; the new one joins them once it is fitted
        for a, b in both(pair):
            chart.plot(a, b, 'o', ms=7, color=SURFACE, mec=INK, mew=1.2, alpha=refit if k == len(pairs) and not final else 1, zorder=3, clip_on=False)
    if placed > 0 and not final:
        for a, b in both(pairs[-1]):
            for colour, wide in ((INK, 5), ('white', 2.2)):
                chart.plot(a, b, 'o', ms=15, color='none', mec=colour, mew=wide, alpha=placed*(1-refit), zorder=4, clip_on=False)


def draw(job):
    os.environ['OMP_NUM_THREADS'] = '1'
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    shape, frames, path, work, still = job
    film, last, picture = Film(shape, work), None, None
    figure = plt.figure(figsize=(WIDE/100, HIGH/100), dpi=DPI, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{WIDE*DPI//100}x{HIGH*DPI//100}', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for k in frames:
        state = film.moment(k/FPS)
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
        jobs = [(s, [round(t*FPS) for t in stills], work, work, True) for s in shapes]
    else:
        parts = np.array_split(np.arange(round(LENGTH*FPS)), max(1, 2*workers//len(shapes)))
        jobs = [(s, part.tolist(), work/f'{s}_{k:02d}.mp4', work, False) for s in shapes for k, part in enumerate(parts)]
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(draw, jobs))
    if stills:
        return
    out.mkdir(parents=True, exist_ok=True)
    joins = []
    for s in shapes:                                                     # join the parts and compress once more, all shapes at a time
        listing = work/f'{s}.txt'
        listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p, job in zip(done, jobs) if job[0] == s))
        joins.append(subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c:v', 'libx264', '-crf', '26',
                                       '-preset', 'slow', '-tune', 'animation', '-g', '240', '-threads', '3', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                                       str(out/f'grid_and_free_{s}.mp4')]))
    if any(join.wait() for join in joins):
        raise RuntimeError('ffmpeg failed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', choices=('prepare', 'render', 'page'))
    parser.add_argument('--work', type=Path, required=True, help='a folder for the scores, the parts and the stills')
    parser.add_argument('--run', type=Path, default=RUN)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--shapes', nargs='+', choices=SHAPES, default=SHAPES)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--workers', type=int, default=12)
    args = parser.parse_args()
    if args.what == 'prepare':
        prepare(args.run, args.work)
    elif args.what == 'page':
        page(args.run, args.work, args.out or args.work)
    else:
        render(args.work, args.out or args.work, args.shapes, args.stills, args.workers)
