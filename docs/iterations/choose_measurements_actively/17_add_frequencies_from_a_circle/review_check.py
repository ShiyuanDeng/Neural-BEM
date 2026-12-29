"""Reviewer's recount of the frequency ladder (reviewer-fable, 29 December 2026). Saved records and forward checks only.

Part 1 recounts the report and recomputes every ladder answer from its saved state.
Part 2 checks the coordinator's count: per row, keep the cheaper of the two finished searches (16 all at once, 17 ladder).
Part 3 reads the saved stages: where each ladder stage ended.
No fit runs here. The single fits are in review_check_probe.py. Truth scores only. About half a minute:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/17_add_frequencies_from_a_circle/review_check.py
"""
import json, time
from collections import Counter
from pathlib import Path
import numpy as np
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as B
from experiments.choose_next_pair import ladder_a as L, replay_wider_a as W, scene as S, score, table as T
from experiments.choose_next_pair.replay_fits import readings

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-29_add_frequencies_from_a_circle')
keys = [(s, r, n) for s in W.SHAPES for r in W.DRAWS for n in W.COUNTS]
name = lambda k: f'{k[0]}_{k[1]}_{k[2]}_A.json'
sc = {k: json.loads((OUT/'scores'/name(k)).read_text()) for k in keys}
ft = {k: json.loads((OUT/'fits'/name(k)).read_text()) for k in keys}
new = [k for k in keys if sc[k]['cohort'] == 'new']
probed = [k for k in keys if sc[k]['cohort'] == 'probed']
control = [k for k in keys if sc[k]['cohort'] == 'control']
other = W.SHAPES[2:]
meta = W.verify_source()
model = L.stage_model(5)
truths = {s: S.State(curve_from(read(B.INPUTS/'inputs'/s/'truth.json')).coefficients*S.LENGTH, 16.) for s in W.SHAPES}


def gap(k, m):
    x, d = sc[k][m], sc[k]['diagnostic']
    return max(abs(x['cost']-d['cost']), abs(x['cost_fine']-d['cost_fine']))


match = lambda k, m: gap(k, m) <= 1.
short = lambda rows: ', '.join(f'{s} {r}@{n}' for s, r, n in rows)

print('PART 1. Recount from the saved records')
lad, old = [k for k in new if match(k, 'ladder')], [k for k in new if match(k, 'previous')]
print(f'  new rows {len(new)}, probed {len(probed)}, circle and kite {len(control)}')
print(f'  ladder matches {len(lad)} of {len(new)}; 16 all at once matches {len(old)}; saved label agrees {sum((sc[k]["comparison"] == "matched") == (k in lad) for k in new)} of {len(new)}')
print(f'  gained by the ladder ({len(set(lad)-set(old))}): {short(k for k in lad if k not in old)}')
print(f'  lost by the ladder ({len(set(old)-set(lad))}): {short(k for k in old if k not in lad)}')
print(f"  paired check: failures of 16 that the ladder passes {sum(sc[k]['ladder']['passes'] and not sc[k]['previous']['passes'] for k in new)}, "
      f"passes of 16 that the ladder fails {sum(not sc[k]['ladder']['passes'] and sc[k]['previous']['passes'] for k in new)}")
print(f"  both probed rows match again: {all(match(k, 'ladder') for k in probed)}")
for label, groups in (('shape', [(s, [k for k in new if k[0] == s]) for s in other]), ('pairs', [(n, [k for k in new if k[2] == n]) for n in W.COUNTS])):
    for g, rows in groups:
        mean = lambda m: 100*np.mean([sc[k][m]['area'] for k in rows])
        outs = Counter('settled' if sc[k]['ladder']['passes'] and sc[k]['ladder']['stationary'] else 'unsettled' if sc[k]['ladder']['passes'] else 'failed' for k in rows)
        print(f"  by {label} {g}: rows {len(rows)}, 16 matches {sum(k in old for k in rows)}, ladder {sum(k in lad for k in rows)}, outcomes {outs['settled']}/{outs['unsettled']}/{outs['failed']}, "
              f"area saved {mean('saved'):.2f}% 16 {mean('previous'):.2f}% ladder {mean('ladder'):.2f}% right-outline fit {mean('diagnostic'):.2f}%")
print(f"  the {len(lad)} matches: largest cost gap {max(gap(k, 'ladder') for k in lad):.2g}, largest outline difference {100*max(sc[k]['outline_distance'] for k in lad):.4f}%, "
      f"largest paired difference {max(sc[k]['paired_distance'] for k in lad):.2g}")
