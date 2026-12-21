"""Video of activity 07 on one case's clean turning frames: a fit from scratch every frame beside a fit from the last answer.

Both panels run on one clock of work units, the runner's ledger, so at every instant both have done the same work.
Each panel shows its start outline, then the saved outline at each stage end, then the returned outline; no outline
is saved per step. The strip under each panel draws the area error of every accepted step from the step trace.
Frame 0 of the cold arm is the archived 19 November fit; the last answer is given the truth there (c_shape) or carries
that fit's endpoint (asymmetric). Reruns are the records results.md reports. An end card gives the per-frame summary.
Reads saved records only: no solver, no fit, no GPU. MP4 (H.264, 1920 x 1080) from raw frames, a GIF if small, and a
still of one frame's end (--still) for checking against results.md.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/07_test_tracking_a_turning_target_at_permittivity_4/animate_cold_and_tracking.py c_shape
    ... asymmetric             (second video)
    ... c_shape --still 3      (only the still of frame 3's end, figures/video_still_c_shape_frame3.png)
    ... c_shape --still card   (only the end card, figures/video_card_c_shape.png)
"""
import json
import subprocess
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from experiments.benchmark import campaign  # noqa: E402
from experiments.comparison.report_truth_band_starts import BLUE, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE  # noqa: E402

import plot_tracking as P  # noqa: E402  (this folder: activity 07's figure script)

HERE = Path(__file__).resolve().parent
RUN = campaign.ROOT/'results/bem/turning_target_c4/2026-12-20'
DATA = 'clean'
FPS = 25
RATE = 1500                                       # work units per second of video, both panels, every frame
HOLD = dict(start=.9, end=1.6, card=7.)           # seconds of video
WIDTH, HEIGHT, DPI = 13.333, 7.5, 144             # 1920 x 1080
AMBER = '#eda100'
ARMS = (('cold', 'From scratch', 'centred circle every frame', ORANGE),
        ('previous', 'From the last answer', 'its previous fit\'s outline and contrast', BLUE))
STOPS = dict(COMPLETED_SCHEDULE='completed its schedule', TRIAL_WALL_LIMIT='stopped at the 120 s wall',
             NUMERICAL_FAILURE='numerical failure')
TITLES = dict(
    c_shape='C-shape, contrast 4, clean: from the last answer every 5° and 15° step is recovered, from scratch none',
    asymmetric='Asymmetric, contrast 4, clean: both recover every frame to 40°; the last answer is within 5% sooner',
)
SUBTITLES = dict(
    c_shape='The last answer is given the true frame 0 and misses the 45° step (frame 5). The cold fits of frames 1 to 5 '
            'stopped at the 120 s wall on a shared GPU.',
    asymmetric='Frame 0 is fitted by the cold arm and carried. At the 45° step (frame 5) the last answer returns no usable '
               'outline; from scratch recovers it.',
)
CASE_NOTES = dict(
    c_shape='Cold arm: frame 0 is the archived 19 November fit (stage ends only, no step trace); frames 1 to 5 stopped at the '
            '120 s wall on a shared GPU and were kept, not rerun. Last answer: frame 5 is the rerun with the GPU alone.',
    asymmetric='Frame 0 is the archived 19 November cold fit; its outlines and trace are from the base check, the same fit run '
               'again (same stages, outcome and area error). Every fit of frames 1 to 5 had the GPU alone.',
)


def pct(value):
    return '–' if value is None else f'{100*value:.3g}%'


def units_text(value):
    return f'{value:,.0f}'


