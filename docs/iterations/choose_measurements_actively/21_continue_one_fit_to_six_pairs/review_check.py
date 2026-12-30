"""Reviewer's recount of activity 21 (reviewer-fable, 30 December 2026). No fit is run.

It reads the saved states, scores, source readings and results.md. The only model calls are single evaluations of the
misfit at saved states, to check that every stage started where its record says, and the speed of saved outlines.

    export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/21_continue_one_fit_to_six_pairs/review_check.py
"""
import json, re, time
from collections import Counter
from pathlib import Path
import numpy as np
from bem_inverse.io import digest
from experiments.choose_next_pair import ladder_a as L, replay_wider_a as W, scene as S, table as T

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-30_continue_one_fit_to_six_pairs')
DOC = Path('docs/iterations/choose_measurements_actively/21_continue_one_fit_to_six_pairs')
SOURCE = Path('results/active_sensing/2026-12-29_ordered_readings')
SHAPES, DRAWS, COUNTS = ('circle', 'kite', 'peanut', 'star', 'asymmetric', 'c_shape'), (2, 3), (3, 4, 5, 6)
NAMES = dict(zip(('Circle', 'Kite', 'Peanut', 'Star', 'Asymmetric', 'C shape'), SHAPES))
THREE = ('peanut', 'asymmetric', 'c_shape')
KEYS = [(s, d, n, a) for s in SHAPES for d in DRAWS for n in COUNTS for a in 'ABCR' if n > 3 or a != 'C']
load = lambda p: json.loads(Path(p).read_text())
name = lambda k: '_'.join(map(str, k))+'.json'
own = lambda k: (k[0], k[1], k[2], 'B') if k[3] == 'C' and k[2] == 3 else k       # C shares B's three-pair state
fits = {k: load(OUT/'fits'/name(k)) for k in KEYS}
scores = {k: load(OUT/'scores'/name(k)) for k in KEYS}
meta = load(SOURCE/'state.json')
ok = lambda flag: 'yes' if flag else 'NO'


def source(k):
    return load((Path(meta['reference']) if k[3] == 'A' else SOURCE)/'fits'/name(k))


def readings(k):
    row = source(k)
    return S.AnglePairs(row['pairs'], repeated=True), np.asarray(row['real'])+1j*np.asarray(row['imag'])


# ---- 1. the single start -----------------------------------------------------------------------------------------
print('1. THE SINGLE START')
circle = np.r_[0., 0., .065, np.zeros(24), np.log(8.)]
first = [k for k in KEYS if k[2] == 3]
print(f'  three-pair records: {len(first)} (A, B and R of 12 histories; C reads B\'s)')
print('  each starts at centre (0,0), radius 65 mm, permittivity 8, all else zero, exactly:',
      ok(all(np.array_equal(fits[k]['start'], circle) for k in first)))
print('  each has a fresh warm-up that left the 24 other outline numbers at zero:',
      ok(all('warmup' in fits[k] and not np.any(np.asarray(fits[k]['warmup']['q'])[3:-1]) for k in first)))
print('  no later record has a warm-up:', ok(not any('warmup' in fits[k] for k in KEYS if k[2] > 3)))
print('  warm-up outcomes:', dict(Counter(fits[k]['warmup']['outcome'] for k in first)),
      '| iterations', min(fits[k]['warmup']['iterations'] for k in first), 'to', max(fits[k]['warmup']['iterations'] for k in first))

# ---- 2. the release 6, 12, 16, 22, 28 ----------------------------------------------------------------------------
print('\n2. THE RELEASE')
ORDER = np.array([0, 0, 1]+[k for k in (-1, -2, 2)+W.EXTRA for _ in (0, 1)]+[99])   # outline order behind each number
orders, basis = L.stage_model(5).model(28).shape_basis()
layout = all(set(orders[np.abs(basis[:, j]) > 0]) == {ORDER[j]} for j in range(27))
print('  my order of the 28 numbers agrees with the model\'s own outline basis:', ok(layout))
PLAN = ((-1, 1), (-3, 2), (-4, 3), (-5, 5), (-7, 6))                               # the bands the plan names
SIZES = (6, 12, 16, 22, 28)
free = [np.r_[(ORDER[:-1] >= low) & (ORDER[:-1] <= high), True] for low, high in PLAN]
print('  numbers free in the plan\'s bands:', [int(f.sum()) for f in free], '| planned', list(SIZES))
bands = holds = chain = entry = budget = True
stops, evaluations = Counter(), 0
for k in first:
    pairs, data = readings(k)
    q = np.asarray(fits[k]['warmup']['q'])
    stages = fits[k]['stages']
    bands &= len(stages) == 5
    for j, x in enumerate(stages, 1):
        end, held = np.asarray(x['q']), ~free[j-1]
        bands &= x['free'] == SIZES[j-1] and sorted(x['held']) == list(np.flatnonzero(held)) and x['N'] == 2*j*len(pairs.degrees)
        holds &= np.array_equal(end[held], q[held]) and not np.any(end[held])
        bands &= x['noise_limit'] == (None if j == 5 else 1.21*x['N'])
        bands &= (x['stop'].startswith('misfit')) == (j < 5 and x['M'] <= 1.21*x['N'])
        start = L.stage_model(j).evaluate(q, pairs, data[:j], T.ETA)[0]            # one evaluation, not a fit
        evaluations += 1
        chain &= bool(np.isclose(start, x['start_M'], rtol=1e-9, atol=1e-9))
        budget &= x['steps'] <= 120 and x['trials'] <= 300 and x['valid']
        stops[x['stop']] += 1
        q = end
