# Full joint had the lowest development loss

1 January 2027 · [Plan](plan.md) · [832 trajectories](tables.md).
Wall 64.86 s. **Keep for a fresh comparison.** Freeze stop_111, best
fixed directstop_five, independent_110, best single stop_010, best
pair stop_110, stop_frozen and original five. Do not infer a win yet.

| Method | Mean loss | Failures |
|---|---:|---:|
| Five | .06774 | 2 |
| Deterministic earlier release | .05790 | 2 |
| Independently selected position and order | .05934 | 4 |
| Order alone | .05354 | 2 |
| Updated position and order | .05233 | 1 |
| Full joint | .05079 | 1 |
| Frozen selector | .05631 | 2 |

Joint averaged .353 s including .041 s for choices. Original five took
.442 s and tuned fixed .321 s. Joint used all 320 decisions. Earlier
order changed the fifth pair 12 times with adaptive frequency. Changing
position changed stage-three release twice and stage-four release 11
times. Both interaction intervals crossed zero. Gains over fixed and
independent also crossed zero at the two-rival confidence level.

All joint stages finished. The final 491 trials included 27 tiny accepts
and no rejected tail. Star 5 draw 1 still drifted at stage three. All
failures were stars. Variants also failed on stars 9, 21, 25 or 29.
Material and stage paths are in the table. Smooth 4 draw 1 was typical.
Star 21 draw 1 lost most against five and star 29 draw 0 gained most.

Run [28](../28_check_joint_transfer/plan.md) without further tuning.

`bash experiments/joint-inversion/local/cpu.sh choices.py locked regression five directstop_five independent_110 stop_010 stop_110 stop_frozen stop_111`
