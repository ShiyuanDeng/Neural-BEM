"""Audit a matched, single-budget synthetic comparison. Python 3.9+, NumPy, SciPy.
See SCORING.md. No solver or external service is called.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path
import numpy as np
from scipy.stats import beta

REQUIRED = ('case_id', 'method', 'status', 'iou', 'rel_q', 'boundary95',
            'pairs', 'reads', 'seconds', 'factors', 'rhs')
STATUS = {'ok', 'invalid', 'timeout', 'error'}


def load_csv(path, keys):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        if not set(keys).issubset(fields) or len(fields) != len(set(fields)):
            raise ValueError(f'{path} needs unique columns including {keys}')
        result = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f'{path} malformed line {reader.line_num}')
            result.append({k: v.strip() for k, v in row.items()})
        return result


def prepare(plan, rows, methods, pair_cap, read_cap, time_cap):
    if min(pair_cap, read_cap, time_cap) <= 0 or not math.isfinite(time_cap):
        raise ValueError('Caps must be finite and positive')
    cases = {}
    for r in plan:
        c, s = r['case_id'], r['shape_id']
        if not c or not s or c in cases:
            raise ValueError(f'Blank or duplicate planned case {c!r}')
        cases[c] = s
    if not cases:
        raise ValueError('Empty plan')
    chosen = {m: {} for m in methods}
    for r in rows:
        m, c = r['method'], r['case_id']
        if not m or c not in cases:
            raise ValueError(f'Unknown case or blank method in {m}/{c}')
        if m not in chosen:
            continue
        if c in chosen[m]:
            raise ValueError(f'Duplicate {m}/{c}')
        def num(key, integer=False):
            x = int(r[key]) if integer else float(r[key])
            if not math.isfinite(x) or x < 0:
                raise ValueError(f'Bad {key} for {m}/{c}')
            return x
        pairs, reads, factors, rhs = (num(k, True) for k in ('pairs','reads','factors','rhs'))
        sec = num('seconds')
        if pairs > pair_cap or reads > read_cap or pairs > reads or (reads and not pairs):
            raise ValueError(f'Exposure count or cap violation {m}/{c}')
        if r['status'] not in STATUS:
            raise ValueError(f'Unknown status for {m}/{c}')
        ok = r['status'] == 'ok'
        if ok and sec > time_cap:
            raise ValueError(f'Late result cannot be marked ok for {m}/{c}')
        if ok:
            iou, q, b = (num(k) for k in ('iou', 'rel_q', 'boundary95'))
            if iou > 1:
                raise ValueError(f'IoU exceeds 1 for {m}/{c}')
            e = 1 - iou
        else:
            e, q, b = 1., np.nan, np.nan
        failed = not ok or e >= .25 or q > .20
        chosen[m][c] = (e, float(failed), sec, reads, pairs, factors, rhs,
                        float(not ok), q, b)
    ids = sorted(cases)
    shape_ids, idx = np.unique([cases[c] for c in ids], return_inverse=True)
    for m in chosen:
        missing = set(ids) - chosen[m].keys()
        if missing:
            raise ValueError(f'{m} missing {len(missing)} planned rows, e.g. {min(missing)}')
        chosen[m] = np.asarray([chosen[m][c] for c in ids], dtype=float)
    return chosen, idx, len(shape_ids)


def analyze(plan, rows, base, candidate, positions, pair_cap, read_cap, time_cap,
            reps=5000, seed=20261231, level=.95):
    if not base or not candidate or base == candidate:
        raise ValueError('Select two different methods')
    if positions and (len(positions) != 4 or len(set(positions)) != 4):
        raise ValueError('Interaction needs four distinct names ordered 00 10 01 11')
    if not 0 < level < 1 or reps < 100:
        raise ValueError('Use a confidence level in (0,1) and at least 100 replicates')
    methods = list(dict.fromkeys([base, candidate] + list(positions)))
    data, idx, n = prepare(plan, rows, methods, pair_cap, read_cap, time_cap)
    sizes = np.bincount(idx)
    def cluster(x):
        return np.bincount(idx, weights=x)/sizes
    def stats(x):
        return [float(np.median(x)), float(np.quantile(x, .90))]
    def valid_mean(x):
        return float(np.nanmean(x)) if np.isfinite(x).any() else None
    summary = {}
    for m, arr in data.items():
        e, f, sec, r, p, lu, rhs, invalid, q, b = arr.T
        summary[m] = dict(mean_E=float(cluster(e).mean()), E_p50_p90=stats(e),
            failure_rate=float(cluster(f).mean()), n_failures=int(f.sum()),
            n_invalid_or_missing_result=int(invalid.sum()),
            seconds_p50_p90=stats(sec), mean_seconds=float(cluster(sec).mean()),
            mean_reads=float(cluster(r).mean()), mean_pairs=float(cluster(p).mean()),
            mean_factorizations=float(cluster(lu).mean()), mean_rhs=float(cluster(rhs).mean()),
            valid_only_mean_rel_q=valid_mean(q), valid_only_mean_boundary95=valid_mean(b))
    a, b = data[base], data[candidate]
    series = {
        'gain_E': cluster(a[:,0]-b[:,0]),
        'extra_failure_rate': cluster(b[:,1]-a[:,1]),
        'seconds_saved': cluster(a[:,2]-b[:,2]),
        'reads_saved': cluster(a[:,3]-b[:,3])
    }
    if positions:
        e00,e10,e01,e11 = [data[m][:,0] for m in positions]
        series['interaction_E'] = cluster(e10+e01-e00-e11)
    X = np.stack(list(series.values()), axis=1)
    boot = None
    if n >= 2:
        rng = np.random.default_rng(seed)
        boot = np.empty((reps,X.shape[1]))
        for start in range(0,reps,128):
            take = min(128,reps-start)
            boot[start:start+take] = X[rng.integers(n,size=(take,n))].mean(axis=1)
    differences = {}
    tail = (1-level)/2
    for j, (key, x) in enumerate(series.items()):
        ci = None if boot is None else np.quantile(boot[:,j],[tail,1-tail]).tolist()
        differences[key] = dict(mean=float(x.mean()), interval=ci)
    def percent(k):
        ref = cluster(a[:,k]).mean()
        return None if ref == 0 else 100*float(1-cluster(b[:,k]).mean()/ref)
    harmed = int((cluster((b[:,1] > a[:,1]).astype(float)) > 0).sum())
    bound = 1. if harmed == n else float(beta.ppf(1-tail,harmed+1,n-harmed))
    warnings = []
    if n < 32:
        warnings.append('Small number of independent shapes. Use as a diagnostic.')
    if np.ptp(sizes):
        warnings.append('Unequal repeats. Means weight shapes equally, quantiles pool cases.')
    if harmed < 5 or np.ptp(series['extra_failure_rate']) == 0:
        warnings.append('Sparse adverse events. Do not infer safety from a narrow bootstrap interval.')
    if (a[:,2] > time_cap).any() or (b[:,2] > time_cap).any():
        warnings.append('Overrun detected on unsuccessful rows. Investigate enforcement before claims.')
    return dict(base=base, candidate=candidate, cases=len(idx), independent_shapes=n,
        caps=dict(pairs=pair_cap,reads=read_cap,seconds=time_cap),
        bootstrap=dict(confidence=level, reps=reps, seed=seed, unit='base shape'),
        methods=summary, differences=differences,
        relative_percent=dict(gain_E=percent(0),time_saved=percent(2),reads_saved=percent(3)),
        interaction_00_10_01_11=list(positions),
        adverse_shapes=harmed, iid_harmed_shape_upper_bound=bound, warnings=warnings)


def self_test():
    plan = [dict(case_id=str(i),shape_id=s) for i,s in enumerate(['x','x','y'])]
    rows = []
    for name, losses in [('a',[.2,.2,.4]),('p',[.18,.18,.38]),
                         ('o',[.15,.15,.35]),('j',[.1,.1,.2])]:
        for c,e in enumerate(losses):
            rows.append(dict(case_id=str(c),method=name,status='ok',iou=str(1-e),
                rel_q='.1',boundary95='.05',pairs='3',reads='8',seconds='2',factors='11',rhs='28'))
    def calc(rs):
        return analyze(plan,rs,'a','j',['a','p','o','j'],5,25,3,200,37)
    v = calc(rows)
    assert v['independent_shapes']==2 and v['cases']==3
    assert np.isclose(v['differences']['gain_E']['mean'],.15)
    assert np.isclose(v['differences']['interaction_E']['mean'],.08)
    assert v==calc(list(reversed(rows)))
    fail = rows[:-1]+[dict(rows[-1], status='timeout', iou='',rel_q='',boundary95='')]
    assert np.isclose(calc(fail)['methods']['j']['mean_E'],.55)
    for rs in (rows[:-1], rows+[rows[0]], *[rows[:-1]+[dict(rows[-1],**change)]
            for change in [dict(pairs='6'),dict(reads='26'),dict(seconds='4'),
                           dict(iou='NaN'),dict(rel_q='-1'),dict(case_id='absent')]]):
        try:
            calc(rs)
        except ValueError:
            continue
        raise AssertionError('Invalid data were accepted')
    print('PASS: matched cases, cluster weights, interaction, deterministic intervals, failure penalty and audit checks.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test',action='store_true')
    for k in ('plan','rows','base','candidate'):
        parser.add_argument('--'+k)
    parser.add_argument('--interaction',nargs=4,default=[],metavar=('M00','M10','M01','M11'))
    parser.add_argument('--pairs',type=int,default=5)
    parser.add_argument('--reads',type=int,default=25)
    parser.add_argument('--seconds',type=float)
    parser.add_argument('--reps',type=int,default=5000)
    parser.add_argument('--seed',type=int,default=20261231)
    parser.add_argument('--level',type=float,default=.95)
    args=parser.parse_args()
    if args.self_test:
        return self_test()
    if not all((args.plan,args.rows,args.base,args.candidate,args.seconds)):
        parser.error('Supply --plan, --rows, --base, --candidate and --seconds')
    result = analyze(load_csv(args.plan,('case_id','shape_id')),load_csv(args.rows,REQUIRED),
        args.base,args.candidate,args.interaction,args.pairs,args.reads,args.seconds,
        args.reps,args.seed,args.level)
    json.dump(result,sys.stdout,indent=2,allow_nan=False)
    print()


if __name__ == '__main__':
    try:
        main()
    except (ValueError,OSError,csv.Error) as err:
        sys.exit(f'Audit failed: {err}')
