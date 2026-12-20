## Run

{'replays': 4, 'replays_exact': 4, 'slots': {'part_a FoamDielInt ok': 32, 'part_b FoamDielInt pointer': 26, 'part_b FoamDielInt ok': 17, 'part_b FoamDielInt no_valid_start': 2, 'part_b FoamDielExt ok': 20, 'part_b FoamDielExt pointer': 5, 'part_b FoamDielExt no_valid_start': 14, 'part_b FoamTwinDiel ok': 36, 'part_b FoamTwinDiel pointer': 10, 'part_b FoamTwinDiel no_valid_start': 17}, 'fits': 105, 'seconds': 3246.918190335855}

## Part A, readings

{
 "host_1view": {
  "fits": 8,
  "within_3_mm": 4,
  "views_within": [
   1,
   5,
   6,
   8
  ],
  "mean_image_error": 0.6194528478422914,
  "passes_line": false,
  "passes_image_bar": false,
  "warmups_repeat": 8,
  "reading": "joining is needed"
 },
 "host_2views": {
  "fits": 8,
  "within_3_mm": 7,
  "views_within": [
   1,
   2,
   3,
   4,
   5,
   6,
   8
  ],
  "mean_image_error": 0.4249081536597069,
  "passes_line": true,
  "passes_image_bar": false,
  "warmups_repeat": 8,
  "brought_back": [
   3,
   4
  ],
  "reading": "not enough by the rule"
 },
 "host_4views": {
  "fits": 8,
  "within_3_mm": 5,
  "views_within": [
   1,
   2,
   5,
   6,
   8
  ],
  "mean_image_error": 0.5814905996730477,
  "passes_line": false,
  "passes_image_bar": false,
  "warmups_repeat": 8,
  "brought_back": [],
  "reading": "not enough by the rule"
 },
 "lone_2views": {
  "fits": 8,
  "within_3_mm": 4,
  "views_within": [
   3,
   4,
   7,
   8
  ],
  "mean_image_error": 0.8076700018652736,
  "passes_line": false,
  "passes_image_bar": false,
  "warmups_repeat": 8,
  "reading": "not shown"
 }
}

## Part A, every fit

