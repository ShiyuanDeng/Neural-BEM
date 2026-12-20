"""Animation of the asymmetric tracking sequence of activity 03 Part B, from the saved records.

Fits are shown only at their saved frames, never interpolated. Between frames only the truth turns, by the
same rigid turn about its centroid that made the frames; the previous-fit panel holds its last answer, which is
the next frame's start, and the cold panel shows its centred circle start. MP4 at 12 fps from raw frames, and a
GIF made from it. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/03_test_tracking_a_turning_target_from_a_known_first_frame/animate_tracking.py
"""
import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from bem_inverse.continuation.geometry import values  # noqa: E402
from bem_inverse.io import curve_from  # noqa: E402
from experiments.benchmark import campaign  # noqa: E402
from experiments.benchmark import scenes as S  # noqa: E402
from experiments.comparison import check_truth_band_starts as T  # noqa: E402
from experiments.comparison.report_truth_band_starts import BLUE, INK, MUTED, ORANGE, SPINE, SURFACE  # noqa: E402
from experiments.comparison.track_turning_target import ANGLES, moved, pivot_of  # noqa: E402

HERE = Path(__file__).resolve().parent
RUN = campaign.ROOT/'results/bem/turning_target/2026-12-20'
CASE = 'asymmetric'
OUTPUT = HERE/'figures/tracking_asymmetric'
FPS = 12
AMBER, GREEN = '#eda100', '#1baf7a'
LINE, FLOOR = .05, 1e-4
SECONDS = dict(start=2.5, show=1.6, start_shown=.8, final=4.)


def mm(curve_or_record, count=1024):
    curve = curve_from(curve_or_record) if isinstance(curve_or_record, dict) else curve_or_record
    z = 1e3*campaign.S.LENGTH*values(curve.coefficients, count)
    return np.r_[z, z[:1]]


def percent(value):
    return f'{100*value:.0f}%' if value >= .995 else (f'{100*value:.1f}%' if value >= .0005 else f'{100*value:.2f}%')


def load():
    source = T.truth_curve(CASE)
    pivot = pivot_of(source)
    rows = [{arm: json.loads((RUN/'sequence'/CASE/str(f)/arm/'record.json').read_text()) for arm in ('previous', 'cold')}
            for f in range(len(ANGLES))]
    # The turned truth must be the frame truth the run wrote, so the turning between frames is the same rule.
    for f in range(1, len(ANGLES)):
        saved = curve_from(json.loads((RUN/'frames'/CASE/str(f)/'truth.json').read_text())).coefficients
        assert np.max(np.abs(moved(source, pivot, ANGLES[f]).coefficients-saved)) < 1e-12, f
    return source, pivot, rows


def timeline():
    """(frame, phase, angle): 'show' a saved frame, or 'turn' the truth towards it with the last answer held."""
    items = [(0, 'show', ANGLES[0])]*int(SECONDS['start']*FPS)
    for f in range(1, len(ANGLES)):
        step = ANGLES[f]-ANGLES[f-1]
        count = int(FPS*(.4+.035*step))
        items += [(f, 'turn', ANGLES[f-1]+step*(k+1)/count) for k in range(count)]
        items += [(f, 'start', ANGLES[f])]*int(SECONDS['start_shown']*FPS)
        items += [(f, 'show', ANGLES[f])]*int(SECONDS['final' if f == len(ANGLES)-1 else 'show']*FPS)
    return items


def encode(fig, path, frames, draw):
    fig.canvas.draw()
    width, height = fig.canvas.get_width_height()
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{width}x{height}', '-r', str(FPS), '-i', '-', '-an', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2:color=0xfcfcfb',
               '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-threads', '2', '-movflags', '+faststart', str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        last = pixels = None
        for frame in frames:
            if frame != last:
                draw(frame)
                fig.canvas.draw()
                pixels = np.ascontiguousarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3]).tobytes()
                last = frame
            process.stdin.write(pixels)
        process.stdin.close()
        stderr = process.stderr.read().decode()
        if process.wait():
            raise RuntimeError(f'ffmpeg failed: {stderr}')
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                                'stream=nb_frames', '-of', 'json', str(path)], text=True))
    assert int(probe['streams'][0]['nb_frames']) == len(frames)


def gif_from(video, path, width=1280):
    palette = f'fps={FPS},scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(video), '-vf', palette, '-loop', '0', str(path)], check=True)


