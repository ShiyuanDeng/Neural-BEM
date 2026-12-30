"""Apply saved ring steps at different point spacings. No fitting or placement search."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import shapely
import torch

from bem_inverse.continuation.geometry import FourierCurve, normal_basis
from bem_inverse.errors import UpdateRefused
from bem_inverse.geometry_update_methods import slider
from experiments.benchmark import scenes
from experiments.quantify_shape_uncertainty import family as F

from . import checked_fit, continuous, scene as S, table

SOURCE = Path('results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl')
SHAPES = ('circle', 'kite', 'peanut', 'star', 'asymmetric', 'c_shape')
# Original curve argument = t + amplitude * sin(order * t).
MAPS = {'native': (0., 1), 'once': (.6, 1), 'twice': (-.3, 2)}
N, FINE, MODES = 4096, 16384, 32
METHODS = ('plain', 'slider', 'xy', 'normal', 'matched_slider')
UNIT = S.LENGTH
MM = 1000. * UNIT  # all FourierCurve coordinates, including displacement, in package units


def grid(count):
    return 2*np.pi*np.arange(count)/count


def label(t, mapping):
    a, k = MAPS[mapping]
    return t + a*np.sin(k*t)


def inverse(t, mapping):
    a, k = MAPS[mapping]
    u = t.copy()
    for _ in range(10):
        u -= (label(u, mapping)-t)/(1+a*k*np.cos(k*u))
    assert np.max(np.abs(label(u, mapping)-t)) < 1.e-12
    return u


def at(curve, t, derivative=0):
    w = np.exp(1j*t)
    c = curve.coefficients*(1j*curve.modes)**derivative
    return np.polynomial.polynomial.polyval(w, c)*w**(-curve.band)


def error(x, y):
    return float(np.max(np.abs(x-y))*MM)


def project(v, normal):
    return (v*normal.conj()).real


def cases(checks):
    """Reproduce each signed step once in its original representation."""
    records = [json.loads(line) for line in SOURCE.read_text().splitlines()]
    data = {(r['shape'], r['repeat'], r['policy'], r['n']): (i, r)
            for i, r in enumerate(records, 1)}
    model = checked_fit.model(S.NUMBERS)
    directions = F.directions(S.FAMILY)
    for shape in SHAPES:
        for draw in (2, 3):
            for n in (3, 4, 5):
                line, r = data[shape, draw, 'shared' if n == 3 else 'old_free', n]
                next_line, following = data[shape, draw, 'old_free', n+1]
                assert following['previous_id'] == r['fit_id']
                pick = following['pick']
                q = np.asarray(r['fit']['q'])
                gain = continuous.Gain(model, r['pairs'], q, r['fit']['M'], table.ETA)
                gap = abs(float(gain([pick['pair']])[0])-pick['gain'])
                assert gap < 1.e-6 and gain.halved == pick['halved']
                assert gain.end_problems == [None, None]
                dq = (gain.states[2]-gain.states[1])/2
                curve = FourierCurve(S.state(q).coefficients/UNIT)
                delta = FourierCurve(directions@dq[:-1]/UNIT)
                for sign, end in zip((-1, 1), gain.states[1:]):
                    np.testing.assert_allclose(q+sign*dq, end, rtol=0., atol=1.e-14)
                    checks['native_xy_mm'].append(error(curve.values(N)+sign*delta.values(N),
                                                        S.state(end).points(N)/UNIT))
                velocity = curve.values(F.NODES, 1)
                h = project(delta.values(F.NODES), -1j*velocity/abs(velocity))
                checks['native_normal_mm'].append(error(h, F.normal_moves(q, S.FAMILY)[0]@dq[:-1]/UNIT))
                checks['gain_gap'].append(gap)
                meta = dict(group='fit', shape=shape, draw=draw, n=n, line=line, pick_line=next_line,
                            halved=gain.halved, q=q.tolist(), delta_q=dq.tolist())
                yield meta, curve, delta
        # A separate, prescribed two-mode geometry control on the actual TG-002 fixture.
        delta = FourierCurve(np.array([0, .0015, 0, 0, .001j])/UNIT)
        yield dict(group='fixture', shape=shape, draw=0, n=0), scenes.truth_fixture(shape), delta


def prepare(curve, delta, mapping, band, checks):
    """Re-express the base and, separately, its vector field. Project both inputs for B6."""
    original = label(grid(FINE), mapping)
    base = FourierCurve.from_samples(at(curve, original), band)
    same_numbers = FourierCurve(np.pad(delta.coefficients, (band-delta.band,)*2))
    transported = FourierCurve.from_samples(at(delta, original), band)
    plain = FourierCurve(base.coefficients+same_numbers.coefficients)
    moved = FourierCurve(base.coefficients+transported.coefficients)
    checks['base_mm'].append(error(base.values(FINE), at(curve, original)))
    checks['indexed_xy_mm'].append(error(plain.values(FINE), base.values(FINE)+delta.values(FINE)))
    checks['transported_mm'].append(error(moved.values(FINE), at(curve, original)+at(delta, original)))

    update = slider.SliderUpdate(UNIT, device='cpu')
    space = update.prepare(base, MODES, band)
    nodes = base.nodes(space.samples)
    vel = base.values(space.samples, 1)
    normal = -1j*vel/abs(vel)
    basis = normal_basis(nodes, MODES)
    root = np.sqrt(nodes.arc_length_weights[:, None])
    vectors = np.column_stack((same_numbers.values(space.samples), transported.values(space.samples)))
    distances_m = UNIT*project(vectors, normal[:, None])
    a = np.linalg.lstsq(root*basis, root*distances_m, rcond=None)[0]
    changes = space.derivatives@a
    steps = {'plain': same_numbers, 'xy': transported}
    refused = {}
    for j, name in enumerate(('slider', 'matched_slider')):
        steps[name] = FourierCurve(changes[:, j])
        for sign in (-1, 1):
            try:
                candidate, _ = slider.geometry_update(sign*a[:, j], prepared=space, settings=update)
                assert error(candidate.coefficients, base.coefficients+sign*changes[:, j]) < 1.e-8
            except UpdateRefused as exc:
                # Preserve the unclipped candidate too. Never send it to a forward solve.
                refused[name, sign] = exc.reason
    return base, steps, refused


def outlines(curve, delta, mapping, band, checks):
    """Equal physical marks for distance, uniform parameter marks for speeds and validity."""
    base, steps, refused = prepare(curve, delta, mapping, band, checks)
    t = grid(FINE)
    original = label(t, mapping)
    z = base.values(FINE)
    velocity = base.values(FINE, 1)
    normal = -1j*velocity/abs(velocity)
    arrows = at(delta, original)
    h = project(arrows, normal)
    shifts = {k: v.values(FINE) for k, v in steps.items()}
    shifts['xy'] = arrows
    shifts['normal'] = normal*h
    # Evaluate each curve at the relabelled arguments of the same native marks.
    # No nearest-point correspondence or interpolation of the displacements.
    u = inverse(t, mapping)
    origin = label(u, mapping)
    ref = at(curve, origin)
    tangent = at(curve, origin, 1)
    n = -1j*tangent/abs(tangent)
    vectors = at(delta, origin)
    common = dict(xy=vectors, normal=n*project(vectors, n))
    for key in ('plain', 'slider', 'matched_slider'):
        common[key] = at(steps[key], u)
    length = abs(np.roll(z, -1)-z)
    weights = length/length.sum()
    for key in METHODS:
        change = shifts[key]
        h_error = project(change, normal)-h
        for sign in (-1, 1):
            result = z+sign*change
            poly = polygon(result)
            ds = abs(np.roll(result, -1)-result)
            stretch = ds/length
            stretch /= weights@stretch
            stats = dict(simple=bool(poly.is_valid), reason=shapely.is_valid_reason(poly),
                         refused=refused.get((key, sign), ''), ccw=bool(poly.exterior.is_ccw),
                         min_speed_ratio=float(ds.min()/ds.mean()),
                         stretch_cv=float(np.sqrt(weights@(stretch-1)**2)),
                         normal_rms_error_mm=float(MM*np.sqrt(weights@h_error**2)))
            yield key, sign, (ref+sign*common[key])*MM, stats


def coords(z):
    return np.column_stack((z.real, z.imag))


def polygon(z):
    return shapely.Polygon(coords(z))


def directed(z, w):
    """Largest of all vertex distances to the closest segment of the other closed polygon."""
    xy = coords(w)
    segments = shapely.linestrings(np.stack((xy, np.roll(xy, -1, axis=0)), axis=1))
    _, dist = shapely.STRtree(segments).query_nearest(shapely.points(coords(z)),
                                                     all_matches=False, return_distance=True)
    return dist.max()


def distance(z, w):
    same_mark = float(np.max(abs(z-w)))
    if same_mark < 1.e-9:  # an upper bound below a picometre in mm
        return same_mark
    return float(max(directed(z, w), directed(w, z)))


def measure(meta, curve, delta, band, checks, worst, pictures):
    native = {}
    sub = FINE//N
    area = polygon(curve.values(FINE)*MM).area
    for mapping in MAPS:
        for method, sign, fine, stats in outlines(curve, delta, mapping, band, checks):
            if mapping == 'native':
                native[method, sign] = fine
            target = native[method, sign]
            original = native['plain', sign]
            z, w, v = fine[::sub], target[::sub], original[::sub]
            drift = distance(z, w)
            # Compare to the actual original candidate separately from spacing sensitivity.
            change = drift if method == 'plain' else distance(z, v)
            a, b = polygon(z), polygon(w)
            area_pct = None
            if stats['simple'] and a.is_valid and b.is_valid and polygon(target).is_valid:
                area_pct = 0. if drift < 1.e-9 else 100*a.symmetric_difference(b).area/area
            row = {k: meta[k] for k in ('group', 'shape', 'draw', 'n')}
            row.update(band=band, mapping=mapping, method=method, sign=sign,
                       drift_mm=drift, change_mm=change, area_drift_pct=area_pct, **stats)
            for metric, value, other in [('drift', drift, target), ('change', change, original)]:
                bucket = (meta['group'], band, method, metric)
                if bucket not in worst or worst[bucket][0] < value:
                    worst[bucket] = (value, row, fine, other)
            if meta['group'] == 'fit' and band == 64:
                pictures[meta['shape'], meta['draw'], meta['n'], mapping, method, sign] = z.copy()
            yield row


def summarise(rows):
    groups = {}
    for r in rows:
        groups.setdefault((r['group'], r['band'], r['method']), []).append(r)
    for (group, band, method), records in groups.items():
        native = [r for r in records if r['mapping'] == 'native']
        moved = [r for r in records if r['mapping'] != 'native']
        d = np.array([r['drift_mm'] for r in moved])
        c = np.array([r['change_mm'] for r in native])
        yield dict(group=group, band=band, method=method, comparisons=len(d),
                   median_mm=float(np.median(d)), max_mm=float(d.max()), above_001=int(sum(d > .01)),
                   native_change_median_mm=float(np.median(c)), native_change_max_mm=float(c.max()),
                   native_crossings=sum(not r['simple'] for r in native),
                   moved_crossings=sum(not r['simple'] for r in moved),
                   refused=sum(bool(r['refused']) for r in records),
                   native_median_stretch_cv=float(np.median([r['stretch_cv'] for r in native])),
                   median_normal_error_mm=float(np.median([r['normal_rms_error_mm'] for r in moved])))


def figures(folder, rows, pictures):
    """Show the largest plain drift and the distribution for every method."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    names = ('Same coefficients', 'Project, then slider', 'Matched x/y',
             'Matched normal only', 'Matched normal, then slider')
    ink, accent, contrast, grey = '#192c40', '#176981', '#ca4c22', '#acb7c2'
    plt.rcParams.update({'text.color': ink, 'axes.labelcolor': ink, 'axes.titlecolor': ink,
                         'xtick.color': ink, 'ytick.color': ink, 'font.size': 11})
    moved = [r for r in rows if r['group'] == 'fit' and r['band'] == 64 and r['mapping'] != 'native']
    worst = max((r for r in moved if r['method'] == 'plain'), key=lambda r: r['drift_mm'])
    prefix = tuple(worst[k] for k in ('shape', 'draw', 'n'))
    mapping, sign = worst['mapping'], worst['sign']
    base = (pictures[*prefix, 'native', 'plain', -1]+pictures[*prefix, 'native', 'plain', 1])/2
    fig, axes = plt.subplots(2, 3, figsize=(12, 8.5))
    fig.subplots_adjust(left=.045, bottom=.07, top=.84, right=.975, hspace=.33, wspace=.2)
    fig.text(.04, .94, 'Same outline and step, different point spacing', size=19, weight='bold')
    fig.text(.04, .897, f"Largest change with plain addition   /   {prefix[0].replace('_',' ').title()}, draw {prefix[1]}, "
             f"{prefix[2]} pairs, sign {sign:+d}, map {mapping}   /   mm, true scale")
    mid = (base.real.min()+base.real.max())/2 + .5j*(base.imag.min()+base.imag.max())
    extent = 1.08*max(np.max(abs(f.real-mid.real)) for key, f in pictures.items() if key[:3] == prefix)
    extent = max(extent, 1.08*max(np.max(abs(f.imag-mid.imag)) for key, f in pictures.items() if key[:3] == prefix))
    for ax, key, name in zip(axes.flat, ('base', *METHODS), ('Starting points', *names)):
        ax.set_aspect('equal')
        ax.set_xlim(mid.real-extent, mid.real+extent)
        ax.set_ylim(mid.imag-extent, mid.imag+extent)
        ax.spines[['top', 'right']].set_visible(False)
        ax.spines[['bottom', 'left']].set_color(grey)
        ax.tick_params(labelsize=9, length=2, color=grey)
        ax.plot(*coords(np.r_[base, base[0]]).T, color=grey, lw=1.3)
        if key == 'base':
            for m, color, marker in [('native', accent, 'o'), (mapping, contrast, 'x')]:
                points = at(FourierCurve.from_samples(base, 3), label(grid(26), m))
                ax.scatter(points.real, points.imag, c=color, marker=marker, s=23)
            title = 'Same fitted outline'
        else:
            a, b = [pictures[*prefix, m, key, sign] for m in ('native', mapping)]
            ax.plot(*coords(np.r_[a, a[0]]).T, color=accent, lw=2.5)
            ax.plot(*coords(np.r_[b, b[0]]).T, color=contrast, lw=1.75, ls=(0, (4, 3)))
            gap = distance(a, b)
            title = f'{gap:.3f} mm' if gap >= .0005 else '< 0.0005 mm'
            if not (polygon(a).is_valid and polygon(b).is_valid):
                title += '   /   crossing'
        ax.set_title(name+'\n'+title, fontsize=11, weight='bold')
    fig.legend([Line2D([], [], color=c, ls=ls, lw=2) for c, ls in
                [(grey, '-'), (accent, '-'), (contrast, '--')]],
               ['Fit', 'Original spacing', 'Changed spacing'], loc='lower center',
               ncol=3, frameon=False, bbox_to_anchor=(.5, -.003))
    fig.savefig(folder/'outlines.png', dpi=170)
    plt.close(fig)

    spread(folder, moved, names, ink, contrast, accent)


