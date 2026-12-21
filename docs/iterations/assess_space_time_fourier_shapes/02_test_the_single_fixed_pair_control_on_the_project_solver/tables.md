draws [0, 1, 2, 3, 4, 5]; missing [[], [], [], [], [], []]; code errors [[], [], [], [], [], []]

### Boundary error (mean over frames; six-draw mean, lowest to highest draw)

| Method | Error (E1 score) | Without the sampling floor | Facing side | Far side | Misfit/noise | Setting (lam/nit, mu or terms) | Usable draws |
|---|---|---|---|---|---|---|---|
| Normal processing | 0.190 (0.188 to 0.191) | 0.190 (0.188 to 0.191) | 0.187 (0.186 to 0.189) | 0.191 (0.190 to 0.192) | 192.87 (191.68 to 194.52) |  | 6 of 6 |
| Each frame alone, best against the truth | 0.174 (0.170 to 0.178) | 0.174 (0.170 to 0.178) | 0.111 (0.108 to 0.114) | 0.222 (0.217 to 0.227) | 0.13 (0.09 to 0.25) | 0.01/4 ×5; 0.1/4 ×1 | 6 of 6 |
| Each frame alone, fixed | 0.178 (0.177 to 0.179) | 0.178 (0.176 to 0.179) | 0.115 (0.113 to 0.118) | 0.226 (0.225 to 0.227) | 0.26 (0.23 to 0.29) | 0.1/4 | 6 of 6 |
| Frame after frame, best against the truth | 0.165 (0.151 to 0.172) | 0.165 (0.151 to 0.172) | 0.112 (0.107 to 0.117) | 0.206 (0.188 to 0.217) | 0.23 (0.07 to 0.31) | 0.1/4 ×4; 0.01/2 ×1; 0.01/4 ×1 | 6 of 6 |
| Frame after frame, fixed | 0.167 (0.159 to 0.172) | 0.167 (0.159 to 0.172) | 0.114 (0.112 to 0.117) | 0.208 (0.195 to 0.217) | 0.28 (0.23 to 0.31) | 0.1/4 | 6 of 6 |
| Change penalty, best against the truth | 0.359 (0.263 to 0.473) | 0.359 (0.263 to 0.473) | 0.249 (0.118 to 0.397) | 0.414 (0.272 to 0.600) | 0.04 (0.01 to 0.13) | 100 ×4; 1000 ×2 | 6 of 6 |
| Change penalty, fixed | 0.615 (0.520 to 0.796) | 0.615 (0.519 to 0.796) | 0.528 (0.166 to 0.860) | 0.657 (0.547 to 0.728) | 0.21 (0.10 to 0.27) | 10000 | 6 of 6 |
| Joint table, Legendre | 0.595 (0.423 to 0.813) | 0.595 (0.423 to 0.813) | 0.503 (0.194 to 0.873) | 0.622 (0.536 to 0.770) | 0.78 (0.66 to 0.87) | 2 ×5; 3 ×1 | 6 of 6 |
| Joint table, cosines | 0.590 (0.373 to 0.822) | 0.590 (0.373 to 0.822) | 0.545 (0.347 to 0.808) | 0.606 (0.389 to 0.796) | 0.85 (0.57 to 1.10) | 3 ×3; 2 ×2; 4 ×1 | 6 of 6 |
| Joint table, cosines, within the toy's term counts | 0.590 (0.373 to 0.822) | 0.590 (0.373 to 0.822) | 0.545 (0.347 to 0.808) | 0.606 (0.389 to 0.796) | 0.85 (0.57 to 1.10) | 3 ×3; 2 ×2; 4 ×1 | 6 of 6 |

### Each draw (E1 score)