def fit(case, frame, arm, truth):
    """One arm's fit at one frame as the video draws it: start, stage-end outlines on the work clock, trace, end."""
    record = P.read(RUN/DATA/'sequence'/case/str(frame)/arm/'record.json')
    out = dict(record=record, kind='fit', start=None, stages=[], points=None, final=record.get('final_curve'),
               units=record.get('work_units') or 0, rerun=P.first_try(RUN, DATA, case, frame, arm) is not None,
               archived=bool(record.get('archive')))
    if record.get('frame0') == 'given':
        out.update(kind='given', start=truth, final=truth, units=0)
        return out
    if record.get('frame0') == 'fitted':
        out.update(kind='fitted', units=0)
        return out
    if record.get('stages_file'):
        stages_path = RUN/record['stages_file']
        out['start'] = P.read(stages_path.parent/'start.json')['start']['curve']
    elif record.get('trace'):
        stages_path = (RUN/record['trace']).parent/'stages.json'
        out['start'] = P.read(stages_path.parent/'start.json')['start']['curve']
    else:
        stages_path = None
        # The cold start is the same centred circle on every frame; frame 1's saved start is taken for frame 0.
        out['start'] = P.read(next((RUN/DATA/'sequence'/case/'1'/'cold').glob('attempt-*'))/'start.json')['start']['curve']
    if stages_path is not None:
        out['stages'] = [(s['work']['work_units'], s['curve']) for s in P.read(stages_path)['stages']]
    else:
        archive = P.read(campaign.ROOT/record['archive'])['stages']
        totals = np.cumsum([s['work_units'] for s in archive])
        out['stages'] = [(int(u), s['curve']) for u, s in zip(totals, archive)]
        out['points'] = [(0, record['start_area_error'])] + [(int(u), s['area_error']) for u, s in zip(totals, archive)]
        out['stage_ends_only'] = True
    if record.get('trace'):
        rows = P.read(RUN/record['trace'])['rows']
        out['points'] = [(r['work_units'], r['area_error']) for r in rows]
    out['first'] = next((u for u, e in out['points'] if e <= P.LINE), None) if record.get('trace') else None
    return out


def load(case):
    truths, _ = P.load(RUN, DATA, case)
    frames = []
    for f in range(len(P.ANGLES)):
        arms = {arm: fit(case, f, arm, truths[f]) for arm, *_ in ARMS}
        if arms['previous']['kind'] == 'fitted':
            arms['previous']['final'] = arms['cold']['final']
            arms['previous']['units_shown'] = arms['cold']['units']
        frames.append(arms)
    return truths, frames


def curve_at(arm, t):
    """The outline to draw at work units t: the start, the last stage end reached, or the returned outline."""
    if arm['kind'] != 'fit':
        return arm['start'], 'given' if arm['kind'] == 'given' else None
    if t >= arm['units']:
        return arm['final'], 'returned'
    done = [c for u, c in arm['stages'] if u <= t]
    return (done[-1], f'stage {len(done)} of {len(arm["stages"])} end') if done else (arm['start'], 'start')


def timeline(frames):
    items = []
    for f, arms in enumerate(frames):
        total = max(arms['cold']['units'], arms['previous']['units'])
        count = int(np.ceil(total/RATE*FPS))
        items += [(f, 0.)]*int(HOLD['start']*FPS)
        items += [(f, total*(k+1)/count) for k in range(count)]
        items += [(f, float(total))]*int(HOLD['end']*FPS)
    return items + [('card', None)]*int(HOLD['card']*FPS)


