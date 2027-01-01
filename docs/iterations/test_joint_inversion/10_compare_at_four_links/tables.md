# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.05344 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.0568 / 0.0667 | 0.05490 | 0 / 0 | 0.00647 | 0.0548 / 2.45 | 4.00 / 20.00 | 0.838 / 0.903 | 0.670 / 0.000 | 583.6 / 9200.0 | 3 |
| fixed_hold | 0.25123 | -0.19779 [-0.39489, -0.02487] | -370.1% | 0.1404 / 0.5518 | 0.35627 | 3 / 0 | 0.03972 | 0.2840 / 12.38 | 4.00 / 20.00 | 0.864 / 0.903 | 0.763 / 0.000 | 658.1 / 10392.0 | 4 |
| adaptive | 0.06402 | -0.01058 [-0.03386, 0.00205] | -19.8% | 0.0530 / 0.0927 | 0.06581 | 0 / 0 | 0.01040 | 0.0635 / 2.75 | 3.88 / 19.38 | 0.880 / 0.903 | 0.729 / 0.109 | 1006.4 / 12598.4 | 3 |
| late_hold | 0.11902 | -0.06558 [-0.12763, -0.00353] | -122.7% | 0.0721 / 0.2128 | 0.12972 | 1 / 0 | 0.01720 | 0.1475 / 6.90 | 3.50 / 17.50 | 0.902 / 0.903 | 0.745 / 0.000 | 690.4 / 8690.4 | 5 |
| late | 0.04910 | 0.00434 [-0.00002, 0.01304] | 8.1% | 0.0512 / 0.0667 | 0.05044 | 0 / 0 | 0.00698 | 0.0482 / 2.14 | 4.00 / 20.00 | 0.600 / 0.757 | 0.585 / 0.000 | 578.2 / 7774.9 | 1 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| fixed | late | 0.00434 [-0.00002, 0.01304] | 8.1% | 0.874 | 0.00000 [0.00000, 0.00000] |
| fixed_hold | late | 0.20214 [0.02486, 0.39489] | 80.5% | 0.767 | -0.37500 [-0.75000, 0.00000] |
| adaptive | late | 0.01492 [-0.00105, 0.03436] | 23.3% | 0.699 | 0.00000 [0.00000, 0.00000] |
| late_hold | late | 0.06992 [0.00353, 0.13631] | 58.7% | 0.786 | -0.12500 [-0.37500, 0.00000] |

## Loss by object and draw

| Object | fixed | fixed_hold | adaptive | late_hold | late |
|---|---:|---:|---:|---:|---:|
| c_shape | 0.05708 / 0.02834 | 0.42350 / 0.12491 | 0.04267 / 0.04046 | 0.30802 / 0.05424 | 0.02230 / 0.02834 |
| star | 0.03820 / 0.05650 | 0.03822 / 0.15595 | 0.04815 / 0.04831 | 0.15632 / 0.17204 | 0.03825 / 0.05650 |
| hook | 0.04595 / 0.05973 | 0.59032 / 0.53525 | 0.07029 / 0.12646 | 0.06131 / 0.05850 | 0.04595 / 0.05973 |
| cross | 0.05886 / 0.08284 | 0.05886 / 0.08284 | 0.05763 / 0.07818 | 0.05886 / 0.08284 | 0.05886 / 0.08284 |

Draws in order 6 7

