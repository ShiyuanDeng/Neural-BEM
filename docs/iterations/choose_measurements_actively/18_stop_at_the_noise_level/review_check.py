"""Reviewer's check of the noise-stop ladder (reviewer-fable, 29 December 2026). Saved records, and two single replays.

Part 1 recounts the report from the saved scores of both arms.
Part 2 checks the order of plan, launch, failure and resume, and replays one finished path of each arm under the final code.
Part 3 asks what could make the result look better than it is.
Part 4 scores the rule the user has to decide on: the ten-number answer where it passes its own data check, else this path from it.

Run it in the run's own environment (gf5, as in the plan). In another environment the replays differ in the last digits.

    export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/18_stop_at_the_noise_level/review_check.py
"""
import json, re, subprocess, tempfile, time
from pathlib import Path
import numpy as np
from experiments.choose_next_pair import noise_ladder as NL, replay_wider_a as W

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-29_stop_at_the_noise_level')
HERE = 'docs/iterations/choose_measurements_actively/18_stop_at_the_noise_level'
ARMS = dict(from_saved='from the saved answer', from_circle='from its circle')
keys = [(s, r, n) for s in W.SHAPES for r in W.DRAWS for n in W.COUNTS]
name = lambda k: f'{k[0]}_{k[1]}_{k[2]}_A.json'
sc = {a: {k: json.loads((OUT/a/'scores'/name(k)).read_text()) for k in keys} for a in ARMS}
ft = {a: {k: json.loads((OUT/a/'fits'/name(k)).read_text()) for k in keys} for a in ARMS}
REVIEWED = [(s, r, n) for s in W.SHAPES for r, n in ((2, 6), (3, 3))]+[('star', 3, 6), ('star', 2, 4)]
untouched = [k for k in keys if k not in REVIEWED]
new = [k for k in untouched if k[0] in W.SHAPES[2:] and k != ('asymmetric', 3, 4)]
tag = lambda k: f'{k[0]} {k[1]}@{k[2]}'


def kind(row, method):
    """Against the cost reached from the right outline, at 48 and 96 nodes: match within one unit, else lower or higher."""
    x, d = row[method], row['diagnostic']
    if max(abs(x['cost']-d['cost']), abs(x['cost_fine']-d['cost_fine'])) <= 1.:
        return 'match'
    return 'lower' if x['cost'] < d['cost'] else 'higher'


count = lambda arm, rows, method='ladder': [sum(kind(sc[arm][k], method) == c for k in rows) for c in ('match', 'lower', 'higher')]
area = lambda arm, rows, pick: 100*np.mean([pick(sc[arm][k]) for k in rows])
kept = lambda row: row[row['choices']['cost']]                                 # the cost rule's answer: 'ladder' or 'saved'

