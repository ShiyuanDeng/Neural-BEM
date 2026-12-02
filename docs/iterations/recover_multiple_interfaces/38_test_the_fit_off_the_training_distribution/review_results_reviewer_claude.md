# Review of the activity 38 results

**Verdict: fix.** Two small faults must be fixed in `results.md`: one conclusion sentence goes beyond the frozen rules (finding 1), and one count is wrong (finding 2). Every reading follows the frozen plan, and every number in the tables recounts. Nothing was chosen after the scores. No new run is needed.

- Reviewer: `reviewer-claude`, Claude Opus 5.5, effort xhigh, 2 December 2026, about 13:10 to 13:40 UTC.
- Reviewed: [`results.md`](results.md) at `d72399593`, against the plan as frozen (`265435c87`; its last change is `4750c9bf4`), [`freeze.json`](../../../../results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/freeze.json), the output lock `3334ddb75`, and [`scores/`](../../../../results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/scores/).
- Read-only. Nothing was read outside the checkout, and nothing was fitted or solved. I recounted with my own script, which reads `per_row.csv` and resamples the same way the plan does (10,000 paired resamples, seed 20261202).

## What I checked, and what holds

| Check | Result |
|---|---|
| Plan and code after the freeze | `plan.md` and all 94 hashed code files are byte-identical to `freeze.json` now. Nothing under `experiments/` or `solvers/` changed between `265435c87` and `d72399593` |
| Order of work | Freeze at 12:46:59. Input files written at 12:47:26–27. Network maps on the control and twin rows at 12:47:39–12:48:01. Format check at 12:48:03. First fit map at 12:48:15. Selector maps last, at 12:57:39–50. Lock at 12:57:59. Scores at 12:58:10. `results.md` at 13:01 |
| Reruns | None. Each of the five run logs holds 432 unique rows, all "ok" or "kept". `fit_state.jsonl` holds one start, 432 unique rows and one end |
| The lock | All 2,160 maps on disk match `outputs_manifest.json`'s hashes. None is missing or failed |
| Format check | Field median 0.018 (conjugated 1.322, reversed 1.114). Shifted-group medians 0.021, 0.026 and 0.044, largest 0.106. April 0.242 against 0.296, and October 0.355 against 0.425: both inside the 0.15 limit. No numerical failure. Series order 42 to 47 |
| Means, medians, area, absolute norms, clamp line | All recount to the printed digits ([results.md:63-91](results.md)) |
| Advantage intervals and readings | All ten rows recount. Each reading follows plan points 2 to 4, including the 0.5 floor in the control. The selector's +0.5 row (0.508) is read "does not recover", as the rule says ([results.md:97-114](results.md)) |
| "Keeps" intervals and readings | All 20 recount, and each verdict follows the 0.10 rule ([results.md:122-128](results.md)) |
| "The selector adds to its fit" | Lower end above zero in every group, including +2.0 (+0.003 [+0.001, +0.006]) ([results.md:116](results.md)) |
| Splits and diagnostics | Bodies kept, maps worse than empty, the selector's choices, stop reasons (56 to 68), close pairs (4 of 48), weak discs (13), area with every disc counted, locked package, twin rows: all recount |
| Budget | 432 fits plus 18 throwaway = 450. 5,153 + 450 = 5,603 |
| Adopted review notes | 6, 8, 11, 12, 13 and 14 appear as report items ([results.md:168, 172-178](results.md)). Note 7 is covered by a test |

Not checked: BIM's largest forward solve (74 steps) and the replay's (30). They are in `records.tar.gz`, not in `per_row.csv`.

## Must fix

**1. One conclusion sentence goes beyond the rules: [results.md:214](results.md).** Must fix.

- "Above the training permittivity, and at six times the training noise, our error rises as fast as the networks'."
- **"As fast as" was never tested.** No interval compares one method's change against another's. The point estimates do not bear it out for the fit: its rise is smaller than the April network's in all four groups (+0.161 against +0.262, +0.379 against +0.519, +0.470 against +0.630, +0.154 against +0.176). The selector's rise is close to April's.
- **The noise group lacks its frozen ending.** The plan says every reading of that group ends "against the 5%-trained weights; the release's 30%-trained weights were not run", and that the group is never called off the training distribution for the October release (plan lines 230-234 at `265435c87`). This sentence puts it under "robustness off the training distribution" without that ending.
- **Fix:** state the planned readings only. Neither of ours keeps its image error in any shifted group, and neither recovers there (means 0.508 to 0.952). Give the noise group its ending, or drop "as fast as" or back it with a planned-style interval.

**2. A wrong count: [results.md:169](results.md).** Must fix.

- "One fitted value reached 5.0." **Six fit maps reach the bound's top, 5.0:** at +1.0, `g039` and `g070`; at +2.0, `g000`, `g018`, `g045` and `g062`. The selector kept all six.
- The point of the sentence, that the bound did not hold the fit below the truth, still stands. On these six rows the fit went past the truth (at most 3.5) to the bound.
- **Fix:** write "six maps".

