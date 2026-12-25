"""My own check from refits.csv.gz alone, without the grouping code: spread of the candidates inside each pool."""
import csv, gzip, json, sys
from collections import Counter, defaultdict
R = sys.argv[1]
rows = list(csv.DictReader(gzip.open(R+'/refits.csv.gz', 'rt')))
labels = {(c['seed'], c['layout']): c for c in json.load(open('results/active_sensing/2026-12-23_tell_missed_from_ambiguous/labels.json'))['cases'] if 'outcome' in c}
for family in ('A', 'D'):
    pool = defaultdict(list)
    for r in rows:
        if r['family'] == family and (family == 'D' or 'label' in r['pools'].split('|') or 'label' in r['pools']):
            pool[int(r['seed']), r['layout']].append(r)
    print(f'family {family}: {len(pool)} pools with ends, {sum(len(v) for v in pool.values())} ends; final outcomes', dict(Counter(r['final_outcome'] for v in pool.values() for r in v)))
    worst = []; none = []; mixed = []
    for key, ends in sorted(pool.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        cand = [r for r in ends if r['final_outcome'] == 'candidate']
        if not cand:
            none.append((key, dict(Counter(r['final_outcome'] for r in ends)))); continue
        if len(cand) < len(ends):
            mixed.append((key, dict(Counter(r['final_outcome'] for r in ends))))
        a = [float(r['area_cm2']) for r in cand]; s = [float(r['S']) for r in cand]; e = [float(r['permittivity']) for r in cand]
        stored = [float(r['stored_area_cm2']) for r in ends]
        worst.append((max(a)/min(a), max(s)-min(s), max(e)/min(e), key, len(cand), len(ends), max(stored)/min(stored), min(s)))
    worst.sort(reverse=True)
    print('  pools with a candidate:', len(worst), '| with an area ratio of 1.3 or more among candidates:', sum(w[0] >= 1.3 for w in worst), '| ratio above 1.001:', sum(w[0] > 1.001 for w in worst))
    for w in worst[:6]:
        print('   widest: %s %s area ratio %.6f, S range %.3g, permittivity ratio %.6f, %d candidates of %d ends, stored areas ratio %.2f, S %.2f' % (w[3][0], w[3][1], w[0], w[1], w[2], w[4], w[5], w[6], w[7]))
    print('  largest S range among candidates of a pool: %.3g' % max(w[1] for w in worst))
    print('  pools with ends but no candidate:', len(none)); [print('   ', k, o, labels[k]['outcome'] if k in labels else '') for k, o in none]
    print('  pools with candidates and other outcomes:', len(mixed)); [print('   ', k, o, labels[k]['outcome'] if k in labels else '') for k, o in mixed]
    amb = [w for w in worst if labels.get(w[3], {}).get('outcome') == 'ambiguous']
    print('  labelled ambiguous with a candidate:', len(amb), '| their stored-area ratios min %.2f max %.2f' % (min(w[6] for w in amb), max(w[6] for w in amb)), '| their candidates area ratio max %.6f' % max(w[0] for w in amb))
