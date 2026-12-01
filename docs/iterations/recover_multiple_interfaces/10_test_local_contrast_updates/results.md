# Retain the two-image replay selector for both noise conditions

The lead method selects between clipped April and bounded_raw using their replay errors on the observed TX0 rows. Bounded_raw is the standalone physics result. The independent scorer found positive lower interval endpoints on 5 of the 10 required comparisons for the projected local update. The locked rule required all 10. [Decision and independent scores](results_scoring.md) · [Pre-run rule](plan.md)

## Image evidence

We tested four local updates on the 16 original and 24 reused development scenes in clean and stored 5% noise on 1 December 2026. Each of the 80 suites returned all four images. Mean relative contrast errors and full charged seconds appear below. Clean and noisy use the same scenes within each cohort.

| Method | Original 16 clean | Original 16 at 5% | Reused 24 clean | Reused 24 at 5% | Reused 24 seconds clean / 5% |
| --- | --- | --- | --- | --- | --- |
| April as released | 0.3931 | 0.3920 | 0.3542 | 0.3570 | 0.108 / 0.108 |
| Clipped April | 0.3905 | 0.3891 | 0.3541 | 0.3568 | 0.108 / 0.108 |
| Bounded BEM | 0.3832 | 0.3608 | 0.3837 | 0.3987 | 7.913 / 9.350 |
| Replay selector | 0.2646 | 0.2769 | 0.2455 | 0.2829 | 8.051 / 9.486 |
| Scalar blend | 0.2595 | 0.2698 | 0.2515 | 0.2811 | 8.058 / 9.494 |
| Raw local | 0.2559 | 0.2699 | 0.2488 | 0.2800 | 8.162 / 9.597 |
| Projected local | 0.2547 | 0.2695 | 0.2483 | 0.2798 | 8.163 / 9.597 |
| April local | 0.3890 | 0.3891 | 0.3559 | 0.3554 | 0.209 / 0.207 |
| April gain + local | 0.3882 | 0.3886 | 0.3542 | 0.3547 | 0.220 / 0.217 |

For the distinctive local ranking step, raw minus projected image error on the reused 24 was 0.00048 clean and 0.00023 at 5%. Both paired 95% intervals included zero. Replacing the selector with the projected update also had an interval crossing zero in each condition. Both April-only controls had higher image error than projected in both conditions. [All paired differences](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/paired_per_case.csv)

| Comparator minus projected | Original 16 clean | Original 16 at 5% | Reused 24 clean | Reused 24 at 5% |
| --- | --- | --- | --- | --- |
| Raw local | 0.00120 [0.00004, 0.00269] | 0.00036 [-0.00051, 0.00161] | 0.00048 [-0.00012, 0.00117] | 0.00023 [-0.00097, 0.00188] |
| Replay selector | 0.00987 [-0.00021, 0.01892] | 0.00736 [-0.00183, 0.01662] | -0.00283 [-0.02399, 0.01374] | 0.00315 [-0.02632, 0.03042] |
| Scalar blend | 0.00476 [0.00161, 0.00867] | 0.00028 [-0.00042, 0.00125] | 0.00317 [0.00063, 0.00559] | 0.00127 [-0.00021, 0.00298] |
| April local | 0.13434 [0.06634, 0.21053] | 0.11961 [0.05607, 0.19284] | 0.10761 [0.03654, 0.20434] | 0.07563 [0.00771, 0.16974] |
| April gain + local | 0.13355 [0.06571, 0.21048] | 0.11909 [0.05601, 0.19224] | 0.10589 [0.03487, 0.20256] | 0.07493 [0.00772, 0.16916] |

![Paired differences in relative contrast error for each cohort and noise condition](figures/paired_contrast_error.png)

The projected update accepted 19/24 clean and 7/24 noisy local moves. Against the scalar base the accepted moves averaged 5.39% and 8.19% of its contrast norm, with mean peak changes of 0.127 and 0.173. The median fractions of the changes outside the single blend direction were 0.9981 and 0.9988. [Case-by-case updates](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/decisions.json)