def build(case, truths, frames):
    fig = plt.figure(figsize=(WIDTH, HEIGHT), facecolor=SURFACE, dpi=DPI)

    def at(x_in, y_from_top):
        return x_in/WIDTH, 1-y_from_top/HEIGHT

    def text(x, y, s='', **kw):
        return fig.text(*at(x, y), s, **kw)

    shapes = [P.mm(t) for t in truths if t]
    for arms in frames:
        for a in arms.values():
            shapes += [P.mm(c) for c in [a['start'], a['final']] + [c for _, c in a['stages']] if c]
    every = np.concatenate(shapes)
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .52*max(np.ptp(every.real), np.ptp(every.imag))

    static = [text(.45, .36, TITLES[case], fontsize=14.5, fontweight='bold', color=INK, va='top'),
              text(.45, .78, SUBTITLES[case], fontsize=10.5, color=MUTED, va='top')]
    view = dict(fig=fig, static=static, header=text(.45, 1.28, fontsize=14, fontweight='bold', color=INK, va='top'),
                clock=text(12.88, 1.28, fontsize=12.5, fontweight='bold', color=INK, va='top', ha='right'),
                panels={})
    static.append(text(12.88, 1.56, f'shared clock: {RATE:,} work units per second of video', fontsize=8.5, color=MUTED,
                       va='top', ha='right'))
    for k, (arm, name, role, colour) in enumerate(ARMS):
        x0 = .45+k*6.5
        static += [text(x0, 1.98, name, fontsize=12.5, fontweight='bold', color=colour, va='baseline'),
                   text(x0+(1.95 if k == 0 else 2.55), 1.98, f'({role})', fontsize=9.5, color=MUTED, va='baseline')]
        ax = fig.add_axes([x0/WIDTH, 1-(2.15+2.8)/HEIGHT, 2.8/WIDTH, 2.8/HEIGHT])
        ax.set_facecolor(SURFACE), ax.set_xticks([]), ax.set_yticks([]), ax.set_aspect('equal')
        for side in ax.spines.values():
            side.set_color(SPINE)
        ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
        truth_line, = ax.plot([], [], color=INK, lw=1.1, ls=(0, (3.5, 2.2)), zorder=5)
        start_line, = ax.plot([], [], color=colour, lw=1., ls=(0, (1, 1.6)), alpha=.7, zorder=3)
        now_line, = ax.plot([], [], color=colour, lw=2.2, zorder=4)
        middle = ax.text(.5, .5, '', transform=ax.transAxes, ha='center', va='center', fontsize=10, fontweight='bold',
                         color=ORANGE, zorder=6, bbox=dict(fc=SURFACE, ec='none', alpha=.85, pad=3))
        shown = ax.text(.02, .98, '', transform=ax.transAxes, ha='left', va='top', fontsize=8, color=MUTED, zorder=6)
        ix = x0+3.0
        info = dict(start=text(ix, 2.3, fontsize=10, color=INK, va='top'),
                    now=text(ix, 2.65, fontsize=10, color=INK, va='top'),
                    first=text(ix, 3.0, fontsize=10, color=INK, va='top'),
                    reading=text(ix, 3.5, fontsize=13, fontweight='bold', color=INK, va='top'),
                    stop=text(ix, 3.92, fontsize=9.5, color=MUTED, va='top', linespacing=1.35),
                    flag=text(ix, 4.55, fontsize=9, color=ORANGE, va='top', fontweight='bold', linespacing=1.3))
        strip = fig.add_axes([(x0+.55)/WIDTH, 1-(5.25+1.05)/HEIGHT, 5.35/WIDTH, 1.05/HEIGHT])
        P.axes_style(strip)
        strip.set_yscale('log'), strip.set_ylim(P.FLOOR*.6, 4.), strip.minorticks_off()
        strip.set_yticks([1e-4, 1e-2, 1.]), strip.set_yticklabels(['≤0.01%', '1%', '100%'])
        strip.axhline(P.LINE, color=INK, lw=.9, ls=(0, (2, 2)))
        strip.text(1.005, P.LINE, '5%', transform=strip.get_yaxis_transform(), fontsize=8, color=INK, va='center')
        trace_line, = strip.plot([], [], color=colour, lw=1.6, marker='.', ms=3)
        first_mark, = strip.plot([], [], lw=0, marker='o', ms=7, mfc=SURFACE, mec=colour, mew=1.5, zorder=5)
        clock_line = strip.axvline(0, color=MUTED, lw=.8)
        strip_note = strip.text(.5, .5, '', transform=strip.transAxes, ha='center', va='center', fontsize=9, color=MUTED)
        strip.set_xlabel('work units into this frame\'s fit', fontsize=8.5, color=MUTED, labelpad=2)
        view['panels'][arm] = dict(ax=ax, truth=truth_line, start=start_line, now=now_line, middle=middle, shown=shown,
                                   info=info, strip=strip, trace=trace_line, first_mark=first_mark, clock=clock_line,
                                   strip_note=strip_note, colour=colour)
    notes = ['Outlines: the start, the saved state at each stage end (none is saved per step), then the returned outline. '
             'Strips: area error at every accepted step, from the step trace; hollow dot: first step within 5%.',
             f'Clock: work units, the runner\'s ledger, which GPU load does not change; both panels share it, at {RATE:,} per '
             'second of video. Seconds exclude setup and are not the clock.',
             CASE_NOTES[case],
             'Area error: missing plus extra area over true area, unaligned. Activity 07 records (results/bem/turning_target_c4/'
             '2026-12-20): modal_muller + slider, real data only, recovered contrast, contrast 4. No new fits.']
    for i, note in enumerate(notes):
        static.append(text(.45, 6.82+.16*i, note, fontsize=7.5, color=INK if i == 2 else MUTED, va='top'))
    return view