| Arm | First view | After the warm-up on one row: rod off, mm | At the end: rod off, mm | Image error | Rod radius, mm | Misfit on its rows | Stop | Returned | Warm-up repeats activity 02 |
|---|---|---|---|---|---|---|---|---|---|
| `host_1view` | 1 | 1.9 | 2.6 | 0.402 | 15.6 | 0.082 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_1view` | 2 | 2.1 | 3.1 | 0.433 | 15.8 | 0.072 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_1view` | 3 | 21.0 | 20.6 | 0.930 | 17.7 | 0.374 | completed; last stage no_decreasing_step | earlier | yes |
| `host_1view` | 4 | 27.7 | 26.8 | 1.043 | 18.2 | 0.429 | completed; last stage maximum_iterations | earlier | yes |
| `host_1view` | 5 | 0.7 | 1.8 | 0.424 | 16.1 | 0.064 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_1view` | 6 | 1.4 | 2.6 | 0.419 | 15.8 | 0.052 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_1view` | 7 | 19.1 | 18.4 | 0.889 | 17.6 | 0.369 | completed; last stage no_decreasing_step | earlier | yes |
| `host_1view` | 8 | 2.3 | 2.9 | 0.415 | 16.0 | 0.068 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 1 | 1.9 | 2.0 | 0.333 | 15.7 | 0.092 | completed; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 2 | 2.1 | 1.7 | 0.356 | 16.1 | 0.089 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 3 | 21.0 | 1.9 | 0.339 | 15.9 | 0.089 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 4 | 27.7 | 1.9 | 0.387 | 15.6 | 0.102 | completed; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 5 | 0.7 | 2.1 | 0.361 | 15.9 | 0.078 | completed; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 6 | 1.4 | 2.1 | 0.372 | 16.1 | 0.079 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_2views` | 7 | 19.1 | 18.4 | 0.889 | 17.6 | 0.605 | completed; last stage no_decreasing_step | earlier | yes |
| `host_2views` | 8 | 2.3 | 2.0 | 0.360 | 16.0 | 0.086 | TRIAL_SOLVE_CAP; last stage maximum_iterations | endpoint | yes |
| `host_4views` | 1 | 1.9 | 1.9 | 0.318 | 15.7 | 0.087 | completed; last stage maximum_iterations | endpoint | yes |
| `host_4views` | 2 | 2.1 | 1.9 | 0.382 | 16.2 | 0.086 | completed; last stage maximum_iterations | endpoint | yes |
| `host_4views` | 3 | 21.0 | 20.6 | 0.930 | 17.7 | 0.664 | completed; last stage no_decreasing_step | earlier | yes |
| `host_4views` | 4 | 27.7 | 23.7 | 1.072 | 16.9 | 0.803 | completed; last stage no_decreasing_step | start | yes |
| `host_4views` | 5 | 0.7 | 1.9 | 0.318 | 15.7 | 0.087 | completed; last stage maximum_iterations | endpoint | yes |
| `host_4views` | 6 | 1.4 | 1.9 | 0.357 | 16.0 | 0.086 | completed; last stage maximum_iterations | endpoint | yes |
| `host_4views` | 7 | 19.1 | 18.4 | 0.889 | 17.6 | 0.636 | completed; last stage no_decreasing_step | earlier | yes |
| `host_4views` | 8 | 2.3 | 2.0 | 0.386 | 16.2 | 0.087 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 1 | 21.6 | 5.8 | 0.762 | 18.8 | 0.489 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 2 | 23.1 | 5.5 | 0.758 | 19.0 | 0.480 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 3 | 24.5 | 1.3 | 0.849 | 27.0 | 0.323 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 4 | 23.7 | 0.2 | 0.827 | 26.7 | 0.287 | TRIAL_SOLVE_CAP; last stage no_decreasing_step | endpoint | yes |
| `lone_2views` | 5 | 22.6 | 4.9 | 0.765 | 18.7 | 0.472 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 6 | 23.1 | 5.5 | 0.782 | 18.8 | 0.478 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 7 | 23.3 | 0.5 | 0.834 | 27.1 | 0.326 | completed; last stage maximum_iterations | endpoint | yes |
| `lone_2views` | 8 | 22.2 | 1.2 | 0.885 | 26.7 | 0.333 | completed; last stage maximum_iterations | endpoint | yes |

## Part B, FoamDielInt

{
 "returned_scenes": 41,
 "left_out_by_geometry": 0,
 "chosen": {
  "name": "hosted",
  "view": 4,
  "walls": 2,
  "misfit": 0.08671511592716118,
  "image_error": 0.3258819724672561,
  "image_error_registered": 0.19492627403666973,
  "strongest_area_error": 0.13846153846153847,
  "whole_area_error": 0.08181818181818182,
  "fit_folder": "2026-12-20_join_measured_views/rod_in_host/rod_in_host_tx04"
 },
 "oracle": {
  "name": "hosted",
  "view": 1,
  "walls": 2,
  "misfit": 0.08687625416606957,
  "image_error": 0.3122429681719652,
  "image_error_registered": 0.18374386197362513,
  "strongest_area_error": 0.12307692307692308,
  "whole_area_error": 0.07954545454545454,
  "fit_folder": "2026-12-20_join_measured_views/rod_in_host/rod_in_host_tx01"
 },
 "picks_well": true,
 "helps": true,
 "paper_bar": 0.566,
 "each_view_alone": 1.069
}

| Candidate | Starts fitted | Shared with another | No valid start | Lowest misfit | Image error at that misfit | Image error, lowest to highest | Left out by the geometry check |
|---|---|---|---|---|---|---|---|
| `own` | 0 | 8 | 0 | 0.311 (view 4) | 0.828 | 0.828 to 1.012 | 0 |
| `lone` | 0 | 8 | 0 | 0.311 (view 5) | 0.829 | 0.732 to 0.829 | 0 |
| `hosted` | 0 | 8 | 0 | 0.087 (view 4) | 0.326 | 0.312 to 0.326 | 0 |
| `two` | 5 | 2 | 0 | 0.429 (view 6) | 0.786 | 0.759 to 1.014 | 0 |
| `hosted_two` | 6 | 0 | 1 | 0.087 (view 5) | 0.344 | 0.344 to 0.987 | 0 |
| `two_hosted` | 6 | 0 | 1 | 0.537 (view 6) | 0.879 | 0.879 to 1.049 | 0 |

| Candidate | First view | Walls | Misfit over all rows | Image error | Registered | Strongest-body area error | Whole-target area error | Stop | Returned | Geometry check |
|---|---|---|---|---|---|---|---|---|---|---|
| `hosted` (shared fit) | 4 | 2 | 0.087 | 0.326 | 0.195 | 0.138 | 0.082 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 8 | 2 | 0.087 | 0.319 | 0.180 | 0.131 | 0.082 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 7 | 2 | 0.087 | 0.326 | 0.192 | 0.138 | 0.082 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 5 | 2 | 0.087 | 0.325 | 0.193 | 0.138 | 0.080 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 6 | 2 | 0.087 | 0.325 | 0.194 | 0.138 | 0.081 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 2 | 2 | 0.087 | 0.325 | 0.193 | 0.138 | 0.080 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 1 | 2 | 0.087 | 0.312 | 0.184 | 0.123 | 0.080 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted_two` | 5 | 3 | 0.087 | 0.344 | 0.235 | 0.154 | 0.090 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` (shared fit) | 3 | 2 | 0.087 | 0.326 | 0.206 | 0.138 | 0.077 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted_two` | 1 | 3 | 0.116 | 0.420 | 0.304 | 0.254 | 0.103 | completed; last stage no_decreasing_step | endpoint | passes |
| `lone` (shared fit) | 5 | 1 | 0.311 | 0.829 | 0.822 | 2.046 | 0.550 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 6 | 1 | 0.311 | 0.829 | 0.822 | 2.046 | 0.550 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 3 | 1 | 0.311 | 0.828 | 0.821 | 2.038 | 0.551 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 7 | 1 | 0.311 | 0.827 | 0.820 | 2.031 | 0.552 | completed; last stage maximum_iterations | endpoint | passes |
| `own` (shared fit) | 4 | 1 | 0.311 | 0.828 | 0.821 | 2.038 | 0.551 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 4 | 1 | 0.311 | 0.828 | 0.821 | 2.038 | 0.551 | completed; last stage maximum_iterations | endpoint | passes |
| `two` | 6 | 2 | 0.429 | 0.786 | 0.746 | 0.592 | 0.685 | completed; last stage no_decreasing_step | earlier | passes |
| `own` (shared fit) | 8 | 2 | 0.491 | 0.887 | 0.675 | 0.931 | 0.808 | completed; last stage no_decreasing_step | earlier | passes |
| `two` (shared fit) | 8 | 2 | 0.491 | 0.887 | 0.675 | 0.931 | 0.808 | completed; last stage no_decreasing_step | earlier | passes |
| `own` (shared fit) | 2 | 2 | 0.499 | 0.922 | 0.701 | 1.031 | 0.811 | completed; last stage no_decreasing_step | earlier | passes |
| `two` (shared fit) | 2 | 2 | 0.499 | 0.922 | 0.701 | 1.031 | 0.811 | completed; last stage no_decreasing_step | earlier | passes |
| `lone` (shared fit) | 8 | 1 | 0.505 | 0.735 | 0.714 | 0.554 | 0.770 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 2 | 1 | 0.505 | 0.732 | 0.711 | 0.546 | 0.772 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 1 | 1 | 0.505 | 0.735 | 0.714 | 0.554 | 0.770 | completed; last stage maximum_iterations | endpoint | passes |
| `own` (shared fit) | 3 | 3 | 0.516 | 0.956 | 0.807 | 1.162 | 0.690 | completed; last stage no_decreasing_step | earlier | passes |
| `two` | 1 | 2 | 0.519 | 0.759 | 0.738 | 0.538 | 0.882 | completed; last stage no_decreasing_step | endpoint | passes |
| `two_hosted` | 6 | 3 | 0.537 | 0.879 | 0.656 | 0.892 | 0.797 | completed; last stage no_decreasing_step | earlier | passes |
| `own` (shared fit) | 7 | 3 | 0.545 | 0.942 | 0.786 | 1.131 | 0.752 | completed; last stage maximum_iterations | earlier | passes |
| `own` (shared fit) | 1 | 3 | 0.547 | 1.012 | 0.892 | 1.292 | 0.785 | completed; last stage no_decreasing_step | earlier | passes |
| `own` (shared fit) | 5 | 3 | 0.558 | 0.937 | 0.783 | 1.023 | 1.031 | completed; last stage maximum_iterations | earlier | passes |
| `hosted_two` | 2 | 3 | 0.570 | 0.966 | 0.761 | 1.177 | 0.903 | completed; last stage no_decreasing_step | earlier | passes |
| `two` | 3 | 2 | 0.576 | 0.944 | 0.811 | 1.415 | 0.613 | completed; last stage maximum_iterations | earlier | passes |
| `hosted_two` | 7 | 3 | 0.587 | 0.906 | 0.774 | 1.062 | 0.934 | completed; last stage no_decreasing_step | earlier | passes |
| `two_hosted` | 5 | 3 | 0.590 | 0.942 | 0.771 | 1.023 | 1.087 | completed; last stage no_decreasing_step | earlier | passes |
| `hosted_two` | 8 | 3 | 0.594 | 0.987 | 0.802 | 1.408 | 0.825 | completed; last stage no_decreasing_step | earlier | passes |
| `hosted_two` | 3 | 3 | 0.600 | 0.927 | 0.800 | 1.146 | 0.901 | completed; last stage no_decreasing_step | earlier | passes |
| `two` | 7 | 2 | 0.615 | 0.974 | 0.827 | 1.238 | 0.814 | completed; last stage no_decreasing_step | earlier | passes |
| `own` (shared fit) | 6 | 3 | 0.632 | 0.979 | 0.867 | 1.454 | 0.778 | completed; last stage no_decreasing_step | start | passes |
| `two` | 5 | 2 | 0.667 | 1.014 | 0.871 | 1.285 | 0.833 | completed; last stage maximum_iterations | start | passes |
| `two_hosted` | 1 | 3 | 0.689 | 1.043 | 0.922 | 1.269 | 0.878 | completed; last stage maximum_iterations | start | passes |
| `two_hosted` | 3 | 3 | 0.708 | 0.975 | 0.903 | 1.385 | 0.975 | completed; last stage no_decreasing_step | earlier | passes |
| `two_hosted` | 8 | 3 | 0.730 | 1.049 | 0.943 | 1.500 | 0.887 | completed; last stage no_decreasing_step | earlier | passes |
| `two_hosted` | 2 | 3 | 0.736 | 1.012 | 0.929 | 1.892 | 0.876 | completed; last stage maximum_iterations | earlier | passes |