print('  every three-pair record has five stages with 6, 12, 16, 22, 28 numbers free, the planned ones, on 1 to 5 frequencies:', ok(bands))
print('  every held number stayed exactly zero through its stage:', ok(holds))
print('  each stage starts at the end of the one before (misfit there recomputed on the wider frequency set):', ok(chain))

# ---- 3. the carries ----------------------------------------------------------------------------------------------
print('\n3. THE CARRIES')
later = [k for k in KEYS if k[2] > 3]
exact = shape = prefix = restart = True
zero = []
for k in later:
    s, d, n, a = k
    before = (s, d, n-1, 'B' if a == 'C' and n == 4 else a)
    record, x = fits[k], fits[k]['stages'][0]
    pairs, data = readings(k)
    old_pairs, old = readings(before)
    exact &= np.array_equal(record['start'], fits[before]['stages'][-1]['q'])
    shape &= (len(record['stages']) == 1 and x['free'] == 28 and len(x['held']) == 0 and x['noise_limit'] is None
              and x['N'] == 10*len(pairs.degrees) and len(pairs.degrees) == (n if a == 'A' else n*n))
    prefix &= np.array_equal(data[:, :old.shape[1]], old) and np.array_equal(pairs.degrees[:old.shape[1]], old_pairs.degrees)
    start = L.stage_model(5).evaluate(np.asarray(record['start']), pairs, data, T.ETA)[0]
    evaluations += 1
    restart &= bool(np.isclose(start, x['start_M'], rtol=1e-9, atol=1e-9))
    budget &= x['steps'] <= 120 and x['trials'] <= 300 and x['valid']
    stops[x['stop']] += 1
    if x['steps'] == 0:
        zero.append(k)
print(f'  transitions into pairs four, five and six: {len(later)}')
print('  each starts at the exact end of the pair count before (C at four from B at three), bit for bit:', ok(exact))
print('  each is one stage on all five frequencies, all 28 numbers free, no noise stop:', ok(shape))
print('  the misfit of that carried state on the new readings equals the recorded entry misfit:', ok(restart))
print('  the new readings keep every earlier reading unchanged in front:', ok(prefix))
k = ('peanut', 3, 5, 'R')                                                     # control: the recount must notice a wrong start
shifted = np.asarray(fits[k]['start'])+1e-7*np.eye(28)[2]
control = L.stage_model(5).evaluate(shifted, *readings(k), T.ETA)[0]
print('  control, a start with the radius 0.0001 mm off is noticed by that test:', ok(not np.isclose(control, fits[k]['stages'][0]['start_M'], rtol=1e-9, atol=1e-9)))
print('  only six-pair records are marked complete:', ok(all(fits[k]['complete'] == (k[2] == 6) for k in KEYS)))
print(f'  stages in all: {sum(stops.values())} | stops', dict(stops), '| within 120 iterations and 300 trials, all valid:', ok(budget))
print('  singular solves or failed field trials recorded:',
      sum(x['singular']['trials']+x['singular']['checks']+len(x.get('failed_field_trials', [])) for k in KEYS for x in fits[k]['stages']))
print(f'  later stages that made no iteration at all: {len(zero)} of {len(later)}:', dict(Counter((k[0], k[3]) for k in zero)))
code = ['experiments/choose_next_pair/'+f for f in ('mixed_circle.py', 'noise_ladder.py', 'ladder_a.py', 'replay_wider_a.py', 'continuous_data.py')]
state, timing = load(OUT/'state.json'), load(OUT/'timing.json')
print('  runner files unchanged since both launches:', ok(all(digest(p) == state['sha256'][p] == timing['sha256'][p] for p in code)),
      '| launches', timing['started'], state['started'], '| failures', len(state['failures']))