def ending(arm):
    """The reading and its colour once the arm's fit has ended."""
    record = arm['record']
    if arm['kind'] == 'given':
        return 'GIVEN · the true outline', MUTED
    if arm['kind'] == 'fitted':
        return f'FITTED · {pct(record["area_error"])}', MUTED
    word = 'missed' if record['reading'] == 'miss' else record['reading']
    if record.get('area_error') is None:
        return word.upper(), ORANGE
    return f'{word.upper()} · {pct(record["area_error"])}', GREEN if word in ('held', 'corrected') else ORANGE


def draw(view, case, truths, frames, item):
    f, t = item
    arms = frames[f]
    total = max(arms['cold']['units'], arms['previous']['units'])
    step = P.ANGLES[f]-P.ANGLES[f-1] if f else None
    view['header'].set_text(f'Frame {f} · pose {P.ANGLES[f]}°' + (f' · step +{step}° from frame {f-1}' if f else
                                                                  ' · the first frame'))
    view['clock'].set_text(f'work units into frame {f}: {units_text(t)}')
    truth = P.mm(truths[f])
    for name, panel in view['panels'].items():
        arm, record = arms[name], arms[name]['record']
        info = panel['info']
        panel['truth'].set_data(truth.real, truth.imag)
        start = P.mm(arm['start']) if arm['start'] else np.array([])
        panel['start'].set_data(start.real, start.imag)
        panel['start'].set_visible(arm['kind'] == 'fit' and t > 0)
        done = arm['kind'] == 'fitted' and t >= arm.get('units_shown', 0) or arm['kind'] != 'fitted' and t >= arm['units']
        if arm['kind'] == 'fitted':
            curve, label = (arm['final'], 'carried') if done else (None, None)
        else:
            curve, label = curve_at(arm, t)
        z = P.mm(curve) if curve else np.array([])
        panel['now'].set_data(z.real, z.imag)
        panel['now'].set_alpha(.35 if done and arm['kind'] == 'fit' and record.get('area_error') is None else 1.)
        panel['middle'].set_text('no usable state:\nthe returned outline\nfailed the validity check'
                                 if done and arm['kind'] == 'fit' and record.get('area_error') is None else '')
        unusable = done and arm['kind'] == 'fit' and record.get('area_error') is None
        panel['shown'].set_text('outline: none usable' if unusable else f'outline: {label}' if label else '')
        # Info column.
        if arm['kind'] == 'given':
            info['start'].set_text('Frame 0 is given the true outline.')
            info['now'].set_text('No fit.')
            info['first'].set_text('')
        elif arm['kind'] == 'fitted':
            info['start'].set_text('Frame 0 carries the cold fit\'s')
            info['now'].set_text('endpoint: the same fit as the left panel.')
            info['first'].set_text('')
        else:
            reached = [e for u, e in arm['points'] if u <= t]
            current = reached[-1] if reached and t > 0 else record['start_area_error']
            info['start'].set_text(f'start: {pct(record["start_area_error"])} area error')
            info['now'].set_text('end: no valid outline' if unusable else
                                 f'now: {pct(current)}' + (' (last stage end)' if arm.get('stage_ends_only') else ''))
            if arm.get('stage_ends_only'):
                info['first'].set_text('first within 5%: no step trace')
            elif arm['first'] is not None and t >= arm['first']:
                info['first'].set_text(f'first within 5%: {units_text(arm["first"])} units')
            else:
                info['first'].set_text('first within 5%: ' + ('never' if done else 'not yet'))
        if done:
            words, colour = ending(arm)
            info['reading'].set_text(words), info['reading'].set_color(colour)
            if arm['kind'] == 'fit':
                gpu = ('archived 19 November fit' if arm['archived'] else
                       'GPU shared' if record.get('gpu_shared') else 'GPU alone')
                info['stop'].set_text(f'{STOPS.get(record["outcome"], record["outcome"])}\n'
                                      f'after {units_text(record["work_units"])} work units · {gpu}')
            else:
                info['stop'].set_text('')
        else:
            info['reading'].set_text(''), info['stop'].set_text('')
        info['flag'].set_text('rerun with the GPU alone\n(results.md, Reruns)' if arm['rerun'] else '')
        # Strip.
        strip = panel['strip']
        strip.set_xlim(0, max(total, 1)*1.01)
        if arm['kind'] == 'fit':
            pts = [(u, max(e, P.FLOOR)) for u, e in arm['points'] if u <= t] if t > 0 else []
            panel['trace'].set_data([u for u, _ in pts], [e for _, e in pts])
            panel['trace'].set_linestyle('none' if arm.get('stage_ends_only') else '-')
            panel['trace'].set_marker('o' if arm.get('stage_ends_only') else '.')
            first = arm['first']
            panel['first_mark'].set_data(([first], [max(dict(arm['points'])[first], P.FLOOR)]) if first is not None and
                                         t >= first else ([], []))
            panel['strip_note'].set_text('archived fit: stage ends only, no step trace' if arm.get('stage_ends_only')
                                         else '')
            panel['strip_note'].set_position((.5, .3))
        else:
            panel['trace'].set_data([], []), panel['first_mark'].set_data([], [])
            panel['strip_note'].set_text('no fit: frame 0 is given' if arm['kind'] == 'given' else
                                         'the same fit as the left panel')
            panel['strip_note'].set_position((.5, .5))
        panel['clock'].set_xdata([t, t])


