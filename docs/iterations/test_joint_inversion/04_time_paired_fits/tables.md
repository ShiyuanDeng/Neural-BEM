## All eight shapes

| Method | Mean loss | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Seconds p50 / p90 | Mean factors / RHS |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.0630 | 0.0476 / 0.1190 | 0 / 0 | 0.0080 | 0.0845 | 0.6237 / 0.9265 | 619.8 / 12211.9 |
| sequential | 0.0505 | 0.0397 / 0.0823 | 0 / 0 | 0.0064 | 0.0597 | 1.0534 / 1.6719 | 1331.2 / 20871.4 |
| adaptive | 0.0521 | 0.0585 / 0.0630 | 0 / 0 | 0.0082 | 0.0840 | 1.4791 / 2.0136 | 2115.8 / 30002.9 |
| chosen_replay | 0.0521 | 0.0585 / 0.0630 | 0 / 0 | 0.0082 | 0.0840 | 1.1681 / 1.6258 | 1472.6 / 22420.4 |
| terminal_replay | 0.0652 | 0.0618 / 0.0848 | 0 / 0 | 0.0107 | 0.0885 | 0.5593 / 0.8318 | 589.9 / 11628.8 |

| Reference to candidate | Mean gain | 95% interval | Relative gain | Candidate / reference time | Extra failures |
|---|---:|---:|---:|---:|---:|
| fixed to sequential | 0.0125 | -0.0022 / 0.0401 | 19.8% | 1.82 | 0 |
| fixed to adaptive | 0.0109 | -0.0146 / 0.0409 | 17.3% | 2.43 | 0 |
| terminal_replay to chosen_replay | 0.0131 | 0.0013 / 0.0326 | 20.0% | 2.06 | 0 |
| chosen_replay to adaptive | 0.0000 | 0.0000 / 0.0000 | 0.0% | 1.26 | 0 |

## Individual results

Loss is one minus IoU. The other area column gives symmetric difference divided by true area. Ratio error is relative. Time includes all online work.