Wall 45.82 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c5c6ac0f135/block.json) | fixed | 0.05708 | 0.05835 | 0.00165 | 3.45 | 0 | 0.9030 | 0.0000 | 4 / 4 | 4 | 27.043 | 443 / 6808 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c5c6ac0f135/block.json) | fixed_hold | 0.42350 | 0.68732 | 0.21291 | 41.33 | 1 | 0.9013 | 0.0000 | 4 / 4 | 2 | 1606.155 | 471 / 7256 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c5c6ac0f135/block.json) | adaptive | 0.04267 | 0.04346 | 0.00496 | 1.94 | 0 | 0.8795 | 0.1734 | 4 / 4 | 5 | 17.611 | 947 / 11764 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c5c6ac0f135/block.json) | late_hold | 0.30802 | 0.35285 | 0.06537 | 19.23 | 1 | 0.9029 | 0.0000 | 3 / 3 | 5 | 66.050 | 594 / 6888 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c5c6ac0f135/block.json) | late | 0.02230 | 0.02262 | 0.00570 | 1.04 | 0 | 0.5890 | 0.0000 | 4 / 4 | 5 | 12.191 | 393 / 4956 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c5c6ac0f135/block.json) | fixed | 0.02834 | 0.02870 | 0.00256 | 1.53 | 0 | 0.9024 | 0.0000 | 4 / 4 | 5 | 13.455 | 603 / 9388 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c5c6ac0f135/block.json) | fixed_hold | 0.12491 | 0.13898 | 0.04262 | 6.21 | 0 | 0.9012 | 0.0000 | 4 / 4 | 3 | 33.825 | 508 / 7868 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c5c6ac0f135/block.json) | adaptive | 0.04046 | 0.04121 | 0.00342 | 1.92 | 0 | 0.7316 | 0.1278 | 4 / 4 | 5 | 14.460 | 784 / 9788 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c5c6ac0f135/block.json) | late_hold | 0.05424 | 0.05551 | 0.01022 | 1.98 | 0 | 0.9017 | 0.0000 | 3 / 3 | 5 | 6.059 | 700 / 8220 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c5c6ac0f135/block.json) | late | 0.02834 | 0.02870 | 0.00256 | 1.53 | 0 | 0.6136 | 0.0000 | 4 / 4 | 5 | 13.455 | 524 / 7188 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/cbb1e156d68/block.json) | fixed | 0.03820 | 0.03890 | 0.00334 | 1.91 | 0 | 0.9012 | 0.0000 | 4 / 4 | 5 | 26.306 | 885 / 13988 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/cbb1e156d68/block.json) | fixed_hold | 0.03822 | 0.03892 | 0.00335 | 1.91 | 0 | 0.7694 | 0.0000 | 4 / 4 | 5 | 26.304 | 739 / 11652 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/cbb1e156d68/block.json) | adaptive | 0.04815 | 0.04936 | 0.00275 | 2.31 | 0 | 0.7253 | 0.0917 | 4 / 4 | 5 | 19.650 | 876 / 11087 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/cbb1e156d68/block.json) | late_hold | 0.15632 | 0.17060 | 0.01901 | 10.39 | 0 | 0.4858 | 0.0000 | 4 / 3 | 4 | 24.683 | 383 / 4572 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/cbb1e156d68/block.json) | late | 0.03825 | 0.03895 | 0.00334 | 1.91 | 0 | 0.6952 | 0.0000 | 4 / 4 | 5 | 26.300 | 728 / 9652 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/cbb1e156d68/block.json) | fixed | 0.05650 | 0.05792 | 0.00860 | 3.61 | 0 | 0.8522 | 0.0000 | 4 / 4 | 5 | 16.250 | 908 / 14416 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/cbb1e156d68/block.json) | fixed_hold | 0.15595 | 0.16974 | 0.00513 | 11.47 | 0 | 0.6261 | 0.0000 | 4 / 4 | 4 | 35.929 | 556 / 8784 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/cbb1e156d68/block.json) | adaptive | 0.04831 | 0.04946 | 0.00830 | 2.58 | 0 | 0.7764 | 0.0714 | 4 / 4 | 5 | 21.059 | 975 / 12335 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/cbb1e156d68/block.json) | late_hold | 0.17204 | 0.18980 | 0.00241 | 13.96 | 0 | 0.6188 | 0.0000 | 4 / 3 | 4 | 25.482 | 545 / 7236 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/cbb1e156d68/block.json) | late | 0.05650 | 0.05791 | 0.00860 | 3.61 | 0 | 0.6101 | 0.0000 | 4 / 4 | 5 | 16.251 | 638 / 8392 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8f5aee871a/block.json) | fixed | 0.04595 | 0.04665 | 0.00788 | 1.61 | 0 | 0.3825 | 0.0000 | 4 / 4 | 5 | 8.616 | 316 / 4996 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8f5aee871a/block.json) | fixed_hold | 0.59032 | 0.88498 | 0.02825 | 18.21 | 1 | 0.9054 | 0.0000 | 4 / 4 | 4 | 1042.202 | 859 / 13684 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8f5aee871a/block.json) | adaptive | 0.07029 | 0.07267 | 0.00009 | 2.78 | 0 | 0.8798 | 0.1613 | 4 / 4 | 5 | 18.462 | 1096 / 14492 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8f5aee871a/block.json) | late_hold | 0.06131 | 0.06227 | 0.01639 | 1.79 | 0 | 0.9030 | 0.0000 | 3 / 3 | 5 | 4.946 | 887 / 10599 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8f5aee871a/block.json) | late | 0.04595 | 0.04665 | 0.00788 | 1.61 | 0 | 0.4365 | 0.0000 | 4 / 4 | 5 | 8.616 | 405 / 5275 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8f5aee871a/block.json) | fixed | 0.05973 | 0.06203 | 0.00715 | 1.54 | 0 | 0.3058 | 0.0000 | 4 / 4 | 5 | 11.043 | 234 / 3684 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8f5aee871a/block.json) | fixed_hold | 0.53525 | 0.78357 | 0.00490 | 14.02 | 1 | 0.9017 | 0.0000 | 4 / 4 | 5 | 1284.474 | 873 / 13908 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8f5aee871a/block.json) | adaptive | 0.12646 | 0.13048 | 0.04692 | 4.44 | 0 | 0.9029 | 0.0964 | 3 / 3 | 5 | 10.222 | 1071 / 12657 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8f5aee871a/block.json) | late_hold | 0.05850 | 0.06013 | 0.00358 | 1.94 | 0 | 0.9021 | 0.0000 | 3 / 3 | 5 | 8.443 | 952 / 11379 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8f5aee871a/block.json) | late | 0.05973 | 0.06203 | 0.00715 | 1.54 | 0 | 0.4824 | 0.0000 | 4 / 4 | 5 | 11.043 | 472 / 6159 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8479e6f4a0/block.json) | fixed | 0.05886 | 0.06096 | 0.00807 | 2.77 | 0 | 0.2859 | 0.0000 | 4 / 4 | 5 | 18.470 | 253 / 3968 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8479e6f4a0/block.json) | fixed_hold | 0.05886 | 0.06096 | 0.00807 | 2.77 | 0 | 0.2702 | 0.0000 | 4 / 4 | 5 | 18.470 | 226 / 3536 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8479e6f4a0/block.json) | adaptive | 0.05763 | 0.05920 | 0.00636 | 2.55 | 0 | 0.9034 | 0.0755 | 4 / 4 | 5 | 20.509 | 1146 / 14212 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8479e6f4a0/block.json) | late_hold | 0.05886 | 0.06096 | 0.00807 | 2.77 | 0 | 0.3406 | 0.0000 | 4 / 4 | 5 | 18.470 | 332 / 4524 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_6/c8479e6f4a0/block.json) | late | 0.05886 | 0.06096 | 0.00807 | 2.77 | 0 | 0.3536 | 0.0000 | 4 / 4 | 5 | 18.470 | 352 / 4764 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8479e6f4a0/block.json) | fixed | 0.08284 | 0.08567 | 0.01254 | 3.15 | 0 | 0.8247 | 0.0000 | 4 / 4 | 5 | 12.881 | 1027 / 16352 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8479e6f4a0/block.json) | fixed_hold | 0.08284 | 0.08567 | 0.01254 | 3.15 | 0 | 0.8274 | 0.0000 | 4 / 4 | 5 | 12.881 | 1033 / 16448 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8479e6f4a0/block.json) | adaptive | 0.07818 | 0.08062 | 0.01044 | 3.45 | 0 | 0.9031 | 0.0725 | 4 / 4 | 5 | 31.487 | 1156 / 14452 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8479e6f4a0/block.json) | late_hold | 0.08284 | 0.08567 | 0.01254 | 3.15 | 0 | 0.9030 | 0.0000 | 4 / 4 | 5 | 12.881 | 1130 / 16105 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_four_links/draw_7/c8479e6f4a0/block.json) | late | 0.08284 | 0.08567 | 0.01254 | 3.15 | 0 | 0.9012 | 0.0000 | 4 / 4 | 5 | 12.881 | 1114 / 15813 |