## Part B, FoamDielExt

{
 "returned_scenes": 20,
 "left_out_by_geometry": 0,
 "chosen": {
  "name": "own",
  "view": 8,
  "walls": 3,
  "misfit": 0.412672939726644,
  "image_error": 0.7832667567320483,
  "image_error_registered": 0.7326744172662177,
  "strongest_area_error": 0.5303030303030303,
  "whole_area_error": 0.5484189723320158,
  "fit_folder": "2026-12-20_test_start_topologies/part_b/FoamDielExt/own/own_tx08"
 },
 "oracle": {
  "name": "own",
  "view": 5,
  "walls": 1,
  "misfit": 0.46942800822613695,
  "image_error": 0.7333558197236195,
  "image_error_registered": 0.712750151396199,
  "strongest_area_error": 1.0,
  "whole_area_error": 0.34782608695652173,
  "fit_folder": "2026-12-20_test_start_topologies/part_b/FoamDielExt/own/own_tx05"
 },
 "picks_well": false,
 "helps": false,
 "paper_bar": 0.77,
 "each_view_alone": 1.161
}

| Candidate | Starts fitted | Shared with another | No valid start | Lowest misfit | Image error at that misfit | Image error, lowest to highest | Left out by the geometry check |
|---|---|---|---|---|---|---|---|
| `own` | 8 | 0 | 0 | 0.413 (view 8) | 0.783 | 0.733 to 1.218 | 0 |
| `lone` | 5 | 3 | 0 | 0.469 (view 5) | 0.733 | 0.733 to 0.973 | 0 |
| `hosted` | 1 | 0 | 7 | 0.937 (view 1) | 1.151 | 1.151 to 1.151 | 0 |
| `two` | 3 | 2 | 0 | 0.457 (view 2) | 0.771 | 0.771 to 0.934 | 0 |
| `hosted_two` | 1 | 0 | 4 | 0.713 (view 1) | 1.048 | 1.048 to 1.048 | 0 |
| `two_hosted` | 2 | 0 | 3 | 0.649 (view 8) | 0.842 | 0.842 to 0.871 | 0 |

