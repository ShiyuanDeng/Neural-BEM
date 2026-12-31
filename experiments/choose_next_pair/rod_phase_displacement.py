"""58. Direct rotation-phase measurements on the non-reserved Fresnel rows.

Run from the checkout root in gf5. No solver, fitted return, reference
position, target radius or material enters this calculation.
"""
from hashlib import sha256
from pathlib import Path
import csv
import json

import numpy as np

BASE = Path('results/active_sensing')
OUT = BASE / '2026-12-31_measure_rod_displacement_from_phase'
PUBLIC = Path.home() / 'neural_bem_external/CC-CSI/FresnelData/The_first_opus'
FILES = BASE / '2026-12-31_check_fresnel_rod_reference/supplements.json'
MASK = BASE / '2026-12-31_test_slider_release_on_measured_rod/settings.json'
FREQ = {'8f': range(1, 9), '4f': [4, 8, 12, 16]}
STEP = np.deg2rad(10)
CHORD = 2*np.sin(STEP/2)
MID = STEP*(np.arange(36)+.5)
TANGENT = 1j*np.exp(1j*MID)
GAPS = tuple(range(-175, -55, 5)) + tuple(range(60, 181, 5))
C_MM_NS = 299.792458
LABELS = {'label': 0., 'tx_minus_2p5': -2.5}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def key(view, gap):
    return view+1, (2*view + gap//5) % 72 + 1


def acquire(tag, reserved):
    path = PUBLIC / f'dielTM_dec{tag}.txt'
    meta = json.loads(FILES.read_text())[path.name]
    assert digest(path) == meta['sha256']
    keep = {key(v, g) for v in range(36) for g in GAPS} - reserved
    assert len(keep) == 1620
    table = {f: {} for f in FREQ[tag]}
    skipped = set()
    with path.open('rb') as fp:
        for row in fp:
            if not row.strip():
                continue
            i, j, f, fields = row.split(None, 3)
            pair, freq = (int(i), int(j)), int(f)
            if pair in reserved:
                skipped.add((freq, pair))
                continue
            assert pair in keep and pair not in table[freq]
            re, im, r0, i0 = map(float, fields.split())
            table[freq][pair] = (complex(re, im), complex(r0, i0))
    assert skipped == {(f, k) for f in table for k in reserved}
    assert all(rows.keys() == keep for rows in table.values())
    assert meta['rows'] == len(table)*len(keep)+len(skipped)
    return table, dict(file=path.name, sha256=meta['sha256'], skipped=len(skipped),
                       decoded=len(table)*len(keep), reserved_fields_decoded=0)


def compare_tables(a, b):
    """Compare common-frequency readings without assuming repeated acquisitions."""
    assert a.keys() == b.keys()
    x, y = (np.asarray([rows[k] for k in sorted(a)]) for rows in [a, b])
    report = {'pairs': len(a), 'identical_four_columns': int(np.all(x == y, axis=1).sum())}
    for name, p, q in [('total', x[:, 0], y[:, 0]), ('incident', x[:, 1], y[:, 1]),
                       ('scattered', x[:, 0]-x[:, 1], y[:, 0]-y[:, 1])]:
        report[name] = dict(equal=int((p == q).sum()),
                            norm_difference_over_8f=float(np.linalg.norm(p-q)/np.linalg.norm(p)))
    return report


def rotation(rows, gap, normalized):
    """Stay at fixed signed nominal separation while both bearings turn."""
    values = np.full(36, np.nan + 1j*np.nan)
    for v in range(36):
        pair = key(v, gap)
        if pair not in rows:
            continue
        total, inc = rows[pair]
        scale = rows[key(v, 180)][1] if normalized else 1.
        if scale:
            values[v] = (total-inc)/scale
    return values


def increments(z):
    ok = np.isfinite(z) & (abs(z) > 0)
    allowed = ok & np.roll(ok, -1)
    change = np.angle(np.roll(z, -1)[allowed]*z[allowed].conj())
    return allowed, change


def harmonic(axis, change):
    """Return the two real quadratures. Correct nonuniform sampling on deletion."""
    x, y = axis.real, axis.imag
    xx, yy, xy = x@x, y@y, x@y
    den = xx*yy-xy**2
    assert den > 0
    a, b = x@change, y@change
    return ((a*yy-b*xy) + 1j*(b*xx-a*xy))/den


def bearing_sum(gap, tx):
    return np.exp(1j*np.deg2rad(tx)) + np.exp(1j*np.deg2rad(gap))


def project(h, f, gap, tx):
    """Phase quadratures to mm. No estimate when the two directions cancel."""
    w = bearing_sum(gap, tx)
    if abs(w) < 1.e-12:
        return None, None
    scale = 2*np.pi*f/C_MM_NS*CHORD
    return h/(scale*w.conjugate()), np.pi/(scale*abs(w))


def measure(tag, f, rows, gap, normalize):
    z = rotation(rows, gap, normalize)
    mask, phase = increments(z)
    axis = TANGENT[mask]
    assert np.isfinite(z).sum() == (36 if gap % 10 == 0 else 30)
    h = harmonic(axis, phase)
    residual = phase - (axis.conj()*h).real
    group = ('complete' if gap % 10 == 0 else 'partial') if abs(gap) <= 120 else 'near_opposition'
    record = dict(file=tag, ghz=f, gap_deg=gap, phase='opposite' if normalize else 'raw',
                  group=group, views=int(np.isfinite(z).sum()), zero=int((z == 0).sum()),
                  increments=len(phase), min_magnitude=np.nanmin(abs(z)),
                  median_magnitude=np.nanmedian(abs(z)), max_abs_increment_rad=max(abs(phase)),
                  cycle_turns=int(round(phase.sum()/(2*np.pi))) if mask.all() else None,
                  first_real_rad=h.real, first_imag_rad=h.imag, first_amplitude_rad=abs(h),
                  residual_rms_rad=np.sqrt(np.mean(residual**2)))
    for label, tx in LABELS.items():
        pos, limit = project(h, f, gap, tx)
        record[label+'_wrap_limit_mm'] = limit
        for field, value in zip(['x', 'y', 'distance'], [None]*3 if pos is None else
                                [pos.real, pos.imag, abs(pos)]):
            record[f'{label}_{field}_mm'] = value
    # A 60-degree sector of midpoints is omitted at a time for complete gaps.
    if group == 'complete':
        for i in range(6):
            use = np.flatnonzero(mask)//6 != i
            record[f'omit_{i}_amplitude_rad'] = abs(harmonic(axis[use], phase[use]))
    return record


def summarize(block, label):
    distance = label+'_distance_mm'
    primary = [r for r in block if r['group'] == 'complete']
    partial = [r for r in block if r['group'] == 'partial']
    other = [r for r in block if r['group'] == 'near_opposition' and r[distance] is not None]
    assert (len(primary), len(partial)) == (14, 12)
    ranked = sorted(primary, key=lambda r: r['median_magnitude'])
    weak, strong = ranked[:7], ranked[7:]

    def med(group, name=distance):
        return np.median([r[name] for r in group])

    f = primary[0]['ghz']
    dropped = [np.median([abs(project(r[f'omit_{i}_amplitude_rad'], f, r['gap_deg'],
                                     LABELS[label])[0]) for r in primary]) for i in range(6)]
    p25, p75 = np.percentile([r[distance] for r in primary], [25, 75])
    return dict(file=primary[0]['file'], ghz=f, phase=primary[0]['phase'], angles=label,
                distance_mm=med(primary), q25_mm=p25, q75_mm=p75,
                median_x_mm=med(primary, label+'_x_mm'), median_y_mm=med(primary, label+'_y_mm'),
                negative_mm=med([r for r in primary if r['gap_deg'] < 0]),
                positive_mm=med([r for r in primary if r['gap_deg'] > 0]),
                partial_mm=med(partial), near_opposition_mm=med(other),
                weak_mm=med(weak), strong_mm=med(strong),
                weak_median_signal=med(weak, 'median_magnitude'),
                strong_median_signal=med(strong, 'median_magnitude'),
                weak_rms_rad=med(weak, 'residual_rms_rad'),
                strong_rms_rad=med(strong, 'residual_rms_rad'),
                omit_sector_low_mm=min(dropped), omit_sector_high_mm=max(dropped),
                smallest_wrap_limit_mm=min(r[label+'_wrap_limit_mm'] for r in primary),
                largest_increment_rad=max(r['max_abs_increment_rad'] for r in primary),
                nonzero_cycles=sum(r['cycle_turns'] not in (0, None) for r in primary),
                incomplete_cycles=sum(r['cycle_turns'] is None for r in primary),
                max_residual_rms_rad=max(r['residual_rms_rad'] for r in primary),
                median_residual_rms_rad=med(primary, 'residual_rms_rad'))


def check_projection(reserved):
    """Algebra only. Known quadratures through both masks, signs, and angle mappings."""
    point = 7.2-12.3j
    maximum = 0.
    for tx in LABELS.values():
        for gap in GAPS:
            if gap == 180 and tx == 0:
                assert project(1, 8, gap, tx) == (None, None)
                continue
            alpha = STEP*np.arange(36)
            directions = np.exp(1j*(alpha+np.deg2rad(tx))) + np.exp(1j*(alpha+np.deg2rad(gap)))
            phase = 2*np.pi*8/C_MM_NS*(directions.real*point.real+directions.imag*point.imag)
            z = (3+2j)*np.exp(1j*phase)
            z[[key(v, gap) in reserved for v in range(36)]] = np.nan
            mask, delta = increments(z)
            assert mask.sum() == (36 if gap % 10 == 0 else 24)
            h = harmonic(TANGENT[mask], delta)
            np.testing.assert_allclose(h, 2*np.mean(TANGENT[mask]*delta), atol=1e-14)
            recovered, _ = project(h, 8, gap, tx)
            maximum = max(maximum, abs(point-recovered))
    assert maximum < 1e-10
    return maximum


def write_csv(name, rows):
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with (OUT / name).open('w', newline='') as out:
        w = csv.DictWriter(out, fieldnames=columns, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    reserved = set(map(tuple, json.loads(MASK.read_text())['held']))
    assert len(reserved) == 144 and reserved == {
        (i, j) for i in range(1, 37) for j in range(1, 73)
        if i % 6 == 2 and j % 2 == 0 and 60 <= (5*(j-1)-10*(i-1)) % 360 <= 300}
    checks = dict(mask=str(MASK), mask_sha256=digest(MASK), reserved_keys=len(reserved),
                  synthetic_projection_error_mm=check_projection(reserved),
                  script_sha256=digest(Path(__file__)), tables={})
    tables = {}
    for tag in FREQ:
        tables[tag], checks['tables'][tag] = acquire(tag, reserved)
    checks['overlap'] = {f: compare_tables(tables['8f'][f], tables['4f'][f]) for f in (4, 8)}
    gaps, summary = [], []
    for tag, frequencies in tables.items():
        for f, rows in frequencies.items():
            for normalized in (False, True):
                block = [measure(tag, f, rows, gap, normalized) for gap in GAPS]
                gaps.extend(block)
                summary.extend(summarize(block, label) for label in LABELS)
    checks['zero_scattered'] = sum(r['zero'] for r in gaps if r['phase'] == 'raw')
    checks['zero_opposite_incident'] = sum(rows[key(v, 180)][1] == 0 for table in tables.values()
                                           for rows in table.values() for v in range(36))
    assert all(r['increments'] == (36 if r['gap_deg'] % 10 == 0 else 24)
               for r in gaps if r['zero'] == 0)
    OUT.mkdir(exist_ok=True)
    write_csv('gaps.csv', gaps)
    write_csv('summary.csv', summary)
    (OUT / 'checks.json').write_text(json.dumps(checks, indent=2, allow_nan=False)+'\n')
    print(f'{len(gaps)} gap rows, {len(summary)} summaries. See {OUT}.')


if __name__ == '__main__':
    main()