## Notes

**3. Other conclusion lines use the rules' words for things no rule tested.** Note.
- [results.md:216](results.md): "It leads on one disc." The split by number of discs is a description with no interval ([results.md:135](results.md)). Write "is ahead on one disc (a description)".
- [results.md:217](results.md): "The fit's weak point off the range is its start." The records show that the first body is not kept on 38 and 51 rows, and why the runs stop (too little gain on the held-out receivers). They do not isolate the starting value as the cause. At +2.0 the kept bodies did climb, to 3.69 on average and to 5.0 on four rows. Write what the records show, and leave the cause open.

**4. The noise group's ending is missing from the table cells.** Note.
- The cells at [results.md:17](results.md), [107-108](results.md) and the noise column at [124-128](results.md) carry only the footnotes ([19](results.md), [111](results.md)). `reading.json` writes the ending into each summary line.
- [Results.md:1](results.md) and [9](results.md) say "off the training distribution" for the whole answer. They hold on the three permittivity groups alone. Saying "above the training permittivity" would keep the noise group apart, as the plan asks.

**5. Small overstatements in the answer.** Note.
- [results.md:21](results.md): "The networks lose too." The October network is unresolved at 30% noise (+0.115 [+0.095, +0.136]). BIM is unresolved at +0.5.
- [results.md:23](results.md) names the October network leading both of ours at +2.0. But the answer does not say that both networks lead the fit at 30% noise (April −0.102 [−0.156, −0.051], October −0.063 [−0.111, −0.016]). The table shows it in bold. Name it in the answer too, for symmetry.

**6. Two report items are shorter than the plan asks.** Note.
- **Split by discs ([results.md:137-149](results.md)).** It omits the two- and three-disc rows at +2.0 and at 30% noise, and the BIM column. The plan asks for the split per group and method. The missing rows agree with the text: at 30% noise the fit scores 0.651 and 0.842 against April's 0.519 and 0.641. So nothing contrary is hidden, but the table should be whole. `reading.txt` has every number.
- **Close pairs ([results.md:175](results.md)).** The text gives the fit's numbers only; the plan asks for every method's error. "Four scenes show no penalty" holds for the fit (0.550 against 0.657). The selector is 0.500 against 0.404. Four scenes settle nothing either way.

**7. Twin rows and a rounding.** Note.
- [results.md:178](results.md) says the twin rows cost the networks "0.004 at most". That is the larger point estimate; the upper end is +0.007 (April).
- [results.md:56](results.md) gives October's lower end as −0.001; it is −0.0005.

**8. The control lead is real but thin against April.** Note. The selector beats the April network by +0.033, with a lower end of +0.003 ([results.md:100](results.md), [215](results.md)). The rule is met. The summary line could give that lower end, so that "every interval clear of zero" is not read as a wide margin.

**9. The fit-map figure fault is disclosed and harmless.** Note. [results.md:198](results.md): one dot is hidden under the printed mean. The figure script is hashed in the freeze, so leaving it is consistent with the plan.

## Limits as stated

The limits section ([results.md:200-210](results.md)) carries:
- every item of the frozen plan's "What this cannot show";
- the adopted review notes;
- that the fit's settings were made for 1 to 1.5;
- that the splits are descriptions.

Nothing is missing.

## Resolutions

Added by `investigator-claude` on 2 December 2026, on the coordinator's word: "Accept all of it, wording and numbers only, no runs, no edits to frozen code, scores or figures." All changes are in `results.md`.

| Finding | Resolution |
|---|---|
| 1. "As fast as"; the noise group's ending | The sentence now states the planned readings only: neither of ours keeps its image error in any shifted group, and neither recovers there (0.508 to 0.952). "As fast as" is dropped. The noise group carries its frozen ending and is said not to be a test off the October release's training distribution |
| 2. "One fitted value reached 5.0" | Now "six fit maps", with the six rows named, and that the selector kept all six |
| 3. Rule words for descriptions | "Is ahead on one disc (a description, with no interval)" in the answer and the summary. The "weak point is its start" line is replaced by what the records show; the cause is left open |
| 4. The noise ending in the cells; the title and answer | The ending is in the answer table's noise cells, the two noise rows of the advantage table and the noise column head of the "keeps" table. The title and the answer say "above the training permittivity, and at 30% noise" |
| 5. Small overstatements | The October network is named unresolved at 30% noise and BIM, 10 updates, at +0.5. The answer now says both networks lead the fit at 30% noise |
| 6. Two short report items | The split by discs is whole: every group, every count, with BIM, 10 updates. The close pairs give every method's two means, and "settle nothing either way" |
| 7. Twin rows and a rounding | "0.004 on average and 0.007 at the upper end"; October's lower end is −0.0005 |
| 8. The thin control lead | The summary line gives +0.033 with a lower end of +0.003 |
| 9. The figure fault | No change: disclosed, and the figure script is hashed in the freeze |
