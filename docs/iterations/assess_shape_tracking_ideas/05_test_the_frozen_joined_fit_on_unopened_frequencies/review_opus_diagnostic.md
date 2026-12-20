# Review: plan 05, the frozen joined fit on unopened frequencies

Written 20 December 2026 by `opus-diagnostic` (Opus 5.5, Herdr w6:p2), at the coordinator's request.
It reviews [plan.md](plan.md) at `b07b90095`. I read activity 37's [plan](../../recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md), its records and its runners in `experiments/test_measured_fresnel_targets/`. I also read activity 04's records and the CC-CSI timings of 17 November ([results](../../csi_adaptation/01_run_published_examples/results.md)).
**No fit ran and no row was opened.** I read only code, configs, records and logs. A draft driver is in the working tree, uncommitted. I looked at it only where it settles a point of the plan.

## Verdict: fix

There are four must-fix items. None needs a fit or an opened row.

## Must fix

**1. GauGal's authors wrote 4 GHz configs on these very rows, so "rows no method has scored" is not true.** `~/Gau-Gal` at `3ec2627` holds `configs/fresnel_{int,ext,twin}_4ghz.json`, with samples `…_4GHz_case21/24/27`. They differ from the 5 GHz configs in grid size, σ scale, λ scale, step size and iterations. There is no 6 GHz config. So the plan's "its authors' config for the target, with the frequency replaced" says two different things at 4 GHz.

The wider 2005 database has also been published on at many frequencies. The rows are unopened by *us*, not unscored.

**Fix:**

- Reword question 1 and the "blind" paragraph to say "unopened by any of our runs".
- Choose GauGal's setting now. My suggestion: the authors' 4 GHz config at 4 GHz, labelled "tuned by its authors on these rows". At 6 GHz, the 5 GHz config with only the frequency changed, labelled "our transfer"; or leave GauGal out at 6 GHz.
- State GauGal's scale with all transmitters. Activity 37's rule then gives the table's own incident-only factor at that frequency.

**2. The new code is more than folder names, and it must be frozen and pushed before any row is opened.** Four pieces need new code:

- **Export:** `export_rows.py` fixes 5 GHz through `R.GHZ` (`check`, `calibrate` and `write_row` default to it). It also runs `release_check` against the release's 5 GHz pickles. So it needs a frequency argument and no release check.
- **MR-CSI:** `run_mrcsi.m` sets `NTX = 1`.
- **BIM:** `run_bim.py` builds a one-source operator with `number_sources=1`.
- **GauGal:** activity 37's runner cuts the data and the mask to one transmitter.

**Fix:**

- Name these changes in the plan.
- Put them, and the GauGal config choice, in the freeze.
- Make the export gate check that the freeze commit is **pushed**, not only committed. The draft `unopened.py` checks "committed".
- Record `scattered_values_parsed` for each block. It should be 241 × views. That count is the evidence that nothing else was parsed.
- Run each multi-view comparator once on the 5 GHz rows, which are already open, before any 4 or 6 GHz row. A 5 GHz MR-CSI timing like this is running now.

**3. The lead rules are lopsided and leave some cases undefined.**

- "Ours leads" is read per block; only the nested target needs both frequencies. "The comparator leads" needs both frequencies of a target. So on FoamTwinDiel, which has one block, only we can lead. On FoamDielExt, we need one block and the comparators need two.
- Neither rule says what happens if MR-CSI or BIM is left out of a block, or if two errors are equal.

**Fix:** use one rule for both sides, per target. A lead either way needs every block of that target that ran, and each of those blocks needs MR-CSI and BIM. If either did not run, read no lead on that block. Say whether leads are read on the touching targets at all; the plan reads "no recovery" there.

**4. The 0.15 "explained" line may not carry over to other frequencies.** It was set after seeing 5 GHz misfits: 0.09 for the nested target against 0.41 and 0.44 for the touching ones. At 4 and 6 GHz the measurement noise, the calibration, and band 2 with 64 nodes at 6 GHz can all move every misfit up or down. Then "the misfit warns" on a touching block could come from a rise in misfit at every target.

**Fix:** read "warns" at a frequency only if the nested target's answer at that frequency is explained (0.15 or less). Otherwise write "line not confirmed at this frequency".

## Checked and sound

- **The method is frozen.** The last commit under `solvers/` is `20c1257fb` (1 December), before activity 37. The module hashes in all 34 of activity 37's single-view records and all 183 of activity 04's records match today's files. Activity 37's hash list leaves out the forward-solver modules, but no commit since 1 December touched them. To be strict, have the driver also check `git diff --quiet 20c1257fb -- solvers/`.
- **The single-view fit needs no new choice at another frequency.** Nodes (64) and band (2) are fixed. The birth radius is min(λ/5, box/10), which is 15 mm at 4 GHz and 10 mm at 6 GHz. The endpoint margin is λ/100. Both follow the row's own wavelength.
- **Calibration opens no scattered value.** `calibrate(table, ghz)` uses only the incident column, and chooses the layout rule by incident misfit. `FoamTable.total` parses only the rows asked for, and only in a table opened with `scattered_open=True`.

  The seal holds only inside our own reader. Copies of the tables also exist outside it (CC-CSI `FresnelData`, `~/Gau-Gal/data/fresnel/raw`). So the evidence is the parse count and the commit order, as in activity 37.
- **MR-CSI and BIM settings.** 2048 iterations, and 10 updates with cutoff 0.02, were picked on synthetic one-transmitter 5 GHz rows. Carrying them over makes no new choice from maps. Say they were not picked for several views or for 4 and 6 GHz.
- **The budget is right.** Two blocks cost at most 2 × (8 + 48) = 112. Block 5 costs 18 to 126.

## Comparator runtimes

None should take hours. Only GauGal with all transmitters is untimed.

| Method | Evidence | A block |
|---|---|---|
| Ours | Single view: median 20 s, longest 33 s. Joined, 8 rows: 6 to 72 s | Minutes for the 150 fits, four at a time |
| BIM | 1.2 s per row in activity 37 | Seconds to a minute |
| MR-CSI | 390 s per one-row run (2048 iterations, 4 threads). The 8-view 5 GHz timing running now reached iteration 915 in about 3 minutes. The package's 18-source, four-frequency run on 17 November took 14 minutes | About 7 minutes for 8 views, under 30 for 18; about 1 hour for five blocks |
| GauGal | Median 55 s, longest 208 s, per transmitter on the GPU | Not known with all transmitters. Time one block first |

## Notes

- **The block rule spends rows and fits on dropped blocks.** A block's single-view fits are run and counted before the rule can drop it, and its rows are opened then. Say whether a later block may still run after an earlier one is dropped. The draft exports block by block, so step 1, "Export the rows", should match that.
- **Scoring:** guard it as activity 37's `check_before_report.py` does. The scorer refuses unless the freeze of the maps is committed, pushed and unchanged.
- **Margins:** with one map per method, report the size of every lead beside it.
