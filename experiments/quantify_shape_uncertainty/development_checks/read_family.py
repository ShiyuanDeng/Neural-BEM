import gzip
import json, sys
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import chi2
rows = [json.loads(l) for l in (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1], 'rt')]
N = dict(few=20, middle=40, many=80)
by = defaultdict(list)
for r in rows: by[r['seed'], r['layout']].append(r)
for fam in ('band2', 'no_c2'):
    print('\n######## family', fam)
    for case, some in sorted(by.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        bad = [r for r in some if r[fam].get('problem')]
        good = [r for r in some if not r[fam].get('problem')]
        stops = Counter(r[fam]['stop'] for r in good)
        sec = np.array([r[fam]['seconds'] for r in some]); sol = np.array([r[fam]['solves'] for r in good]); st = np.array([r[fam]['steps'] for r in good])
        print('==', case, 'N', N[case[1]], 'limit %.2f' % chi2.ppf(.95, N[case[1]]), '| states', len(some), 'problems', dict(Counter(r[fam]['problem'][:40] for r in bad)), 'stops', dict(stops))
        print('   seconds mean %.2f max %.1f | solves mean %.0f max %d | steps mean %.1f max %d' % (sec.mean(), sec.max(), sol.mean(), sol.max(), st.mean(), st.max()))
        conv = [r for r in good if r[fam]['predicted_drop'] <= 1e-6]
        print('   predicted drop <= 1e-6:', len(conv), 'of', len(good))
        # distinct minima: greedy on the distance in units of the lowest member's H
        answers = []
        for r in sorted(conv, key=lambda r: r[fam]['S']):
            q = np.array(r[fam]['q'])
            for a in answers:
                d = q-a['q']
                if d@a['H']@d <= 1e-2:
                    a['members'].append(r['index']); break
            else:
                answers.append(dict(q=q, H=np.array(r[fam]['H']), S=r[fam]['S'], area=r[fam]['area'], eps=r[fam]['permittivity'], members=[r['index']],
                                    eig=r[fam]['scaled_eigenvalues'][0], stored=[r['stored_area']]))
        # nearest-pair distances between distinct answers
        print('   distinct minima:', len(answers))
        for a in answers[:10]:
            Cov = np.linalg.inv(a['H']); 
            others = [np.sqrt((b['q']-a['q'])@a['H']@(b['q']-a['q'])) for b in answers if b is not a]
            print('     S %.4f area %.3f cm2 eps %.3f | %3d states | smallest scaled eigenvalue %.1e | sd log eps %.4f | nearest other minimum at %.1f sd | q-shape(mm) %s'
                  % (a['S'], a['area']*1e4, a['eps'], len(a['members']), a['eig'], np.sqrt(Cov[-1, -1]), min(others) if others else float('nan'), np.round(1e3*a['q'][:-1], 2).tolist()))
        # within-answer agreement
        for a in answers[:3]:
            mem = [r for r in conv if r['index'] in a['members']]
            Ss = np.array([r[fam]['S'] for r in mem]); qs = np.array([r[fam]['q'] for r in mem])
            print('     within the answer of S %.4f: S spread %.1e, largest outline-number spread %.1e mm' % (a['S'], np.ptp(Ss), 1e3*np.ptp(qs[:, :-1], axis=0).max()))