# ---- 4. recount of results.md ------------------------------------------------------------------------------------
print('\n4. RECOUNT OF results.md')
area = lambda k: scores[own(k)]['area_pct']
passed = lambda k: scores[own(k)]['passed']
matched = lambda k: scores[own(k)]['comparison'] == 'matched'
ten = lambda k: scores[own(k)]['ten_area_pct']
text = (DOC/'results.md').read_text().splitlines()
tables, block = [], []
for line in text+['']:
    if line.startswith('|'):
        block.append([c.strip() for c in line.strip('|').split('|')])
    elif block:
        tables.append(block[2:])
        block = []
num = lambda cell: [None if v in ('—', '-') else float(v) for v in re.findall(r'[-+]?\d+\.\d+|—', cell)]
same = lambda a, b: len(a) == len(b) and all((x is None and y is None) or (x is not None and y is not None and abs(x-y) < .0051) for x, y in zip(a, b))
mean = lambda v: float(np.mean(v)) if len(v) else None


def cell(keys):
    return [mean([ten(k) for k in keys]), mean([area(k) for k in keys]), mean([area(k) for k in keys if passed(k)])]


wrong = 0
for row in tables[0]:                                                        # area by shape and count
    for a, c in zip('ABCR', row[2:]):
        wrong += not same(num(c), cell([(NAMES[row[0]], d, int(row[1]), a) for d in DRAWS]))
print('  area table, 96 cells of three numbers: cells that differ', wrong)
word = lambda flags: {(True, True): 'both', (True, False): '2', (False, True): '3', (False, False): '—'}[tuple(flags)]
wrong = 0
for row in tables[1]:                                                        # passes and matches
    for a, c in zip('ABCR', row[2:]):
        keys = [(NAMES[row[0]], d, int(row[1]), a) for d in DRAWS]
        wrong += c != f'{word([passed(k) for k in keys])} / {word([matched(k) for k in keys])}'
print('  pass and match table, 96 cells: cells that differ', wrong)
GROUPS = {'Circle and kite': ('circle', 'kite'), 'Other four': ('peanut', 'star', 'asymmetric', 'c_shape'),
          'Star': ('star',), 'Three without star': THREE, 'Peanut, asymmetric, C shape': THREE}
wrong = 0
for row in tables[2]:                                                        # groups
    for a, c in zip('ABCR', row[2:]):
        keys = [(s, d, int(row[1]), a) for s in GROUPS[row[0]] for d in DRAWS]
        tail = f"({sum(map(passed, keys))}/{len(keys)})"
        wrong += not (same(num(c.split('(')[0]), cell(keys)) and c.endswith(tail))
print('  group table, 64 cells with pass counts: cells that differ', wrong)
wrong = 0
for row in tables[3]:                                                        # comparisons
    one, two = row[1][0], row[1][-1]
    keys = [(s, d, n) for s in GROUPS[row[0]] for d in DRAWS for n in (COUNTS[1:] if one == 'C' else COUNTS)]
    x, y = [area((*k, one)) for k in keys], [area((*k, two)) for k in keys]
    both = [passed((*k, one)) and passed((*k, two)) for k in keys]
    mine = [np.mean(x), np.mean(y), np.mean(x)-np.mean(y), np.mean(np.subtract(x, y)[both])]
    wrong += not (int(row[2]) == len(keys) and same(num(' '.join(row[3:])), mine) and all(both))
print('  comparison table, 6 rows, every row passing on both sides: rows that differ', wrong)
wrong = 0
for row in tables[4]:                                                        # against activity 18, ordinary readings
    keys = [(s, d, n, 'A') for s in ([NAMES[row[0]]] if row[0] != 'All' else SHAPES) for d in DRAWS for n in COUNTS]
    old = [scores[k]['previous_area_pct'] for k in keys]
    old_pass = [scores[k]['previous_passed'] for k in keys]
    mine = ([mean(old), mean(np.asarray(old)[old_pass])], sum(old_pass), sum(scores[k]['previous_comparison'] == 'matched' for k in keys),
            cell(keys)[1:], sum(map(passed, keys)), sum(map(matched, keys)))
    theirs = (num(row[1]), int(row[2]), int(row[3]), num(row[4]), int(row[5]), int(row[6]))
    wrong += not (same(theirs[0], mine[0]) and same(theirs[3], mine[3]) and theirs[1:3] == mine[1:3] and theirs[4:] == mine[4:])