| Shape | Method | Loss | Area | Ratio error | Boundary p95 mm | Failure | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| [circle](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c90d9c5089e/block.json) | fixed | 0.0243 | 0.0246 | 0.0015 | 3.97 | 0 | 0.807 |
| [circle](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c90d9c5089e/block.json) | sequential | 0.0302 | 0.0307 | 0.0010 | 1.88 | 0 | 2.099 |
| [circle](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c90d9c5089e/block.json) | adaptive | 0.0354 | 0.0359 | 0.0051 | 11.39 | 0 | 1.293 |
| [circle](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c90d9c5089e/block.json) | chosen_replay | 0.0354 | 0.0359 | 0.0051 | 11.39 | 0 | 1.106 |
| [circle](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c90d9c5089e/block.json) | terminal_replay | 0.0461 | 0.0470 | 0.0056 | 4.13 | 0 | 0.595 |
| [peanut](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5ef15b4ba5/block.json) | fixed | 0.1060 | 0.1115 | 0.0049 | 5.91 | 0 | 0.476 |
| [peanut](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5ef15b4ba5/block.json) | sequential | 0.1060 | 0.1115 | 0.0049 | 5.91 | 0 | 1.489 |
| [peanut](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5ef15b4ba5/block.json) | adaptive | 0.0453 | 0.0458 | 0.0147 | 1.86 | 0 | 2.387 |
| [peanut](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5ef15b4ba5/block.json) | chosen_replay | 0.0453 | 0.0458 | 0.0147 | 1.86 | 0 | 2.012 |
| [peanut](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5ef15b4ba5/block.json) | terminal_replay | 0.0614 | 0.0625 | 0.0196 | 5.91 | 0 | 0.524 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5c6ac0f135/block.json) | fixed | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.464 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5c6ac0f135/block.json) | sequential | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.626 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5c6ac0f135/block.json) | adaptive | 0.0309 | 0.0314 | 0.0014 | 1.43 | 0 | 0.949 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5c6ac0f135/block.json) | chosen_replay | 0.0309 | 0.0314 | 0.0014 | 1.43 | 0 | 0.719 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c5c6ac0f135/block.json) | terminal_replay | 0.0309 | 0.0314 | 0.0014 | 1.43 | 0 | 0.412 |
| [kite](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c00f5ac22e8/block.json) | fixed | 0.0578 | 0.0603 | 0.0210 | 2.42 | 0 | 0.897 |
| [kite](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c00f5ac22e8/block.json) | sequential | 0.0593 | 0.0619 | 0.0210 | 2.65 | 0 | 1.057 |
| [kite](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c00f5ac22e8/block.json) | adaptive | 0.0637 | 0.0656 | 0.0042 | 2.62 | 0 | 1.706 |
| [kite](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c00f5ac22e8/block.json) | chosen_replay | 0.0637 | 0.0656 | 0.0042 | 2.62 | 0 | 1.328 |
| [kite](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c00f5ac22e8/block.json) | terminal_replay | 0.0636 | 0.0655 | 0.0042 | 2.61 | 0 | 0.824 |
| [star](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cbb1e156d68/block.json) | fixed | 0.1494 | 0.1641 | 0.0134 | 10.22 | 0 | 0.996 |
| [star](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cbb1e156d68/block.json) | sequential | 0.0419 | 0.0427 | 0.0013 | 1.89 | 0 | 1.050 |
| [star](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cbb1e156d68/block.json) | adaptive | 0.0562 | 0.0577 | 0.0050 | 3.54 | 0 | 1.417 |
| [star](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cbb1e156d68/block.json) | chosen_replay | 0.0562 | 0.0577 | 0.0050 | 3.54 | 0 | 0.998 |
| [star](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cbb1e156d68/block.json) | terminal_replay | 0.1341 | 0.1467 | 0.0195 | 7.43 | 0 | 0.851 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cddeb126fb6/block.json) | fixed | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.345 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cddeb126fb6/block.json) | sequential | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.748 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cddeb126fb6/block.json) | adaptive | 0.0627 | 0.0647 | 0.0012 | 5.66 | 0 | 1.854 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cddeb126fb6/block.json) | chosen_replay | 0.0627 | 0.0647 | 0.0012 | 5.66 | 0 | 1.460 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_time_paired_fits/cddeb126fb6/block.json) | terminal_replay | 0.0627 | 0.0646 | 0.0013 | 5.73 | 0 | 0.459 |
| [hook](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8f5aee871a/block.json) | fixed | 0.0344 | 0.0350 | 0.0017 | 1.15 | 0 | 0.772 |
| [hook](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8f5aee871a/block.json) | sequential | 0.0344 | 0.0350 | 0.0017 | 1.15 | 0 | 1.433 |
| [hook](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8f5aee871a/block.json) | adaptive | 0.0609 | 0.0613 | 0.0293 | 1.43 | 0 | 1.211 |
| [hook](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8f5aee871a/block.json) | chosen_replay | 0.0609 | 0.0613 | 0.0293 | 1.43 | 0 | 0.973 |
| [hook](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8f5aee871a/block.json) | terminal_replay | 0.0609 | 0.0613 | 0.0293 | 1.43 | 0 | 0.709 |
| [cross](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8479e6f4a0/block.json) | fixed | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.322 |
| [cross](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8479e6f4a0/block.json) | sequential | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.728 |
| [cross](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8479e6f4a0/block.json) | adaptive | 0.0621 | 0.0639 | 0.0048 | 2.17 | 0 | 1.542 |
| [cross](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8479e6f4a0/block.json) | chosen_replay | 0.0621 | 0.0639 | 0.0048 | 2.17 | 0 | 1.231 |
| [cross](../../../../results/joint_inversion/2027-01-01_time_paired_fits/c8479e6f4a0/block.json) | terminal_replay | 0.0621 | 0.0639 | 0.0048 | 2.17 | 0 | 0.397 |

## Four predeclared hard shapes

| Method | Mean loss | Mean area | Ratio error | Failures | Mean seconds |
|---|---:|---:|---:|---:|---:|
| fixed | 0.0697 | 0.0741 | 0.0077 | 0 | 0.639 |
| sequential | 0.0428 | 0.0438 | 0.0047 | 0 | 0.959 |
| adaptive | 0.0525 | 0.0536 | 0.0101 | 0 | 1.280 |
| chosen_replay | 0.0525 | 0.0536 | 0.0101 | 0 | 0.980 |
| terminal_replay | 0.0720 | 0.0758 | 0.0137 | 0 | 0.592 |

## Clocks

| Method | Mean fit s | Mean selection or replay s | Mean next choice s | Worst RSS MiB |
|---|---:|---:|---:|---:|
| fixed | 0.6347 | 0.0000 | 0.0000 | 1162.5 |
| sequential | 1.1534 | 0.0001 | 0.0001 | 1162.5 |
| adaptive | 1.2313 | 0.3133 | 0.1567 | 1162.5 |
| chosen_replay | 1.2279 | 0.0001 | 0.0001 | 1162.5 |
| terminal_replay | 0.5962 | 0.0000 | 0.0000 | 1162.5 |

The shared process peak is cumulative. The fixed clock is 0.926518 s. Batch wall time was 63.34 s, including 0.99 s of setup and 0.067 s of warm-up.
The fixed repeat on peanut took 0.4740 s after 0.4757 s.