miss = [k for k in new if k not in lad]
print(f"  the {len(miss)} misses: smallest cost excess at either resolution {min(min(sc[k]['cost_gap'], sc[k]['fine_gap']) for k in miss):.1f}, smallest outline difference {100*min(sc[k]['outline_distance'] for k in miss):.2f}%; "
      f"pass at stage 1 {sum(ft[k]['stages'][0]['passes'] for k in miss)}, at stage 2 {sum(ft[k]['stages'][1]['passes'] for k in miss)}, at the end {sum(ft[k]['stages'][4]['passes'] for k in miss)}; "
      f"slowest point at most 0.105 in {sum(sc[k]['ladder']['slowest'] <= .105 for k in miss)}, of the matches {sum(sc[k]['ladder']['slowest'] <= .105 for k in lad)}; "
      f"end 'no decreasing step' {sum(ft[k]['stages'][4]['stop'] == 'no decreasing step' for k in miss)}")
print('  ladder answers taken on the new rows: cost rule', sum(sc[k]['choices']['cost'] == 'ladder' for k in new), ', old rule', sum(sc[k]['choices']['settled'] == 'ladder' for k in new),
      '; on circle and kite by either', sum(v == 'ladder' for k in control for v in sc[k]['choices'].values()))
print('  stops over all 240 stages:', dict(Counter(st['stop'] for k in keys for st in ft[k]['stages'])))
print(f"  circle and kite: ladder area error larger than saved in {sum(sc[k]['ladder']['area'] > sc[k]['saved']['area'] for k in control)} of {len(control)}")
print('  six pairs, each shape: mean area saved / 16 / ladder / cost rule / old rule; halved; both draws inside their own line (score/line)')
for s in other:
    rows = [(s, r, 6) for r in W.DRAWS]
    out = []
    for m in ('saved', 'previous', 'ladder', 'cost', 'settled'):
        ans = [sc[k][sc[k]['choices'].get(m, m)] for k in rows]
        area = 100*np.mean([x['area'] for x in ans])
        out.append((m, area, area <= 100*np.mean([sc[k]['saved']['area'] for k in rows])/2, all(x['adjusted_pass'] for x in ans), all(x['cross_pass'] for x in ans),
                    ' '.join(f"{x['cross_mse']:.3f}/{x['adjusted_line']:.3f}" for x in ans)))
    print(f"    {s}{' (one probed row)' if any(k in probed for k in rows) else ''}: " + '; '.join(
        f"{m} {a:.2f}% halved {h} inside {p} plain {q} [{t}]" for m, a, h, p, q, t in out))
worst = np.zeros(4)
cross = {}
for k in keys:                                               # every ladder answer again from its saved state
    row = W.saved(meta, *k)
    pairs, data = S.AnglePairs(row['pairs']), readings(row)
    q, x = np.asarray(ft[k]['stages'][-1]['q']), sc[k]['ladder']
    mis = [float(np.sum(np.abs((model.fields(q, pairs, fine=f)[0]-data)/T.ETA)**2)) for f in (False, True)]
    cross[k] = W.unused(row, B.ROOT/W.SOURCE.parent/'fits'/name(k).replace('_A', '_B'))
    unused = float(np.mean((S.rows(model.fields(q, cross[k][0], fine=True)[0]-cross[k][1])/T.ETA)**2))
    area = score.errors(model.state(q), truths[k[0]])['area_error']
    worst = np.maximum(worst, [abs(mis[0]-x['M']), abs(mis[1]-x['M_fine']), 100*abs(min(2., area)-x['area']), abs(unused-x['cross_mse'])])
print('  all 48 ladder answers recomputed from their saved states: largest difference in misfit at 48 and 96 nodes, area % and unused score:', np.array2string(worst, precision=2))
rng = np.random.default_rng(20261229)
print('  the line for the unused readings at six pairs, by 200,000 simulated draws of the same local model (saved line in brackets):')
for s in other:
    for r in W.DRAWS:
        k = (s, r, 6)
        row = W.saved(meta, *k)
        q = np.asarray(ft[k]['stages'][-1]['q'])
        stack = lambda j: np.vstack((j.real, j.imag)).reshape(-1, 28)/T.ETA
        scale = np.r_[np.full(27, .001), .01]
        a, b = (stack(model.fields(q, p, jacobian=True)[1])*scale for p in (S.AnglePairs(row['pairs']), cross[k][0]))
        reg = np.zeros(28)
        reg[9:-1] = scale[9:-1]/model.SCALES
        gain = np.linalg.lstsq(np.vstack((a, np.diag(reg))), np.eye(len(a)+28, len(a)), rcond=None)[0]
        sv = np.linalg.svd(b@gain, compute_uv=False)
        w = np.ones(len(b))
        w[:len(sv)] += sv**2
        extra = np.flatnonzero(w > 1.+1e-9)                   # each weight multiplies its own squared normal draw
        draws = rng.chisquare(len(b)-len(extra), 200000)
        for i in extra:
            draws += w[i]*rng.standard_normal(200000)**2
        x = sc[k]['ladder']
        print(f"    {s} draw {r}: simulated 95% line {np.quantile(draws, .95)/len(b):.3f} [{x['adjusted_line']:.3f}], score {x['cross_mse']:.3f}, inside {x['cross_mse'] <= np.quantile(draws, .95)/len(b)}")