print('PART 1. Recount')
print(f'  rows: {len(keys)} per arm; reviewed {len(REVIEWED)}, untouched {len(untouched)}, of them new {len(new)}, controls {sum(k[0] in W.SHAPES[:2] for k in untouched)}, earlier probe 1')
for arm, title in ARMS.items():
    saved_labels = sum(sc[arm][k]['comparison'] == dict(match='matched').get(kind(sc[arm][k], 'ladder'), kind(sc[arm][k], 'ladder')) for k in keys)
    print(f'  {title}: new 21 match/lower/higher {count(arm, new)}; untouched 34 {count(arm, untouched)}; reviewed 14 {count(arm, REVIEWED)}; all 48 {count(arm, keys)}; saved labels agree on {saved_labels} of 48')
    print(f"    by shape on the 21: " + ', '.join(f"{s} {count(arm, [k for k in new if k[0] == s])[0]} of {sum(k[0] == s for k in new)}" for s in W.SHAPES[2:]))
    print(f"    misses on the 21: {[tag(k) for k in new if kind(sc[arm][k], 'ladder') == 'higher']}; lower anywhere: {[tag(k) for k in keys if kind(sc[arm][k], 'ladder') == 'lower']}")
    misses = [k for k in keys if kind(sc[arm][k], 'ladder') == 'higher']
    print(f"    all {len(misses)} misses on 48 rows: {[tag(k) for k in misses]}; of them failing their own paired check {sum(not sc[arm][k]['ladder']['passes'] for k in misses)}; "
          f"matched or lower rows failing it {sum(not sc[arm][k]['ladder']['passes'] for k in keys if k not in misses)}")
    before = [k for k in untouched if kind(sc[arm][k], 'previous') == 'match']
    ladder = [k for k in untouched if kind(sc[arm][k], 'original_ladder') == 'match']
    print(f"    on the 34: all at once (16) matches {len(before)}, of which this arm misses {[tag(k) for k in before if kind(sc[arm][k], 'ladder') == 'higher']}; "
          f"the ladder as run (17) matches {len(ladder)}, of which this arm misses {[tag(k) for k in ladder if kind(sc[arm][k], 'ladder') == 'higher']}")
    print(f"    mean area error on the 21: saved {area(arm, new, lambda r: r['saved']['area']):.2f}%, raw {area(arm, new, lambda r: r['ladder']['area']):.2f}%, cost rule {area(arm, new, lambda r: kept(r)['area']):.2f}%, "
          f"all at once {area(arm, new, lambda r: r['previous']['area']):.2f}%, ladder as run {area(arm, new, lambda r: r['original_ladder']['area']):.2f}%, fit from the right outline {area(arm, new, lambda r: r['diagnostic']['area']):.2f}%")
    for s in W.SHAPES:
        six = [(s, r, 6) for r in W.DRAWS]
        unused = ', '.join(f"{sc[arm][k]['ladder']['cross_mse']:.3f}/{sc[arm][k]['ladder']['adjusted_line']:.3f}" for k in six)
        print(f"    six pairs, {s}: saved {area(arm, six, lambda r: r['saved']['area']):.2f}%, raw {area(arm, six, lambda r: r['ladder']['area']):.2f}%, cost rule {area(arm, six, lambda r: kept(r)['area']):.2f}%; raw unused score/own line {unused}")
first = sc['from_saved']
earlier = lambda k: 'previous' if first[k]['previous']['cost'] < first[k]['original_ladder']['cost'] else 'original_ladder'
print(f"  on the 21: all at once matches {count('from_saved', new, 'previous')[0]}, the ladder as run {count('from_saved', new, 'original_ladder')[0]}, the cheaper of those two {sum(kind(first[k], earlier(k)) == 'match' for k in new)}; "
      f"the cheaper of the two new arms {sum(kind(sc[min(ARMS, key=lambda a: sc[a][k]['ladder']['cost'])][k], 'ladder') == 'match' for k in new)}")
stops = {a: {} for a in ARMS}
for a in ARMS:
    for k in keys:
        for st in ft[a][k]['stages']:
            stops[a][st['stop']] = stops[a].get(st['stop'], 0)+1
print(f'  stage stops: {stops}')
stuck = lambda st: st['steps'] <= 1 and st['refused'] >= 15
for arm, title in ARMS.items():
    print(f"  {title}: untouched rows with a stage in which every trial was refused: {[tag(k) for k in untouched if any(stuck(st) for st in ft[arm][k]['stages'])]}")
probe = {}
for line in Path('docs/iterations/choose_measurements_actively/17_add_frequencies_from_a_circle/review_check_probe.txt').read_text().split('\n'):
    head = re.match(r'^(\w+) draw (\d), (\d) pairs', line)
    if head:
        current = (head[1], int(head[2]), int(head[3]))
    fit = re.match(r'^  ([IL]) .*?: cost ([0-9.]+) at 48, ([0-9.]+) at 96', line)
    if fit:
        probe[current, fit[1]] = (float(fit[2]), float(fit[3]))
for arm, letter in (('from_saved', 'L'), ('from_circle', 'I')):
    gaps = [max(abs(sc[arm][k]['ladder']['cost']-probe[k, letter][0]), abs(sc[arm][k]['ladder']['cost_fine']-probe[k, letter][1])) for k in REVIEWED]
    print(f"  {ARMS[arm]} against my single fits (schedule {letter}) on the 14 reviewed rows: same cost within 0.1 on {sum(g <= .1 for g in gaps)}, largest gap {max(gaps):.1f} ({tag(REVIEWED[int(np.argmax(gaps))])})")

