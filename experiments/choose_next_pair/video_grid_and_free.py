"""Videos of the placement rule on the 10 degree grid and with free angles, side by side, from the saved six-shape run.

``prepare`` reads results/active_sensing/2026-12-28_checked_ring_pairs/steps.jsonl, scores every pair again on the saved
fits and stops if a recorded pick does not get its recorded score. It also scores each arm's saved answer on the other
arm's saved readings. ``render`` draws the videos. No new reading and no new fit is made. The scores need the code of the
run (commit b48f0036e): later limits on the contrast change the nearby shapes and the check then fails.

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
RUN = Path('results/active_sensing/2026-12-28_checked_ring_pairs/steps.jsonl')
FOUR = Path('results/active_sensing/2026-12-28_free_ring_angles/steps.jsonl')
DRAW, COUNTS, ARMS = 2, (4, 5, 6), ('grid', 'free')
ANGLE = np.arange(0, 360, 4)                                   # the map: the angle of one sensor against the angle of the other
FPS, INTRO, SCORE, PICK, SEND, REFIT, END = 24, 4.5, 3.0, 2.2, 1.4, 2.4, 3.5
STEP = SCORE+PICK+SEND+REFIT
LENGTH = INTRO+len(COUNTS)*STEP+END
SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE, GREEN, AMBER, VIOLET, SAME = '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#8a5cd1', '#d6246e'
ZOOM, RING, REACH = 2.2, 30., 47.


def middle(pair):
    """(direction of the middle, opening) of a pair in degrees, opening 0 to 180."""
    a, b = pair
    d = (b-a) % 360
    return ((a+d/2) % 360, d) if d <= 180 else ((b+(360-d)/2) % 360, 360-d)


# --- data -------------------------------------------------------------------------------------------------------------
def prepare_shape(job):
    shape, run = job
    import torch
    torch.set_num_threads(2)
    from experiments.benchmark import scenes
    from experiments.quantify_shape_uncertainty import family as F
    from . import checked_fit as K, continuous as C, rules as R, scene as S, table as T

    rows = [json.loads(line) for line in Path(run).read_text().splitlines()]
    index = {(r['repeat'], r['policy'], r['n']): r for r in rows if r['shape'] == shape}
    model, arrays, steps, answers = K.model(S.NUMBERS), {}, [], []
    one, two = np.triu_indices(len(ANGLE))                                # swapping the sensors changes nothing: half the map is enough
    dense = np.column_stack((ANGLE[one], ANGLE[two])).astype(float)
    site = np.arange(0, 360, 2.)

    def curve(q):
        return 100*S.state(np.asarray(q)).points(256)

    def doubt(q, A):
        cov = np.linalg.inv(A.T@A+np.diag(1/R.PRIOR**2))
        moves = F.normal_moves(q, S.FAMILY)[0]
        return [float(1e3*np.sqrt(np.einsum('sp,pq,sq->s', moves, cov[:-1, :-1], moves).mean())), float(100*np.sqrt(cov[-1, -1]))]

    def misfit(q, row):
        y = np.array(row['real'])+1j*np.array(row['imag'])
        return float(np.sum(np.abs((K.fields(np.array(q), S.AnglePairs(row['pairs']))[0]-y)/T.ETA)**2))

    arrays['truth'] = 100*S.LENGTH*np.exp(1j*np.outer(2*np.pi*np.arange(256)/256, np.arange(-(b := (len(
        z := scenes.truth_fixture(shape).coefficients)-1)//2), b+1)))@z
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
                steps.append(dict(shape=shape, repeat=repeat, arm=arm, n=n, pair=pick['pair'], score=pick['gain'], off=abs(again-pick['gain']),
                                  doubt=[doubt(q, gain.past[0]), doubt(q, np.vstack((gain.past[0], extra)))],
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
                before = after
    arrays['grid_pairs'] = C.GRID
    return shape, arrays, steps, answers


def prepare(run, work):
    work.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(SHAPES)) as pool:
        done = list(pool.map(prepare_shape, [(s, str(run)) for s in SHAPES]))
    for shape, arrays, *_ in done:
        np.savez_compressed(work/f'{shape}.npz', **arrays)
    steps, answers = [x for d in done for x in d[2]], [x for d in done for x in d[3]]
    (work/'steps.json').write_text(json.dumps(dict(steps=steps, answers=answers)))
    print(len(steps), 'picks scored again; largest difference', max(s['off'] for s in steps))


def page(run, work, out):
    """The numbers behind the page, ``data.js``: the steps of the filmed draw, and both saved runs of grid against free."""
    first = [json.loads(line) for line in FOUR.read_text().splitlines()]
    second = [json.loads(line) for line in run.read_text().splitlines()]
    runs = [({(r['shape'], r['repeat'], r['arm'], r['n']): r for r in first}, SHAPES[:4], (0, 1), 'grid', 'free'),
            ({(r['shape'], r['repeat'], r['policy'], r['n']): r for r in second}, SHAPES, (2, 3), 'old_grid', 'old_free')]
    saved = json.loads((work/'steps.json').read_text())
    film = {s: {n: {} for n in COUNTS} for s in SHAPES}
    for t in saved['steps']:
        if t['repeat'] != DRAW:
            continue
        data, key = np.load(work/f"{t['shape']}.npz"), f"{t['arm']}_{t['n']}"
        curve = data[key+'_near'] if t['arm'] == 'grid' else data[key+'_site'][::2]
        film[t['shape']][t['n']][t['arm']] = dict(
            pair=[round(v, 1) for v in t['pair']], score=round(t['score'], 2), doubt=[[round(v, 2) for v in w] for w in t['doubt']],
            err=[round(v, 1) for v in t['error']], ok=t['passes'], seen=round(t['seen'], 1),
            past=[round(middle(p)[0]) for p in data[key+'_pairs'][:-1].tolist() if middle(p)[1] <= 90], curve=[round(float(v), 2) for v in curve])
    means = [[[s]+[round(100*float(np.mean([index[s, i, p, n]['capped_area'] for i in draws for n in COUNTS])), 2) for p in (grid, free)] for s in shapes]
             for index, shapes, draws, grid, free in runs]
    four = [[k, s, d, round(index[s, i, free, 4]['pick']['gain']-index[s, i, grid, 4]['pick']['gain'], 3),
             round(100*(index[s, i, free, 4]['capped_area']-index[s, i, grid, 4]['capped_area']), 2)]
            for k, (index, shapes, draws, grid, free) in enumerate(runs, 1) for s in shapes for d, i in enumerate(draws, 1)]
    stuck = [[round(x['free_on_free']), round(x['grid_on_free'])] for x in saved['answers'] if x['shape'] == 'c_shape' and x['n'] == 4]
    out.mkdir(parents=True, exist_ok=True)
    (out/'data.js').write_text('const DATA='+json.dumps(dict(film=film, runs=means, four=four, stuck=stuck), separators=(',', ':'))+';\n')


# --- drawing ----------------------------------------------------------------------------------------------------------
def px(size):
    return .72*size                                                      # text size in pixels of the 1280 x 720 layout


class Film:
    def __init__(self, shape, work):
        self.shape, self.data = shape, dict(np.load(work/f'{shape}.npz'))
        steps = [s for s in json.loads((work/'steps.json').read_text())['steps'] if s['shape'] == shape and s['repeat'] == DRAW]
        self.steps = {(s['arm'], s['n']): s for s in steps}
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
    place = lambda x, y, w, h: figure.add_axes([x/1280, y/720, w/1280, h/720])
    say = lambda x, y, text, size, **k: figure.text(x/1280, y/720, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    picks = {a: film.steps[a, n]['pair'] for a in ARMS}
    if scored == 0:
        head, line = 'the shared start', 'Pairs 1 to 3 are fixed and the same on both sides, so both sides start from this fit.'
    elif final:
        head, line = 'after six pairs', 'Three fixed pairs, then three chosen by the rule. Every reading was kept.'
    else:
        head = f'choosing pair {n}'
        line = ('Score every pair of angles (map). Around the ring: the best score a sensor there can reach with any partner.' if placed == 0 else
                f"Take the highest score{', here a wide pair' if middle(picks['free'])[1] > 90 else ''}. Grid: {words(picks['grid'])}. Free: {words(picks['free'])}." if wave == 0 else
                'Measure there and keep every earlier reading.' if refit == 0 else
                f'Fit all {n} pairs together, again from the one starting circle.')
    say(28, 682, f'{NAMES[film.shape]}, {head}', 28, fontweight='bold')
    say(28, 652, line, 20, color=MUTED)
    for arm, left in zip(ARMS, (0, 640)):
        half(film, arm, left, state, ramp, place, say, plt)
    figure.add_artist(plt.Line2D([.5, .5], [.09, .87], color=SPINE, lw=1))
    key = place(28, 8, 1230, 30)
    key.axis('off'), key.set_xlim(0, 1230), key.set_ylim(0, 30)
    x = 0
    for text, wide, draw in (('fitted shape', 156, lambda x: key.plot([x, x+26], [15, 15], color=AMBER, lw=3.5)),
                             ('true shape', 144, lambda x: key.plot([x, x+26], [15, 15], color=INK, lw=1.8, ls=(0, (3, 2)))),
                             ('nearby shapes scored', 232, lambda x: key.plot([x, x+26], [15, 15], color=VIOLET, lw=1.8)),
                             ('transmitter', 146, lambda x: key.plot([x+13], [15], 'o', ms=10, color=ORANGE)),
                             ('receiver', 120, lambda x: key.plot([x+13], [15], 's', ms=9, color=GREEN)),
                             ('already measured', 192, lambda x: key.plot([x+13], [15], 'o', ms=8, color=SURFACE, mec=INK, mew=1.4)),
                             ('both at the same angle', 0, lambda x: key.plot([x, x+26], [15, 15], color=SAME, lw=2.4))):
        draw(x)
        key.text(x+34, 15, text, fontsize=px(16.5), color=MUTED, va='center')
        x += wide


def half(film, arm, left, state, ramp, place, say, plt):
    n, scored, placed, wave, refit, final = state
    data, key, step = film.data, f'{arm}_{n}', film.steps[arm, n]
    pairs, top, low = data[key+'_pairs'], film.top[n], film.low[n]
    shade = lambda v: ramp((v-low)/(top-low))
    fade = scored*(1-refit)                                              # the scores belong to the old fit
    say(left+28, 606, 'Grid' if arm == 'grid' else 'Free', 28, fontweight='bold')
    say(left+106, 606, 'sites every 10°' if arm == 'grid' else 'any two angles', 18, color=MUTED)

    ring = place(left+14, 232, 350, 350)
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
    say(left+189, 222, f'object drawn {ZOOM} times larger', 15, color=MUTED, ha='center')

    say(left+28, 166, 'Area error', 18, color=MUTED)
    errors = [film.steps[arm, 4]['error'][0]]+[film.steps[arm, k]['error'][1] for k in COUNTS]
    known = n-3+(refit >= .5)
    for k, error in enumerate(errors):
        last = k == known-1
        say(left+28+92*k, 134, f'{k+3} pairs', 17, color=INK if last else MUTED)
        if k < known:
            say(left+28+92*k, 100, f'{error:.1f}%', 25 if last else 21, color=INK if last else MUTED, fontweight='bold' if last else 'normal')
    if placed > 0 and not final:
        say(left+410, 166, f'Pair {n}', 18, color=MUTED, alpha=placed)
        say(left+410, 134, words(pairs[-1]), 21, fontweight='bold', alpha=placed)
        say(left+410, 102, f"score {step['score']:.2f}", 19, color=MUTED, alpha=placed)

    chart = place(left+392, 266, 222, 222)                               # every pair: one sensor across, the other up
    chart.set_facecolor(SURFACE), chart.set_aspect('equal')
    for side in ('top', 'right'):
        chart.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        chart.spines[side].set_color(SPINE)
    chart.set_xlim(-8, 366), chart.set_ylim(-8, 366)
    ticks = (0, 90, 180, 270, 360)
    chart.set_xticks(ticks), chart.set_yticks(ticks)
    chart.set_xticklabels([f'{v}°' if v % 180 == 0 else '' for v in ticks]), chart.set_yticklabels([f'{v}°' if v % 180 == 0 else '' for v in ticks])
    chart.tick_params(colors=MUTED, labelsize=px(15.5), length=3, color=SPINE, pad=3)
    say(left+380, 526, 'Score of every pair', 18, fontweight='bold')
    say(left+380, 505, 'one sensor across, the other up', 15.5, color=MUTED)
    if fade > 0 and arm == 'free':
        turn = np.append(np.arange(len(ANGLE)), 0)                       # 360 degrees is 0 degrees again
        chart.imshow(data[key+'_dense'][np.ix_(turn, turn)], extent=(-2, 362, -2, 362), origin='lower', cmap=ramp, vmin=low, vmax=top, alpha=fade, zorder=1, interpolation='bilinear')
    elif fade > 0:
        a, b = data['grid_pairs'].T
        chart.scatter(np.r_[a, b], np.r_[b, a], c=np.tile(data[key+'_grid'], 2), cmap=ramp, vmin=low, vmax=top, s=9, lw=0, alpha=fade, zorder=1)
    chart.plot([0, 360], [0, 360], color='white', lw=3.4, alpha=.8, zorder=2)
    chart.plot([0, 360], [0, 360], color=SAME, lw=1.7, zorder=2)         # both sensors at the same angle
    both = lambda pair: [pair] if middle(pair)[1] < 40 else [pair, pair[::-1]]
    for k, pair in enumerate(pairs, 1):                                  # measured pairs stay; the new one joins them once it is fitted
        for a, b in both(pair):
            chart.plot(a, b, 'o', ms=6, color=SURFACE, mec=INK, mew=1.2, alpha=refit if k == len(pairs) and not final else 1, zorder=3, clip_on=False)
    if placed > 0 and not final:
        for a, b in both(pairs[-1]):
            for colour, wide in ((INK, 5), ('white', 2.2)):
                chart.plot(a, b, 'o', ms=14, color='none', mec=colour, mew=wide, alpha=placed*(1-refit), zorder=4, clip_on=False)


def draw(job):
    os.environ['OMP_NUM_THREADS'] = '1'
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    shape, frames, path, work, still = job
    film, last, picture = Film(shape, work), None, None
    figure = plt.figure(figsize=(12.8, 7.2), dpi=150, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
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
