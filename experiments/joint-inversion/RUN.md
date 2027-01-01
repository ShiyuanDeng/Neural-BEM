# Run card

Copy into one new directory per batch. Complete the first part before running. Keep raw per-case rows and action traces. Keep one human-readable ledger entry per batch, including null results.

## Before

| Field | Record |
|---|---|
| ID, date, parent, owner | |
| Hypothesis and mechanism | |
| One change or preregistered factorial contrasts | |
| Expected change, useful magnitude, falsifier | |
| Primary metric, limits on failures and material error | |
| Reference, candidate and other controls | |
| Independent shapes, cases, noise draws, dataset version | |
| Split, manifest digest, blind IDs, simulation and noise seeds | |
| Placement, reading, online seconds and optional work caps | |
| Hardware, precision, threads, versions, source revision and local diff | |
| Timed region, setup costs, clocks, warm-ups, instrumentation | |
| Pilot estimate of elapsed time and storage, available resources | |
| Stop rules, frozen analysis and exact launch/resume commands | |

## After

| Method | N shapes / cases | Mean E | Paired gain [interval] | Median / p90 E | Failures | Relative material error | Boundary p95 | Pairs / reads | Seconds p50 / p90 | Factorizations / RHS |
|---|---|---|---|---|---|---|---|---|---|---|
| Reference | | | | | | | | | | |
| Candidate | | | | | | | | | | |

- Include time to next decision, peak memory, actual time spent scoring versus refitting, coverage of valid estimates and cap hits. Report separate curves by budget and dataset.
- Link the frozen plan, input checksums, rows, action traces, worst regressions, typical case and win. Explain one plausible mechanism and one alternative explanation.
- Mark each result confirmed, exploratory or unresolved. State what comparison could disprove the leading explanation.
- Record the decision, justification, next command and resume point. Append a ledger line with ID, predecessor, split, comparison, paired effect, time ratio, failure change, decision and next ID.

## Minimal action trace

Save one timestamped record per proposed and executed action. Include case, method, step, current order, active frequencies, revealed tuple IDs, continuous Tx/Rx coordinates and separation, current fit diagnostics, predicted gain, predicted cost, risk components, chosen action and fallback. Record actual costs, cumulative caps spent, remaining resources and the current valid checkpoint ID. Add truth-based action outcomes only in evaluator output after inference is complete.

## First three run cards in brief

| Run | Expected movement | Decision |
|---|---|---|
| R00-a | Identical traces until the first differing reveal. Correct derivative sign and converged reference fields. | Any leakage, wrong field convention or counter error triggers repair. |
| R01-a | One-shot versus repeated fits of identical data isolate refitting overhead. | Identify dominant time component. No performance claim from 8 smoke cases. |
| R01-b | With paired observations, 8 later restarts reduce time versus 16 with at most 0.005 extra mean E. | If promising, check fewer starts and validate on fresh shapes. If worse, inspect which fits needed extra starts. |