print('\nPART 2. Plan, launch, failure and resume')
git = lambda *a: subprocess.check_output(('git',)+a, text=True).strip()
pushes = {line.split()[0]: line.split('{')[1].split('}')[0] for line in git('reflog', 'show', '--date=format:%H:%M:%S', 'origin/organised').split('\n')[:60]}
for rev, what in (('8b426f764', 'the review that proposed the test'), ('9344cc3cb', 'plan'), ('9d8fc57f0', 'runner and tests'), ('09d27c6af', '95 finished paths and the failure'),
                  ('0b8487c93', 'runner fix and the plan note'), ('2788e0ebf', 'results')):
    print(f"  {rev} {what}: committed {git('show', '-s', '--format=%cd', '--date=format:%H:%M:%S', rev)}, pushed {pushes.get(rev)}")
failed, state = json.loads((OUT/'failed_search.json').read_text()), json.loads((OUT/'state.json').read_text())
print(f"  first launch started {failed['started'][11:19]}, ended {failed['ended'][11:19]}, finished paths {len(failed['search'])}, failures {[(f['case'], f['arm']) for f in failed['failures']]}; "
      f"scores read before the failure: {len(failed['diagnose'])}; resume started {state['started'][11:19]}, failures {state['failures']}")
print(f"  plan lines changed between the plan commit and the launch: {git('diff', '--shortstat', '9344cc3cb', '9d8fc57f0', '--', HERE+'/plan.md')}; after the launch: {git('diff', '--shortstat', '9d8fc57f0', '2788e0ebf', '--', HERE+'/plan.md')}")
before_launch = git('show', '9d8fc57f0:'+HERE+'/plan.md')
print(f"  limits in the plan at launch: '11 of 21' {'11 of 21' in before_launch}, 'three or more of the 34' {'three or more of the 34' in before_launch}, '15 of 21 or more' {'15 of 21 or more' in before_launch}, '1.21 per real value' {'1.21 per real value' in before_launch}")
changed = [l.split('\t')[-1] for l in git('diff', '--name-status', '09d27c6af', '2788e0ebf', '--', str(OUT)).split('\n')]
print(f"  search records changed after the failure commit: {[c for c in changed if '/fits/' in c or '/forecasts/' in c]}; other files changed there: {sorted({'/'.join(Path(c).parts[3:5]) if '/scores/' in c else Path(c).name for c in changed if '/fits/' not in c and '/forecasts/' not in c})}")
print(f"  code changed between launch and resume: {git('diff', '--stat', '9d8fc57f0', '0b8487c93', '--', 'experiments').split(chr(10))[:-1]}")
print(f"  inputs with a changed hash between the two launches: {[n for n in state['sha256'] if state['sha256'][n] != failed['sha256'][n]]}")
print(f"  fits holding a rejected field trial: {[(a, tag(k)) for a in ARMS for k in keys if any('failed_field_trials' in st for st in ft[a][k]['stages'])]}")
meta = W.verify_source()
sites = W.next_sites(NL.B.ROOT/Path(meta['reference'])/'rescore_nearby.json')
with tempfile.TemporaryDirectory() as folder:
    for arm, key in (('from_saved', ('peanut', 2, 5)), ('from_circle', ('star', 3, 4))):
        (Path(folder)/arm/'fits').mkdir(parents=True), (Path(folder)/arm/'forecasts').mkdir(parents=True)
        NL.search(Path(folder), meta, key, sites.get(key), arm)
        again = json.loads((Path(folder)/arm/'fits'/name(key)).read_text())
        strip = lambda record: [{k: v for k, v in st.items() if k != 'seconds'} for st in record['stages']]
        print(f"  replay under the final code, {ARMS[arm]}, {tag(key)}: every stage identical to the saved first-launch record: {strip(again) == strip(ft[arm][key])}")

