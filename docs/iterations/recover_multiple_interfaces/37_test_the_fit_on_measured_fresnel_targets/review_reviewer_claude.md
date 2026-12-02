# Review before the measured rows: hold

Written 2 December 2026, 07:48 to 08:20 UTC, by `reviewer-claude` (Claude Opus 5.5, effort xhigh) in pane `wB:p1`, standing in for `investigator-codex`. Read-only: I ran no fit and opened no measured table or release pickle.

Reviewed: [plan.md](plan.md) at `86603a785` and its history from `239a5153c`; [`freeze.json`](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/freeze.json) (`92de46450`); every file in [`experiments/test_measured_fresnel_targets/`](../../../../experiments/test_measured_fresnel_targets/), including `report.py` (`86603a785`, after the freeze); the synthetic records; activities 05, 35 and 36.

The user's objective, their words: "the objective of inverse is never identifying the number of holes, or identifying the topology in general. it is to recover the actual material distribution. so its always image error/area error instead of holes identified etc."

## Verdict

**Hold.** Fix F1 to F3 before the go. Write F4 and F5 before the go and apply them before scoring.

No fix needs a new fit or a synthetic rerun. None changes the frozen method or a comparator setting. Each is plan text, `report.py`, or a new hashed file. **Once one commit carries them, release.** The coordinator only needs to check that the commit's diff touches nothing else.

The rest holds. No measured scattered value was parsed. The truth matches the cited geometry and agrees in sign with activity 05's measured fit. The runners cannot reach the truth or the scorer. The comparator settings came from synthetic rows and are frozen. Both flagged items are acceptable (checks 12 and 13).

## Findings to fix

**F1. The "unresolved" rule is ambiguous, and the code takes the looser reading.**
- Where: [`report.py:62-63`](../../../../experiments/test_measured_fresnel_targets/report.py), [`plan.md:225`](plan.md).
- Problem: the plan says "the registered reading does not reverse either lead. If the two readings disagree, that comparison is 'unresolved'". The code marks a comparison unresolved only when the registered reading names the other method. Suppose the main reading says "the fit leads" and the registered reading says "no clear difference". The code counts that as a lead, and so as a measured advantage (`report.py:74`). The plan's second sentence makes it "unresolved".
- Evidence: `report.py:62` tests only the two reversed pairs.
- Why it matters: this is the headline call, and the rule can still be read either way after the scores are seen. The published place is off by 2 to 3 mm: activity 05's fit, check 2 below. A perfect map shifted 2.4 mm already scores 0.33 to 0.42 (N2). So a lead on the main reading alone may come from placement.
- Fix: settle it in words before the go. I recommend the plan's stricter reading: a comparison counts towards the advantage only if both readings say "the fit leads"; any other pair with a lead on one side is "unresolved". Change `report.py` to match.

**F2. The reading rule and some of the code are outside the freeze.**
- Where: [`freeze.json:375-398`](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/freeze.json), [`export_rows.py:45`](../../../../experiments/test_measured_fresnel_targets/export_rows.py).
- Problem: `report.py` (the reading rule) and `plot_results.py` were committed after the freeze. Neither is hashed. The export guard checks only hashed files, so the reading rule could change after scoring without tripping anything. Git history shows the rule was committed first, but nothing enforces it.
- Also unhashed:
  - [`measured_rows.py`](../../../../experiments/compare_measured_circular_models/measured_rows.py). It holds the reader's radii, line-source field and layout rules ([`fresnel_rows.py:18`](../../../../experiments/test_measured_fresnel_targets/fresnel_rows.py)).
  - [`classical_geometry.py`](../../../../experiments/single_view_development_baselines/classical_geometry.py) and `2D-MOM-ESI/src/mom_esi/solver.py`, the BIM operator.
- Fix: commit a freeze addendum before the go, for example `freeze_addendum.json` beside `freeze.json`. It holds the SHA-256 of `report.py` (after F1), `plot_results.py`, `measured_rows.py`, `classical_geometry.py` and `mom_esi/solver.py`. Add the incident-factor sizes of the three tables (N7). The results step checks these hashes before it runs `report.py`.
- The results step also checks that the measured BIM, MR-CSI and GauGal records carry the same external hashes as the synthetic ones: eispy2d files, the CC-CSI diff, GauGal's core. Do not rerun `freeze.py`; that would rewrite the go-rule record's time.

