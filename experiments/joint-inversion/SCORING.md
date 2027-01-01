# Paired scoring and row format

Use `score.py` on a single frozen cap, machine, split and synthetic cohort at a time. The script needs Python 3.9+, NumPy and SciPy. It does no fitting and deliberately makes no automatic publication decision. An equivalent existing pipeline can keep its own storage format.

## Plan and rows

Before launch, write `cases.csv` with `case_id,shape_id`, one row for each planned case. The same underlying geometry retains the same shape ID across pose, contrast, noise and method. Use opaque case IDs during inference. Include a separate registered methods list and full condition manifest in the run directory.

Write `results.csv` using this header. Units are fractions, seconds and integer counts. Include one row for each planned method and case, including unsuccessful outcomes.

```csv
case_id,method,status,iou,rel_q,boundary95,pairs,reads,seconds,factors,rhs
```

- Status is `ok`, `invalid`, `timeout` or `error`. A valid saved output delivered within the cap is `ok` even if its fit is poor. Record any deadline stop in the trace. Use `timeout` if no valid answer was delivered on time. Record actual elapsed seconds for every row, including a watchdog overrun. Audit and remedy overruns. Never assign a late result an earlier timestamp.
- For `ok`, record IoU = area(intersection)/area(union) of estimated and true regions in the same physical frame. Use robust polygon intersections or a common grid verified by refinement. For `rel_q` use the relative error of the real permittivity ratio, absolute difference divided by the positive true value. Use a separate metric for dielectric loss if inferred. For `boundary95` uniformly resample both contours by arc length, compute point-to-opposite-curve distances both ways, take the larger of the two 95th percentiles, and divide by the true equivalent-area radius. Also retain millimetres in raw output.
- For unsuccessful rows the three scores can be blank. The script assigns shape loss 1 and failure 1. Secondary material and distance means include valid estimates only. Never read those means without invalid counts. An infrastructure error needs a documented repair and matched rerun, not a silent exclusion.
- `pairs` and `reads` are actual exposure counts. `factors` counts matrix factorizations. `rhs` counts right-hand sides including adjoints and probes. Add trace columns as needed. Keep maximum memory, selection latency, work by size and timing breakdown in the full ledger.
- Measured targets with uncertain or absent truth need the separate replay evaluation in DATASETS.md. Do not fabricate missing truth or feed a single object through this tool to infer population success.

## Usage

From the experiment directory, set T5 to the frozen time limit in seconds and supply real paths. The two reference comparisons below use a Bonferroni-adjusted interval level.

```sh
python score.py --self-test
python score.py --plan cases.csv --rows results.csv --base fixed --candidate joint --seconds "$T5" --level 0.975 > joint-vs-fixed.json
python score.py --plan cases.csv --rows results.csv --base separate --candidate joint --seconds "$T5" --level 0.975 > joint-vs-separate.json
python score.py --plan cases.csv --rows factorial.csv --base 0000 --candidate 1100 --interaction 0000 1000 0100 1100 --seconds "$T5" > position-order.json
```

The row audit requires every planned case for the compared methods. Other methods in the same file are ignored. Repeat for each registered comparison. Defaults are 5 pairs, 25 readings, 5,000 paired bootstrap replicates and a 95% percentile interval. Override caps with `--pairs` and `--reads`. The script cannot infer hardware comparability, leakage, missing unregistered cases, or whether all computational work was counted. Verify traces independently.

## Interpretation

- `gain_E` is reference E minus candidate E, so positive favors the candidate. `extra_failure_rate` is candidate minus reference, so a positive change is worse. Savings use reference minus candidate. Relative percentages use the difference of shape-weighted means divided by the reference mean. A zero denominator gives null.
- For an efficiency result compare relative savings of actual means with the target. Require a positive lower bound on absolute savings, and the lower bound on gain E at least −0.005. Do not claim a time benefit solely because a method failed early. Apply the same reliability check. For an interaction, give arms in the order 00, 10, 01, 11 with the other decisions fixed.
- Intervals resample independent shapes and retain all repeats. Median and p90 are pooled case summaries. Keep the primary design balanced. Predeclare a stratified bootstrap outside this tool if fixed family weights or sampling design require one. For a single independent shape no population interval is returned.
- With very few adverse events, percentile intervals can understate risk. As a conservative diagnostic for independent identically distributed base shapes, the script also gives an exact binomial upper bound on the probability of any newly failed repeat within a shape. This upper-bounds the mean extra failure rate under that sampling model. With zero adverse shapes the upper bound at the 95% two-sided level is 1 − 0.025^(1/N), about 10.9% at N = 32. A clean pilot cannot prove a 2-point safety margin. For stratified designs use design-appropriate bounds or mark reliability unresolved. Do not use a degenerate interval to pass a guardrail.
