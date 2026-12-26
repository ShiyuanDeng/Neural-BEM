"""investigator-fable's own reading of the labelled stuck-case run, from its committed files only. Nothing is solved.

    python read_run.py results/shape_uncertainty/2026-12-25_refit_stuck_cases_in_the_fixed_family > reading.txt

It recounts the candidates from the raw lines of attempts.csv.gz, and reads what report.md does not put side by side:
the lowest point of each case without a candidate at 1, 20 and 200 starts against the reference refit from the truth.
"""
import collections
import csv
import gzip
import json
import statistics as st
import sys

R = sys.argv[1]
LIMIT = dict(many=101.88, middle=55.76)
report = json.load(open(R+'/report.json'))
truth_side = json.load(gzip.open(R+'/references.json.gz'))
rows = list(csv.DictReader(gzip.open(R+'/attempts.csv.gz', 'rt')))
number = lambda row, key: float(row[key]) if row[key] not in ('', 'None') else 0.0
start_of = lambda row: int(row['name'].split('_')[1])
both = lambda point: max(point['S'], point['S_fine'])
table = {(x['seed'], x['layout']): x for x in report['table']}

print('1. CANDIDATES RECOUNTED FROM THE RAW LINES (a line with outcome "candidate" among the first k starts)')
lines = collections.defaultdict(list)
for row in rows:
    lines[(row['method'], row['layout'], int(row['seed']))].append(row)
for method in ('main', 'cold', 'small'):
    first = {}
    for (m, layout, seed), its in lines.items():
        if m == method:
            found = [start_of(x) for x in its if x['outcome'] == 'candidate' and start_of(x) < 20]
            first[(layout, seed)] = min(found) if found else None
    for k in (1, 2, 5, 10, 20):
        reached = [key for key, v in first.items() if v is not None and v < k]
        print(f'   {method:5s} {k:3d} starts: {len(reached):3d} of {len(first)} cases; MANY {sum(key[0] == "many" for key in reached)}, MIDDLE {sum(key[0] == "middle" for key in reached)}')
print('   report.json, main, settled pools:', [(b, n) for b, _, n in report['reach']['added']['main']])

print('\n2. THE 74 RETURNED CANDIDATES BESIDE THE TRUTH')
returns = report['returned_errors']
for key in ('area_error', 'image_error', 'area_ratio', 'permittivity_ratio'):
    v = sorted(x[key] for x in returns)
    print(f'   {key:18s} min {v[0]:.4f}  median {st.median(v):.4f}  max {v[-1]:.4f}')
print('   largest image errors:', [(x['seed'], x['layout'], round(x['area_error'], 3), round(x['image_error'], 3)) for x in sorted(returns, key=lambda x: -x['image_error'])[:3]])
print('   cases whose return is marked as not trusted:', sum(v['distrust'] not in (None, [], '') for v in table.values()), '; candidate groups that miss the tolerances:', len(report['flagged']))

print('\n3. THE CASES WITHOUT A CANDIDATE THROUGH 200 STARTS: THE LOWEST POINT OF A AGAINST THE REFERENCE FROM THE TRUTH')
facts = {(x['seed'], x['layout']): x for x in truth_side['facts']}
references = {(x['seed'], x['layout']): x for x in report['references'] if x['family'] == 'main'}
lowest = {}
for x in report['shown']:
    if x['method'] == 'main' and x['role'] == 'lowest point above the limit':
        for budget in x['budget'] if isinstance(x['budget'], list) else [x['budget']]:
            lowest[(x['seed'], x['layout'], budget)] = x
misses = sorted(key for key, v in table.items() if v['standings']['last'] != 'recovered')
print('   seed layout | truth passes, its S | lowest S at 1, 20, 200 starts | S of the reference refit | limit | of the point at 200: area error, image error, area ratio, permittivity ratio | gap of A | 9-number family: candidate, recovered')
kept = []
for key in misses:
    one, twenty, last, reference = lowest.get((*key, 1)), lowest[(*key, 20)], lowest[(*key, 200)], references[key]
    wider = table[key]['wider']
    print(f'   {key[0]} {key[1]:6s} | {str(table[key]["truth_passes"]):5s} {both(facts[key]):6.1f} | {both(one) if one else float("nan"):7.2f} {both(twenty):7.2f} {both(last):7.2f} | {reference["S"]:7.2f} {reference["outcome"]} | {LIMIT[key[1]]} |'
          f' {last["area_error"]:.3f} {last["image_error"]:.3f} {last["area_ratio"]:.3f} {last["permittivity_ratio"]:.3f} | {table[key]["gap"]:.3f} | {[(x["named_by"], x["candidate"], x["recovered"]) for x in wider]}')
    kept.append((key, one, twenty, last, reference))