print('  table against activity 18, 7 rows: rows that differ', wrong)
ends = {a: [scores[(s, d, 6, a)] for s in SHAPES for d in DRAWS] for a in 'ABCR'}
ends['All'] = sum(ends.values(), [])
wrong = 0
for row in tables[5]:                                                        # iterations and time
    r = ends[row[0]]
    mine = [len(r), sum(x['passed'] for x in r), sum(x['comparison'] == 'matched' for x in r), sum(bool(x['settled']) for x in r),
            np.mean([x['iterations'] for x in r]), np.mean([x['seconds'] for x in r]), sum(x['seconds'] for x in r)]
    wrong += not (list(map(int, row[1:5])) == mine[:4] and np.allclose(list(map(float, row[5:])), mine[4:], atol=.0051))
print('  iteration and time table, 5 rows: rows that differ', wrong)
labels = Counter((scores[k]['passed'], scores[k]['comparison']) for k in KEYS)
print(f"  states {len(KEYS)} | pass {sum(scores[k]['passed'] for k in KEYS)} | pass and match {labels[True, 'matched']} | pass, higher {labels[True, 'higher']}"
      f" | pass, lower {labels[True, 'lower']} | flagged, higher {labels[False, 'higher']} | flagged, other {labels[False, 'matched']+labels[False, 'lower']}"
      f" | references passing {sum(scores[k]['reference_passed'] for k in KEYS)} | invalid {sum(not scores[k]['valid'] for k in KEYS)}")
print('  passes that do not match, by shape:', dict(Counter(k[0] for k in KEYS if scores[k]['passed'] and scores[k]['comparison'] != 'matched')))
its = [x['iterations'] for x in ends['All']]
secs = [x['seconds'] for x in ends['All']]
once = [k for k in KEYS if k[2] == 6 and k[3] != 'C']
shared = lambda field: sum(scores[k][field] for k in once)+sum(scores[(s, d, 6, 'C')][field]-scores[(s, d, 3, 'B')][field] for s in SHAPES for d in DRAWS)
print(f"  completed fits: iterations {min(its)} to {max(its)}, seconds {min(secs):.3f} to {max(secs):.3f} | shared prefixes once: {shared('iterations')} iterations, {shared('seconds'):.2f} s")
print(f"  first fit (peanut, draw 2, B): {scores[('peanut', 2, 6, 'B')]['seconds']:.2f} s, {scores[('peanut', 2, 6, 'B')]['iterations']} iterations"
      f" | stop of the 48 last stages: {dict(Counter(fits[k]['stages'][-1]['stop'] for k in KEYS if k[2] == 6))}")
print('  the planned test, flags on peanut, asymmetric and C shape at four to six pairs:',
      {a: f"{sum(not passed((s, d, n, a)) for s in THREE for d in DRAWS for n in COUNTS[1:])}/18" for a in 'ABCR'})
print('  flags on star, all counts:', {a: f"{sum(not passed((s, d, n, a)) for s in ('star',) for d in DRAWS for n in COUNTS)}/8" for a in 'ABCR'},
      '| flags elsewhere:', sum(not scores[k]['passed'] for k in KEYS if k[0] != 'star'))

# ---- 5. the failures ---------------------------------------------------------------------------------------------
print('\n5. THE STAR FAILURES (stage: numbers free, misfit per value at entry > at end, stop, iterations, trials refused, slowest point of the outline over its mean speed; floor 0.100)')
waves = L.stage_model(5).model(28).check_speeds.numpy()
CODE = {'misfit at most 1.21 per value': 'noise stop', 'predicted drop below 1e-8': 'settled', 'no decreasing step': 'no lower trial', 'step limit': '120 reached'}


def slowest(q):
    pace = np.abs(waves@np.asarray(q)[:-1])
    return pace.min()/pace.mean()


amplitude = lambda q, order: float(np.hypot(*np.asarray(q)[ORDER == order]))/q[2]
for d in DRAWS:
    for a in 'ABR':
        print(f'  star draw {d}, {a}:')
        for n in COUNTS:
            k = ('star', d, n, a)
            for x in fits[k]['stages']:
                q = x['q']
                print(f"    {n} pairs [{x['free']:2d}] {x['start_M']/x['N']:6.1f} > {x['M']/x['N']:6.2f} {CODE[x['stop']]:14s} {x['steps']:3d} it, {x['refused']:2d} refused, "
                      f"slowest {slowest(q):.3f}, order -4 at {100*amplitude(q, -4):4.1f}% of the radius, +6 at {100*amplitude(q, 6):4.1f}%"
                      + ('' if len(fits[k]['stages']) > 1 else f" | area {area(k):.1f}%, {'pass' if passed(k) else 'FLAG'}"))
