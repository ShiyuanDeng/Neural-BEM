# Start with coincident transmitters and receivers

29 December 2026, investigator-placement. Written before changing the default.

The user asked “here its all theoretical so i actually never liked the 10 deg setting as it feels
arbitrary. can we just make the default 0?” Use (0°,0°), (120°,120°), (240°,240°) for the three
starting pairs. Keep the old 10° starts available by name. The user asked to leave both later
angles free and count how often they separate. The earlier [mixing test](../12_test_cross_pair_reception/results.md)
and [paired run](../11_rerun_without_the_material_limit/results.md) both started with 10° gaps.

## What changes and what stays

- Change the starting pairs in continuous.py. The original fixed layout starts at 10° gaps.
  Replace just its starting prefix for the new default so the next fixed fallback stays (80°,90°).
  Keep the saved layouts intact. Support the earlier 10° prefix in comparison runners.
- Keep the 10° rotate control and the close seed used in the two-angle search, the 36 sites spaced
  by 10°, and the 10° close seed in cross_pair.py. These help search for a later pair. They impose
  no minimum gap on free angles. The old integer-table close rule and round0 controls are separate.
- Before continuing past the first circle start, check the measured fits, two nearby states,
  finite gains and ten derivatives against centred differences. Check the reciprocal counts and
  the paired and joint scores in tests. Stop on a failed check. Keep the first fits as evidence.

## Questions and settings

Compare paired A starting at 0° against A starting at 10° in activity 11. Does recovery change?
At the new start, repeat A (one link per pair), B (all links at A's positions) and C (all links,
joint selection) as in activity 12. Compare B against A, C against B and three cross-connected
pairs against six paired ones. Check how much gain a matched number of independent repeats predicts.
Count later separations above 0.001°, above 1° and above 90°. Report exact coincidences and gaps near
the duplicate threshold. One angle per pair would require a separate test.

Use the same first six TG-002 shapes at contrast 4, draws 2 and 3, one centred start per fit,
no localisation. Use modal Müller, slider and recovered contrast for the lowest real frequency
band-1 warm-up then the same ten-number ring fit and continuation. Keep the 0.30 m ring,
five real frequencies 0.4 to 1.2 GHz, fixed noise 0.0004445 per component and matched draws by slot.
Use only scattered fields. The same-site starts yield three paired or six distinct cross-connected
links. As in activity 12, treat sites within 0.001° as coincident for deduplication only. Keep just
the first reading, noise draw and score contribution for reciprocal twins. Use the original
three-state score. No new search for a reconstruction start.

Report missing plus excess area over true area (capped at 200%, also charged for invalid fits),
mean absolute relative contrast error, 95% data checks at both resolutions, failures and time.
Use equal weights for shapes, draws and counts. Call lower mean area error promising with at least
four of six shape wins over 3–6 for the start comparison and B against A, 4–6 for C against B,
and separately for the three against six comparison. Check field accuracy as in activity 12.

## Commands and budget

The coordinator estimated about 120 fits. Exactly 12 cases times four A fits, one shared B/C fit
and six later B/C fits gives 132. No extra fit for the initial checks. One detached CPU process,
one numerical thread, limit 30 minutes. Keep the state, fits, checks, scores and summary in the
output folder below. Save figures in figures/ and findings in results.md here.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_{continuous,cross_pair,checked_rule,checked_fit,provisional_grid}.py
python -m experiments.choose_next_pair.cross_pair --out results/active_sensing/2026-12-29_zero_gap_start
python -m experiments.choose_next_pair.report_cross_pair results/active_sensing/2026-12-29_zero_gap_start
```