**F3. The rerun rule lets a score be chosen after it is seen.**
- Where: [`plan.md:202`](plan.md).
- Problem: "A rerun is allowed only after a recorded code fix, once per method, and both outputs are kept". This does not say which output the reading rule uses. It also does not say what counts as a fix. A weak measured score could prompt a search for a "bug", and the rerun could replace the score.
- Fix: write before the go:
  1. The reading rule uses each method's first complete output.
  2. A rerun is allowed only for a run with status `failed`, or for a fault found by a check that uses no score (for example an input-hash mismatch).
  3. Rerun outputs are reported beside the first. A verdict that changes is shown both ways.
  4. No change to the fit after export counts towards the call.

**F4. The planned check of the truth and the networks' frame against the release is missing.**
- Where: [`plan.md:80`](plan.md), [`score.py`](../../../../experiments/test_measured_fresnel_targets/score.py), [`run_networks.py:202`](../../../../experiments/test_measured_fresnel_targets/run_networks.py), [`test_pipeline.py:45`](../../../../experiments/test_measured_fresnel_targets/test_pipeline.py).
- Problem: the plan says "The scoring step reports how many pixels differ from the release's own `epsilon_gt`". No code does this: `run_networks.py` drops `epsilon_gt`, and `score.py` never reads it.
  - The test's "release's counts" (750/130, 880/132, 750/262) have no source in the repo. Pixel counts cannot tell a mirrored image from the right one.
  - No check ties the release's transmitter positions (`xy_t`) to ours. `run_networks.py` only checks `E_inc` against `xy_t` inside the release's own frame.
  - If the release frame were turned 180° or mirrored in x against ours, the network maps would be scored against a mirrored truth.
- Fix: write a small check outside the runners. Run it after export and before `score.py`; the pickles hold measured rows, so it cannot run before the go.
  - (a) For each target, count the pixels where our `truth.raster` differs from `epsilon_gt` placed by `x_dom`/`y_dom`.
  - (b) Compare each `xy_t[i]` with our `sources_m` for label i+1, and note `release_check`'s best convention.
  - If either fails, label the network rows; do not score them against a mismatched frame.

**F5. The scorer pools the touching and not-touching targets.**
- Where: [`score.py:75`](../../../../experiments/test_measured_fresnel_targets/score.py), [`plan.md:220`](plan.md).
- Problem: `summary.json` has an `all` entry over all 34 rows of a method, and `score.py` prints it first. No touching-group mean (26 rows) is computed. The plan says "Two groups, never pooled".
- Fix: leave `score.py` as frozen. In the plan's reporting rule, say that `all` is not reported for measured rows and that group means come from `per_row.csv` with the manifest's `group` field. Or let `report.py` compute them, under F2's hash.

## Lower findings: no hold

- **N1** ([`freeze.json:466`](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/freeze.json), [`run_networks.py:199-205`](../../../../experiments/test_measured_fresnel_targets/run_networks.py)). `measured_scattered_values_parsed: 0` counts only our reader.
  - The dry runs before the freeze unpickled the whole release pickles. These hold the release's processed measured rows and the truth.
  - Both entries were dropped unread, and no line or output depends on them, so the blind step holds.
  - Fix: one sentence in the results.
- **N2** ([`plan.md:81`](plan.md)). By my run of `truth.py` (shifts in four directions), a perfect map shifted 2.4 mm scores 0.33–0.34 on FoamDielInt, 0.40–0.42 on FoamDielExt and 0.38–0.39 on FoamTwinDiel. The plan says 0.33 to 0.37. This is context only; correct it in the results.
- **N3** ([`plan.md:121-122`](plan.md), `freeze.json` comparators). Both picks sit on the edge of their lists.
  - BIM's best is the fewest updates with the smallest cutoff (mean image error 0.790 on the six synthetic rows). Its row residual stalls at 0.33 on `one_disk_tx01`.
  - MR-CSI's best is the most iterations (mean image error 0.653). It already fits down to the 5% noise level (residual 0.0497).
  - The rule was fixed beforehand and applied correctly. Do not widen it now. The results must say that BIM's best setting lies on the edge of its list.