| Method | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| Normal processing | 0.1905 | 0.1890 | 0.1908 | 0.1897 | 0.1883 | 0.1894 |
| Each frame alone, best against the truth | 0.1737 (0.01/4) | 0.1697 (0.01/4) | 0.1753 (0.01/4) | 0.1777 (0.1/4) | 0.1735 (0.01/4) | 0.1744 (0.01/4) |
| Each frame alone, fixed | 0.1785 (0.1/4) | 0.1765 (0.1/4) | 0.1789 (0.1/4) | 0.1777 (0.1/4) | 0.1767 (0.1/4) | 0.1779 (0.1/4) |
| Frame after frame, best against the truth | 0.1515 (0.01/2) | 0.1625 (0.1/4) | 0.1699 (0.1/4) | 0.1719 (0.1/4) | 0.1617 (0.01/4) | 0.1708 (0.1/4) |
| Frame after frame, fixed | 0.1593 (0.1/4) | 0.1625 (0.1/4) | 0.1699 (0.1/4) | 0.1719 (0.1/4) | 0.1655 (0.1/4) | 0.1708 (0.1/4) |
| Change penalty, best against the truth | 0.4730 (1000) | 0.2631 (100) | 0.3122 (100) | 0.4409 (100) | 0.3597 (1000) | 0.3053 (100) |
| Change penalty, fixed | 0.6132 (10000) | 0.7960 (10000) | 0.5786 (10000) | 0.5308 (10000) | 0.6542 (10000) | 0.5195 (10000) |
| Joint table, Legendre | 0.5403 (2) | 0.8126 (3) | 0.6628 (2) | 0.6531 (2) | 0.4764 (2) | 0.4227 (2) |
| Joint table, cosines | 0.5178 (3) | 0.8216 (4) | 0.5912 (2) | 0.5117 (3) | 0.7232 (3) | 0.3727 (2) |
| Joint table, cosines, within the toy's term counts | 0.5178 (3) | 0.8216 (4) | 0.5912 (2) | 0.5117 (3) | 0.7232 (3) | 0.3727 (2) |

### The table: every term count tried (misfit/noise, error; the chosen count in bold)

**Legendre**

| Draw | 2 terms | 3 terms | 4 terms | 5 terms | Chosen | Start error | Rebuilt from its time fit |
|---|---|---|---|---|---|---|---|
| 0 | **0.79, 0.5403** | 0.66, 0.6573 | 0.56, 0.5295 | 0.51, 0.7575 | 2 | 0.6130 | 0.5407 |
| 1 | 1.12, 0.8020 | **0.77, 0.8126** | 0.59, 0.8023 | 0.54, 0.8067 | 3 | 0.7960 | 0.8126 |
| 2 | **0.76, 0.6628** | 0.64, 0.4470 | 0.60, 0.5577 | 0.46, 0.7598 | 2 | 0.5784 | 0.6620 |
| 3 | **0.87, 0.6531** | 0.79, 0.4826 | 0.63, 0.4298 | 0.45, 0.6938 | 2 | 0.5308 | 0.6538 |
| 4 | **0.84, 0.4764** | 0.67, 0.6570 | 0.62, 0.7517 | 0.46, 0.4095 | 2 | 0.6540 | 0.4752 |
| 5 | **0.66, 0.4227** | 0.50, 0.4823 | 0.43, 0.5334 | 0.36, 0.5847 | 2 | 0.5193 | 0.4233 |

**cosines**

| Draw | 2 terms | 3 terms | 4 terms | 5 terms | 6 terms | Chosen | Start error | Rebuilt from its time fit |
|---|---|---|---|---|---|---|---|---|
| 0 | 1.17, 0.3814 | **0.74, 0.5178** | 0.60, 0.4473 | 0.49, 0.6700 | 0.32, 0.6233 | 3 | 0.6132 | 0.5177 |
| 1 | 1.86, 0.6964 | 1.16, 0.8152 | **0.57, 0.8216** | 0.50, 0.8466 | 0.43, 0.7673 | 4 | 0.7960 | 0.8216 |
| 2 | **1.10, 0.5912** | 0.74, 0.5145 | 0.61, 0.6626 | 0.55, 0.5900 | 0.48, 0.6235 | 2 | 0.5785 | 0.5913 |
| 3 | 1.90, 0.5455 | **0.80, 0.5117** | 0.62, 0.6214 | 0.42, 0.5568 | 0.39, 0.4508 | 3 | 0.5309 | 0.5126 |
| 4 | 1.54, 0.4561 | **0.81, 0.7232** | 0.55, 0.5915 | 0.50, 0.5521 | 0.41, 0.5899 | 3 | 0.6541 | 0.7239 |
| 5 | **1.06, 0.3727** | 0.58, 0.5215 | 0.41, 0.5076 | 0.30, 0.4860 | 0.24, 0.4478 | 2 | 0.5195 | 0.3717 |

