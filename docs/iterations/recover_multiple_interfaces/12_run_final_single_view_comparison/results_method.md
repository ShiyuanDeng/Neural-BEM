# Deliver the locked method packages

On 1 December 2026, W7 ran one direct package on each of the 48 observations released by W6. The first command started at 05:35:21 UTC and the last finished at 05:37:37 UTC. Each command used one CPU thread, with up to four observations running concurrently. The lead and standalone methods used the same settings for both conditions. [Run plan](plan.md) · [Locked commands](../11_prepare_final_replay_controls/run_final_comparison.md)

| Condition | Packages | Returned endpoints | April inferences | Bounded fits | Selector forward replays | Mean selector charged seconds | Mean package elapsed seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clean | 24 | 96/96 | 24 | 24 | 48 | 8.750 | 9.791 |
| Stored 5% | 24 | 96/96 | 24 | 24 | 48 | 8.666 | 9.704 |

The four endpoints are native April, clipped April, standalone bounded_raw and the finalist selector. The native and clipped April images share one inference. The standalone map and the selector share one bounded fit. Selector time includes the charged time of both candidates and replay. Package elapsed time includes setup and writing the package. The start and finish receipts also cover interpreter startup and exit.

All 48 input files matched the [release manifest](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/release_manifest.json) at `e5e0e33f6`. W7 recomputed each returned NPZ file hash, its 64 × 64 image hash and the matching result file hash. The [method receipts](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/method_receipts.json) list the released input, package manifest, every endpoint, actual work, and the hash of every retained file per observation.

Method receipt SHA-256 is `22f7c670f9846742bef45e11a5bcde99acf4fec3740f316214d6c2fd2086d48d`. The run recorded 0 package failures. Each package returned all four endpoints. W6 owns the independent baselines, both-condition freeze and comparison scores.