| Candidate | First view | Walls | Misfit over all rows | Image error | Registered | Strongest-body area error | Whole-target area error | Stop | Returned | Geometry check |
|---|---|---|---|---|---|---|---|---|---|---|
| `own` | 8 | 3 | 0.413 | 0.783 | 0.733 | 0.530 | 0.548 | completed; last stage maximum_iterations | earlier | passes |
| `own` | 2 | 3 | 0.423 | 0.740 | 0.657 | 0.523 | 0.459 | completed; last stage no_decreasing_step | earlier | passes |
| `two` | 2 | 2 | 0.457 | 0.771 | 0.706 | 0.598 | 0.604 | completed; last stage no_decreasing_step | earlier | passes |
| `own` | 5 | 1 | 0.469 | 0.733 | 0.713 | 1.000 | 0.348 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 5 | 1 | 0.469 | 0.733 | 0.713 | 1.000 | 0.348 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 4 | 1 | 0.472 | 0.734 | 0.709 | 1.000 | 0.349 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 6 | 1 | 0.475 | 0.738 | 0.713 | 1.000 | 0.374 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 4 | 2 | 0.506 | 0.776 | 0.738 | 1.000 | 0.625 | completed; last stage no_decreasing_step | earlier | passes |
| `two` (shared fit) | 4 | 2 | 0.506 | 0.776 | 0.738 | 1.000 | 0.625 | completed; last stage no_decreasing_step | earlier | passes |
| `lone` | 1 | 1 | 0.537 | 0.781 | 0.751 | 1.000 | 0.492 | completed; last stage no_decreasing_step | endpoint | passes |
| `two` | 8 | 2 | 0.541 | 0.819 | 0.779 | 0.629 | 0.551 | completed; last stage no_decreasing_step | earlier | passes |
| `own` | 6 | 2 | 0.560 | 0.828 | 0.789 | 1.000 | 0.644 | completed; last stage maximum_iterations | earlier | passes |
| `two` (shared fit) | 6 | 2 | 0.560 | 0.828 | 0.789 | 1.000 | 0.644 | completed; last stage maximum_iterations | earlier | passes |
| `two` | 1 | 2 | 0.642 | 0.934 | 0.902 | 1.727 | 0.822 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 1 | 3 | 0.647 | 1.218 | 1.135 | 2.250 | 0.896 | completed; last stage no_decreasing_step | endpoint | passes |
| `two_hosted` | 8 | 3 | 0.649 | 0.842 | 0.820 | 1.000 | 0.397 | completed; last stage no_decreasing_step | earlier | passes |
| `two_hosted` | 2 | 3 | 0.665 | 0.871 | 0.852 | 1.008 | 0.483 | completed; last stage no_decreasing_step | earlier | passes |
| `lone` | 2 | 1 | 0.683 | 0.885 | 0.858 | 2.712 | 0.814 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 8 | 1 | 0.686 | 0.874 | 0.856 | 2.068 | 0.851 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted_two` | 1 | 3 | 0.713 | 1.048 | 1.030 | 1.500 | 0.912 | completed; last stage no_decreasing_step | earlier | passes |
| `own` | 3 | 1 | 0.755 | 0.935 | 0.871 | 1.000 | 1.102 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 3 | 1 | 0.755 | 0.935 | 0.871 | 1.000 | 1.102 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 7 | 1 | 0.809 | 0.973 | 0.904 | 1.000 | 1.131 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 7 | 1 | 0.809 | 0.973 | 0.904 | 1.000 | 1.131 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` | 1 | 2 | 0.937 | 1.151 | 1.136 | 1.417 | 1.255 | completed; last stage no_decreasing_step | earlier | passes |

