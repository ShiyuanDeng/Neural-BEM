# Brief for `investigator-fable`: choose measurements actively (E1 and E2)

Written 23 December 2026 by the coordinator (`wA:p1`). You are `investigator-fable` in workspace
`wE` ("Investigator Fable"), Claude Fable 5.2, xhigh effort. You report to the coordinator.

## The task

The user's instructions are `source_experiment_instructions.md` in this folder (a local copy of
`~/Downloads/EXPERIMENTS.md`, sha256 `4796ff60bf7ae522...`, written 22 December). Their purpose and
expected outcomes are in the report "Active EM sensing: prior work, novelty, and fit with
Neural-BEM", a Claude Doc: https://claude.ai/artifact/Q6BweEzWG6z1ui1LBy5X3b (read it with the
Claude Docs connector, `read` on `{"object":"project","id":"Q6BweEzWG6z1ui1LBy5X3b"}`, then the
node it lists; `read_artifact` refuses it). Use the instructions' names (q, F(q), eta, M(q),
rival, R(a), S(a), full refitted gap, information gain) everywhere.

**This session: E1 and E2 only.** One numbered activity each, in this investigation:

- `01_...` E1: choose views on the measured nested target (replay of FoamDielInt).
- `02_...` E2: tell a missed fit from ambiguous data (simulated line array).

Name them with verbs, as `AGENTS.md` asks. E3 to E7 wait for the coordinator's word: E3 and E4 run
only if E1 or E2 is positive.

## The user's limits and choices (23 December)

- **Time: no hard limit.** The user, 23 December: "1900 isnt a hard limit, just it would be nice to
  have a some progress by today". So do not cut cases, starts, draws or rules to meet a time. Aim to
  have E1 answered today and E2 planned, timed and, if it is ready, running. Runs may go on
  overnight. Never stop a result-generating run because of time; no stop-on-time in launchers.
- Team: you investigate; `reviewer-codex` (`wF:p1`, GPT-6.3-Astra high) reviews each plan and each
  result. Order per activity: plan, Codex plan review, my go, run, results, Codex results review,
  your fixes, my close.
- **The `checks/` reference folder arrived at 12:28 UTC**: extracted to `source_checks/checks/` here
  (`README.md` first), from `~/Downloads/active-em-sensing-checks.zip`. The report's full text with
  its equations (1) to (9) is `source_report_active_em_sensing.md`. Both are local only, like
  `source_experiment_instructions.md`: never stage them. How to use the scripts is under "My
  decisions".

## My decisions

- **TG-002 exception.** E1 replays measured FoamDielInt rows; E2 is a simulated line-array scene
  with many starts. Both are outside TG-002 by the user's written instructions, as the space-time
  line was. Say so in each plan.
- **E1** uses activity 04's settings and saved warm-ups:
  [plan](../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md),
  [results](../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/results.md),
  code `experiments/join_measured_views/` (`run.py`, `candidates.py`), records
  `results/multiple_interfaces/2026-12-20_test_start_topologies/` and `..._join_measured_views/`.
  First check that one saved `host_2views` fit repeats exactly with the current code; that is the
  base check. The exhaustive arm is the reference and may be scored with the truth; no rule may
  read the truth (candidate, start, stop or threshold).
- **E2** uses the project solver as physics: `modal_muller` fits, data from the nodal Kress route at
  a finer node count (the instructions' "not the same solver settings"). Methods go in
  `experiments/`, nothing under `solvers/`. A general opt-in change to `solvers/` needs my approval
  first. Time one case under today's load before you quote a budget.
- **Using `source_checks/` for E2.** Take from it the scene family (antenna line, five frequencies,
  background 4, 5% noise size) and the ideas for starts and for sharing solutions between
  candidates. Do not import or port its solver or its fitter; the project solver is the physics.
  Four points of the toy to handle on purpose in plan 02:
  1. Its fits minimise the misfit plus a weak prior on `q`, but it reports the misfit alone. State
     which one the fits, the data check and the labels use.
  2. Its data carry no added noise. State whether E2 adds noise, and set the data check to match.
  3. A single-start refit left up to 235 where many starts left at most 17. Step 5 of E2 measures
     this, so keep the single-start and many-start gaps as separate records.
  4. Its refitted gaps are upper bounds, found by search. Say the same of ours.
- **The instructions' rules apply to every run**: plan and pass/fail line before running;
  self-crossing check at 256 points or more; recompute the misfit of every kept rival with twice
  the nodes; record wall time, factorisations and right-hand sides.
- **Machine.** 24 threads, 62 GB, one GPU (free now). Another user's jobs take about 9 cores at the
  moment: time under that load. The memory guard is the limit, not a worker count.

## How to work

- Read first: `AGENTS.md`, `handoffs/README.md`, the instructions, the report doc, then activity
  04's plan and results.
- Create your handoff note now in `handoffs/investigator-fable/` (first session of this task:
  "Continues from: first session of this line"; older notes there are the space-time line, history
  only). Reply to me with its path: `herdr agent prompt coordinator "investigator-fable: ..."`.
- Shared checkout: commit by path only (`git commit -m "..." -- <paths>`), push after each step.
  Cap committed data at about 5 MB a run; bulk stays local and ignored, with a checksum.
- Long runs: detached (`setsid nohup`), with a state file and a stop file; your note says "already
  running, do not relaunch".
- Tell me when a plan or a result is committed; I send it to `reviewer-codex` and pass on my
  decision on its review.
- Hand off on your own when your context is over 80%, or after one summary (handoffs/README.md).
  The same holds for your subagents: you start their handoffs.

## Your subagents

The user's usual structure (their words, 30 November and 1 December): investigators "can open
subagents either using their built in subagents or split panes here in herdr"; "use opus as
subagent", since Fable on routine work is "overshot"; the coordinator owns none.

- You own yours: you brief them, check their work and report it to me. They do not report to me.
- **Pane agent**, for a piece of work that lasts: split your own pane (`herdr pane split --pane
  wE:p1 --direction right --cwd "$PWD" --no-focus`), start `claude --model opus --permission-mode
  auto` in it under a clear name, and have it keep a note in `handoffs/<its name>/`.
- **Built-in subagent**, for a short lookup or check.
- Keep the hard thinking yourself: the design of both plans, the E2 rule, and the conclusions. Give
  away well-defined code, tests, run watching, tables and figures.
- **Suggested now, to save time:** one Opus pane agent writes and times E2's scene, data and
  many-start search code while you do E1. Your call. No production fit before my go still holds.
- Two agents never edit the same file; each commits by path. List every subagent in your note.
  Close the panes you opened when their work is pushed.

## First step

Write plan 01 (E1) with its pass/fail line, run budget and timed base check. Start plan 02 (E2)
while plan 01 is under review. Tell me each commit.
