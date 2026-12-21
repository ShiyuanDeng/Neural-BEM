"""Read-only checks of timings, relabelling and data changes. No solver imports."""
import json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[4]
BEM = ROOT / 'results/bem'
CLEAN = BEM / 'turning_target/2026-12-20'
NOISE = BEM / 'turning_target_noise/2026-12-20'
SCENES = ('asymmetric', 'hook')


def read(path):
    return json.loads(path.read_text())


def summary(title, values):
    print(f'{title} (n={len(values)}) min/median/mean/max:',
          *(f'{v:.3f}' for v in (min(values), np.median(values), np.mean(values), max(values))))


def timing():
    print('03 previous arm | scene, frame, seconds, accepted, actual forward and reciprocal calls, usable')
    tracked = []
    for scene in SCENES:
        for frame in range(1, 6):
            rec = read(CLEAN / f'sequence/{scene}/{frame}/previous/record.json')
            counts = rec['physics']['counts']
            tracked.append(rec['seconds'])
            print(scene, frame, round(rec['seconds'], 3), sum(s['accepted_steps'] for s in rec['stages']),
                  counts['evaluation_attempts'], counts['derivative_attempts'], rec['usable'])
    summary('03 all ten carried fits, including misses (s)', tracked)
    summary('03 first four moves per scene (s)', [s for i,s in enumerate(tracked) if i % 5 != 4])
    moves = [read(p)['seconds'] for p in (CLEAN / 'moves').glob('*/*/record.json')]
    assert len(moves) == 63
    summary('03 moved starts (s)', moves)
    archive = BEM / 'stage_scheduling/2026-11-19/clean_tg002/warmup'
    cold = [read(p) for p in sorted(archive.glob('*__c4.json'))]
    assert len(cold) == 10
    summary('19 Nov cold, contrast 4 (s)', [r['seconds'] for r in cold])
    first = [s for r in cold for s in r['stages'] if s['stage']=='full_1_M11']
    summary('19 Nov first full stage (s)', [s['seconds'] for s in first])
    summary('19 Nov first full stage seconds per 19 charged calls',
            [19*s['seconds']/s['work_units'] for s in first])


def samples(c, n):
    # Centre the stored signed modes, then wrap negative modes to the FFT tail.
    pad = n//2 - len(c)//2
    z = np.fft.ifft(np.fft.ifftshift(np.pad(c, (pad, pad-1))))*n
    return z


def arclength(c, n):
    # Interpolate in chord length with the final segment closing the loop.
    z = samples(c, n)
    z = np.append(z, z[0])
    s = np.r_[0., np.cumsum(np.abs(np.diff(z)))]
    return np.interp(np.arange(n)*s[-1]/n, s, z)


def coeffs(d):
    return np.array(d['real']) + 1j*np.array(d['imag'])