## Part B, FoamTwinDiel

{
 "returned_scenes": 36,
 "left_out_by_geometry": 0,
 "chosen": {
  "name": "hosted",
  "view": 7,
  "walls": 2,
  "misfit": 0.4404098469432296,
  "image_error": 0.6440348310013718,
  "image_error_registered": 0.6085401093418275,
  "strongest_area_error": 0.6641221374045801,
  "whole_area_error": 0.4535573122529645,
  "fit_folder": "2026-12-20_test_start_topologies/part_b/FoamTwinDiel/hosted/hosted_tx07"
 },
 "oracle": {
  "name": "hosted",
  "view": 7,
  "walls": 2,
  "misfit": 0.4404098469432296,
  "image_error": 0.6440348310013718,
  "image_error_registered": 0.6085401093418275,
  "strongest_area_error": 0.6641221374045801,
  "whole_area_error": 0.4535573122529645,
  "fit_folder": "2026-12-20_test_start_topologies/part_b/FoamTwinDiel/hosted/hosted_tx07"
 },
 "picks_well": true,
 "helps": true,
 "paper_bar": 0.81,
 "each_view_alone": 1.09
}

| Candidate | Starts fitted | Shared with another | No valid start | Lowest misfit | Image error at that misfit | Image error, lowest to highest | Left out by the geometry check |
|---|---|---|---|---|---|---|---|
| `own` | 14 | 0 | 0 | 0.435 (view 4) | 0.780 | 0.666 to 1.196 | 0 |
| `lone` | 7 | 7 | 0 | 0.474 (view 18) | 0.716 | 0.666 to 1.532 | 0 |
| `hosted` | 6 | 0 | 8 | 0.440 (view 7) | 0.644 | 0.644 to 1.130 | 0 |
| `two` | 4 | 3 | 0 | 0.490 (view 12) | 0.824 | 0.824 to 1.366 | 0 |
| `hosted_two` | 2 | 0 | 5 | 0.694 (view 11) | 1.124 | 1.124 to 1.175 | 0 |
| `two_hosted` | 3 | 0 | 4 | 0.727 (view 7) | 1.072 | 1.072 to 1.285 | 0 |

