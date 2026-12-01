# Select between the learned image and the boundary fit

On the 24 hash-drawn development scenes, the native-field selector reduced mean image error against both clipped April and bounded BEM at both noise levels. Regional fitting failed its two primary comparisons against the selector and scalar blend. We carried the selector forward as the simple prior-assisted finalist. Bounded_raw remains the standalone physics finalist. [Independent scores](results_scoring.md) · [Fresh paired differences](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/summary.json)

## Image accuracy and inference cost

Each error is mean relative contrast error. Fresh times are mean per observation on one CPU thread and charge every constituent required by that arm. The first 16 cases were used in development and included deliberately selected scenes. The fresh 24 were locked before the suite ran. Clean and noisy observations are paired by scene.

| Method | Original 16 clean | Original 16 at 5% | Fresh 24 clean | Fresh 24 at 5% | Fresh clean seconds | Fresh 5% seconds |
|---|---:|---:|---:|---:|---:|---:|
| April as released | 0.3931 | 0.3920 | 0.3542 | 0.3570 | 0.108 | 0.108 |
| April clipped | 0.3905 | 0.3891 | 0.3541 | 0.3568 | 0.108 | 0.108 |
| Bounded BEM | 0.3832 | 0.3608 | 0.3837 | 0.3987 | 7.913 | 9.350 |
| Fixed half blend | 0.3259 | 0.3138 | 0.3182 | 0.3286 | 8.021 | 9.458 |
| Replay selector | 0.2646 | 0.2769 | 0.2455 | 0.2829 | 8.051 | 9.487 |
| Scalar blend | 0.2595 | 0.2698 | 0.2515 | 0.2811 | 8.058 | 9.494 |
| BEM-region blend | 0.2592 | 0.2698 | 0.2500 | 0.2800 | 8.075 | 9.509 |

The selector picked the image with lower contrast error for 24/24 clean and 19/24 noisy fresh observations. Its gain over clipped April was 0.1086 [0.0406, 0.2075] clean and 0.0739 [0.0043, 0.1740] at 5%. Against bounded BEM its gains were 0.1382 [0.0577, 0.2309] and 0.1157 [0.0384, 0.2073]. The intervals use 10,000 paired resamples of scenes. Each interval describes its named development comparison. [Fresh selector decisions](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/selector_per_case.csv)

Regional gains against the selector were −0.00456 [−0.02350, 0.01025] clean and 0.00294 [−0.02559, 0.02945] noisy. Against scalar blending they were 0.00144 [−0.00034, 0.00406] and 0.00106 [−0.00004, 0.00291]. Using April's intensity bins instead of BEM regions also produced intervals spanning zero. The ordinary all-receiver replay choice captures most of the image improvement seen here.

![Paired contrast error differences for both development cohorts](figures/paired_contrast_error.png)

On fresh clean observations the selector's mean measured-row and unused-15 errors were 0.0643 and 0.1000. Regional fitting reached 0.0563 and 0.1089. At 5% the selector gave 0.0866 and 0.1093, the regional fit 0.0877 and 0.1225. The unused transmitters entered independent scoring only. All 640 requested endpoints across both cohorts returned finite images. [Fresh case scores](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/per_case.csv)

## What the correction tested

The selector compares two fixed images by propagating each through the native nonlinear volume solver. Choosing an image by measured-field agreement has a direct microwave precedent. The tested addition was fitting bounded coefficients on the April-to-BEM image difference over a disjoint exterior and the fitted material regions. The scalar and April-partition controls used the same predictors. Both original predictors saw all 32 receivers. The two confirmation groups check the correction conditionally. [Closest primary work and implementation comparison](prior_art.md) · [Numerical settings](plan_numerics.md)

April uses supervision from the cylinder generator and a checkpoint trained with 5% noise. The scored 64 × 64 archive is simulated single-transmitter data. Actual training compute and exact training membership were unavailable. On fresh cases, regional processing added 0.0532 s clean and 0.0509 s noisy to the constituent costs, whereas selection added 0.0295 s and 0.0286 s. Reported inference times exclude interpreter startup, cache checks and publication outside the timed reconstruction stages. Each suite also records elapsed time and process peak memory. [Per-arm budgets and memory](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/costs.json) · [April dependency and setup](results_april.md)

## Run, verification and custody

The runs took place on 1 December 2026. The custodian excluded 168 distinct indices before drawing the new 24, including eight additional indices found in historical named examples. Method commit `319babd71` and the pre-run manifest `cf150d01d` precede the first suite. Original prediction freezes were `a71527aae` and `031a8f9eb`. Fresh prediction freezes were `f41e7f465` and `34c702f54`, clean then noisy. The independent scorer received a separate release for each completed cohort. W6 retains custody of the final evaluation and reserve. [Fresh draw and export](results_fresh_inputs.md) · [Pinned method and dependencies](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/method.json)

Eight manufactured physics checks and five runner checks passed. Relative directional-derivative errors against dense centred differences were 4.78e−7 over the row and 7.39e−7 at the receiver colocated with the source. On original clean c0002, the released April image, bounded BEM image, clip, fixed blend and independently replayed selector all matched exactly. A cold no-cache manufactured run completed all eight arms in 8.172 s from one neutral observation, including April and BEM. [Implementation](../../../../experiments/reconstruct_single_view/correct_prior.py) · [Physics checks](../../../../experiments/reconstruct_single_view/test_prior_correction.py)

Both April and bounded BEM miscounted half-peak support components on two original scenes in each condition. In the fresh set shared count errors affected c0431 and c0432 clean, and c0729 and c0432 noisy. The regional fit did not repair them. Activity 10 tests one local update that may change pixels outside the interval between the two predictions. These 24 cases are reused development data for that decision. [Support-count evidence](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/support_counts.json)