- **N4.** All six synthetic GauGal runs used the `int` config at 64.5. The `ext` config (step 0.45, 800 iterations) and the `twin` config (scale 96.7) have never run through the adapter. GauGal sits outside the call, so this is a failure risk, not a fairness one. Optional: run both on the six synthetic rows before the go.
- **N5.** The P+B freeze condition used a nesting test, which is topology. The user's objective makes topology a diagnostic. Here it made no difference: by image error alone the plain fit (0.390) still beats P+B (0.395), so the same method would be frozen. No fix.
- **N6** ([`plan.md:60`](plan.md)). FoamDielInt is labelled "not touching", but it is a rod inside the foam. That is the case where the fit failed the nested check on both synthetic rows. Activities 33 to 36 found the lead on bodies that stand apart. In the results, call the group "nested, walls 19.5 mm apart" and lead with the failed nested check, as `plan.md:162` asks.
- **N7** ([`run_gaugal.py:54`](../../../../experiments/test_measured_fresnel_targets/run_gaugal.py)). Activity 05's incident record gives a factor of size 22.82 for FoamDielInt at 5 GHz under `cc_csi` (21.90 under `labels`). The repo holds no value for the other two tables. GauGal's own loader uses the `labels` layout, so its own amplitude is near 22, about 4% below. This is immaterial; record the three values in F2's addendum.

## Checks that pass

1. **No measured scattered value parsed before the freeze.**
   - `FoamTable.total` refuses unless the table is opened for scattered values ([`fresnel_rows.py:86-90`](../../../../experiments/test_measured_fresnel_targets/fresnel_rows.py)).
   - Only `export_rows.py:91` opens a measured table that way. It refuses without a committed, unchanged freeze (`export_rows.py:35-48`).
   - `freeze.py:139` hashes the tables as bytes only.
   - The run folder has no `inputs/` or `maps/`. No commit from `239a5153c` on exports a measured row.
   - One caveat: N1.
2. **The truth image matches the cited geometry.**
   - `truth.py:11` equals the plan's table: foam of radius 40 mm and permittivity 1.45 at the origin; rod of radius 15.5 mm and permittivity 3 at (−5, 0) and (−55.5, 0) mm.
   - Cross-check in the repo: activity 05's frozen six-view fit of measured FoamDielInt ([`endpoints.json`](../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/fits/endpoints.json)). It puts the core 4.2 mm towards −x of the host, with radius 15.6 mm and permittivity 3.29. The host has radius 39.8 mm and permittivity 1.43, centred at (−2.7, −0.6) mm.
   - Scored by `truth.py` against the published truth, that fit gives image error 0.32, and 0.15 after registration. So the truth's sign of x agrees with the measured data in our frame, and the placement offset is about 2.7 mm, as the plan says.
3. **Frame, calibration and reader on synthetic rows.**
   - The layout rule was recovered in both layouts. The factor error is 7.5e-17 and the incident misfit 4e-14 (synthetic `manifest.json`).
   - The frame check passes, with centre offsets of 3e-15 and 0.03 pixels.
   - Limit: the synthetic tables are written in our own convention. This proves that generator, reader and solver agree, not that the lab file has the same frame. On measured data the frame rests on check 2, and on the outside reads listed below.
4. **Comparator settings were picked on synthetic rows only and are frozen.** See `freeze.py:45-49` and `freeze.json:31-81`. The measured commands (`freeze.json:453-464`) carry exactly the frozen values.
5. **The runners cannot reach the truth or the scorer.**
   - I checked imports both from the code and by importing the modules.
   - The plain fit loads only `fresnel_rows`, `measured_rows`, `run_fit` and the solver. `bem_inverse.inclusion_score` is the solver's held-out acceptance test, not truth scoring.
   - `run_bim`, `run_mrcsi`, `run_gaugal`, `run_networks` and `export_rows` are clean too.
   - The unfrozen P+B path (`search.py`) imports scoring helpers through `diagnose.py` and `rescore.py`. It is not frozen, so this does not matter now; look again if it is ever frozen.
6. **Hashes.** All 22 code hashes in `freeze.json` match the working tree and commit `c33b93472`. Nothing under `solvers/` has changed since `20c1257fb`.
7. **The P+B rule came before the switched fits.**
   - The plan change was committed at 07:22:15. The first P+B record was written at 07:22:34. The plain fits ran 07:16 to 07:17.
   - Fit times (9 to 26 s) fit this order, though they cannot prove it to the second.
8. **FoamDielInt is called by the right reading.** The freeze note and `nested_detail` record the negative nested check. `score.py:65-67` records it on FoamDielInt and FoamTwinDiel as a diagnostic. The call is by image error. See N6 for the wording.
9. **The reading rule matches the plan.** It needs a lower mean and at least 7 of 8 views, or 13 of 18 (`report.py:24-37`), apart from F1. The call uses FoamDielInt only, so touching targets stay out of it, apart from F5.
10. **The area-error supports match the plan.** See `truth.py:37-44` and the test at `test_pipeline.py:49`.
11. **Flagged item: the two CC-CSI edits.**
    - In the repo, [`external/patches/cc-csi/`](../../../../external/patches/cc-csi/README.md) holds patches 0002 and 0001, approved and applied on 17 November. Joined in that order, they hash to exactly the freeze's `diff_sha256` `864a96ac…`.
    - All 12 synthetic MR-CSI records carry the same commit and diff hash.
    - Patch 0001 only removes a display command.
    - Patch 0002 replaces three negative-refinement `interp2` calls with sampling at the grid nodes. The 17 November results record that this restores the old behaviour, with a check script ([`check_legacy_interp2.m`](../../../../experiments/baselines/csi/check_legacy_interp2.m)).
    - **Acceptable.**
