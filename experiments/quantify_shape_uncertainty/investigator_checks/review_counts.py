"""Recount of the numbers in Codex's review of the results, from the committed tables and E2's fits table (no truth)."""
import csv, gzip, json, sys
from collections import Counter, defaultdict
R = sys.argv[1]
E2 = 'results/active_sensing/2026-12-23_tell_missed_from_ambiguous'
allrows = list(csv.DictReader(gzip.open(R+'/refits.csv.gz', 'rt')))
rows = [r for r in allrows if r['family'] == 'A' and 'label' in r['pools']]
labels = {(c['seed'], c['layout']): c['outcome'] for c in json.load(open(E2+'/labels.json'))['cases'] if 'outcome' in c}
LIMIT = {'few': 31.410, 'middle': 55.758, 'many': 101.879}       # 95% point of chi-square with N degrees
pool = defaultdict(list)
for r in rows:
    pool[int(r['seed']), r['layout']].append(r)
f = lambda r, k: float(r[k])

print('1. FEW 124 and edges that pass the misfit limit at both resolutions, 1.3 or more from the candidate in area')
for key, ends in sorted(pool.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    cand = [r for r in ends if r['final_outcome'] == 'candidate']
    if not cand:
        continue
    best = min(cand, key=lambda r: f(r, 'S')); S, A = f(best, 'S'), f(best, 'area_cm2')
    edges = [r for r in ends if r['final_outcome'] == 'edge' and r['S'] and r['S_fine']]
    passing = [r for r in edges if f(r, 'S') <= LIMIT[key[1]] and f(r, 'S_fine') <= LIMIT[key[1]] and max(f(r, 'area_cm2')/A, A/f(r, 'area_cm2')) >= 1.3]
    if edges:
        print(f'   {key[0]} {key[1]}: candidate S {S:.3f}, area {A:.3f} cm2; edges {len(edges)}, passing and 1.3 apart {len(passing)}',
              '| their S %.3f to %.3f, fine %.3f to %.3f, area %.3f to %.3f' % (min(f(r, 'S') for r in passing), max(f(r, 'S') for r in passing), min(f(r, 'S_fine') for r in passing),
                 max(f(r, 'S_fine') for r in passing), min(f(r, 'area_cm2') for r in passing), max(f(r, 'area_cm2') for r in passing)) if passing else '')
r = next(r for r in pool[124, 'few'] if r['name'] == 'start_0196')
print('   FEW 124 start_0196:', r['final_outcome'], 'area', r['area_cm2'], 'S', r['S'], 'fine', r['S_fine'], 'stored S', r['stored_S'], 'stored area', r['stored_area_cm2'])

print('2. The rivals')
stop = {}
with gzip.open(E2+'/fits.csv.gz', 'rt') as fh:
    rd = csv.DictReader(fh); cols = rd.fieldnames
    for x in rd:
        stop[int(x['seed']), x['layout'], x.get('name') or x.get('start') or x.get('fit')] = x
print('   columns of E2 fits:', cols[:24])
twelve = {}; split_all = Counter(); split_close = Counter(); nrv = 0
for key, ends in pool.items():
    if labels[key] != 'ambiguous':
        continue
    cand = [r for r in ends if r['final_outcome'] == 'candidate']
    if not cand:
        continue
    best = min(cand, key=lambda r: f(r, 'S')); S, A = f(best, 'S'), f(best, 'area_cm2')
    riv = [r for r in ends if max(f(r, 'stored_area_cm2')/A, A/f(r, 'stored_area_cm2')) >= 1.3]
    nrv += len(riv); split_all.update(r['final_outcome'] for r in riv)
    close = [r for r in riv if f(r, 'stored_S') - S <= 3.84]
    split_close.update(r['final_outcome'] for r in close)
    if riv:
        b = min(riv, key=lambda r: f(r, 'stored_S'))
        if f(b, 'stored_S') - S <= 3.84:
            twelve[key] = (b['name'], b['final_outcome'], round(f(b, 'stored_S') - S, 2), Counter(r['final_outcome'] for r in close))
print('   rivals', nrv, dict(split_all), '| close or better', sum(split_close.values()), dict(split_close))
for key, v in sorted(twelve.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    print('   best rival of', key[0], key[1], *v[:3], '| close or better in the case:', dict(v[3]))
print('   best rivals by outcome:', dict(Counter(v[1] for v in twelve.values())))

# how E2's stored fits of the rivals stopped
by = {}
with gzip.open(E2+'/fits.csv.gz', 'rt') as fh:
    for x in csv.DictReader(fh):
        by[int(x['seed']), x['layout'], int(x['index'])] = x
def e2_fit(key, name):
    return by.get((key[0], key[1], int(name.rsplit('_', 1)[1]))) if name.startswith('start_') else None
stops = Counter(); best_stops = Counter(); missing = 0
for key, ends in pool.items():
    if labels[key] != 'ambiguous':
        continue
    cand = [r for r in ends if r['final_outcome'] == 'candidate']
    if not cand:
        continue
    A = f(min(cand, key=lambda r: f(r, 'S')), 'area_cm2')
    for r in ends:
        if max(f(r, 'stored_area_cm2')/A, A/f(r, 'stored_area_cm2')) >= 1.3:
            x = e2_fit(key, r['name'])
            if x is None:
                missing += 1; continue
            stops[x['stop']] += 1
            if key in twelve and twelve[key][0] == r['name']:
                best_stops[x['stop']] += 1
print('   how E2 stopped the rivals:', dict(stops), '| not matched', missing, '| the 12 best:', dict(best_stops))

print('3. Check D')
fam = json.load(open(R+'/summary.json'))['families_by_case']
print('   FEW samples with a candidate:', sum(bool(c['D']['groups']) for c in fam if c['sampled']), 'of', sum(c['sampled'] for c in fam),
      '| trusted in D:', [(c['seed'], c['layout'], c['D']['outcomes']) for c in fam if c['D'].get('trusted')])
full = [c for c in fam if not c['sampled']]
print('   read in full:', len(full), '| with a candidate', sum(bool(c['D']['groups']) for c in full), '| trusted', sum(bool(c['D'].get('trusted')) for c in full),
      '| complete', [(c['seed'], c['layout']) for c in full if c['D']['status'] == 'complete'])
agree = [c for c in full if c['row_agrees']]
print('   rows agree:', len(agree), '| both row 5:', sum(c['A']['row'] == 5 and c['D']['row'] == 5 for c in agree), '| the others:', [(c['seed'], c['layout'], c['A']['row']) for c in agree if c['A']['row'] != 5])
print('   D narrower than A:', [(c['seed'], c['layout'], round(c['A']['width'], 5), round(c['D']['width'], 5)) for c in fam if c['D'].get('width') and c['A'].get('width') and c['D']['width'] < c['A']['width']])
c = next(c for c in fam if (c['seed'], c['layout']) == (163, 'middle')); print('   MIDDLE 163 widths A, D:', round(c['A']['width'], 5), round(c['D']['width'], 5))
C = json.load(open(R+'/summary.json'))['C_by_case']
cc = [c for c in C if c['outcome'] == 'candidate']
print('   check C: keys', list(cc[0]['A'].keys())[:8], '| narrower than A:', sum(c['C']['width'] < c['A']['width'] for c in cc if c['C'].get('width') and c['A'].get('width')), 'of', len(cc))

print('4. Work and counts')
w = json.load(open(R+'/work.json'))
parts = ('label_refits', 'rule_refits', 'retries', 'checks', 'family_c', 'family_d', 'retries_d', 'checks_d')
fit = sum(v['fit']['factorisations'] for p in parts for v in w[p].values() if 'fit' in v); fine = sum(v['fine']['factorisations'] for p in parts for v in w[p].values() if 'fine' in v)
secs = sum(v.get('seconds', 0) for p in parts for v in w[p].values())
print('   factorisations: fit', fit, 'fine', fine, 'all', fit+fine, '| core-hours %.2f' % (secs/3600), '| FEW in A %.2f' % ((w['label_refits']['few']['seconds']+w['rule_refits']['few']['seconds'])/3600),
      '| D on MIDDLE %.2f' % (w['family_d']['middle']['seconds']/3600))
d = [r for r in allrows if r['family'] == 'D' and r['layout'] == 'middle' and r['final_outcome'] == 'edge']
print('   D MIDDLE edges', len(d), 'core-hours %.2f' % (sum(f(r, 'seconds') for r in d)/3600), 'over 100 s:', sum(f(r, 'seconds') > 100 for r in d), 'longest %.2f' % max(f(r, 'seconds') for r in d))
other = [r for r in allrows if r['family'] == 'A' and 'label' not in r['pools'] and r['final_outcome'] == 'minimum that fails the check']
print('   rule\'s other ends above the limit:', len(other), dict(Counter(r['layout'] for r in other)), [(r['seed'], r['layout'], r['name']) for r in other if r['layout'] != 'many'])

print('5 and suggestions')
S = json.load(gzip.open(R+'/spreads.json.gz', 'rt'))
import statistics
for lay in ('few', 'middle', 'many'):
    v = [x['half_width_log_area'] for x in S if x['layout'] == lay and x['status'] == 'complete']; t = [x['half_width_log_area'] for x in S if x['layout'] == lay and x['status'] == 'complete' and x['trusted']]
    print('   %s complete %d median half-width %.4f | trusted %d median %.4f' % (lay, len(v), statistics.median(v), len(t), statistics.median(t)))
trusted = {(x['seed'], x['layout']) for x in S if x['trusted']}
C1, C8 = 3.841458820694124, 15.50731305586545
for lay in ('few', 'middle', 'many'):
    e = [r for r in rows if r['layout'] == lay]; g = [f(r, 'gap_stored') for r in e]; gt = [f(r, 'gap_stored') for r in e if (int(r['seed']), lay) in trusted]
    print('   %s stored gaps: above the 95%% point for 1: %d (literal 3.84: %d); for 8: %d (literal 15.51: %d) of %d | trusted pools: %d and %d of %d' % (
        lay, sum(x > C1 for x in g), sum(x > 3.84 for x in g), sum(x > C8 for x in g), sum(x > 15.51 for x in g), len(g), sum(x > C1 for x in gt), sum(x > C8 for x in gt), len(gt)))
    o = Counter(r['final_outcome'] for r in e if (int(r['seed']), lay) in trusted)
    print('      outcomes of the label ends in trusted pools:', dict(o))
print('   check C tasks:', len(C), '| label pools with a candidate on MIDDLE and MANY:', sum(1 for k, e in pool.items() if k[1] != 'few' and any(r['final_outcome'] == 'candidate' for r in e)))
