"""Reviewer's recount of the kite coverage test (reviewer-fable, 29 December 2026). Reads saved records only: no draw,
fit, solve or scoring. Run from the root: python docs/iterations/quantify_shape_uncertainty/16_test_kite_coverage/review_check.py"""
import csv, json, os
from pathlib import Path
import numpy as np
from scipy.stats import binomtest, spearmanr

R = Path('results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage')
frozen, rows = json.loads((R/'classification.json').read_text()), json.loads((R/'scores.json').read_text())
table = list(csv.DictReader((R/'draws.csv').open()))
assert [r['draw'] for r in rows] == list(range(1, 101)) and len(table) == 100
wil = lambda h, n: '{:.1f}-{:.1f}%'.format(*(100*x for x in binomtest(h, n).proportion_ci(method='wilson')))
ok = [r for r in rows if r['truth_pass']]
no = [r for r in rows if not r['truth_pass']]
print('1. Counts')
for name in ('expanded', 'plain', 'fixed'):
    h = lambda g: sum(r[name]['hit'] for r in g)
    w = lambda g: np.mean([r[name]['width_mm'] for r in g])
    print(f"  {name}: all {h(rows)}/100 ({wil(h(rows), 100)}) at {w(rows):.3f} mm; truth passes {h(ok)}/{len(ok)} at {w(ok):.3f}; truth rejected {h(no)}/{len(no)} at {w(no):.3f}; "
          f"misses beyond 0.25 mm {sum(r[name]['worst_mm'] > .25 for r in rows)}, worst {max(r[name]['worst_mm'] for r in rows):.3f} mm; missed draws {[r['draw'] for r in rows if not r[name]['hit']]}")
print(f"  search misses among passing truths: {sum(not r['expanded']['hit'] for r in ok)} of {len(ok)}, upper 95% bound {100*binomtest(0, len(ok)).proportion_ci(method='wilson').high:.2f}%")
print(f"  forecast from scattered stand-ins on the {len(ok)} passing truths: {sum(r['forecast'] for r in ok):.2f}; recomputed from held/passing {sum(r['standins']['scatter']['held']/r['standins']['scatter']['passing'] for r in ok):.2f}; on all 100: {sum(r['forecast'] for r in rows):.2f}")
for a, b in (('expanded', 'plain'), ('expanded', 'fixed')):
    win = sum(r[a]['hit'] and not r[b]['hit'] for r in rows)
    loss = sum(r[b]['hit'] and not r[a]['hit'] for r in rows)
    print(f"  {a} against {b}: {win} wins, {loss} losses, exact two-sided p {binomtest(win, win+loss).pvalue:.4f}")
print(f"  status { {r['status'] for r in rows} }, fits passing {sum(r['fit_pass'] for r in rows)}, stationary {sum(r['stationary'] for r in rows)}, stopped growing {sum(bool(r['stable']) for r in rows)}, "
      f"rejected truths {[r['draw'] for r in no]}, errors {sum(any(k.endswith('error') for k in r) for r in rows)}")
sca = [r['standins']['scatter'] for r in rows]; edg = [r['standins']['edge'] for r in rows]
print(f"  stand-ins: scattered held {sum(s['held'] for s in sca)}/{sum(s['passing'] for s in sca)}, edge held {sum(s['held'] for s in edg)}/{sum(s['passing'] for s in edg)}")
print(f"  csv agrees with scores on the three hit columns: {all((t['expanded_hit'], t['plain_hit'], t['fixed_hit']) == tuple(str(r[n]['hit']) for n in ('expanded', 'plain', 'fixed')) for t, r in zip(table, rows))}")

print('2. Frozen before scoring')
same = all(all(r[k] == f[k] for k in f) for f, r in zip(frozen, rows))
print('  every value of the frozen roster is unchanged in the scores:', same, '; frozen keys that hold truth:', [k for k in frozen[0] if 'truth' in k or 'hit' in k or 'required' in k])
t_roster, t_scores = os.path.getmtime(R/'classification.json'), os.path.getmtime(R/'scores.json')
per = [(os.path.getmtime(R/str(i)/'classification.json'), os.path.getmtime(R/str(i)/'score.json')) for i in range(1, 101) if (R/str(i)/'score.json').exists()]
print(f"  roster saved {t_scores-t_roster:.1f} s before the scores file; per draw files found {len(per)}; last own classification {max(p[0] for p in per)-t_roster:+.2f} s against the roster; "
      f"first score {min(p[1] for p in per)-t_roster:+.2f} s after the roster; every draw classified before it was scored {all(a < b for a, b in per)}")

print('3. What the truth needed, and what a band of one fixed width rests on')
need = np.array([r['required_half_mm'] for r in rows]); width = np.array([r['expanded']['width_mm'] for r in rows]); noise = np.array([r['noise_sum_squares'] for r in rows])
print(f"  needed half-width: mean {need.mean():.3f}, median {np.median(need):.3f}, range {need.min():.3f}-{need.max():.3f}; sorted top eight {np.round(np.sort(need)[-8:], 2).tolist()}")
print('  hits of a fixed band by half-width in mm:', {h: int((need <= h).sum()) for h in (1.5, 2.0, 2.25, 2.5, 2.75, 2.83, 3.0, 3.6)}, '; smallest half-width for 91, 95, 98 hits:', [round(float(np.sort(need)[k-1]), 2) for k in (91, 95, 98)])
other = np.array([(need <= r['radius_mm']).sum() for r in rows])
print(f"  had the fixed width been taken from another draw's search instead of draw 0: hits min {other.min()}, lower quarter {int(np.percentile(other, 25))}, median {int(np.median(other))}, max {other.max()}; "
      f"draws giving 91 or more {int((other >= 91).sum())}, 95 or more {int((other >= 95).sum())}; fixed radius used {rows[0]['fixed_radius_mm']:.3f} mm")
print(f"  expanded width: range {width.min():.2f}-{width.max():.2f} mm; rank correlation with noise size {spearmanr(width, noise)[0]:+.2f}, with what the truth needed {spearmanr(width, need)[0]:+.2f}; "
      f"needed against noise size {spearmanr(need, noise)[0]:+.2f}")
for lo, hi in ((0, 25), (25, 50), (50, 75), (75, 100)):
    pick = (noise >= np.percentile(noise, lo)) & (noise <= np.percentile(noise, hi)) if hi == 100 else (noise >= np.percentile(noise, lo)) & (noise < np.percentile(noise, hi))
    print(f"    noise quarter {lo}-{hi}%: noise sum of squares {noise[pick].mean():.1f}, expanded width {width[pick].mean():.2f} mm, needed half-width {need[pick].mean():.2f} mm, "
          f"share of the half-range used {np.mean(need[pick]/(width[pick]/2)):.2f}, expanded hits {sum(rows[i]['expanded']['hit'] for i in np.flatnonzero(pick))}/{pick.sum()}")
print(f"  search cost: {sum(r['cpu_s'] for r in rows)/100:.0f} CPU seconds a draw; of that the fit and its first profiles {np.mean([r['profiles']['cpu_s'] for r in rows]):.0f} s")