truth = W.nearest(S.State(__import__('bem_inverse.io', fromlist=['x']).curve_from(load('development_results/TG-002/inputs/star/truth.json')).coefficients*S.LENGTH, 16.))
print(f'  nearest allowed drawing of the true star: order -4 at {100*amplitude(truth, -4):.1f}% of the radius, +6 at {100*amplitude(truth, 6):.1f}%, slowest {slowest(truth):.3f}')
floor = {k: slowest(fits[k]['stages'][-1]['q']) for k in KEYS}
print('  states with the slowest point within 0.005 of the floor:', sum(v <= .105 for v in floor.values()), 'of 180 | flagged among them',
      sum(v <= .105 and not scores[k]['passed'] for k, v in floor.items()), 'of', sum(not scores[k]['passed'] for k in KEYS), 'flagged')
print('  passing states at the floor:', sorted(('_'.join(map(str, k)), scores[k]['comparison']) for k, v in floor.items() if v <= .105 and scores[k]['passed']))
old = Path('results/active_sensing/2026-12-29_stop_at_the_noise_level')
for arm in ('from_saved', 'from_circle'):
    rows = [load(old/arm/'scores'/f'star_{d}_{n}_A.json')['ladder'] for d in DRAWS for n in COUNTS]
    print(f"  activity 18, ordinary star readings, {arm}: {sum(r['passes'] for r in rows)} of 8 pass, mean area {100*np.mean([r['area'] for r in rows]):.2f}%")

# ---- 6. how far the comparison carries ---------------------------------------------------------------------------
print('\n6. THE COMPARISON BY PATH (area error in percent; one path is one shape and draw)')
for label, group in (('peanut, asymmetric, C shape', THREE), ('circle and kite', ('circle', 'kite'))):
    paths = [(s, d) for s in group for d in DRAWS]
    print(f'  {label}: {len(paths)} paths')
    for one, two in ('BA', 'BR', 'CB'):
        end = np.array([area((*p, 6, one))-area((*p, 6, two)) for p in paths])
        counts = COUNTS[1:] if one == 'C' else COUNTS
        every = np.array([[area((*p, n, one))-area((*p, n, two)) for n in counts] for p in paths])
        print(f"    {one} minus {two}: at six pairs mean {end.mean():+.2f}, {one} lower on {int((end < 0).sum())} of {len(paths)} paths, range {end.min():+.2f} to {end.max():+.2f}"
              f" | all {every.size} states mean {every.mean():+.2f}, {one} lower in {int((every < 0).sum())}; by count "
              + ', '.join(f'{n}: {v:+.2f}' for n, v in zip(counts, every.mean(0))))
    print('    six-pair means:', {a: round(float(np.mean([area((*p, 6, a)) for p in paths])), 2) for a in 'ABCR'},
          '| saved ten-number answers', {a: round(float(np.mean([ten((*p, 6, a)) for p in paths])), 2) for a in 'ABCR'})
both = [(s, d, n) for s in ('circle', 'kite') for d in DRAWS for n in COUNTS if matched((s, d, n, 'A')) and matched((s, d, n, 'B'))]
print(f"  circle and kite, B minus A on the {len(both)} of 16 states where both match the reference cost: "
      f"{np.mean([area((*k, 'B'))-area((*k, 'A')) for k in both]):+.2f}")
print('  28-number answer worse than the saved ten-number answer on circle and kite:',
      sum(area(k) > ten(k) for k in KEYS if k[0] in ('circle', 'kite')), 'of', sum(k[0] in ('circle', 'kite') for k in KEYS), 'states')
for arm in 'AC':
    reasons = Counter(source((s, d, n, arm))['pick']['reason'] for s in SHAPES for d in DRAWS for n in COUNTS[1:])
    print(f'  how activity 15 chose pairs four to six, {arm}:', dict(reasons), '(both rules read the ten-number fit of the time)')
capped = [k for k in KEYS if k[2] == 6 and fits[k]['stages'][-1]['stop'] == 'step limit']
print('  completed fits whose last stage ran into the 120-iteration limit:', [('_'.join(map(str, k)), 'pass' if passed(k) else 'FLAG', scores[k]['comparison']) for k in capped])
print(f'\n{evaluations} single misfit evaluations, no fit, {time.time()-t0:.0f} seconds')