print(f'   cases: {len(kept)}; whose truth passes: {sum(table[k]["truth_passes"] for k, *_ in kept)}')
print('   largest change of the lowest S from 20 to 200 starts:', max(abs(both(t)-both(l)) for _, _, t, l, _ in kept))
print('   cases with a point at 1 start:', sum(o is not None for _, o, *_ in kept), '; largest change from 1 to 20 starts among them:', max(abs(both(o)-both(t)) for _, o, t, _, _ in kept if o))
print('   of the', sum(table[k]['truth_passes'] for k, *_ in kept), 'cases whose truth passes: with that point from start 0:', sum(o is not None and table[k]['truth_passes'] for k, o, *_ in kept),
      '; without an allowed start at start 0:', [k for k, o, *_ in kept if o is None])
print('   another stationary point of the same case (after Codex\'s review), 113 MANY, attempts of starts 0 and 4: name, attempt, outcome, S, area in cm2')
for x in rows:
    if x['method'] == 'main' and (x['seed'], x['layout']) == ('113', 'many') and x['name'] in ('start_0000', 'start_0004'):
        print(f'      {x["name"]} {x["attempt"]:6s} {x["outcome"]}  S {number(x, "S"):.2f}  area {number(x, "area_cm2"):.2f}')
print('   largest difference between the reference refit and the lowest point at 200:', max(abs(r['S']-both(l)) for _, _, _, l, r in kept))
print('   reference outcomes:', collections.Counter(r['outcome'] for *_, r in kept))
over = sorted(both(l)/LIMIT[k[1]] for k, _, _, l, _ in kept)
print(f'   lowest S over the limit: min {over[0]:.3f}, median {st.median(over):.3f}, max {over[-1]:.3f}')
for key in ('area_error', 'image_error', 'area_ratio', 'permittivity_ratio'):
    v = sorted(l[key] for *_, l, _ in kept)
    print(f'   of the lowest point, {key:18s} min {v[0]:.4f}  median {st.median(v):.4f}  max {v[-1]:.4f}')
print('   such points inside both working tolerances (area error below 0.10, image error below 0.35):', sum(l['area_error'] < 0.10 and l['image_error'] < 0.35 for *_, l, _ in kept))
gaps = lambda keys: sorted(table[k]['gap'] for k in keys)
got = [k for k, v in table.items() if v['standings']['last'] == 'recovered']
print(f'   gap of A over the radius: without a candidate min {gaps(misses)[0]:.3f} median {st.median(gaps(misses)):.3f} max {gaps(misses)[-1]:.3f}; recovered min {gaps(got)[0]:.3f} median {st.median(gaps(got)):.3f} max {gaps(got)[-1]:.3f}')
print('   gap below 7% of the radius: family A in', sum(v['gap'] < 0.07 for v in table.values()), 'cases, the smaller family in', sum(v['gap_small'] < 0.07 for v in table.values()), 'of', len(table))
print('   the ten cases whose truth fails the check, with the truth\'s S:', sorted((k[0], k[1], round(both(f), 1), table[k]['standings']['last']) for k, f in facts.items() if not f['passes']))
print('   the 9-number family from the pool of 20: no candidate in', [(x['seed'], x['layout'], round(x['end']['S'], 1) if isinstance(x.get('end'), dict) and 'S' in x['end'] else None) for x in report['wider'] if 20 in x['named_by'] and not x['candidate']])

with_candidate = collections.defaultdict(set)
for x in rows:
    if x['method'] == 'main' and x['outcome'] == 'candidate' and start_of(x) < 20:
        with_candidate[(x['seed'], x['layout'])].add(x['name'])
counts = sorted(len(v) for v in with_candidate.values())
print(f'\n3b. MAIN, FIRST 20 STARTS: starts that end at a candidate, in the {len(counts)} cases that have one: sum {sum(counts)}, min {counts[0]}, median {st.median(counts)}, max {counts[-1]}, of 20 a case')

print('\n4. DEFAULT AGAIN: PASSING ENDS BY CASE, AND WHAT MAIN SAYS OF THE SAME CASE')
ends = collections.Counter((x['seed'], x['layout']) for x in report['default'])
for key, n in sorted(ends.items()):
    best = min((x for x in report['default'] if (x['seed'], x['layout']) == key), key=lambda x: x['S'])
    print(f'   {key[0]} {key[1]:6s}: {n:2d} of 20 ends pass; the lowest: S {best["S"]:.1f}, area error {best["area_error"]:.3f}, image error {best["image_error"]:.3f}; main: {table[key]["standings"]["first"]}, first budget {table[key]["first_budget"]}')
print('   ends:', sum(ends.values()), 'in', len(ends), 'cases; lines of default again:', collections.Counter(x['outcome'] for x in rows if x['method'] == 'default'))

