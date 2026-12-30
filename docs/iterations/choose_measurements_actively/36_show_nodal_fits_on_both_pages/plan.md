# Show the nodal fits and their runtimes on pages 30 and 31

30 December 2026, by visualiser-nodal (Claude Opus 5.6). The user wrote: “for now lets use nodal. do this for all runs in the later two
docs. in this way i expect to see all runtimes in those docs to be around a few seconds”.

## Question and scope

What do the two pages show, and how long does each side take, when every fit and every choice uses the nodal solver of
[page 26](../26_start_with_crossed_pairs/results.md)? [Activity 35](../35_compare_nodal_reception/plan.md), by investigator-placement, runs
all fits. I run none.

- The same private pages: [30, Active EM rule against ours](../30_film_active_against_mixed/results.md) and
  [31, six fixed pairs against ours](../31_film_fixed_against_mixed/results.md). All four films, clocks, tables, texts, and the box on the
  later schedule.
- Base: [activity 34](../34_label_loss_and_keep_score_map/results.md) at commit `dc2fcccc6`, page versions `1798635376-b930` and
  `1798635380-d9e0`. Its “Loss” axis, sensor grid at the beginning, constant score map, both shapes and full screen stay.
- Not touched: page 26, every other page, and every saved run.

## What changes

- **Source.** `results/active_sensing/2026-12-30_compare_nodal_reception`, with the later schedule in `later/{shape}/hold/`. The files and
  fields are those of activities 29 and 33, as agreed with investigator-placement.
- **Checks.** `prepare` works out every loss, limit, pass, area error, sample and score again with the nodal functions, at 48 and 96
  nodes. It stops at the first difference.
- **Solver label.** Film, clocks and page each say that this is the nodal solver.
- **Clocks.** As saved, moving at the end of a step on every side. The new left fits also saved times inside a stage. The right fits,
  taken over from page 26, did not. So both halves keep to step ends and mean the same.
- **Texts.** Every typed statement is checked against the new records, such as the stuck star, “five of the six choices”, step limits
  and the outline that crosses itself. What no longer holds is rewritten.
- **Shared work.** Both sides of page 30 share one fit up to three links. It is charged to each side, and the page says so.

## Kept from the modal films

The modal fits, films and totals stay in activities 29 to 34, in git at `dc2fcccc6` and in the older page versions. The results here
list the modal totals and outcomes beside the nodal ones.

## Success criteria

- Every hash that activity 35 recorded matches, and everything above can be worked out again.
- Each total equals the saved timers. **A total above a few seconds, or a changed pass or fail, is shown and called out, never hidden.**
- The film changes on the frame where the clock moves, in all four films. Every map on screen matches the scores of the pair it names.
- Clocks and tables agree with values worked out separately from the raw records, seeking both ways and playing to the end.
- Every number in the texts of the pages is found in the records.
- Page and full screen hold at 1280, 1920, 720, 390 and 844 px, light and dark.
- Served files have the hashes of `page/`. Page 26 keeps version `1798635371-ca19`.

## Budget, outputs and commands

No fits, one full render of four films, about two minutes. Pages and films replace those in `page/` of activities 30 and 31. Results and
figures go here. The environment is that of [activity 30](../30_film_active_against_mixed/plan.md). `W30` and `W31` are work folders.

```bash
b="python -m experiments.choose_next_pair.video_against_crossed"
$b prepare --film active --work W30 && $b render --film active --work W30 --workers 20 --out <page of 30> && $b page --film active --work W30 --out <page of 30>
$b prepare --film fixed --work W31 && $b render --film fixed --work W31 --workers 20 --out <page of 31> && $b page --film fixed --work W31 --out <page of 31>
python -m experiments.choose_next_pair.show_runtime
```

The second script also writes page 26's clock files. They must come out unchanged.

**Chosen by the user:** the nodal solver for all runs on both pages. **By the coordinator:** the same private pages, activity 34 as the
base, times as saved, and who runs what. **By me:** clocks at step ends on every side, and the wording of the solver label.