### Tuning grids (E1 score by draw; best against the truth in bold)

| alone | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | mean |
|---|---|---|---|---|---|---|---|
| lam0.01_nit2 | 0.1770 | 0.1740 | 0.1799 | 0.1805 | 0.1752 | 0.1750 | 0.1769 |
| lam0.01_nit4 | **0.1737** | **0.1697** | **0.1753** | 0.1785 | **0.1735** | **0.1744** | 0.1742 |
| lam0.1_nit2 | 0.1844 | 0.1808 | 0.1833 | 0.1815 | 0.1816 | 0.1811 | 0.1821 |
| lam0.1_nit4 | 0.1785 | 0.1765 | 0.1789 | **0.1777** | 0.1767 | 0.1779 | 0.1777 |
| lam1_nit2 | 0.2037 | 0.2023 | 0.2028 | 0.2026 | 0.2024 | 0.2024 | 0.2027 |
| lam1_nit4 | 0.1951 | 0.1937 | 0.1946 | 0.1944 | 0.1936 | 0.1942 | 0.1943 |
| lam10_nit2 | 0.2187 | 0.2186 | 0.2186 | 0.2185 | 0.2185 | 0.2185 | 0.2186 |
| lam10_nit4 | 0.2142 | 0.2139 | 0.2140 | 0.2141 | 0.2139 | 0.2140 | 0.2140 |

| sweep | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | mean |
|---|---|---|---|---|---|---|---|
| lam0.01_nit2 | **0.1515** | 0.1713 | 0.3446 | 0.5623 | 0.1659 | 0.1796 | 0.2625 |
| lam0.01_nit4 | 0.1540 | 0.1762 | 0.1828 | 0.1842 | **0.1617** | 0.2072 | 0.1777 |
| lam0.1_nit2 | 0.1639 | 0.1678 | 0.1740 | 0.1845 | 0.1716 | 0.1755 | 0.1729 |
| lam0.1_nit4 | 0.1593 | **0.1625** | **0.1699** | **0.1719** | 0.1655 | **0.1708** | 0.1667 |
| lam1_nit2 | 0.1817 | 0.1813 | 0.1844 | 0.1837 | 0.1791 | 0.1843 | 0.1824 |
| lam1_nit4 | 0.1713 | 0.1713 | 0.1751 | 0.1734 | 0.1687 | 0.1739 | 0.1723 |
| lam10_nit2 | 0.2066 | 0.2058 | 0.2072 | 0.2063 | 0.2051 | 0.2070 | 0.2063 |
| lam10_nit4 | 0.1996 | 0.1985 | 0.2009 | 0.1994 | 0.1974 | 0.2005 | 0.1994 |

| penalty | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | mean |
|---|---|---|---|---|---|---|---|
| mu100 | 0.5047 | **0.2631** | **0.3122** | **0.4409** | 0.4258 | **0.3053** | 0.3753 |
| mu1000 | **0.4730** | 0.5009 | 0.4014 | 0.5230 | **0.3597** | 0.4841 | 0.4570 |
| mu10000 | 0.6132 | 0.7960 | 0.5786 | 0.5308 | 0.6542 | 0.5195 | 0.6154 |
| mu100000 | 0.6926 | 0.5004 | 0.7353 | 0.7565 | 0.6616 | 0.7254 | 0.6786 |

### Paired comparisons with the Legendre table (six-draw means; draws in which the table is lower)

| Against | Its mean | Table mean | Ratio | Table lower in |
|---|---|---|---|---|
| Normal processing | 0.1896 | 0.5946 | 3.14 | 0 of 6 |
| Each frame alone, best against the truth | 0.1740 | 0.5946 | 3.42 | 0 of 6 |
| Each frame alone, fixed | 0.1777 | 0.5946 | 3.35 | 0 of 6 |
| Frame after frame, best against the truth | 0.1647 | 0.5946 | 3.61 | 0 of 6 |
| Frame after frame, fixed | 0.1667 | 0.5946 | 3.57 | 0 of 6 |
| Change penalty, best against the truth | 0.3590 | 0.5946 | 1.66 | 0 of 6 |
| Change penalty, fixed | 0.6154 | 0.5946 | 0.97 | 3 of 6 |
| Joint table, cosines | 0.5897 | 0.5946 | 1.01 | 2 of 6 |
| Joint table, cosines, within the toy's term counts | 0.5897 | 0.5946 | 1.01 | 2 of 6 |

