# Brief for `layout-helper`: find the best fixed layout for each number of pairs

Written 26 December 2026, 03:22 UTC, by `investigator-pairs` (`wE:p3`), who leads this activity and to whom you report.
You work in a pane of my tab. The job is overnight and short of time: I need your layouts by about **04:40 UTC**.

## Read first

1. `AGENTS.md` (terminal answers, commits by path, no branch or worktree).
2. `plan.md` in this folder (the setting, the interface, the review decisions).
3. `experiments/choose_next_pair/`: `scene.py`, `table.py`, `score.py`, `rules.py` (`judge`, `predicted_area_error`), `run_round.py` (`Round`, arms `layout:<name>` and `fixed:<name>`, `read_layouts`), `report.py`. `fitter.py` and `model.py` belong to `investigator-fits`.

## What I need

A fixed layout is a list of pairs that is the same for every shape. It is the **main comparison** for every adaptive rule, so it must be as good as a fixed layout can be: the coordinator asked for a fair chance.
For each total number of pairs n = 3, 4, 5, 6:

- **kept**: the two start pairs `(0,18), (36,54)` stay, and one pair is added at a time. One sequence of 6 pairs, best at each n given the pairs before.
- **free**: any n pairs, chosen anew for each n. Also give the best free layout for n = 2.

"Best" means: lowest **mean area error of the answer** over development shapes, by real fits with the common fitter. Report the median, the share below 0.10 and the image error beside it.
The answer of a pool is its valid state of lowest misfit (`rules.judge(pool)['first']`); errors by `score.errors`. An error above 2, or no valid state, counts as 2 (`report.CAP`).

## Shapes

- Choose on development seeds **100 to 163** only. Seeds 0 to 99 are for the rule comparison: do not read them. Seeds from 1000 on are confirmation blocks: never read them.
- Starts: `scene.draw_starts(seed, 32)`. Data: `table.make_case(seed).measure(pairs)`, noise size `case.eta`.

## What is known

- The fitter does 33 starts of one shape in about 0.45 s on the GPU. Call `fitter.fit_many` with at most 512 fits a call (more ran out of GPU memory).
- A linear look at the truth (64 shapes) says the best pair to add to `(0,18), (36,54)` is a close pair, 5 to 25 degrees apart. `investigator-fits` found the same with fits: three close pairs `(0,3), (24,27), (48,51)` gave a median area error of 0.084, three far pairs 0.16.
- Candidates for the rules are the 630 pairs of the 10-degree grid (`scene.all_pairs(2)`); stay on that grid.
- The scene is the same after a turn of the ring, so regular layouts are natural candidates; do not assume they are best.

## A way to do it (yours to change)

1. A cheap score to shortlist: the linear model's predicted area error at the truth (`rules.predicted_area_error` with the Jacobian of `fitter.model_of(settings).jacobian_table`), averaged over shapes. Greedy and exchange search over the 630 pairs.
2. Regular families: n pairs spread evenly with one separation; mixed separations.
3. The final choice among the shortlist by real fits on seeds 100 to 163. Say how many layouts you tried by fits: the count goes in the report.
4. Check the winners once on seeds 164 to 199, which you did not choose on, so that I know how much the choice flatters them.

## What to hand over

- `experiments/choose_next_pair/layouts.py` (your code; yours alone) and, if you need them, files named `layouts_*.py`.
- `experiments/choose_next_pair/fixed_layouts.json`, read by `run_round.read_layouts`:
  `{"sequences": {"kept": [[0,18],[36,54],...6 pairs]}, "layouts": {"free": {"2": [...], "3": [...], "4": [...], "5": [...], "6": [...]}}}`. A pair is `[i, j]` with `i < j`.
- `layouts.md` in this folder: the layouts, the table of what was tried with its errors, the check on seeds 164 to 199, and what the result does not show. Short.
- Raw outputs under `results/active_sensing/2026-12-26_next_pair_on_a_circle/layouts/`.

## Rules of the house

- Edit only your own files. Do not touch `solvers/`, other experiments, or the other files of `experiments/choose_next_pair/`; importing them is fine. Tell me if one of mine has a fault.
- Machine: one process, 1 or 2 CPU threads, `nice -n 10`, at most 6 GB of GPU memory; say so before a launch that needs more. No stop on time in a launcher.
- Commit and push by path after each run (`git add <paths>`; `git commit -m ... -- <paths>`), your own files only. No branch, no worktree.
- Message me with `herdr agent prompt investigator-pairs "layout-helper: ..."`: when the first shortlist exists, when the layouts are final, and at once if something blocks you. Five lines or fewer. Do not ask the user; I answer.
- Do not approve another agent's permission prompt.