def spread(folder, moved, names, ink, contrast, accent):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11.8, 5.3))
    fig.subplots_adjust(left=.34, bottom=.2, top=.76, right=.96)
    fig.text(.045, .91, 'How much the candidate boundary changes', size=18, weight='bold')
    fig.text(.045, .85, 'Each line shows 144 comparisons, sorted from smallest to largest. Both signs and both spacing changes are included.')
    for name, key, color in zip(names, METHODS, (contrast, '#984e7a', accent, '#4b809a', '#60459f')):
        y = sorted(r['drift_mm'] for r in moved if r['method'] == key)
        ax.plot(np.linspace(0, 100, len(y)), np.maximum(y, 1.e-6), label=name, color=color, lw=2.5,
                ls='--' if key == 'normal' else '-')
    ax.set_yscale('log')
    ax.set_yticks([1.e-6, 1.e-4, .01, 1., 10.], ['≤0.000001', '0.0001', '0.01', '1', '10'])
    ax.axhline(.01, ls=':', color=ink, lw=1.3)
    ax.set_xlabel('Percentile within method')
    ax.set_ylabel('Maximum boundary gap (mm)')
    ax.grid(alpha=.2)
    ax.set_xlim(0, 100)
    ax.spines[['top', 'right']].set_visible(False)
    fig.legend(loc='upper left', bbox_to_anchor=(.033, .72), frameon=False, fontsize=10)
    fig.text(.045, .045, 'The two point-matched additions overlap at the display floor. The dotted line marks 0.01 mm.', fontsize=10)
    fig.savefig(folder/'spread.png', dpi=170)
    plt.close(fig)