def labels():
    folder = BEM / 'truth_band_starts/2026-12-19'
    truth = read(folder/'kite__c13.3__truth.json')['start']
    assert truth['is_truth']
    fit = read(folder/'kite__c13.3__disc.json')
    a, b = coeffs(fit['final_curve']), coeffs(truth['curve'])
    radius = np.sqrt(np.sum((np.arange(len(b))-len(b)//2)*abs(b)**2))
    raw = np.max(abs(a-np.pad(b,(len(a)-len(b))//2)))/radius
    print(f'Kite: area error {fit["area_error"]:.5%}, largest raw coefficient gap / radius {raw:.5%}')
    for n in (16384, 32768):
        x, y = arclength(a, n), arclength(b, n)
        # Minimise sample RMS over cyclic labels only. Preserve lab pose and size.
        corr = np.fft.ifft(np.fft.fft(x)*np.conj(np.fft.fft(y))).real
        diff = np.roll(x, -int(np.argmax(corr))) - y
        gap = np.max(abs(np.fft.fft(diff)/n))/radius
        rms = np.sqrt(np.mean(abs(diff)**2))/radius
        print(f'n={n} equal arc + cyclic RMS match: max coefficient gap / radius {gap:.5%}, point RMS / radius {rms:.5%}')


def field_change():
    # Equal time between scans assumed. Same previous-frame scale for both residuals.
    print('Field forecast | scene, source, target frames 2,3,4: extrapolation error / hold error')
    for scene in SCENES:
        for draw in ('clean','d0','d1'):
            data = []
            for frame in range(5):
                with np.load(NOISE / f'{"d0" if draw=="clean" else draw}/noise/{scene}/{frame}.npz') as f:
                    if draw == 'clean':
                        d = read(ROOT / str(f['clean_path']))
                        y = np.array(d['clean_real'])+1j*np.array(d['clean_imag'])
                    else:
                        y = f['observed']
                    assert y.shape == (24, 19)
                    data.append(y)
            ratios = []
            for old, last, new in zip(data, data[1:], data[2:]):
                scale = np.linalg.norm(last, axis=0)
                ratios.append(np.linalg.norm((new-2*last+old)/scale)/np.linalg.norm((new-last)/scale))
            print(scene, draw, *(f'{r:.4f}' for r in ratios))


def forecast():
    """One-step starts from saved histories. No correction, fitting or recursive rollout."""
    n = 16384
    def polygon(z):
        return Polygon(np.column_stack((z.real, z.imag)))
    def centre(z):
        p = polygon(z).centroid
        return complex(p.x, p.y)
    print('03: saved histories | scene, target, estimated last turn (deg), area errors (%)')
    print('Columns: hold, raw coefficient secant, equal-arc cyclic secant, repeat rigid map (rotation + translation)')
    for scene in SCENES:
        seq = CLEAN / 'sequence' / scene
        for frame in range(2, 6):
            a, b = [coeffs(read(seq / str(i) / 'previous/record.json')['final_curve'])
                    for i in (frame-2, frame-1)]
            old, last = samples(a,n), samples(b,n)
            x, y = arclength(a,n), arclength(b,n)
            corr = np.fft.ifft(np.fft.fft(x)*np.conj(np.fft.fft(y)))
            matched = np.roll(x, -int(np.argmax(corr.real)))
            # Estimate rotation and cyclic shift jointly after centring each polygon.
            # The same rigid map takes the old centroid to the latest one.
            ca, cb = centre(old), centre(last)
            cc = np.fft.ifft(np.fft.fft(y-cb)*np.conj(np.fft.fft(x-ca)))
            angle = np.angle(cc[np.argmax(abs(cc))])
            rotation = np.exp(1j*angle)
            translation = cb - rotation*ca
            predicted = (last, 2*last-old, 2*y-matched, rotation*last + translation)
            truth = polygon(samples(coeffs(read(CLEAN / 'frames' / scene / str(frame) / 'truth.json')),n))
            def score(z):
                p = polygon(z)
                return 100*p.symmetric_difference(truth).area/truth.area if p.is_valid else np.nan
            scores = list(map(score, predicted))
            baseline = read(seq / str(frame) / 'previous/record.json')['start_area_error']
            assert abs(scores[0]/100-baseline) < 1e-8
            print(scene, frame, f'{np.degrees(angle):.3f}', *(f'{v:.4f}' for v in scores))


def carry_availability():
    """Activity 07 final records only. Count missing predecessors as gaps."""
    root = BEM / 'turning_target_c4/2026-12-20'
    print('07: test 1 carry slots | data, scene, frames 2-5 (alone/shared/gap), work, alone seconds')
    total = 0
    for data in ('clean', 'd0'):
        for scene in SCENES:
            rows = [read(root / data / 'sequence' / scene / str(i) / 'previous/record.json')
                    for i in range(2, 6)]
            flags = ['gap' if r['outcome'] == 'missing predecessor' else
                     'alone' if r['gpu_alone'] else 'shared' for r in rows]
            work = sum(r['work_units'] for r, flag in zip(rows, flags) if flag != 'gap')
            seconds = sum(r['seconds'] for r, flag in zip(rows, flags) if flag == 'alone')
            total += seconds
            print(data, scene, *flags, work, f'{seconds:.3f}')
    print(f'07: GPU-alone subset only, sum of fit seconds {total:.3f}')


if __name__ == '__main__':
    timing()
    labels()
    field_change()
    forecast()
    carry_availability()