| Candidate | First view | Walls | Misfit over all rows | Image error | Registered | Strongest-body area error | Whole-target area error | Stop | Returned | Geometry check |
|---|---|---|---|---|---|---|---|---|---|---|
| `own` | 4 | 3 | 0.435 | 0.780 | 0.762 | 0.718 | 0.719 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` | 7 | 2 | 0.440 | 0.644 | 0.609 | 0.664 | 0.454 | completed; last stage no_decreasing_step | endpoint | passes |
| `own` | 15 | 3 | 0.463 | 0.855 | 0.737 | 1.088 | 0.631 | completed; last stage maximum_iterations | earlier | passes |
| `own` | 18 | 1 | 0.474 | 0.716 | 0.699 | 2.065 | 0.467 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 18 | 1 | 0.474 | 0.716 | 0.699 | 2.065 | 0.467 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 13 | 1 | 0.476 | 0.732 | 0.709 | 1.664 | 0.514 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 13 | 1 | 0.476 | 0.732 | 0.709 | 1.664 | 0.514 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 3 | 1 | 0.478 | 0.741 | 0.713 | 1.718 | 0.512 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 3 | 1 | 0.478 | 0.741 | 0.713 | 1.718 | 0.512 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 16 | 1 | 0.480 | 0.745 | 0.714 | 1.737 | 0.511 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 16 | 1 | 0.480 | 0.745 | 0.714 | 1.737 | 0.511 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 12 | 1 | 0.486 | 0.752 | 0.712 | 1.718 | 0.520 | completed; last stage no_decreasing_step | endpoint | passes |
| `lone` | 15 | 1 | 0.487 | 0.732 | 0.709 | 1.542 | 0.553 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 11 | 1 | 0.490 | 0.706 | 0.686 | 1.630 | 0.519 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 12 | 2 | 0.490 | 0.824 | 0.693 | 1.061 | 0.684 | completed; last stage no_decreasing_step | endpoint | passes |
| `two` (shared fit) | 12 | 2 | 0.490 | 0.824 | 0.693 | 1.061 | 0.684 | completed; last stage no_decreasing_step | endpoint | passes |
| `own` | 11 | 2 | 0.546 | 0.833 | 0.728 | 1.233 | 0.661 | completed; last stage maximum_iterations | earlier | passes |
| `two` (shared fit) | 11 | 2 | 0.546 | 0.833 | 0.728 | 1.233 | 0.661 | completed; last stage maximum_iterations | earlier | passes |
| `own` | 2 | 1 | 0.546 | 0.666 | 0.651 | 0.935 | 0.631 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 2 | 1 | 0.546 | 0.666 | 0.651 | 0.935 | 0.631 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 8 | 1 | 0.562 | 0.678 | 0.671 | 0.954 | 0.628 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 7 | 3 | 0.566 | 0.943 | 0.898 | 1.473 | 0.581 | completed; last stage maximum_iterations | endpoint | passes |
| `two` | 15 | 2 | 0.583 | 0.872 | 0.745 | 0.817 | 0.743 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 4 | 1 | 0.584 | 0.705 | 0.686 | 1.454 | 0.590 | completed; last stage no_decreasing_step | endpoint | passes |
| `own` | 17 | 1 | 0.615 | 0.985 | 0.941 | 1.221 | 0.682 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` (shared fit) | 17 | 1 | 0.615 | 0.985 | 0.941 | 1.221 | 0.682 | completed; last stage maximum_iterations | endpoint | passes |
| `lone` | 7 | 1 | 0.616 | 1.010 | 0.972 | 1.221 | 0.684 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 8 | 3 | 0.643 | 1.196 | 1.108 | 1.866 | 0.795 | completed; last stage no_decreasing_step | earlier | passes |
| `two` | 4 | 2 | 0.646 | 1.085 | 1.078 | 1.588 | 0.779 | completed; last stage maximum_iterations | earlier | passes |
| `hosted_two` | 11 | 3 | 0.694 | 1.124 | 1.033 | 1.721 | 0.690 | completed; last stage no_decreasing_step | earlier | passes |
| `two` | 8 | 2 | 0.696 | 1.366 | 1.303 | 2.095 | 0.894 | completed; last stage maximum_iterations | endpoint | passes |
| `hosted` | 17 | 2 | 0.697 | 0.856 | 0.759 | 1.126 | 0.715 | completed; last stage maximum_iterations | endpoint | passes |
| `own` | 6 | 2 | 0.701 | 1.059 | 0.989 | 1.786 | 0.804 | completed; last stage maximum_iterations | endpoint | passes |
| `two` (shared fit) | 6 | 2 | 0.701 | 1.059 | 0.989 | 1.786 | 0.804 | completed; last stage maximum_iterations | endpoint | passes |
| `two_hosted` | 7 | 3 | 0.727 | 1.072 | 0.996 | 1.385 | 0.773 | completed; last stage no_decreasing_step | earlier | passes |
| `hosted` | 8 | 2 | 0.728 | 0.884 | 0.812 | 1.489 | 0.767 | completed; last stage maximum_iterations | earlier | passes |
| `hosted` | 11 | 2 | 0.761 | 1.072 | 0.985 | 1.519 | 0.727 | completed; last stage no_decreasing_step | start | passes |
| `hosted_two` | 8 | 3 | 0.767 | 1.175 | 1.108 | 1.775 | 0.800 | completed; last stage maximum_iterations | earlier | passes |
| `two_hosted` | 11 | 3 | 0.775 | 1.285 | 1.206 | 1.821 | 1.096 | completed; last stage maximum_iterations | earlier | passes |
| `hosted` | 12 | 2 | 0.776 | 0.953 | 0.857 | 1.447 | 0.823 | completed; last stage maximum_iterations | earlier | passes |
| `two` | 7 | 2 | 0.786 | 1.122 | 1.050 | 1.500 | 0.752 | completed; last stage no_decreasing_step | earlier | passes |
| `lone` | 6 | 1 | 0.789 | 1.532 | 1.395 | 2.698 | 0.827 | completed; last stage maximum_iterations | endpoint | passes |
| `two_hosted` | 8 | 3 | 0.808 | 1.278 | 1.221 | 1.733 | 1.080 | completed; last stage maximum_iterations | earlier | passes |
| `own` | 14 | 1 | 0.934 | 1.048 | 0.993 | 1.332 | 1.086 | completed; last stage no_decreasing_step | start | passes |
| `lone` (shared fit) | 14 | 1 | 0.934 | 1.048 | 0.993 | 1.332 | 1.086 | completed; last stage no_decreasing_step | start | passes |
| `hosted` | 18 | 2 | 0.966 | 1.130 | 1.093 | 1.397 | 0.949 | completed; last stage no_decreasing_step | earlier | passes |
