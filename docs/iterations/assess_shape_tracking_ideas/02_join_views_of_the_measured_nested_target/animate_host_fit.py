"""Animation of one eight-view host fit (rod_in_host, started from view 1), from its saved accepted states.

Every saved accepted state is shown once or held; nothing is interpolated and nothing is solved. The
published outlines and the rod-offset readout are for display only. The last frame must reproduce the
fit record's kept scene and misfits, or rendering stops. House style as in render_videos (12 fps,
start and final holds, ffmpeg from raw frames). Writes an MP4 and a GIF made from it.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/animate_host_fit.py
"""
import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon  # noqa: E402

from bem_inverse.continuation.geometry import values  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets import truth as T  # noqa: E402

HERE = Path(__file__).resolve().parent
RUN = J.ROOT/'results/multiple_interfaces/2026-12-20_join_measured_views'
FIT = RUN/'rod_in_host/rod_in_host_tx01'
OUTPUT = HERE/'figures/host_fit_eight_views'
SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, GREEN, ORANGE, AMBER = '#2a78d6', '#1baf7a', '#eb6834', '#eda100'
CMAP = LinearSegmentedColormap.from_list('permittivity', [SURFACE, '#9cc3ee', BLUE, '#123a6b'])   # as joined_views.png
FPS = 12
SECONDS = dict(start=2., warmup_real=4.5, full_real=4.5, final=5.)
STAGES = dict(warmup_real='Warm-up: view 1\'s row alone, one shape mode per wall',
              full_real='All eight rows at once, two shape modes per wall')
ROD = complex(*T.PUBLISHED['FoamDielInt'][-1][:2])


def walls(scene):
    """(wall id, millimetre points, permittivity inside) for each interface."""
    out = {}
    for interface in scene['interfaces']:
        c = np.array(interface['coefficients']['real'])+1j*np.array(interface['coefficients']['imag'])
        out[interface['id']] = (c, 1e3*values(c, 512), scene['materials'][scene['regions'][interface['inside']]])
    return out


def centre_and_radius(c):
    band = len(c)//2
    return c[band], abs(c[band+1])


def rms(residuals):
    return float(np.sqrt(np.mean(np.square(residuals))))


def timeline(states):
    frames = [0]*int(SECONDS['start']*FPS)
    for stage in ('warmup_real', 'full_real'):
        items = [i for i, s in enumerate(states) if s['stage'] == stage]
        count = max(int(SECONDS[stage]*FPS), len(items))
        frames += [items[round(k*(len(items)-1)/max(1, count-1))] for k in range(count)]
    frames += [len(states)-1]*int(SECONDS['final']*FPS)
    assert set(frames) == set(range(len(states)))
    return frames


def check_endpoint(states, record):
    """The last saved state is the scene the record kept, with the record's misfit on every row."""
    last, kept = states[-1], record['fit_scene']
    for a, b in zip(last['scene']['interfaces'], kept['interfaces']):
        assert a['id'] == b['id'] and np.allclose(a['coefficients']['real'], b['coefficients']['real'], atol=0, rtol=0)
        assert np.allclose(a['coefficients']['imag'], b['coefficients']['imag'], atol=0, rtol=0)
    assert last['scene']['materials'] == kept['materials']
    assert np.allclose(last['relative_residuals'], record['relative_misfit_by_view']['offered'], rtol=1e-12, atol=0)
    assert record['kept'] == 'endpoint' and record['offered_state']['index'] == len(states)-1


def encode(fig, path, frames, draw):
    fig.canvas.draw()
    width, height = fig.canvas.get_width_height()
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{width}x{height}', '-r', str(FPS), '-i', '-', '-an', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2:color=0xfcfcfb',
               '-c:v', 'libx264', '-crf', '22',
               '-pix_fmt', 'yuv420p', '-threads', '2', '-movflags', '+faststart', str(path)]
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
                                                'stream=width,height,nb_frames', '-of', 'json', str(path)], text=True))
    assert int(probe['streams'][0]['nb_frames']) == len(frames)


def gif_from(video, path, width=1280):
    palette = f'fps={FPS},scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(video), '-vf', palette, '-loop', '0', str(path)],
                   check=True)