### One-way sides (the toy's split: true points to the stored curve only)

| Method | Facing | Far |
|---|---|---|
| Normal processing | 0.183 (0.181 to 0.184) | 0.184 (0.180 to 0.188) |
| Each frame alone, best against the truth | 0.110 (0.107 to 0.113) | 0.227 (0.220 to 0.234) |
| Each frame alone, fixed | 0.115 (0.112 to 0.118) | 0.235 (0.233 to 0.237) |
| Frame after frame, best against the truth | 0.112 (0.107 to 0.117) | 0.210 (0.192 to 0.221) |
| Frame after frame, fixed | 0.114 (0.112 to 0.117) | 0.213 (0.201 to 0.221) |
| Change penalty, best against the truth | 0.213 (0.107 to 0.312) | 0.288 (0.218 to 0.364) |
| Change penalty, fixed | 0.370 (0.136 to 0.507) | 0.402 (0.255 to 0.462) |
| Joint table, Legendre | 0.367 (0.140 to 0.594) | 0.360 (0.288 to 0.424) |
| Joint table, cosines | 0.405 (0.255 to 0.629) | 0.353 (0.288 to 0.481) |
| Joint table, cosines, within the toy's term counts | 0.405 (0.255 to 0.629) | 0.353 (0.288 to 0.481) |

frames with an empty side, over the 10 rows above and all draws: 0
frames with an empty side, over every record (tuning grids and all term counts; frames count from 0): 24: draw 3 sweep_lam0.01_nit2 frame 0 (far); draw 3 sweep_lam0.01_nit2 frame 1 (far); draw 3 sweep_lam0.01_nit2 frame 2 (far); draw 3 sweep_lam0.01_nit2 frame 3 (far); draw 3 sweep_lam0.01_nit2 frame 4 (far); draw 3 sweep_lam0.01_nit2 frame 5 (far); draw 3 sweep_lam0.01_nit2 frame 6 (far); draw 3 sweep_lam0.01_nit2 frame 7 (far); draw 3 sweep_lam0.01_nit2 frame 8 (far); draw 3 sweep_lam0.01_nit2 frame 9 (far); draw 3 sweep_lam0.01_nit2 frame 10 (far); draw 3 sweep_lam0.01_nit2 frame 11 (far); draw 3 sweep_lam0.01_nit2 frame 12 (far); draw 3 sweep_lam0.01_nit2 frame 13 (far); draw 3 sweep_lam0.01_nit2 frame 14 (far); draw 3 sweep_lam0.01_nit2 frame 15 (far); draw 3 sweep_lam0.01_nit2 frame 16 (far); draw 3 sweep_lam0.01_nit2 frame 17 (far); draw 3 sweep_lam0.01_nit2 frame 18 (far); draw 3 sweep_lam0.01_nit2 frame 19 (far); draw 3 sweep_lam0.01_nit2 frame 20 (far); draw 3 sweep_lam0.01_nit2 frame 21 (far); draw 3 sweep_lam0.01_nit2 frame 22 (far); draw 3 sweep_lam0.01_nit2 frame 23 (far)

### Time and solves per task (wall seconds of the task, one thread each; six-draw mean, lowest to highest)