print('\nPART 3. What could make it look better than it is')
histories = sorted({k[:2] for k in new})
print(f"  the 21 new rows come from {len(histories)} histories (shape and draw); histories holding a row I had already looked at: {sum(any(r[:2] == h for r in REVIEWED) for h in histories)}")
print('  each history from the saved answer, by pair count 3 4 5 6 (= match, < lower, x higher; r marks a reviewed row):')
mark = dict(match='=', lower='<', higher='x')
for s in W.SHAPES:
    print(f"    {s}: " + '; '.join(f"draw {r}: " + ' '.join(mark[kind(sc['from_saved'][(s, r, n)], 'ladder')]+('r' if (s, r, n) in REVIEWED else '') for n in W.COUNTS) for r in W.DRAWS))
for arm, title in ARMS.items():
    print(f"  {title}, all 8 rows of a shape matched or lower: " + ', '.join(f"{s} {8-count(arm, [k for k in keys if k[0] == s])[2]}" for s in W.SHAPES))
plain = [k for k in new if k[0] != 'asymmetric']
print(f"  the 21 without asymmetric, which every search matches: from the saved answer {count('from_saved', plain)[0]} of {len(plain)}, all at once {count('from_saved', plain, 'previous')[0]}, from its circle {count('from_circle', plain)[0]}")
for n in W.COUNTS:
    rows = [k for k in keys if k[0] in W.SHAPES[2:] and k[2] == n]
    print(f"  four shapes at {n} pairs (8 rows): from the saved answer matched {count('from_saved', rows)[0]}, area raw {area('from_saved', rows, lambda r: r['ladder']['area']):.2f}%, "
          f"saved {area('from_saved', rows, lambda r: r['saved']['area']):.2f}%, right outline {area('from_saved', rows, lambda r: r['diagnostic']['area']):.2f}%")

print('\nPART 4. The rule to decide on: the ten-number answer where it passes its own data check, else this path from it (the cost rule, from the saved answer)')
rows48 = sc['from_saved']
print(f"  ten-number answers passing their own check: {sum(rows48[k]['saved']['passes'] for k in keys)} of 48, by shape {[sum(rows48[k]['saved']['passes'] for k in keys if k[0] == s) for s in W.SHAPES]}")
print(f"  answers kept: saved {sum(rows48[k]['choices']['cost'] == 'saved' for k in keys)}, wide {sum(rows48[k]['choices']['cost'] == 'ladder' for k in keys)}; kept answers passing their own check {sum(kept(rows48[k])['passes'] for k in keys)} of 48; "
      f"kept answers failing it: {[tag(k) for k in keys if not kept(rows48[k])['passes']]}")
for s in W.SHAPES:
    rows = [k for k in keys if k[0] == s]
    print(f"  {s}: mean area error saved {area('from_saved', rows, lambda r: r['saved']['area']):.2f}%, rule {area('from_saved', rows, lambda r: kept(r)['area']):.2f}%, right outline {area('from_saved', rows, lambda r: r['diagnostic']['area']):.2f}%; "
          f"rule by count {[float(round(area('from_saved', [k for k in rows if k[2] == n], lambda r: kept(r)['area']), 1)) for n in W.COUNTS]}; worst row {max(100*kept(rows48[k])['area'] for k in rows):.1f}%")
four = [k for k in keys if k[0] in W.SHAPES[2:]]
print(f"  four shapes, 32 rows: saved {area('from_saved', four, lambda r: r['saved']['area']):.2f}%, rule {area('from_saved', four, lambda r: kept(r)['area']):.2f}%, right outline {area('from_saved', four, lambda r: r['diagnostic']['area']):.2f}%; "
      f"the same without the 6 flagged rows {area('from_saved', [k for k in four if kept(rows48[k])['passes']], lambda r: kept(r)['area']):.2f}%")
seconds = [x['seconds'] for x in state['search'] if x['arm'] == 'from_saved']
print(f"  cost of one path from the saved answer: mean {np.mean(seconds):.2f} s, longest {max(seconds):.2f} s, on one thread ({len(seconds)} paths)")
print('seconds', round(time.time()-t0, 1))