The local step repaired none of the two shared component-count errors in either condition on either cohort. In the planned examples, c0448 remained undercounted and c0432 overcounted. On the reused 24, projection reduced measured-row error from 0.0643 to 0.0498 clean and 0.0866 to 0.0836 noisy. Unused-view errors were 0.1065 and 0.1219 against the selector's 0.1000 and 0.1093. Both unused-view intervals included zero. [Support counts](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/support_per_case.csv) · [Field comparisons](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/summary.json)

## Compute and checks

Each arm ran on one CPU thread. On the reused 24, projection added 0.105 s clean and 0.103 s noisy per case beyond its 09 scalar base. Including inherited work, its correction totaled 115 forwards, 44 tangents and 576 receiver adjoints clean, and 120 forwards, 41 tangents and 576 adjoints noisy. Both April controls used 576 adjoints in each condition.

The April-local control used 48 forward solves per condition. The gain/local control used 90 forwards and 40 tangents clean, and 82 forwards and 37 tangents noisy. It reused the confirmed gain-stage field for its local step. Detailed stage costs, fallback counts and memory are available for all arms in both cohorts. [Original costs](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/costs.json) · [Reused-24 costs](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/costs.json) · [Scorer tables](results_scoring.md)

Nine numerical checks and eight wrapper checks passed on manufactured data. Receiver adjoints agreed with independent dense finite differences to relative error 3.12e−8. The separate shrinking and growing checks at the material cap passed. All four retained original clean c0002 maps matched an independent reconstruction of the recorded update with maximum difference zero. [Numerical tests](../../../../experiments/reconstruct_single_view/test_local_correction.py) · [Final-source gain check](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/manufactured_gain_final.json) · [c0002 check](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/validation/retained_first_suite.json)

The cold selector ran on c0002 from its neutral observation, with separate copies of the five source/config files and checkpoint, and no case cache. The all-row errors were 0.192868 for clipped April and 0.003229 for BEM. It chose BEM and matched all 4,096 saved pixels byte for byte. Process time was 18.065 s, charged inference was 16.238 s and peak memory was 0.658 GiB. [Command, copied asset hashes and elapsed time](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/validation/cold_finalist_c0002/process.json) · [Parity and work](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/validation/cold_finalist_c0002/parity.json)

The portable October and native BIM checks reused the published original clean c0002 evidence. Both reproduced all 4,096 pixels exactly. Elapsed case times with setup were 0.760 s for October and 0.670 s for BIM. [Baseline commands and pins](../09_correct_learned_images_with_boundary_fits/neutral_comparators.md)

## Publication and custody

The pre-run manifest at `3d0301175` binds source `c962b9853`, numerical settings and four prior freezes. Original16 clean/noisy freezes are `44613a22a` and `06659bda7`. Reused24 freezes are `026e1f785` and `d6020db43`. Each cohort went to the independent scorer after publication of its two conditions. [Pinned method](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/method.json) · [Original scores](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/summary.json) · [Reused-24 scores](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/summary.json)

The first original16 score writer stopped on a duplicate arm key after checking all 128 inputs. The scorer retained the failed attempt, fixed the writer and completed scoring from the same freezes. During fresh24 publication, editing the live dispatch helper interrupted four publication commands. All four suites had exited successfully. Their existing bytes were verified and pushed without rerunning inference. [Score-writer failure](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16_scoring_attempt1.json) · [Dispatch log](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/validation/fresh24_dispatch.log)

These are simulated single-transmitter development scenes. The 24 had already informed activity 10's design. W6 controls independent evaluation and reserve. The pre-release protocol includes the individual methods and two BEM-free replay selectors to measure the value of the boundary candidate on independent scenes. [Final comparison protocol](../11_prepare_final_replay_controls/plan.md)