| Task | Seconds | Solves | Refused evaluations |
|---|---|---|---|
| static | 17 (13 to 22) | 33 (30 to 34) | 0 |
| alone_lam0.01_nit2 | 42 (35 to 52) | 98 (98 to 98) | 0 |
| alone_lam0.01_nit4 | 69 (60 to 83) | 194 (194 to 194) | 0 |
| alone_lam0.1_nit2 | 45 (34 to 54) | 98 (98 to 98) | 0 |
| alone_lam0.1_nit4 | 65 (56 to 84) | 194 (194 to 194) | 0 |
| alone_lam1_nit2 | 45 (37 to 54) | 98 (98 to 98) | 0 |
| alone_lam1_nit4 | 77 (63 to 90) | 194 (194 to 194) | 0 |
| alone_lam10_nit2 | 39 (30 to 51) | 98 (98 to 98) | 0 |
| alone_lam10_nit4 | 69 (57 to 85) | 194 (194 to 194) | 0 |
| sweep_lam0.01_nit2 | 42 (10 to 59) | 100 (7 to 146) | 141 |
| sweep_lam0.01_nit4 | 111 (87 to 136) | 290 (290 to 290) | 0 |
| sweep_lam0.1_nit2 | 55 (47 to 66) | 146 (146 to 146) | 0 |
| sweep_lam0.1_nit4 | 100 (78 to 118) | 290 (290 to 290) | 0 |
| sweep_lam1_nit2 | 60 (46 to 70) | 146 (146 to 146) | 0 |
| sweep_lam1_nit4 | 101 (67 to 129) | 290 (290 to 290) | 0 |
| sweep_lam10_nit2 | 52 (45 to 69) | 146 (146 to 146) | 0 |
| sweep_lam10_nit4 | 88 (70 to 96) | 290 (290 to 290) | 0 |
| penalty_mu100 | 1796 (924 to 2139) | 4206 (4082 to 4370) | 0 |
| penalty_mu1000 | 2044 (1074 to 2393) | 4222 (4130 to 4274) | 0 |
| penalty_mu10000 | 2138 (1017 to 2774) | 4342 (4274 to 4394) | 0 |
| penalty_mu100000 | 2302 (1010 to 3658) | 4236 (4154 to 4274) | 131 |
| table_leg_nt2 | 1820 (875 to 3332) | 2794 (1161 to 4392) | 15 |
| table_leg_nt3 | 1807 (1105 to 3008) | 3288 (1399 to 4368) | 23 |
| table_leg_nt4 | 1785 (1252 to 2404) | 3388 (1904 to 4536) | 26 |
| table_leg_nt5 | 3158 (1298 to 5535) | 3906 (1858 to 4598) | 86 |
| table_cos_nt2 | 2991 (1611 to 4999) | 3848 (2448 to 4488) | 99 |
| table_cos_nt3 | 1971 (1092 to 3167) | 2702 (1305 to 3984) | 84 |
| table_cos_nt4 | 2522 (1396 to 4769) | 3849 (1903 to 4571) | 40 |
| table_cos_nt5 | 2190 (1376 to 3390) | 3418 (1829 to 4464) | 38 |
| table_cos_nt6 | 2151 (1354 to 2790) | 3726 (2265 to 4512) | 33 |

all tasks: 49.59 task wall hours (the sum of the tasks' seconds), 49.51 CPU hours, 304940 solves; per solve 0.585 s of task wall time, 0.585 s of CPU time; refusals by reason: {'curve check: Curve self-intersects.': 250, 'curve check: Node-based solver geometry must be counterclockwise so normals are outward. Reverse the continuous parameterization before discretizing.': 82, 'solver: ValueError: Graf expansion requires every source and receiver outside the coefficient bounding circle of the curve.': 65, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=1).': 2, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.999).': 6, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.998).': 6, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.997).': 3, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.996).': 3, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.98).': 4, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.977).': 3, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.975).': 8, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.974).': 4, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.973).': 9, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.972).': 9, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.971).': 21, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.97).': 17, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.969).': 39, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.968).': 39, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.967).': 121, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.982).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.978).': 4, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.976).': 8, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.985).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.986).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.99).': 2, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.988).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.984).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.989).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.991).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.992).': 2, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.993).': 1, 'solver: ValueError: Graf expansion needs more than 1024 orders (rho/d=0.981).': 1}
records by status: {'ok': 180}

### Run time per method (task wall seconds; six-draw mean)