print('  seconds', round(time.time()-t0, 1))

print('\nPART 2. Keep the cheaper of the two finished searches (16 all at once, 17 ladder); no truth')


def cheaper(k, field='cost'):
    return 'ladder' if sc[k]['ladder'][field] < sc[k]['previous'][field] else 'previous'


for field in ('cost', 'cost_fine'):
    print(f"  by {field}: matches {sum(match(k, cheaper(k, field)) for k in new)} of {len(new)} new rows, {sum(match(k, cheaper(k, field)) for k in probed)} of {len(probed)} probed")
print('  rows where the choice differs between 48 and 96 nodes:', short(k for k in keys if cheaper(k) != cheaper(k, 'cost_fine')) or 'none')
same = [k for k in new if abs(sc[k]['ladder']['cost']-sc[k]['previous']['cost']) < 1e-3]
print(f"  rows where the two searches end at the same cost, so the choice is empty ({len(same)}): {short(same)}")
either = [k for k in new if match(k, 'ladder') or match(k, 'previous')]
print(f"  rows matched by either search {len(either)}; of these the cheaper one is the match in {sum(match(k, cheaper(k)) for k in either)}")
left = [k for k in new if not match(k, cheaper(k))]
print(f"  the {len(left)} rows it does not match:")
for k in left:
    x = sc[k][cheaper(k)]
    print(f"    {k[0]} draw {k[1]}, {k[2]} pairs: keeps {cheaper(k)}, cost {x['cost']:.1f} against {sc[k]['diagnostic']['cost']:.1f} from the right outline, area {100*x['area']:.2f}% against {100*sc[k]['diagnostic']['area']:.2f}%, own data check {'passes' if x['passes'] else 'fails'}")
print(f"  kept answers passing their own paired check: {sum(sc[k][cheaper(k)]['passes'] for k in new)} of {len(new)}; cheaper than the saved misfit at both resolutions: "
      f"{sum(all(sc[k][cheaper(k)][c] < sc[k]['saved'][m] for c, m in (('cost', 'M'), ('cost_fine', 'M_fine'))) for k in new+probed)} of {len(new+probed)}")
pick = dict(saved=lambda k: 'saved', previous=lambda k: 'previous', ladder=lambda k: 'ladder', rule=lambda k: sc[k]['choices']['cost'],
            best=cheaper, diagnostic=lambda k: 'diagnostic')
titles = dict(saved='saved', previous='16', ladder='ladder', rule='cost rule on the ladder', best='cheaper of two', diagnostic='right-outline fit')
for label, rows in (('30 new rows', new), ('32 rows with the probed two', new+probed)):
    print(f"  mean area error over the {label}: " + ', '.join(f"{titles[m]} {100*np.mean([sc[k][f(k)]['area'] for k in rows]):.2f}%" for m, f in pick.items()))
print('  six pairs:')
inside = 0
for s in W.SHAPES:
    rows = [(s, r, 6) for r in W.DRAWS]
    ans = [sc[k][cheaper(k)] for k in rows]
    inside += sum(x['adjusted_pass'] for x in ans)*(s in other)
    print(f"    {s}: mean area {100*np.mean([x['area'] for x in ans]):.3f}% (saved {100*np.mean([sc[k]['saved']['area'] for k in rows]):.2f}%), keeps {[cheaper(k) for k in rows]}, "
          f"unused score/line {' '.join(format(x['cross_mse'], '.3f')+'/'+format(x['adjusted_line'], '.3f') for x in ans)}, inside {[x['adjusted_pass'] for x in ans]}")
print(f'    inside their own line, four shapes: {inside} of 8')
print(f"  circle and kite without the guard 'keep a saved answer that passes': the cheaper of two beats the saved misfit in {sum(sc[k][cheaper(k)]['cost'] < sc[k]['saved']['M'] for k in control)} of {len(control)} rows; "
      f"mean area error {100*np.mean([sc[k][cheaper(k)]['area'] for k in control]):.2f}% against saved {100*np.mean([sc[k]['saved']['area'] for k in control]):.2f}%")
