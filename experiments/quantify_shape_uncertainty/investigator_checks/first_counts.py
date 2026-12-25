"""First counts of a finished run, from its committed tables alone (no truth): outcomes, pools, rows, pairs."""
import gzip, json, sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1])
pools = json.load(gzip.open(out/'pools.json.gz', 'rt'))
label = pools['label']
LAYOUTS = ('few', 'middle', 'many')
print('label pools', len(label), 'ambiguous', sum(c['outcome'] == 'ambiguous' for c in label))
ends = Counter(); status = Counter(); groups = Counter()
for c in label:
    r = c['reading']
    for k, v in r['outcomes'].items():
        ends[c['layout'], k] += v
    status[c['layout'], r['status']] += 1
    if r['passing_ends']:
        groups[c['layout'], len(r['groups'])] += 1
for layout in LAYOUTS:
    print(layout, 'ends:', {k: v for (l, k), v in sorted(ends.items()) if l == layout}, '| pools:', {k: v for (l, k), v in sorted(status.items()) if l == layout},
          '| groups a pool:', {k: v for (l, k), v in sorted(groups.items()) if l == layout})
print('all ends:', dict(sum((Counter(c['reading']['outcomes']) for c in label), Counter())))
print('reasons:', dict(sum((Counter(c['reading']['reasons']) for c in label), Counter()).most_common(12)))
print('retries asked by label pools:', sum(len(c['reading']['retries']) for c in label), '| checks used:', sum(len(c['reading']['checks']) for c in label))
flat = lambda c, d='flat', res='fit': c['reading']['readings'][res]['densities'][d]
for name, some in (('all label pools', label), ('labelled ambiguous', [c for c in label if c['outcome'] == 'ambiguous'])):
    for layout in LAYOUTS:
        here = [c for c in some if c['layout'] == layout]
        rows = Counter(str(flat(c)['row']) for c in here)
        trusted = Counter(str(flat(c)['row']) for c in here if c['reading']['trusted'])
        print(f'{name}, {layout}: {len(here)} pools; rows flat/fit {dict(sorted(rows.items()))}; trusted only {dict(sorted(trusted.items()))}')
print('rows by density (all label pools):')
for d in ('flat', 'size-sensitive', 'simulation'):
    for res in ('fit', 'fine'):
        print('  ', d, res, dict(sorted(Counter(str(flat(c, d, res)['row']) for c in label).items())))
print('cases with a differing pair of candidates (label pool):')
for c in sorted(label, key=lambda c: (LAYOUTS.index(c['layout']), c['seed'])):
    r = c['reading']
    if r['pairs']:
        f = flat(c)
        print(f"  {c['seed']} {c['layout']} [{c['label']}] {r['status']}, {len(r['groups'])} groups, {len(r['pairs'])} pairs, row {f['row']}, w2 {f['w2']:.3g}, "
              f"class {f['class']}, size {flat(c, 'size-sensitive')['w2']}, simulation {flat(c, 'simulation')['w2']}, span {r['area_span']:.3g}, trusted {r['trusted']}")
print('ambiguous by class (flat, fit):', dict(Counter(flat(c)['class'] for c in label if c['outcome'] == 'ambiguous')))
print('not ambiguous but with a pair:', [(c['seed'], c['layout']) for c in label if c['outcome'] != 'ambiguous' and c['reading']['pairs']])
for budget, cases in pools.items():
    if budget != 'label':
        print('rule pools at', budget, dict(Counter(c['reading']['status'] for c in cases)), 'with a pair', sum(bool(c['reading']['pairs']) for c in cases))
