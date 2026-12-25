"""My own count of the stored rivals of the family's answer in the 38 ambiguous cases, from refits.csv.gz and E2's labels."""
import csv, gzip, json, sys, statistics
from collections import Counter, defaultdict
R = sys.argv[1]
rows = [r for r in csv.DictReader(gzip.open(R+'/refits.csv.gz', 'rt')) if r['family'] == 'A' and 'label' in r['pools']]
labels = {(c['seed'], c['layout']): c['outcome'] for c in json.load(open('results/active_sensing/2026-12-23_tell_missed_from_ambiguous/labels.json'))['cases'] if 'outcome' in c}
pool = defaultdict(list)
for r in rows:
    pool[int(r['seed']), r['layout']].append(r)
table = Counter(); named = defaultdict(list); detail = []
for key in sorted(k for k, v in labels.items() if v == 'ambiguous'):
    ends = pool[key]; layout = key[1]
    cand = [r for r in ends if r['final_outcome'] == 'candidate']
    if not cand:
        table[layout, 'no family answer'] += 1; named['no family answer'].append(key); continue
    best = min(cand, key=lambda r: float(r['S']))
    S, A = float(best['S']), float(best['area_cm2'])
    apart = lambda r: max(float(r['stored_area_cm2'])/A, A/float(r['stored_area_cm2'])) >= 1.3
    rivals = [r for r in ends if apart(r)]
    if not rivals:
        table[layout, 'no stored shape 1.3 away'] += 1; named['no stored shape 1.3 away'].append(key); continue
    gap = min(float(r['stored_S']) for r in rivals) - S
    cls = 'fits better' if gap < 0 else 'within 3.84' if gap <= 3.84 else 'within 9.21' if gap <= 9.21 else 'worse by more'
    table[layout, cls] += 1; named[cls].append(key)
    med = lambda v: statistics.median(v) if v else float('nan')
    others = [r for r in ends if not apart(r)]
    detail.append((key, len(ends), len(rivals), round(gap, 2), round(S, 2), round(A, 2), dict(Counter(r['final_outcome'] for r in rivals)),
                   round(med([float(r['gap_mm']) for r in rivals if r['gap_mm']]), 1), round(med([float(r['gap_mm']) for r in others if r['gap_mm']]), 1),
                   sum(float(r['stored_S']) - S <= 3.84 for r in rivals)))
order = ('fits better', 'within 3.84', 'within 9.21', 'worse by more', 'no stored shape 1.3 away', 'no family answer')
print('%-28s %4s %6s %4s' % ('best stored rival', 'few', 'middle', 'many'))
for cls in order:
    print('%-28s %4d %6d %4d' % (cls, table['few', cls], table['middle', cls], table['many', cls]))
for cls in order:
    print(cls + ':', ', '.join(f'{l.upper()} {s}' for s, l in sorted(named[cls], key=lambda k: (k[1], k[0]))))
print('as well or better:', len(named['fits better']) + len(named['within 3.84']), 'of', 38 - len(named['no family answer']))
print('case, ends, rivals, best rival S minus family S, family S, family area cm2, refit outcomes of the rivals, median gap mm of rivals / of the others, rivals within 3.84')
for d in sorted(detail, key=lambda d: (d[0][1], d[0][0])):
    print('  ', d[0][0], d[0][1], *d[1:])