def card(view, case, frames):
    fig = view['fig']
    fig.clear()
    fig.set_facecolor(SURFACE)

    def text(x, y, s, **kw):
        return fig.text(x/WIDTH, 1-y/HEIGHT, s, **kw)

    text(.45, .36, f'{case.replace("_", "-").capitalize()}, contrast 4, clean: every frame, from the saved records',
         fontsize=15, fontweight='bold', color=INK, va='top')
    text(.45, .8, 'Each arm: area error of its start → of its returned outline, the reading, the work units to its first '
         'step within 5% (from the step trace), and how it stopped.', fontsize=10.5, color=MUTED, va='top')
    blocks, offsets = ((2.35, 'cold'), (7.75, 'previous')), (0, 1.7, 3.1, 4.15)
    for x, head in ((.45, 'Frame'), (1.2, 'Pose'), (1.75, 'Step'), (2.35, 'From scratch'), (7.75, 'From the last answer')):
        colour = ORANGE if head == 'From scratch' else BLUE if head.startswith('From the') else INK
        text(x, 1.45, head, fontsize=11, fontweight='bold', color=colour, va='top')
    for x0, _ in blocks:
        for dx, head in zip(offsets, ('start → end', 'reading', 'first within 5%', 'stop')):
            text(x0+dx, 1.8, head, fontsize=9, color=MUTED, va='top')
    for f, arms in enumerate(frames):
        y = 2.2+.52*f
        fig.patches.append(FancyBboxPatch(((.35)/WIDTH, 1-(y+.4)/HEIGHT), 12.65/WIDTH, .48/HEIGHT,
                                          boxstyle='round,pad=0,rounding_size=0.01', fc='#f1f0ec' if f % 2 else SURFACE,
                                          ec='none', transform=fig.transFigure))
        text(.45, y, str(f), fontsize=10.5, color=INK, va='top')
        text(1.2, y, f'{P.ANGLES[f]}°', fontsize=10.5, color=INK, va='top')
        text(1.75, y, f'+{P.ANGLES[f]-P.ANGLES[f-1]}°' if f else '—', fontsize=10.5, color=INK, va='top')
        for x0, name in blocks:
            arm, record = arms[name], arms[name]['record']
            if arm['kind'] == 'given':
                cells = ['given (the truth)', '', '', 'no fit']
            elif arm['kind'] == 'fitted':
                cells = [f'fitted · {pct(record["area_error"])}', '', '', 'the cold fit,\ncarried']
            else:
                word = 'missed' if record['reading'] == 'miss' else record['reading']
                first = ('no trace' if arm.get('stage_ends_only') else
                         f'{units_text(arm["first"])} units' if arm['first'] is not None else 'never')
                stop = {'COMPLETED_SCHEDULE': 'schedule done', 'TRIAL_WALL_LIMIT': '120 s wall',
                        'NUMERICAL_FAILURE': 'numerical failure'}.get(record['outcome'], record['outcome'])
                marks = [m for m, on in (('rerun, GPU alone', arm['rerun']), ('GPU shared', record.get('gpu_shared')),
                                         ('archived', arm['archived'])) if on]
                cells = [f'{pct(record["start_area_error"])} → {pct(record.get("area_error"))}', word, first,
                         stop + ('\n' + ', '.join(marks) if marks else '')]
            for k, (dx, cell) in enumerate(zip(offsets, cells)):
                colour = (GREEN if cell in ('held', 'corrected') else ORANGE) if k == 1 else INK
                text(x0+dx, y, cell, fontsize=10 if k < 3 else 8.6, color=colour, va='top',
                     fontweight='bold' if k == 1 else 'normal', linespacing=1.2)
    notes = ['Work units are the clock: the runner\'s ledger, which GPU load does not change. Seconds exclude the setup '
             'before each fit (0.4 to 3.2 s), and results.md gives them only for fits that had the GPU alone.',
             'Readings by area error (missing plus extra area over true area, unaligned): held, start and end within 5%; '
             'corrected, start above 5% and end within 5%; missed, end above 5%; no usable state, no valid outline returned.',
             CASE_NOTES[case],
             'One case, one turn sequence, clean data. Source: activity 07 results.md (reviewed with fixes) and its records. '
             'No new fits.']
    y = 5.5
    for i, note in enumerate(notes):
        for line in textwrap.wrap(note, 178):
            text(.45, y, line, fontsize=8.6, color=INK if i == 2 else MUTED, va='top')
            y += .19
        y += .08


