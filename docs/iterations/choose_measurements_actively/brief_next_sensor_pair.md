# Brief for `investigator-pairs` and `investigator-fits`: find a rule for the next sensor pair on a circle

Written 26 December 2026, about 02:50 UTC, by the coordinator (`wA:p1`). Two new investigators, `investigator-pairs` and `investigator-fits`, work on it side by side and report to the coordinator.
`investigator-fable` (`wE:p1`) is closing another activity (the stuck cases); do not take over its work.

## The user's words

On the layout: "for the start, we can bury a shape and have a track of sensor placements circling it, which was also our brg sensor setup i believe. but we assume here sensors are free to move along that cirle."

On how to work: "the key is you dont drop this line after one failure, to find the correct rule you have to expect failures from experiments, but you learn from them, and find the rule that perform better under our setting or provide concrete evidence the presumption of our settings and rules are wrong."

Answers to my four questions:
"1: precision and/or run time 2: do circle for now as thats easier 3:can change scenes if you need to, but stay reasonably close with existing brg or active em sensing shapes. assume contrast<4. 4: yes, its an overnight job so roughly time yourself for 8hrs"

Question 4 was: may rounds follow each other without asking the user each time, with a report after each, and still asking before a change of the solver's default method, two bodies, or measured data. **So you go from round to round on your own.**

The user's formula, "Profiled Gap":

    d_a  = F_a(theta_2) - F_a(theta_1)          theta_1, theta_2: two states that fit the existing data
    S(a) = min_v ||A v||^2 + ||J_a v - d_a||^2   A: existing data and regularisation Jacobians; J_a: candidate Jacobian at theta_1
         = d_a^T (I + J_a H^-1 J_a^T)^-1 d_a,    H = A^T A
    a*   = argmax_a S(a)

Its stated limitation: local, linearised, pairwise; no guarantee of the largest uncertainty reduction after the nonlinear inversion.

Added while this was being set up: "if gpu allows then run multiple at once. also you know you can use more than one investigators and them can use more subagents"

## Who does what

| | `investigator-pairs` (lead) | `investigator-fits` |
|---|---|---|
| Owns | the rules, the rounds, the confirmation, `plan.md`, `rounds.md`, `results.md` | the fitter, the search for second states, the ceiling, run time, `fits.md` |
| First | the scene, the shapes, the table of all pairs, the rules' scores | one fast fitter for many shapes and starts at once; time it on CPU and on GPU |
| Then | which rule picks better, and why one fails | round 0: how often two states survive, what the best possible pick gains, how often a fit is stuck and what frees it |

- One shared code folder, each file with one owner. **Agree the interface in the first minutes** by message (`herdr agent prompt <name>`): how a shape, a pair, the measured table, a fitted state and a fit's outcome are written. `investigator-pairs` commits it, and has the last word if you disagree.
- Do not wait for each other: until the shared part exists, use a small stand-in.
- **Both may open subagents** for independent work, such as one a rule family or one a cause of failure. Give each its own files. Do not send out a check you can do in a few calls.
- **Several runs may go at once** if the machine allows. Measure first: the GPU is worth using only if it is faster for these small systems in a batch, and its Bessel functions must be accurate enough (`torch.special` is known to be wrong near 1e-6). Before each launch tell the other your process, workers and GPU memory; together at most about 20 CPU workers, 28 GB of GPU memory, and 8 GB of main memory left free.

## The question

With one transmitter and one receiver free to sit anywhere on a circle, which rule for the next pair gives a **more precise** answer for the same number of pairs, **or the same precision in less run time**?
The job ends with one of two things: a rule that does better on shapes it was never tuned on, or concrete evidence that a **named** assumption of our setting or rules is wrong.

## What we know

- **E1** (activity 01) had this formula as "quick refitted gap" (`experiments/choose_measured_views/scores.py`, `score_set`). It was **never triggered**: no second passing state in 92 row sets. That is no failure of the formula. Information gain and the farthest view were tested and failed the line on 8 starts of one target.
- Our version took J and H at the **rival** and **held** the disputed quantity. The user's takes them at theta_1 and leaves everything free. If nothing is held, compensation may turn one state into the other. Test both; do not assume which is right.
- **E2** (activity 02): on a line, 2 traces left two differing states in 20 of 30 cases; 103 of 271 cases had no passing state in 200 starts. So a stuck fit can hide a good pick.
- **Activity 01 of `quantify_shape_uncertainty`:** a 7-number outline family with a stationarity check, code in `experiments/quantify_shape_uncertainty/`. It is fast and may serve as the common fitter; say so if you use it, and what it favours.
- BRG has receivers on a circle but plane-wave illumination. TG-002 has 24 pairs on a 0.30 m ring, the closer model for this scene.