print('  before six pairs, two-draw means, saved / 16 / ladder / cheaper of two: next pair, then unused readings')
for n in (3, 4, 5):
    for s in other:
        rows = [(s, r, n) for r in W.DRAWS]
        cell = lambda f: ' / '.join(f"{np.mean([sc[k][m if m != 'best' else cheaper(k)][f] for k in rows]):.2f}" for m in ('saved', 'previous', 'ladder', 'best'))
        print(f"    {s} {n}: {cell('next_mse')} ; {cell('cross_mse')}")

print('\nPART 3. Where each saved ladder stage ended (all 48 rows)')
speeds = model.model(28).check_speeds.numpy()


def slowest(q):
    pace = np.abs(speeds@np.asarray(q)[:-1])
    return pace.min()/pace.mean()


stuck = lambda st: st['steps'] <= 1 and st['refused'] >= 15
rows_out = []
for k in keys:
    st = ft[k]['stages']
    slow = [slowest(x['q']) for x in st]
    eps = [np.exp(x['q'][-1]) for x in st]
    area = [100*score.errors(model.state(np.asarray(x['q'])), truths[k[0]])['area_error'] for x in st]
    first_floor = next((i+1 for i, v in enumerate(slow) if v <= .105), None)
    first_stuck = next((i+1 for i, x in enumerate(st) if stuck(x)), None)
    rows_out.append(dict(k=k, ok=match(k, 'ladder'), slow=slow, eps=eps, area=area, floor=first_floor, stuck=first_stuck,
                         over=st[0]['M']/st[0]['N'], start=100*score.errors(model.state(np.asarray(ft[k]['start'])), truths[k[0]])['area_error']))
for label, group in (('matches (all 48 rows)', [x for x in rows_out if x['ok']]), ('misses (all 48 rows)', [x for x in rows_out if not x['ok']])):
    print(f"  {label}: {len(group)} rows; first stage ends with misfit below 0.5 per value in {sum(x['over'] < .5 for x in group)}; at the speed floor after stage 1 in {sum(x['slow'][0] <= .105 for x in group)}, "
          f"after stage 1 or 2 in {sum(min(x['slow'][:2]) <= .105 for x in group)}; material after stage 1 outside 14 to 18 in {sum(not 14 <= x['eps'][0] <= 18 for x in group)}; "
          f"area error after stage 1 above the starting circle's in {sum(x['area'][0] > x['start'] for x in group)}; some later stage with every trial refused in {sum(x['stuck'] is not None for x in group)}")
print('  the starting circle against the 0.4 GHz readings, misfit per real value, lowest to highest over the 8 rows of a shape; then the saved ten-number answer: slowest point, area error %')
for s in W.SHAPES:
    start = [ft[k]['stages'][0]['start_M']/ft[k]['stages'][0]['N'] for k in keys if k[0] == s]
    ten = [np.asarray(W.saved(meta, *k)['fit']['q']) for k in keys if k[0] == s]
    pace = [np.abs(model.model(10).check_speeds.numpy()@q[:-1]) for q in ten]
    print(f"    {s}: {min(start):.0f} to {max(start):.0f}; saved answer slowest point at most 0.12 in {sum(p.min()/p.mean() <= .12 for p in pace)} of 8, "
          f"area error {min(100*sc[k]['saved']['area'] for k in keys if k[0] == s):.1f} to {max(100*sc[k]['saved']['area'] for k in keys if k[0] == s):.1f}")
print('  star, each row: the larger of orders +2 and -2 in the saved ten-number answer, then at the end of 16, mm (a five-lobed outline has orders -4, 1 and 6 only)')
size = lambda q: 1000*max(np.hypot(q[5], q[6]), np.hypot(q[7], q[8]))          # the family's order: -1, -2, 2, then the extra ones
print('    ' + ', '.join(f"{k[1]}@{k[2]}: {size(W.saved(meta, *k)['fit']['q']):.0f} then "
                         f"{size(json.loads((L.B.ROOT/L.PREVIOUS/'fits'/name(k)).read_text())['fit']['q']):.0f}" for k in keys if k[0] == 'star'))
print('  each row: match, start circle area %, then per stage slowest point/area %/material; ! marks a stage in which every trial was refused')
for x in rows_out:
    st = ft[x['k']]['stages']
    print(f"    {x['k'][0]} {x['k'][1]}@{x['k'][2]} {'match' if x['ok'] else 'MISS '} start {x['start']:.0f} | " + ' | '.join(
        f"{x['slow'][i]:.3f}/{x['area'][i]:.0f}/{x['eps'][i]:.1f}{'!' if stuck(st[i]) else ''}" for i in range(5)))
print('seconds', round(time.time()-t0, 1))