def postprocess(out, folder):
    """Plot from saved rows, then repeat the largest matched slider gap at double storage."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Rectangle

    with (out/'boundaries.csv').open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ('band', 'draw', 'n', 'sign'):
            r[k] = int(r[k])
        r['drift_mm'] = float(r['drift_mm'])
    main = [r for r in rows if r['group'] == 'fit' and r['band'] == 64 and r['mapping'] != 'native']
    worst = max((r for r in main if r['method'] == 'matched_slider'), key=lambda r: r['drift_mm'])
    meta = next(m for m in map(json.loads, (out/'steps.jsonl').read_text().splitlines())
                if all(m[k] == worst[k] for k in ('shape', 'draw', 'n')))
    base = FourierCurve(S.state(meta['q']).coefficients/UNIT)
    delta = FourierCurve(F.directions(S.FAMILY)@np.asarray(meta['delta_q'][:-1])/UNIT)
    data = []
    for band in (64, 128):
        checks = {k: [] for k in ('base_mm', 'indexed_xy_mm', 'transported_mm')}
        for m in ('native', worst['mapping']):
            results = {(method, side): (z, stats) for method, side, z, stats in outlines(base, delta, m, band, checks)}
            z, stats = results['matched_slider', worst['sign']]
            if m == 'native':
                native = z
            data.append(dict(shape=meta['shape'], draw=meta['draw'], n=meta['n'], sign=worst['sign'],
                             mapping=m, band=band, drift_mm=distance(native, z), **stats))
            if band == 64 and m != 'native':
                normal_only = results['normal', worst['sign']][0]
                original = results['xy', worst['sign']][0]
                changed = z
                reference = native
    write_csv(out/'largest_slider.csv', data)

    # The two methods that discard tangential motion, at the same state and sign.
    ink, grey, blue, orange = '#192c40', '#9daab1', '#176981', '#ca4c22'
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.9))
    fig.subplots_adjust(left=.045, right=.98, top=.74, bottom=.17, wspace=.21)
    fig.text(.04, .905, 'A loop from using only the normal part of the step', size=17, weight='bold', color=ink)
    fig.text(.04, .835, f"Fit to {meta['shape'].replace('_', ' ')}, draw {meta['draw']}, {meta['n']} pairs, sign {worst['sign']:+d}. "
             'All lengths in mm. The middle panel zooms in on the box.', size=11, color=ink)
    crossing = shapely.is_valid_reason(polygon(normal_only))
    centre = complex(*map(float, crossing.split('[')[1].rstrip(']').split()))
    z0 = base.values(FINE)*MM
    for ax, title, curves in zip(axes,
            ['Two ways to move the same points', 'At the crossing', 'Slider with matched normals'],
            [(original, normal_only), (original, normal_only), (reference, changed)]):
        for z, col, ls in [(z0, grey, '-'), (curves[0], blue, '-'), (curves[1], orange, '--')]:
            ax.plot(*coords(np.r_[z,z[0]]).T, color=col, ls=ls, lw=1.8 if col != grey else 1.1)
        ax.set_aspect('equal')
        ax.spines[['top', 'right']].set_visible(False)
        ax.spines[['left', 'bottom']].set_color(grey)
        ax.tick_params(labelsize=8, colors=ink)
        ax.set_title(title, weight='bold', size=10, color=ink)
    radius = 7
    axes[0].add_patch(Rectangle((centre.real-radius, centre.imag-radius), 2*radius, 2*radius, fill=False, ec=ink))
    axes[1].set_xlim(centre.real-radius, centre.real+radius)
    axes[1].set_ylim(centre.imag-radius, centre.imag+radius)
    axes[1].scatter([centre.real], [centre.imag], s=90, facecolor='none', edgecolor=ink, lw=1)
    handles = [Line2D([], [], color=c, ls=ls, lw=2) for c, ls in [(grey, '-'), (blue, '-'), (orange, '--')]]
    fig.legend(handles, ['Fit', 'Full x/y', 'Normal only'], loc='lower center', ncol=3, frameon=False,
               bbox_to_anchor=(.32, .015), fontsize=10)
    fig.legend(handles[1:], ['Original spacing', 'Changed spacing'], loc='lower center', ncol=2, frameon=False,
               bbox_to_anchor=(.825, .015), fontsize=10)
    fig.savefig(folder/'crossing.png', dpi=150)
    plt.close(fig)


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def run(out, folder):
    started = perf_counter()
    torch.set_num_threads(1)
    out.mkdir(parents=True, exist_ok=False)
    folder.mkdir(parents=True, exist_ok=True)
    checks = {key: [] for key in ('native_xy_mm', 'native_normal_mm', 'base_mm', 'indexed_xy_mm',
                                  'transported_mm', 'gain_gap')}
    rows, worst, pictures = [], {}, {}
    with (out/'steps.jsonl').open('w') as f:
        for meta, curve, delta in cases(checks):
            print(json.dumps(meta), file=f, flush=True)
            repeat = meta['group'] == 'fixture' or (meta['draw'] == 2 and meta['n'] == 3)
            for band in ((64, 128) if repeat else (64,)):
                rows.extend(measure(meta, curve, delta, band, checks, worst, pictures))
            if meta['group'] == 'fixture':
                print(meta['shape'], len(rows), 'rows', round(perf_counter()-started, 1), 's', flush=True)
    write_csv(out/'boundaries.csv', rows)
    summary = list(summarise(rows))
    write_csv(out/'summary.csv', summary)
    resolution = []
    for (*_, metric), (value, row, first, second) in worst.items():
        refined = distance(first, second)
        resolution.append(dict(**{k: row[k] for k in ('group', 'shape', 'draw', 'n', 'band', 'mapping', 'method', 'sign')},
                               metric=metric, coarse_mm=value, fine_mm=refined, difference_mm=abs(value-refined)))
    write_csv(out/'resolution.csv', resolution)
    maxima = {k: max(v) for k, v in checks.items()}
    info = dict(maximum=maxima, rows=len(rows), source=str(SOURCE), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                numpy=np.__version__, shapely=shapely.__version__, torch=torch.__version__,
                elapsed_before_figures_s=perf_counter()-started)
    (out/'checks.json').write_text(json.dumps(info, indent=2)+'\n')
    assert len(rows) == (36+6+12)*3*5*2
    assert all(v < (1.e-8 if k.startswith('native') else 1.e-6) for k, v in maxima.items()), maxima
    figures(folder, rows, pictures)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--figures', required=True, type=Path)
    args = parser.parse_args()
    run(args.out, args.figures)
    postprocess(args.out, args.figures)
