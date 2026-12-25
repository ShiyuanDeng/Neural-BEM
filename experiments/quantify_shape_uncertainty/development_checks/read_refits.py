import gzip
import json, sys
from collections import Counter, defaultdict
import numpy as np
rows = [json.loads(l) for l in (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1], 'rt')]
print('rows', len(rows), 'errors', sum('error' in r for r in rows))
for r in rows:
    if 'error' in r: print('  ERROR', r['seed'], r['layout'], r['index'], r['error'][:200])
by = defaultdict(list)
for r in rows:
    if 'error' not in r: by[r['seed'], r['layout']].append(r)
for case, some in sorted(by.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    print('\n==', case, 'refitted', len(some))
    print(' stored stops', dict(Counter(r['stored_stop'] for r in some)))
    D0 = np.array([r['before']['D'] for r in some])
    print(' D at stored state: min %.3g med %.3g max %.3g; share <=0.01: %d of %d' % (D0.min(), np.median(D0), D0.max(), (D0 <= .01).sum(), len(D0)))
    nr = Counter(len(r['rounds']) for r in some); print(' rounds needed', dict(nr))
    print(' first-round stops', dict(Counter(r['rounds'][0]['stop'] for r in some)), 'problems', dict(Counter(str(r['rounds'][-1]['problem']) for r in some)))
    last = [r['rounds'][-1] for r in some]
    ok = [(r, l) for r, l in zip(some, last) if l['after'] is not None and l['after']['D'] is not None and l['after']['D'] <= .01]
    print(' reached D<=0.01:', len(ok), 'of', len(some), '| final D of the others:', [None if l['after'] is None else round(l['after']['D'], 3) for r, l in zip(some, last) if (r, l) not in ok][:8])
    sec = np.array([sum(x['seconds'] for x in r['rounds']) for r in some]); fac = np.array([sum(x['factorisations'] for x in r['rounds']) for r in some]); acc = np.array([sum(x['accepted'] for x in r['rounds']) for r in some])
    print(' seconds a state: mean %.2f med %.2f max %.1f | factorisations mean %.0f med %.0f max %.0f | accepted steps mean %.1f max %d' % (sec.mean(), np.median(sec), sec.max(), fac.mean(), np.median(fac), fac.max(), acc.mean(), acc.max()))
    print(' jacobian seconds mean %.3f' % np.mean([r['before']['jacobian_seconds'] for r in some]))
    if ok:
        S1 = np.array([l['misfit'] for r, l in ok]); A1 = np.array([l['area'] for r, l in ok])*1e4; E1 = np.array([l['permittivity'] for r, l in ok])
        S0 = np.array([r['stored_misfit'] for r, l in ok]); A0 = np.array([r['stored_area'] for r, l in ok])*1e4
        print(' stored: S %.2f..%.2f, area cm2 %.2f..%.2f (ratio %.2f)' % (S0.min(), S0.max(), A0.min(), A0.max(), A0.max()/A0.min()))
        print(' refitted: S %.3f..%.3f, area cm2 %.3f..%.3f (ratio %.3f), permittivity %.3f..%.3f' % (S1.min(), S1.max(), A1.min(), A1.max(), A1.max()/A1.min(), E1.min(), E1.max()))
        # crude clusters on rounded (S, area, eps)
        keys = Counter((round(float(s), 2), round(float(a), 2), round(float(e), 2)) for s, a, e in zip(S1, A1, E1))
        print(' clusters by rounded (S, area, permittivity):', len(keys))
        for k, n in sorted(keys.items())[:12]:
            members = [(r, l) for (r, l) in ok if (round(l['misfit'], 2), round(l['area']*1e4, 2), round(l['permittivity'], 2)) == k]
            a = members[0][1]['after']
            print('   S %.2f area %.2f eps %.2f: %d states | sd log area %.4f sd log eps %.4f corr %.3f | eig min %.3g max %.3g' % (*k, n, a['sd_log_area'], a['sd_log_permittivity'], a['correlation'], a['eigen_min'], a['eigen_max']))