| Method | What is counted | Seconds |
|---|---|---|
| Normal processing | the one task | 17 |
| Each frame alone | the fixed setting alone | 65 |
| Each frame alone | the grid of 8, to tune it | 452 |
| Frame after frame | the fixed setting alone | 100 |
| Frame after frame | the grid of 8, to tune it | 610 |
| Change penalty | the fixed weight alone | 2138 |
| Change penalty | the grid of 4, to tune it | 8280 |
| Joint table, Legendre | the selected fit alone | 1903 |
| Joint table, Legendre | every term count tried | 8571 |
| Joint table, Legendre | its start (the fixed-penalty solve, counted once) | 2138 |
| Joint table, cosines | the selected fit alone | 2375 |
| Joint table, cosines | every term count tried | 11824 |
| Joint table, cosines | its start (the fixed-penalty solve, counted once) | 2138 |

### The rows against the line of 0.1 (score of each draw; unrounded means)

| Row | Judged | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 | Mean | Lowest | Highest | Mean minus the line | Draws below the line |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Normal processing | yes | 0.1905 | 0.1890 | 0.1908 | 0.1897 | 0.1883 | 0.1894 | 0.1896 | 0.1883 | 0.1908 | +0.0896 | none |
| Each frame alone, fixed | yes | 0.1785 | 0.1765 | 0.1789 | 0.1777 | 0.1767 | 0.1779 | 0.1777 | 0.1765 | 0.1789 | +0.0777 | none |
| Frame after frame, fixed | yes | 0.1593 | 0.1625 | 0.1699 | 0.1719 | 0.1655 | 0.1708 | 0.1667 | 0.1593 | 0.1719 | +0.0667 | none |
| Change penalty, fixed | yes | 0.6132 | 0.7960 | 0.5786 | 0.5308 | 0.6542 | 0.5195 | 0.6154 | 0.5195 | 0.7960 | +0.5154 | none |
| Joint table, Legendre | yes | 0.5403 | 0.8126 | 0.6628 | 0.6531 | 0.4764 | 0.4227 | 0.5946 | 0.4227 | 0.8126 | +0.4946 | none |
| Each frame alone, best against the truth | no | 0.1737 | 0.1697 | 0.1753 | 0.1777 | 0.1735 | 0.1744 | 0.1740 | 0.1697 | 0.1777 | +0.0740 | none |
| Frame after frame, best against the truth | no | 0.1515 | 0.1625 | 0.1699 | 0.1719 | 0.1617 | 0.1708 | 0.1647 | 0.1515 | 0.1719 | +0.0647 | none |
| Change penalty, best against the truth | no | 0.4730 | 0.2631 | 0.3122 | 0.4409 | 0.3597 | 0.3053 | 0.3590 | 0.2631 | 0.4730 | +0.2590 | none |
| Joint table, cosines | no | 0.5178 | 0.8216 | 0.5912 | 0.5117 | 0.7232 | 0.3727 | 0.5897 | 0.3727 | 0.8216 | +0.4897 | none |
| Joint table, cosines, within the toy's term counts | no | 0.5178 | 0.8216 | 0.5912 | 0.5117 | 0.7232 | 0.3727 | 0.5897 | 0.3727 | 0.8216 | +0.4897 | none |

outcome: control holds; rows beside with a mean below the line: none
the Legendre table ended worse than its projected start in draws [1, 2, 3], of 6 draws with both
flags: none; faults: none

| Draw | Fixed change penalty | Projected start of the chosen table | The table | Terms |
|---|---|---|---|---|
| 0 | 0.6132 | 0.6130 | 0.5403 | 2 |
| 1 | 0.7960 | 0.7960 | 0.8126 | 3 |
| 2 | 0.5786 | 0.5784 | 0.6628 | 2 |
| 3 | 0.5308 | 0.5308 | 0.6531 | 2 |
| 4 | 0.6542 | 0.6540 | 0.4764 | 2 |
| 5 | 0.5195 | 0.5193 | 0.4227 | 2 |

### Verdict

