# Local experiment handoff

Extract the folder into a new research subdirectory beside your experiment drivers. Keep any existing root AGENTS.md. Start the local coding agent in the repository and explicitly point it at this folder. The following instruction can be pasted as written if the folder is named joint-inversion.

> Read joint-inversion/AGENTS.md and follow it for this investigation. Own the run ledger. Start with R00 and R01 now, using the existing local solver and the starter contours. First establish the physical conventions and actual cost. Make only the instrumentation and adapter changes needed for the next test. Run matched experiments and continue from each recorded decision without waiting for routine choices. Treat the numeric targets as development defaults and lock them before testing. Keep the test split sealed until then. Report a small comparison table after each batch, including negative results, and leave a resumable next command. If another agent is working, coordinate separate case blocks and keep timed benchmarks on an isolated device.

## What the first local session should produce

1. A short mapping to the real forward, fit, evaluate and replay commands, with data units, known defaults and supported physics.
2. Passing integrity checks or a reproducible failing example with a fix. Record how long one case actually takes.
3. A matched comparison of terminal fitting versus repeated fitting on identical readings, followed by adaptive acquisition and a replay of its sequence. Identify where the time went.
4. A recommendation for the next run with one predicted outcome. Work through the queue while resources allow. Save the run ledger and raw traces in the project's normal results area.

## Contents

| File | Use |
|---|---|
| AGENTS.md | Project goals, default targets, stages and self-iteration rules. Can also be read alone. |
| PROTOCOL.md | Timing, baselines, scientific controls, factorial contrasts and final analysis. |
| DATASETS.md | Simulation design, measured-data links, checks and transfer tests. |
| RUN.md | A pre-run and post-run card to copy for each batch. |
| SCORING.md and score.py | Optional synthetic paired-results audit and confidence intervals. |
| SHAPES.md and make_shapes.py | Reproducible generator for development and independent future cohorts. |
| starter/smoke and starter/dev | 8 smoke contours and 32 development contours. No hidden test cases or field measurements. |
| check_tm_circle.py | Independent analytic circle regression and curvature counterexample. |

The supplied scripts use NumPy and SciPy. The agent must supply the link to the local solver. No repository paths, command-line flags, hardware throughput or measured-data availability have been presumed.
