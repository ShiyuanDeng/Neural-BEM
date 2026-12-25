"""Read wider_family.py's lines: per case and family, the minima reached, the runs to an edge, and the areas."""
import gzip
import json
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import chi2

rows = [json.loads(l) for l in (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1], 'rt')]
N = dict(few=20, middle=40, many=80)
by = defaultdict(list)
for r in rows:
    by[r['seed'], r['layout']].append(r)
for family in ('seven', 'with_c3'):
    print('\n######## family', family)
    for case, some in sorted(by.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        limit = chi2.ppf(.95, N[case[1]])
        bad = [r for r in some if r[family].get('problem')]
        good = [r for r in some if not r[family].get('problem')]
        minima = [r for r in good if r[family]['predicted_drop'] <= 1e-6 and r[family]['scaled_singular_values'][-1] > 1e-5]
        rest = [r for r in good if r not in minima]
        print('==', case, 'limit %.2f' % limit, '| ends', len(some), '| no allowed start', len(bad), '| starts', dict(Counter(r[family]['start'] for r in good)),
              '| minima', len(minima), '| not a minimum', len(rest), dict(Counter(r[family]['stop'] for r in rest)))
        seconds, solves = np.array([r[family]['seconds'] for r in some]), np.array([r[family]['solves'] for r in good])
        print('   seconds mean %.1f max %.1f | solves mean %.0f max %d' % (seconds.mean(), seconds.max(), solves.mean(), solves.max()))
        answers = []
        for r in sorted(minima, key=lambda r: r[family]['S']):
            q = np.array(r[family]['q'])
            for a in answers:
                if (q-a['q'])@a['H']@(q-a['q']) <= 1e-2:
                    a['n'] += 1
                    break
            else:
                answers.append(dict(q=q, H=np.array(r[family]['H']), n=1, r=r[family]))
        for a in answers[:8]:
            f = a['r']
            print('   answer: S %.4f %s | area %.2f cm2 eps %.3f | %3d ends | weakest scaled singular value %.1e | slowest point %.2f | numbers mm %s'
                  % (f['S'], 'passes' if f['S'] <= limit else 'FAILS', f['area']*1e4, f['permittivity'], a['n'], f['scaled_singular_values'][-1], f['slowest'],
                     np.round(1e3*a['q'][:-1], 2).tolist()))
        if len(answers) > 1:
            areas = [a['r']['area'] for a in answers if a['r']['S'] <= limit]
            print('   passing answers: %d, largest area ratio %.2f' % (len(areas), max(areas)/min(areas) if areas else float('nan')))
        if rest:
            Ss, areas = np.array([r[family]['S'] for r in rest]), np.array([r[family]['area'] for r in rest])*1e4
            print('   not a minimum: S %.3f to %.3f | area %.2f to %.2f | slowest point %.1e to %.1e | weakest %.1e to %.1e | refused trial steps %d to %d | predicted drop %.1e to %.1e'
                  % (Ss.min(), Ss.max(), areas.min(), areas.max(), min(r[family]['slowest'] for r in rest), max(r[family]['slowest'] for r in rest),
                     min(r[family]['scaled_singular_values'][-1] for r in rest), max(r[family]['scaled_singular_values'][-1] for r in rest),
                     min(r[family]['refused_in_last_step'] for r in rest), max(r[family]['refused_in_last_step'] for r in rest),
                     min(r[family]['predicted_drop'] for r in rest), max(r[family]['predicted_drop'] for r in rest)))