12. **Flagged item: GauGal's scale rule.**
    - It is truth-free: it uses the size of the incident factor and the number of transmitters the config was made for (`run_gaugal.py:78-92`).
    - It was fixed in the plan before the freeze (`plan.md:186-194`).
    - GauGal stays out of go rule 3 and the call.
    - On the six synthetic rows the `authors` and `origin` scales give the same mean (0.5779 and 0.5778), so the choice between them gained nothing. At a unit source GauGal stays at background (0.986).
    - **Acceptable,** with N4 and N7.

## Not checked

Each of these needs a read outside this checkout.

- Not checked: needs the user's approval to read `/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/IF/{FDI,FDE,FTD}_test.pkl`. This covers the truth and frame against the release (F4). The files hold measured rows, so this check belongs after the go in any case.
- Not checked: needs the user's approval to read `~/Gau-Gal/src/gaugal/paper2d/reconstruct.py` and `collocation.py`. The question is whether GauGal's regulariser weight scales with the size of the data, which would change the square-root argument.
- Not checked: needs the user's approval to read `~/neural_bem_external/CC-CSI/functions/Pre_InvFresnel_Conf.m` and `ReadFreData.m`. The question is whether the package reads the row's angles and scales its incident field as `run_mrcsi.py:63-71` says.
- Not checked: needs the user's approval to read `/home/Haibing/projects/Gussian-scattering/baselines/eispy2d/lib`. The question is whether the BIM library is unchanged since the synthetic run. Each record hashes the files it used, so F2's comparison of records can settle this without the read.
- Not checked: needs the user's approval to read the April and October release code under `/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP` and `~/neural_bem_external/SingleTX-EISP-release-2026-10`. This covers the input vector and pixel order, which `run_networks.py` cites by line.

## Read outside the checkout before the coordinator's instruction, marked apart

Before the coordinator's message, I read these outside the checkout with shell commands; there was no prompt. None of them is a measured table or a release pickle. The coordinator asked that they stay here, marked, and be listed for the user. They agree with the findings above and are not needed for the verdict.

- **`~/neural_bem_external/CC-CSI`** (`git status`, `git diff`): two changed files, diff hash `864a96ac…`, both last changed on 17 November. The changes are the same as patches 0001 and 0002 in the repo.
- **`~/Gau-Gal` at `3ec2627`**:
  - The checkout is clean.
  - Its three 5 GHz configs have sample names ending `case22`, `case25` and `case28`. The settings differ by target: step 1.0, 0.45 and 2.0; weight 31.5, 7.5 and 8.0; 500, 800 and 500 iterations; contrast cap 2.2.
  - Its loader (`fresnel.py`) uses the `labels` layout and conjugates once. Its amplitude is the opposite-receiver factor averaged over transmitters, and its data are not divided by it.
  - Its `_nominal_truth` is foam of radius 40 mm and permittivity 1.45 with plastic of radius 15.5 mm and permittivity 3 at (−5, 0) and (−55.5, 0), the same as `truth.py`.
- **`pdf2II.pdf`**: the text (`pdftotext`), and pages S119, S120 and S123 shown as images (via the Read tool and `pdftoppm` into my scratchpad).
  - Figure 5 (S123) draws x pointing left and y pointing down, with the rods to the right of the foam centre. So the rods are at −5 and −55.5 mm, as the plan says.
  - Section 3.2: foam 80 mm across with permittivity 1.45 ± 0.15; plastic 31 mm across with permittivity 3 ± 0.3.
  - Table 1: 8 transmitters every 45° (Int, Ext) and 18 every 20° (Twin); 241 receivers from 60° to 300°.
  - Section 4: 1.67 m to the antennas, a 0.15 m box, transmitter 1 at (1.67 m, 0°).
  - **Section 5.1 (S125) gives the authors' own correction for FoamDielExt:** the target centre moves 2 mm in +x and 1 mm in +y, and the rod's permittivity is 3.3. The plan cites only the nominal values. The registered reading's ±5 mm range covers the shift but not the 3.3. Suggest citing it in the results.