def main():
    states = json.loads((FIT/'receipts/accepted.json').read_text())
    record = json.loads((FIT/'record.json').read_text())
    saved = next(row for row in json.loads((RUN/'summary.json').read_text())['arms']['rod_in_host'] if row['first'] == 1)
    check_endpoint(states, record)
    start_all = rms(record['relative_misfit_by_view']['start'])
    sources = [R.read_row(J.SAVED/'inputs'/f'{J.case(view)}.npz')['sources_m'][0] for view in range(1, J.VIEWS+1)]
    misfit = [rms(s['relative_residuals']) for s in states]
    warm_offsets, end_offsets = [], []
    for first in range(1, J.VIEWS+1):                 # every host fit: the rod offset after its warm-up and at its end
        steps = json.loads((RUN/f'rod_in_host/rod_in_host_tx{first:02d}/receipts/accepted.json').read_text())
        offset = [1e3*abs(centre_and_radius(walls(s['scene'])['body1-wall'][0])[0]-ROD) for s in steps]
        warm_offsets.append(offset[max(i for i, s in enumerate(steps) if s['stage'] == 'warmup_real')])
        end_offsets.append(offset[-1])

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), dpi=144, facecolor=SURFACE)

    def at(x, y_from_top):
        return x/width, 1-y_from_top/height

    fig.text(*at(.45, .36), 'With a host offered, view 1\'s row alone already moves the rod onto its place',
             fontsize=19, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, .84), 'FoamDielInt, measured, 5 GHz. The rod_in_host fit from view 1\'s saved body in a host disc: '
             'warm-up on view 1\'s row, then all eight rows.', fontsize=10.5, color=MUTED, va='top')
    tag_w = 2.3
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.19), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none',
                                      transform=fig.transFigure))
    fig.text(*at(width-.45-tag_w/2, 1.03), 'DIAGNOSTIC · host offered', fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    # The scene.
    size = 5.25
    ax = fig.add_axes([.45/width, 1-(1.55+size)/height, size/width, size/height])
    ax.set_facecolor(SURFACE), ax.set_xticks([]), ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color(SPINE)
    ax.set_xlim(-75, 75), ax.set_ylim(-75, 75), ax.set_aspect('equal')
    for cx, cy, radius, _ in T.PUBLISHED['FoamDielInt']:
        ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=INK, lw=1.3, ls=(0, (4, 2.5)), zorder=5))
    ax.plot(1e3*ROD.real, 1e3*ROD.imag, marker='+', ms=9, mew=1.4, color=INK, zorder=7)
    host_fill = ax.add_patch(Polygon(np.zeros((3, 2)), closed=True, ec='none', zorder=2))
    rod_fill = ax.add_patch(Polygon(np.zeros((3, 2)), closed=True, ec='none', zorder=3))
    host_line, = ax.plot([], [], color=GREEN, lw=2., zorder=6)
    rod_line, = ax.plot([], [], color=ORANGE, lw=2., zorder=6)
    rod_dot, = ax.plot([], [], marker='o', ms=5, mfc=ORANGE, mec=INK, mew=.6, lw=0, zorder=8)
    ticks = [ax.plot(*np.outer([74., 65.], s/np.linalg.norm(s)).T, lw=1.3, color=SPINE, solid_capstyle='butt', zorder=7)[0]
             for s in sources]
    fig.text(*at(.45, 1.33), 'The scene at each accepted step', fontsize=12.5, fontweight='bold', color=INK, va='baseline')
    fig.text(*at(.45, 1.5), 'Ticks: the eight transmitters; dark when their row is fitted.', fontsize=9, color=MUTED,
             va='baseline')

    # The misfit trace.
    tx = 6.55
    phase = fig.text(*at(tx, 1.62), '', fontsize=12.5, fontweight='bold', color=INK, va='baseline')
    trace = fig.add_axes([tx/width, 1-4.0/height, 6.33/width, 2.05/height])
    trace.set_facecolor(SURFACE)
    for side in ('top', 'right'):
        trace.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        trace.spines[side].set_color(SPINE)
    trace.tick_params(colors=MUTED, labelsize=8.5, color=SPINE)
    split = next(i for i, s in enumerate(states) if s['stage'] == 'full_real')
    trace.axvspan(-.5, split-.5, color='#eef3fb', zorder=0)
    trace.text(split/2-.5, .62, 'view 1\'s row', ha='center', fontsize=9, color=MUTED)
    trace.text((split+len(states))/2-.5, .62, 'all eight rows', ha='center', fontsize=9, color=MUTED)
    trace.plot(range(len(states)), misfit, color=MUTED, lw=1., zorder=2)
    trace.scatter([-1.6], [start_all], s=26, color=MUTED, zorder=3, clip_on=False)
    trace.annotate(f'start on all eight rows: {start_all:.2f}', (-1.6, start_all), (1.0, start_all), fontsize=8.5,
                   color=MUTED, va='center')
    trace.set_xlim(-2.2, len(states)-.5), trace.set_ylim(0, .68)
    trace.set_xlabel('accepted step', fontsize=9, color=MUTED)
    trace.set_ylabel('misfit on the rows fitted', fontsize=9, color=MUTED)
    marker, = trace.plot([], [], marker='o', ms=7, color=BLUE, zorder=4)
    done, = trace.plot([], [], color=BLUE, lw=2., zorder=3)

    # The readout.
    readout = [fig.text(*at(tx, 5.0+.27*k), '', fontsize=11, color=INK, va='baseline') for k in range(5)]
    fig.text(*at(tx, 4.74), 'Fitted scene', fontsize=12.5, fontweight='bold', color=INK, va='baseline')
    final_note = fig.text(*at(tx, 6.4), '', fontsize=10, fontweight='bold', color=INK, va='baseline')
    near, far = [d for d in warm_offsets if d <= 3.], [d for d in warm_offsets if d > 3.]
    ends = sorted({f'{d:.1f}' for d in end_offsets}, key=float)
    fig.text(*at(tx, 6.56), f'All eight host fits: the one-view warm-up put the rod within {max(near):.1f} mm in {len(near)},\n'
             f'and {min(far):.0f} to {max(far):.0f} mm off in {len(far)}. All eight end {" to ".join(ends[::max(1, len(ends)-1)])} '
             'mm off on eight rows.', fontsize=9.5, color=MUTED, va='top', linespacing=1.4)
    fig.text(*at(.45, 7.06), 'Saved accepted states only (34): no interpolation, no new solves; playback speed is not solve '
             'time. Dashed and +: the published rod and foam, for display and the offset readout only.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.26), 'Development rows, scored on 2 December. The host is offered by a fixed rule chosen after seeing '
             'the target\'s class: a diagnostic, not an advantage claim. Both stages stopped on their 16-move limit.',
             fontsize=8, color=MUTED, va='top')

    def draw(index):
        state = states[index]
        w = walls(state['scene'])
        host, rod = w['host-wall'], w['body1-wall']
        host_fill.set_xy(np.c_[host[1].real, host[1].imag]), host_fill.set_facecolor(CMAP((host[2]-1)/2.2))
        rod_fill.set_xy(np.c_[rod[1].real, rod[1].imag]), rod_fill.set_facecolor(CMAP((rod[2]-1)/2.2))
        host_line.set_data(np.r_[host[1].real, host[1].real[0]], np.r_[host[1].imag, host[1].imag[0]])
        rod_line.set_data(np.r_[rod[1].real, rod[1].real[0]], np.r_[rod[1].imag, rod[1].imag[0]])
        rod_centre, rod_radius = centre_and_radius(rod[0])
        host_centre, host_radius = centre_and_radius(host[0])
        rod_dot.set_data([1e3*rod_centre.real], [1e3*rod_centre.imag])
        fitted = range(1, J.VIEWS+1) if state['stage'] == 'full_real' else [1]
        for view, tick in enumerate(ticks, 1):
            tick.set_color(INK if view in fitted else SPINE), tick.set_linewidth(3. if view in fitted else 1.3)
        last = index == len(states)-1
        phase.set_text('End: the kept scene' if last and frames_left[0] == 0 else
                       ('Start' if index == 0 else STAGES[state['stage']]))
        marker.set_data([index], [misfit[index]])
        done.set_data(range(index+1), misfit[:index+1])
        lines = (f'misfit {misfit[index]:.3f} on {len(fitted)} row{"s" if len(fitted) > 1 else ""}'
                 f'  ·  step {state["iteration"]} of the '
                 f'{dict(warmup_real="warm-up", full_real="eight-row stage")[state["stage"]]}',
                 f'rod centre {1e3*abs(rod_centre-ROD):.1f} mm from the published one',
                 f'rod radius {1e3*rod_radius:.1f} mm (published 15.5), permittivity {rod[2]:.2f} (3.0)',
                 f'foam radius {1e3*host_radius:.1f} mm (published 40), permittivity {host[2]:.3f} (1.45)',
                 f'foam centre {1e3*abs(host_centre):.1f} mm from the published one')
        for text, line in zip(readout, lines):
            text.set_text(line)
        final_note.set_text(f'Kept scene: image error {saved["image_error"]:.2f} (saved score; one view alone 1.07)'
                            if last and frames_left[0] == 0 else '')

    frames = timeline(states)
    frames_left = [1]
    OUTPUT.parent.mkdir(exist_ok=True)
    video = OUTPUT.with_suffix('.mp4')

    def drawn(frame):
        index, final = frame
        frames_left[0] = 0 if final else 1
        draw(index)

    tagged = [(i, k >= len(frames)-int(SECONDS['final']*FPS)) for k, i in enumerate(frames)]
    encode(fig, video, tagged, drawn)
    gif_from(video, OUTPUT.with_suffix('.gif'))
    drawn(tagged[-1])
    fig.savefig(OUTPUT.with_name(OUTPUT.name+'_final.png'), dpi=144, facecolor=SURFACE)
    print(video, OUTPUT.with_suffix('.gif'))
    print(f'   {len(states)} states, {len(frames)} frames at {FPS} fps; misfit {misfit[0]:.3f} -> {misfit[-1]:.3f}; '
          f'rod offset {1e3*abs(centre_and_radius(walls(states[0]["scene"])["body1-wall"][0])[0]-ROD):.1f} -> '
          f'{1e3*abs(centre_and_radius(walls(states[-1]["scene"])["body1-wall"][0])[0]-ROD):.1f} mm')


if __name__ == '__main__':
    main()