## The setting

- One simulated body, uniform background (no ground surface), noise 5%, one transmitter and one receiver, **each at any angle** of a fine grid on one circle. Start from 0.30 m. All pairs of a scene come from one factorisation a frequency: compute the whole table once.
- **Contrast below 4.** I read it as body permittivity over background below 4, which also holds for the reading "ratio minus one".
- Shapes near BRG's, TG-002's or E2's distribution. You may change scenes, the starting pairs and the frequencies between rounds; write down why. One body, uniform background and 5% noise stay until a rule works.
- An exception to TG-002, by the user's word. Data and fits must not share the same settings (node count, and the assembly route where possible).

## The rounds

**Round 0, the practice check.** How often do 2 or 3 pairs on the circle leave two states that pass and differ? What does the best next pair, picked with the truth, gain over an average pair? Time one full case. If there is no rival or no gain to be had, change the scene or start until there is, or show there cannot be.

**Each later round:** run the rules on development shapes; find the cause of each failure; change one thing; go again. Causes to tell apart, with numbers:

| Cause | How to see it |
|---|---|
| Never triggered | no second state; the rule used its fallback |
| The shortcut is wrong | S(a) disagrees with the full nonlinear refit of the rival |
| Wrong target | the rule separates the states but not in area or image |
| Good pick, stuck fit | a fit started from the truth with the same pairs is right |
| Nothing to gain | the pick made with the truth hardly beats an average pair |

Directions worth thinking about, none required: more than two passing states at once; a fallback when there is no rival (information gain aimed at area, say); choosing two pairs together; a rule that avoids stuck fits.

**Rules to compare:** the user's formula as written; the held version; the raw gap; information gain; the full refitted gap where affordable; random; evenly spaced; farthest; return to the strongest echo; **best fixed layout, chosen on development shapes: the main comparison**; the best pick with the truth, as a ceiling only.
Every arm has the same fitter, the same starts and the same data; the work spent on choosing is counted.

**Read-outs:** area error and image error of the material map, against the number of pairs and against total run time (fits plus choosing). Paired differences with bootstrap intervals over shapes. Share of cases where the rule was triggered.

**No tuning on the test.** Development shapes for the rounds; a fresh block of shapes for a confirmation, opened once, with the rule and the line frozen and committed first. If a confirmation fails, that is a result: learn, and use a new block for the next one. State how many rules were tried.
No rule reads the truth or the unopened measurements when it picks.

## Time and machine

- **About 8 hours in all: aim for the final report by 10:45 UTC on 26 December.** Size the rounds for that: time one case before you quote a total, make early rounds small. A run that is producing results is never stopped because of time; no launcher has a stop on time.
- 24 threads, 62 GB, one RTX 5090 with 32 GB, free now. The stuck-case run (process 271312) still holds 20 workers for its last step; start small until it ends. `nice -n 10`; leave a few threads for the other user; watch memory, not only the worker count. Free disk is 19 GB: warn me under 4 GB, delete nothing.

## How to work

- Activity folder `docs/iterations/choose_measurements_actively/03_...` (a verb name, yours). `plan.md` first, short: the question, the setting, round 0, how a round is decided, the split of shapes, the confirmation. Commit it, tell me, and **start round 0 without waiting**; `reviewer-codex` reads it meanwhile and I pass on what must change.
- Keep `rounds.md` there: one short entry a round with what was tried, what happened, the cause, and the one change that follows. Failed rounds stay in.
- New code in a new folder under `experiments/`. Tests only where a mistake would change an answer. Do not touch `solvers/`, nor, until I say the stuck-case run has ended, `experiments/refit_stuck_cases/`, `experiments/quantify_shape_uncertainty/`, `experiments/tell_missed_from_ambiguous/` or `experiments/fit_space_time_shapes/parallel.py`; importing them is fine.
- **Before a confirmation block is opened:** commit the frozen rule and code, and ask me; Codex checks it and I decide quickly.
- `investigator-pairs` messages me after each round in five lines or fewer: what was tried, the result, the cause, the next change. Ask me at any time; do not wait for the user.
- Pane helpers go in your own tab (Opus for code). Never approve another agent's permission prompt.
- Commit and push after each run, by path, own files only; the source files in this folder are local and never staged; `AGENTS.md` is not to be edited. No branch or worktree.
- Your handoff note goes under `handoffs/<your name>/` (see `handoffs/README.md`); keep it current, and hand off at about 300k tokens.
- **At the end:** `results.md` with the answer in plain words first, one main figure, every round, and what the result does not show.