checks = json.load(gzip.open(R+'/checks.json.gz'))
print('\n4b. LOCAL CHECKS, EVERY METHOD AND THE 9-NUMBER FAMILY (checks.json.gz)')
print('   records:', len(checks), '; by family and verdict "minimum":', sorted(collections.Counter((len(x['family']), x['minimum']) for x in checks).items()), '; reasons of a failed check:', collections.Counter(x['reason'] for x in checks if not x['minimum']))
print('   of the points that pass: at or below the limit', sum(x['minimum'] and max(x['S'], x['S_fine']) <= LIMIT['many' if x['count'] == 80 else 'middle'] for x in checks), ', above it', sum(x['minimum'] and max(x['S'], x['S_fine']) > LIMIT['many' if x['count'] == 80 else 'middle'] for x in checks))

print('\n5. THE CONTROL')
control = report['control']
print('   cases by outcome:', collections.Counter((x['layout'], x['outcome']) for x in control))
print('   candidate groups a case:', collections.Counter(len(x['candidates']) for x in control))
groups = [g for x in control for g in x['candidates']]
print(f'   groups: {len(groups)}; distance to the reference group, in its standard deviations: max {max(g["distance"] for g in groups):.2e}; area ratio to the reference: {min(g["area_ratio_to_reference"] for g in groups):.6f} to {max(g["area_ratio_to_reference"] for g in groups):.6f}')
print('   groups inside both working tolerances beside the truth (after Codex\'s review):', sum(g['area_error'] < 0.10 and g['image_error'] < 0.35 for g in groups), 'of', len(groups))
for x in control:
    for g in x['candidates']:
        if not (g['area_error'] < 0.10 and g['image_error'] < 0.35):
            print(f'      outside: {x["seed"]} {x["layout"]} {g["name"]}: S {g["S"]:.2f}, area error {g["area_error"]:.3f}, image error {g["image_error"]:.3f}; its reference {x["reference"]["first"]}: area error {x["reference"]["area_error"]:.3f}, image error {x["reference"]["image_error"]:.3f}')
print('   lines:', collections.Counter(x['outcome'] for x in rows if x['method'] == 'control'))

print('\n6. TIME OF SINGLE TASKS')
for layout in ('many', 'middle'):
    s = sorted(number(x, 'seconds') for x in rows if x['method'] == 'main' and x['layout'] == layout and start_of(x) < 20)
    print(f'   main, step 1 only, {layout:6s} attempts {len(s):5d}  mean {sum(s)/len(s):6.2f} s  median {st.median(s):5.2f}  share of the time in the slowest 1%: {sum(s[int(.99*len(s)):])/sum(s):.2f}')
for method in ('main', 'cold', 'small', 'default', 'control'):
    for layout in ('many', 'middle'):
        s = sorted(number(x, 'seconds') for x in rows if x['method'] == method and x['layout'] == layout)
        print(f'   {method:8s} {layout:6s} records {len(s):5d}  mean {sum(s)/len(s):6.2f} s  median {st.median(s):5.2f}  95th {s[int(.95*len(s))]:6.1f}  max {s[-1]:6.0f}  share of the time in the slowest 1%: {sum(s[int(.99*len(s)):])/sum(s):.2f}')
    slow = max((x for x in rows if x['method'] == method), key=lambda x: number(x, 'seconds'))
    print(f'      slowest: seed {slow["seed"]} {slow["layout"]} {slow["name"]} {slow["attempt"]}, {slow["outcome"]}, {number(slow, "seconds"):.0f} s' + ('' if method == 'default' else f', area {number(slow, "area_cm2"):.4g} cm2, permittivity {number(slow, "permittivity"):.4g}'))
tasks, work = collections.defaultdict(float), collections.defaultdict(float)
for x in rows:
    if x['method'] == 'main':
        tasks[(x['seed'], x['layout'], x['name'])] += number(x, 'seconds')
        work[(x['seed'], x['layout'], x['name'])] += number(x, 'factorisations')+number(x, 'fine_factorisations')
for layout in ('many', 'middle'):
    one = [v for k, v in tasks.items() if k[1] == layout and int(k[2].split('_')[1]) < 20]
    two = [v for k, v in tasks.items() if k[1] == layout and int(k[2].split('_')[1]) >= 20]
    print(f'   main, seconds a start (both attempts): {layout} step 1 {sum(one)/len(one):.2f} over {len(one)}; step 2 {sum(two)/len(two):.2f} over {len(two)}')
zero = [(tasks[(str(k[0]), k[1], 'start_0000')], work[(str(k[0]), k[1], 'start_0000')]) for k, v in table.items() if v['first_budget'] == 1]
print(f'   the {len(zero)} cases with a candidate from start 0: its refit took mean {sum(a for a, _ in zero)/len(zero):.2f} s (max {max(a for a, _ in zero):.1f}) and {sum(b for _, b in zero)/len(zero):.0f} factorisations (median {st.median(b for _, b in zero):.0f}), without the local check')