```json
{
 "rule": "finding: one judged row has six usable scores, all strictly below 0.1; control holds: all five judged rows have six usable scores and every six-draw mean is above 0.1; unclear: anything else; withheld while a record is missing, a code error or a stale no_start is left, or the draws are not 0 to 5",
 "line": 0.1,
 "draws": [
  0,
  1,
  2,
  3,
  4,
  5
 ],
 "judged": {
  "static": {
   "by_draw": [
    0.1905280168594583,
    0.18896931672451375,
    0.1907562722931523,
    0.18973990482420233,
    0.18825064221518265,
    0.1893874934453863
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.18960527439364927,
   "lowest": 0.18825064221518265,
   "highest": 0.1907562722931523,
   "mean_minus_line": 0.08960527439364926,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "alone": {
   "by_draw": [
    0.1785165167001431,
    0.176519468378721,
    0.17894310721043297,
    0.17772779867585212,
    0.17674735668825692,
    0.17789282463310663
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.1777245120477521,
   "lowest": 0.176519468378721,
   "highest": 0.17894310721043297,
   "mean_minus_line": 0.0777245120477521,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "sweep": {
   "by_draw": [
    0.1593184673358242,
    0.16247956403411545,
    0.169941231241858,
    0.17193402588340975,
    0.16547790412237062,
    0.17075492339777276
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.1666510193358918,
   "lowest": 0.1593184673358242,
   "highest": 0.17193402588340975,
   "mean_minus_line": 0.06665101933589179,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "penalty": {
   "by_draw": [
    0.6132210499978236,
    0.7959732357425642,
    0.5786318166270444,
    0.5307797571275524,
    0.6541555393433284,
    0.5195154575522042
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.6153794760650863,
   "lowest": 0.5195154575522042,
   "highest": 0.7959732357425642,
   "mean_minus_line": 0.5153794760650863,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "table_leg": {
   "by_draw": [
    0.5403008721752175,
    0.8126095151036951,
    0.6628141359331476,
    0.6531245763228003,
    0.476380687719669,
    0.42265024635372717
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.5946466722680427,
   "lowest": 0.42265024635372717,
   "highest": 0.8126095151036951,
   "mean_minus_line": 0.4946466722680427,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  }
 },
 "beside": {
  "alone_tuned": {
   "by_draw": [
    0.17369236677329683,
    0.16971724632425533,
    0.1753066675964825,
    0.17772779867585212,
    0.17345593561966285,
    0.17437295975184897
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.1740454957902331,
   "lowest": 0.16971724632425533,
   "highest": 0.17772779867585212,
   "mean_minus_line": 0.07404549579023309,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "sweep_tuned": {
   "by_draw": [
    0.15147756815747634,
    0.16247956403411545,
    0.169941231241858,
    0.17193402588340975,
    0.16171140769549205,
    0.17075492339777276
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.16471645340168742,
   "lowest": 0.15147756815747634,
   "highest": 0.17193402588340975,
   "mean_minus_line": 0.06471645340168741,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "penalty_tuned": {
   "by_draw": [
    0.4730338056321722,
    0.2630853350721829,
    0.3121924441176753,
    0.440919195558889,
    0.3596533888073366,
    0.3053238363199568
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.3590346675847021,
   "lowest": 0.2630853350721829,
   "highest": 0.4730338056321722,
   "mean_minus_line": 0.25903466758470206,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "table_cos": {
   "by_draw": [
    0.5177501213017781,
    0.8216449332627116,
    0.5912438029233335,
    0.5117262348916838,
    0.7232194490966414,
    0.3727387840344485
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.5897205542517662,
   "lowest": 0.3727387840344485,
   "highest": 0.8216449332627116,
   "mean_minus_line": 0.4897205542517662,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  },
  "table_cos_toy_terms": {
   "by_draw": [
    0.5177501213017781,
    0.8216449332627116,
    0.5912438029233335,
    0.5117262348916838,
    0.7232194490966414,
    0.3727387840344485
   ],
   "usable_draws": 6,
   "complete": true,
   "mean": 0.5897205542517662,
   "lowest": 0.3727387840344485,
   "highest": 0.8216449332627116,
   "mean_minus_line": 0.4897205542517662,
   "draws_below_line": [],
   "all_below_line": false,
   "mean_above_line": true
  }
 },
 "beside_below_line": [],
 "table_ended_worse_than_its_start": {
  "draws": [
   1,
   2,
   3
  ],
  "of": 6
 },
 "flags": [],
 "faults": [],
 "outcome": "control holds",
 "rows": []
}
```

code heads in the records: ['4f7cf603e', '58073dc09', '9205da5e1', 'e928f9571', 'fc8df1bb2']; module hashes equal over all records: True; solvers changed in any record: False
misfit limit 1.1