def main():
    source, pivot, rows = load()
    frames = len(ANGLES)
    circle = mm(rows[1]['cold']['start']['curve']) if rows[1]['cold'].get('start') else mm(S.start_fixture())
    shapes = [mm(source), circle] + [mm(r[a]['final_curve']) for r in rows for a in r if r[a].get('final_curve')]
    every = np.concatenate(shapes)
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .53*max(np.ptp(every.real), np.ptp(every.imag))

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), dpi=144, facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), 'Asymmetric, turning: the last fit follows each step up to 15°; the cold fit misses every frame',
             fontsize=17, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, .82), 'Clean data at contrast 13.3. Frame 0 is given; each later frame is fitted from the previous answer '
             '(left) or from the centred circle (right).', fontsize=10.5, color=MUTED, va='top')
    tag_w = 3.05
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.45), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none', transform=fig.transFigure))
    fig.text(*at(width-.45-tag_w/2, 1.29), 'REVIEWED · fixes being applied', fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    size = 4.25
    panels = []
    for k, (x0, name, sub, colour) in enumerate(((.55, 'Previous fit', 'starts from its last answer', BLUE),
                                                (5.15, 'Cold fit', 'starts from the centred circle, every frame', ORANGE))):
        fig.text(*at(x0, 1.53), name, fontsize=13, fontweight='bold', color=colour, va='baseline')
        fig.text(*at(x0, 1.74), sub, fontsize=9.5, color=MUTED, va='baseline')
        ax = fig.add_axes([x0/width, 1-(1.88+size)/height, size/width, size/height])
        ax.set_facecolor(SURFACE)
        ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
        ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([])
        for side in ax.spines.values():
            side.set_color(SPINE)
        truth, = ax.plot([], [], color=INK, lw=1.4, ls=(0, (4, 2.5)), zorder=5)
        fit, = ax.plot([], [], color=colour, lw=2.4, zorder=4)
        held, = ax.plot([], [], color=colour, lw=1.4, alpha=.55, ls=(0, (1.5, 1.5)), zorder=3)
        note = ax.text(.5, .5, '', transform=ax.transAxes, ha='center', va='center', fontsize=12, fontweight='bold',
                       color=ORANGE, zorder=7, bbox=dict(fc=SURFACE, ec='none', pad=2., alpha=.85))
        readout = fig.text(*at(x0, 1.88+size+.3), '', fontsize=11.5, color=INK, va='baseline')
        detail = fig.text(*at(x0, 1.88+size+.55), '', fontsize=9.5, color=MUTED, va='baseline')
        panels.append(dict(truth=truth, fit=fit, held=held, note=note, readout=readout, detail=detail))

    # Right: the frame and angle, and the area error per frame as frames resolve.
    gx, gw = 10.35, 2.5
    frame_text = fig.text(*at(gx-.35, 1.98), '', fontsize=15, fontweight='bold', color=INK, va='baseline')
    step_text = fig.text(*at(gx-.35, 2.24), '', fontsize=10, color=MUTED, va='baseline')
    ax = fig.add_axes([gx/width, 1-5.6/height, gw/width, 2.85/height])
    ax.set_facecolor(SURFACE)
    fig.text(*at(gx-.35, 2.6), 'Area error per frame', fontsize=10.5, fontweight='bold', color=INK, va='baseline')
    ax.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
    ax.text(-.35, LINE*1.25, '5%', fontsize=8.5, color=INK, va='bottom')
    ax.set_yscale('log'), ax.set_ylim(FLOOR*.6, 16.)
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.]), ax.set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
    ax.set_xlim(-.4, frames-.6), ax.set_xticks(range(frames)), ax.set_xticklabels([f'{a}°' for a in ANGLES])
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(SPINE)
    traces = {arm: ax.plot([], [], color=c, lw=1.8, marker='o', ms=5, zorder=3)[0] for arm, c in (('previous', BLUE), ('cold', ORANGE))}
    given = ax.plot([0], [FLOOR], marker='o', ms=8, mfc=SURFACE, mec=BLUE, mew=1.6, zorder=4)[0]
    missing = ax.plot([], [], marker='x', ms=9, mew=2, color=BLUE, lw=0, zorder=4, clip_on=False)[0]
    missing_text = ax.text(frames-1-.15, 9., '', ha='right', va='center', fontsize=8, color=BLUE)
    for text, colour, y in (('previous fit', BLUE, 6.55), ('cold fit', ORANGE, 6.8)):
        fig.add_artist(plt.Line2D([(gx-.3)/width, (gx+.05)/width], [1-(y-.05)/height]*2, color=colour, lw=2, transform=fig.transFigure))
        fig.text(*at(gx+.15, y), text, fontsize=9, color=INK, va='baseline')
    fig.text(*at(gx-.3, 6.3), '- - -  truth, turned', fontsize=9, color=INK, va='baseline')

    fig.text(*at(.45, 7.12), 'Fits are shown only at their saved frames; between frames only the truth is turned (the same rigid turn '
             'that made the frames), with the last answer held as the next start. Playback speed is not solve time.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.29), 'Drawn from activity 03 Part B records (20 December 2026); no new fits. One case, one turn sequence, '
             'clean noiseless data; the known-turn control (0.00% at every frame) is on the slide, not here.',
             fontsize=8, color=MUTED, va='top')

    def ends(arm, upto):
        xs = [f for f in range(upto+1) if rows[f][arm].get('area_error') is not None]
        return xs, [max(rows[f][arm]['area_error'], FLOOR) for f in xs]

    def draw(item):
        f, phase, angle = item
        truth = mm(moved(source, pivot, angle))
        resolved = f if phase == 'show' else f-1
        frame_text.set_text(f'frame {f} · {angle:.0f}°' if phase != 'turn' else f'turning to frame {f}')
        step_text.set_text('' if f == 0 else f'step +{ANGLES[f]-ANGLES[f-1]}° from {ANGLES[f-1]}°')
        for k, arm in enumerate(('previous', 'cold')):
            p, record = panels[k], rows[f][arm]
            p['truth'].set_data(truth.real, truth.imag)
            p['note'].set_text('')
            p['fit'].set_data([], [])
            p['held'].set_data([], [])
            if phase == 'show' and record.get('final_curve'):
                z = mm(record['final_curve'])
                p['fit'].set_data(z.real, z.imag)
                if f == 0 and arm == 'previous':
                    p['readout'].set_text('frame 0: given (the truth)')
                    p['detail'].set_text('both tracking arms receive it')
                elif arm == 'previous':
                    p['readout'].set_text(f'start {percent(record["start_area_error"])} → fit {percent(record["area_error"])}')
                    p['detail'].set_text(f'{record["reading"]}; contrast {record["contrast"]:.2f}')
                else:
                    p['readout'].set_text(f'fit {percent(record["area_error"])} area error · miss')
                    p['detail'].set_text(f'contrast {record["contrast"]:.2f} (true 13.3)' + (' · the saved 19 November fit' if f == 0 else ''))
            elif phase == 'show':
                z = mm(record['start']['curve'])
                p['held'].set_data(z.real, z.imag)
                p['note'].set_text('no usable state')
                p['readout'].set_text(f'start {percent(record["start_area_error"])} → no usable state')
                p['detail'].set_text('the 45° step returned no usable state')
            elif arm == 'previous':
                z = mm(rows[f-1]['previous']['final_curve'])
                p['held'].set_data(z.real, z.imag)
                p['readout'].set_text('start: the last answer, not turned' if phase == 'turn' else
                                      f'start {percent(record["start_area_error"])} off')
                p['detail'].set_text('fitting frame {}…'.format(f) if phase == 'start' else '')
            else:
                p['held'].set_data(circle.real, circle.imag)
                p['readout'].set_text('start: the centred circle')
                p['detail'].set_text(f'start {percent(record["start_area_error"])} off' if phase == 'start' else '')
        for arm in ('previous', 'cold'):
            traces[arm].set_data(*ends(arm, resolved))
        gone = phase == 'show' and rows[f]['previous'].get('area_error') is None
        missing.set_data(([f], [9.]) if gone else ([], []))
        missing_text.set_text('no usable state' if gone else '')
        given.set_visible(True)

    items = timeline()
    video = OUTPUT.with_suffix('.mp4')
    encode(fig, video, items, draw)
    gif_from(video, OUTPUT.with_suffix('.gif'))
    draw(items[-1])
    fig.savefig(OUTPUT.with_name(OUTPUT.name+'_final.png'), dpi=144, facecolor=SURFACE)
    print(video, OUTPUT.with_suffix('.gif'))
    print(f'   {len(items)} video frames at {FPS} fps ({len(items)/FPS:.1f} s); saved frames shown: {frames}; '
          f'previous ends {[None if r["previous"].get("area_error") is None else round(100*r["previous"]["area_error"], 3) for r in rows]}')


if __name__ == '__main__':
    main()
