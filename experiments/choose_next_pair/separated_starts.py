"""Activity 19. Free placement after three separated pairs, with one or all ordered links."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import json
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from . import continuous as C, continuous_data as D, cross_pair as X, scene as S, table as T

STARTS = (60, 180)
SHAPES, DRAWS = X.previous.SHAPES, X.previous.REPEATS
TIMING = (60, 'circle', 2)
OLD = Path('results/active_sensing/2026-12-29_cross_pair_reception')
ORDERED = Path('results/active_sensing/2026-12-29_ordered_readings')


def starting(gap):
    return [[t, (t+gap) % 360] for t in (0, 120, 240)]


def design(stations, arm):
    if arm == 'C':
        return X.layout(stations)
    return X.Layout(stations, [(j, j) for j in range(len(stations))], stations, len(stations))


def select(stations, arm, fit):
    if not fit['valid']:
        # The saved fallback's first three stations belong to the default start.
        used = set(map(tuple, S.canonical_degrees(stations)))
        pair = next(p.tolist() for p in X.checked_rule.FIXED[3:] if tuple(p) not in used)
        return dict(pair=pair, gap_deg=C.gap(pair), reason='fallback', gain=None, refinements=[])
    if arm == 'C':
        return X.choose(X.layout(stations), fit)
    return C.choose(X.K.model(S.NUMBERS), stations, fit['q'], fit['M'], T.ETA, 'free')


def equal(stations, arm, fit, pick):
    """Check equal-angle peaks independently. Never pass this result back to placement."""
    if pick['gain'] is None:
        return None
    score = (X.JointGain(X.layout(stations), fit) if arm == 'C' else
             C.Gain(X.K.model(S.NUMBERS), stations, fit['q'], fit['M'], T.ETA))
    ring = np.column_stack((C.SITES, C.SITES))
    values = score(ring)
    used = set(map(tuple, S.canonical_degrees(stations))) if arm == 'A' else set()
    for j, pair in enumerate(ring):
        if tuple(pair) in used:
            values[j] = -np.inf
    peaks = np.flatnonzero((values >= np.roll(values, 1)) & (values >= np.roll(values, -1)))
    best = int(values.argmax())
    angle, gain = ring[best, 0], values[best]
    refinements = []
    for j in peaks:
        pair, value, opt = C._refine(score, ring[j], width=0.)
        refinements.append(dict(start=ring[j, 0], angle=pair[0], gain=value, status=opt.status))
        if tuple(pair) not in used and value > gain:
            angle, gain = pair[0], value
    if arm == 'A':
        saved = pick['candidates']['same_site']
        if saved['gain'] > gain:
            angle, gain = saved['pair'][0], saved['gain']
    return dict(angle=angle, gain=gain, difference=pick['gain']-gain, refinements=refinements)


def path(out, gap, shape, draw, n, arm):
    return out/'fits'/f'{gap}_{shape}_{draw}_{n}_{arm}.json'


def run_case(out, gap, shape, draw):
    tic = perf_counter()
    stations0 = starting(gap)
    curve = curve_from(read(B.INPUTS/'inputs'/shape/'truth.json'))
    initial = curve_from(read(B.start_path()))
    ring = D.Ring(curve, X.original.CONTRAST)
    truth = S.State(curve.coefficients*S.LENGTH, X.original.CONTRAST*S.BACKGROUND_PERMITTIVITY)
    noise = X.noise(SHAPES.index(shape), draw)
    for arm in ('A', 'C'):
        stations, past = stations0, None
        for n in range(3, 7):
            pick = same = None
            if past:
                pick = select(stations, arm, past['fit'])
                same = equal(stations, arm, past['fit'], pick)
                stations = stations+[pick['pair']]
            current = design(stations, arm)
            links, data = X.measure(ring, current, noise, past)
            assert current.stations[:3] == stations0
            assert data.shape == (5, n if arm == 'A' else n*n)
            row = X.fit_once(initial, links, data)
            fit = row['fit']
            if row['valid']:
                assert fit['N'] == 2*data.size and len(fit['q']) == 10
                assert fit['passes'] == (max(fit['M'], fit['M_fine']) <= X.fitter.LINES['p95'](fit['N']))
            errors = X.E.errors(S.state(fit['q']), truth) if row['valid'] else None
            row.update(stations=current.stations, slots=current.slots, pick=pick, equal=same,
                       errors=errors, capped_area=min(2., errors['area_error']) if errors else 2.)
            write(path(out, gap, shape, draw, n, arm), row)
            past = row
    check = ring.check()
    write(out/'checks'/f'{gap}_{shape}_{draw}.json', check)
    if not check['passed']:
        raise ArithmeticError('Field check failed.')
    return perf_counter()-tic


def swap(out, shape, draw):
    """Change only the layout supplied to the selector. No observations or fit calls."""
    tic = perf_counter()
    records = []
    for arm in ('A', 'C'):
        for n in (4, 5, 6):
            before = {g: read(path(out, g, shape, draw, n-1, arm)) for g in STARTS}
            for g, other in (STARTS, STARTS[::-1]):
                fit = before[g]['fit']
                for layout in ([other, 0] if n == 4 else [other]):
                    stations = before[layout]['stations'] if layout else starting(0)
                    pick = select(stations, arm, fit)
                    records.append(dict(shape=shape, draw=draw, arm=arm, n=n, fit_start=g,
                                        layout_start=layout, stations=stations, pick=pick))
    write(out/'diagnosis'/f'{shape}_{draw}.json', records)
    return perf_counter()-tic


def extract(source, gap, shape, draw, n, arm, row):
    stations = row.get('stations', row['pairs'])
    assert stations[:3] == starting(gap)
    result = dict(source=source, start=gap, arm=arm, shape=shape, draw=draw, n=n,
                  area_pct=100*row['capped_area'], valid=row['valid'], passed=row['fit']['passes'],
                  settled=row['fit']['stationary'])
    if n == 3:
        return result
    pick = row['pick']
    tx, rx = pick['pair']
    arc = C.gap((tx, rx))
    assert abs(arc-pick['gap_deg']) < 1.e-9 and stations[-1] == pick['pair']
    result.update(tx=tx, rx=rx, gap=arc, together=arc <= .01, below5=arc < 5,
                  above30=arc > 30, above90=arc > 90, gain=pick['gain'],
                  warnings=sum(r['status'] != 0 for r in pick['refinements']))
    if pick['gain'] is None:
        return dict(result, comparison='fallback')
    if 'equal' in row:
        same = row['equal']
        kind, angle, gain = 'refined', same['angle'], same['gain']
    elif arm == 'A':
        same = pick['candidates']['same_site']
        kind, angle, gain = 'saved refined', same['pair'][0], same['gain']
    else:
        same = max((r for r in pick['refinements'] if r['start'][0] == r['start'][1]),
                   key=lambda r: r['start_gain'])
        kind, angle, gain = 'saved grid upper bound', same['start'][0], same['start_gain']
    return dict(result, comparison=kind, equal_deg=angle, equal_gain=gain, difference=pick['gain']-gain)


def tables(out):
    """Read only stored numbers for every historic row."""
    with (X.BASE/'steps.jsonl').open() as stream:
        old = {(r['shape'], r['repeat'], r['n']): r for r in map(json.loads, stream)
               if r['policy'] in ('shared', 'old_free')}
    first = json.loads((OLD/'steps.jsonl').read_text().splitlines()[0])
    continued = OLD.with_name(OLD.name+'_continued')
    records = []
    for shape in SHAPES:
        for draw in DRAWS:
            for n in range(3, 7):
                joint = f"{shape}_{draw}_{n}_{'B' if n == 3 else 'C'}.json"
                rows = [(11, 10, 'A', old[shape, draw, n]),
                        (14, 0, 'A', read(X.PAIRED/'fits'/f'{shape}_{draw}_{n}_A.json')),
                        (12, 10, 'C', first['B'] if (shape, draw, n) == ('circle', 2, 3)
                         else read(continued/'fits'/joint)),
                        (14, 0, 'C', read(X.PAIRED/'fits'/joint)),
                        (15, 0, 'C', read(ORDERED/'fits'/joint))]
                rows.extend((19, g, a, read(path(out, g, shape, draw, n, a))) for g in STARTS for a in ('A', 'C'))
                for source, gap, arm, row in rows:
                    records.append(extract(source, gap, shape, draw, n, arm, row))
    for name, rows in [('picks', [r for r in records if r['n'] > 3]), ('areas', records)]:
        with (out/(name+'.csv')).open('x', newline='') as stream:
            writer = csv.DictWriter(stream, list(dict.fromkeys(k for r in rows for k in r)), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


def one_thread():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)


def run(out, timing):
    tic = perf_counter()
    sources = read(ORDERED/'state.json')['sha256']
    hashes = {p: digest(p) for p in sources if '/fits/' not in p}
    assert all(sources[p] == h for p, h in hashes.items())
    hashes[str(Path(__file__).relative_to(B.ROOT))] = digest(__file__)
    assert list(map(list, C.INITIAL)) == starting(0)
    assert sorted(X.layout(starting(60)).links) == sorted(X.layout(starting(180)).links)
    if timing:
        out.mkdir(parents=True, exist_ok=False)
    else:
        timed = read(out/'timing.json')
        assert timed['status'] == 'complete' and timed['sha256'] == hashes
        assert len(list((out/'fits').glob('*.json'))) == 8 and not (out/'state.json').exists()
    state = out/('timing.json' if timing else 'state.json')
    info = dict(started=X.original.utc(), status='running', starts=list(map(starting, STARTS)),
                workers=1 if timing else 4, threads=1, sha256=hashes, shapes=SHAPES, draws=DRAWS,
                contrast=X.original.CONTRAST, noise=T.ETA, frequencies=S.FREQUENCIES_HZ,
                cases=[] if timing else timed['cases'], diagnosis=[], failures=[])

    def save():
        write(state, dict(info, seconds=perf_counter()-tic, fits=len(list((out/'fits').glob('*.json')))))

    save()
    try:
        if timing:
            one_thread()
            info['cases'].append(dict(case=TIMING, seconds=run_case(out, *TIMING)))
        else:
            cases = [(g, s, d) for g in STARTS for s in SHAPES for d in DRAWS if (g, s, d) != TIMING]
            with ProcessPoolExecutor(max_workers=4, initializer=one_thread) as pool:
                for name, function, keys in [('cases', run_case, cases),
                                             ('diagnosis', swap, [(s,d) for s in SHAPES for d in DRAWS])]:
                    jobs = {pool.submit(function, out, *key): key for key in keys}
                    for job in as_completed(jobs):
                        try:
                            info[name].append(dict(case=jobs[job], seconds=job.result()))
                        except Exception:
                            info['failures'].append(dict(case=jobs[job], error=traceback.format_exc()))
                        save()
                        print(name, jobs[job], round(perf_counter()-tic, 2), flush=True)
                    if info['failures']:
                        raise RuntimeError(f'{name} failed. See state.json.')
            tables(out)
        info['status'] = 'complete'
    except Exception:
        info.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        info['ended'] = X.original.utc()
        save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    phase = parser.add_mutually_exclusive_group(required=True)
    phase.add_argument('--timing-only', action='store_true')
    phase.add_argument('--finish', action='store_true')
    args = parser.parse_args()
    run(args.out, args.timing_only)