def encode(fig, path, items, render):
    fig.canvas.draw()
    width, height = fig.canvas.get_width_height()
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{width}x{height}', '-r', str(FPS), '-i', '-', '-an', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2:color=0xfcfcfb',
               '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-threads', '2', '-movflags', '+faststart', str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        last = pixels = None
        for item in items:
            if item != last:
                render(item)
                fig.canvas.draw()
                pixels = np.ascontiguousarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3]).tobytes()
                last = item
            process.stdin.write(pixels)
        process.stdin.close()
        stderr = process.stderr.read().decode()
        if process.wait():
            raise RuntimeError(f'ffmpeg failed: {stderr}')
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                                'stream=nb_frames,width,height', '-of', 'json', str(path)], text=True))
    assert int(probe['streams'][0]['nb_frames']) == len(items)
    return probe['streams'][0]


def main(case, still=None):
    truths, frames = load(case)
    out = HERE/'figures'
    view = build(case, truths, frames)
    if still == 'card':
        card(view, case, frames)
        path = out/f'video_card_{case}.png'
        view['fig'].savefig(path, dpi=DPI, facecolor=SURFACE)
        print(path)
        return
    if still is not None:
        total = max(frames[still]['cold']['units'], frames[still]['previous']['units'])
        draw(view, case, truths, frames, (still, float(total)))
        path = out/f'video_still_{case}_frame{still}.png'
        view['fig'].savefig(path, dpi=DPI, facecolor=SURFACE)
        print(path)
        return

    def render(item):
        if item[0] == 'card':
            card(view, case, frames)
        else:
            draw(view, case, truths, frames, item)

    items = timeline(frames)
    video = out/f'video_cold_and_tracking_{case}.mp4'
    stream = encode(view['fig'], video, items, render)
    print(video, f'{stream["width"]}x{stream["height"]}, {len(items)} frames at {FPS} fps ({len(items)/FPS:.1f} s)')
    gif = video.with_suffix('.gif')
    palette = (f'fps=10,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];'
               '[b][p]paletteuse=dither=bayer')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(video), '-vf', palette, '-loop', '0', str(gif)], check=True)
    size = gif.stat().st_size/2**20
    if size > 6:
        gif.unlink()
        print(f'   GIF {size:.1f} MiB: too large, removed')
    else:
        print(gif, f'{size:.1f} MiB')
    for f, arms in enumerate(frames):
        cells = []
        for name in ('cold', 'previous'):
            r = arms[name]['record']
            cells.append(f'{name} {arms[name]["kind"]} {pct(r.get("start_area_error"))}->{pct(r.get("area_error"))} '
                         f'{r.get("reading")} first={arms[name].get("first")} units={arms[name]["units"]} '
                         f'{r.get("outcome")}{" rerun" if arms[name]["rerun"] else ""}')
        print(f'   frame {f}: ' + ' | '.join(cells))


if __name__ == '__main__':
    args = sys.argv[1:]
    still = args[args.index('--still')+1] if '--still' in args else None
    main(args[0], None if still is None else still if still == 'card' else int(still))
