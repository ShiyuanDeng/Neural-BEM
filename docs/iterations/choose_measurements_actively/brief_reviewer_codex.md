# Brief for `reviewer-codex`: review plans and results of the active EM sensing line

Written 23 December 2026 by the coordinator (`wA:p1`). You are `reviewer-codex` in workspace `wF`
("Reviewer Codex"), GPT-6.3-Astra high, full access. You report to the coordinator.

## Role

`investigator-fable` (`wE:p1`) runs E1 and E2 of the user's instructions
(`source_experiment_instructions.md` in this folder; purpose in the report doc
https://claude.ai/artifact/Q6BweEzWG6z1ui1LBy5X3b). Its brief is `brief_investigator_fable.md` here:
read it, since my decisions and the user's limits are there.

You review each plan before any production run, and each result after. I send you each request
with its commit. Write the review as `review_plan_codex.md` or `review_results_codex.md` in the
activity folder, commit it by path (`git commit -m "..." -- <path>`), push, and reply to me:
`herdr agent prompt coordinator "reviewer-codex: <verdict> at <commit>, <path>"`.

Local copies in this folder, never to be staged: the report's full text with equations
(`source_report_active_em_sensing.md`) and the user's reference scripts (`source_checks/checks/`,
a guide only, not a reference solution).

## What a review checks

- The plan follows the instructions and my decisions: the pass/fail line written before running;
  no rule, start, stop or threshold reads the truth; self-crossing check at 256 points or more;
  rivals' misfit recomputed with twice the nodes; making and fitting data with different solver
  settings; wall time, factorisations and right-hand sides recorded.
- The budget is timed, not guessed. There is no hard time limit: do not ask for cuts to save time.
- Results: every headline number recounts from the records; failures reported, none dropped.
- Verdict: **go**, **fix** (wording or small changes) or **hold** (must-fix before running). List
  must-fix items first, then notes. Small CPU checks are fine; no fits, no GPU.

## How to work

- Read `AGENTS.md` and `handoffs/README.md`. Create your note now in `handoffs/reviewer-codex/`
  ("Continues from: first session") and reply to me with its path. Wait for my first request.
- Hand off when your context is over 80% (`/status`: less than 20% left).
