# Topology work, activities 13 to 21: summary

Written 1 December 2026 by `investigator-claude`. [Plan](plan.md). No new run; every number links to its report. This closes the line.

## What was asked

"What about the topology cases like cavities, multiple cylinders?" and then "now do a ring scene if there is any?" All of it is for one transmitter and one frequency on the SingleTX-EISP simulated sets.

## What works

| Finding | Numbers | Source |
|---|---|---|
| **Separate objects** are found by the locked finalist | On the 24 scored CYLINDER scenes, 10 hold two objects. The finalist drew the right count in 7 of 10 clean and 8 of 10 noisy, and found 18 of 20 objects. Its contrast error there is 0.316 against 0.190 on one-object scenes | [13](../13_score_topology_cases/results.md) |
| **A ring's hole is in the data** | Filling the hole of one released ring changes the given row by 64% | [15](../15_diagnose_ring_recovery/results.md) |
| **Rings are found about six times in ten** when a nested interface is fitted and read through one fixed rule | Blind, clean rows: 2 of 5, then 4 of 5, then 6 of 10 scenes. 12 of 20 in all. None was misplaced | [16](../16_replicate_ring_recovery/results.md), [18](../18_validate_the_revised_schedule/results.md), [19](../19_test_the_fine_mesh/results.md) |
| **No false hole in solid objects** | Every filled copy of those 20 rings was kept solid, clean and noisy: 40 of 40 observations, 10, 10 and 20 | [16](../16_replicate_ring_recovery/results.md), [18](../18_validate_the_revised_schedule/results.md), [19](../19_test_the_fine_mesh/results.md) |
| **5% noise changes little** | Scenes succeeding, clean then noisy: 2 and 2; 4 and 4; 6 and 5 | [16](../16_replicate_ring_recovery/results.md), [18](../18_validate_the_revised_schedule/results.md), [19](../19_test_the_fine_mesh/results.md) |

![Ten fresh rings with the map each arm selected](../19_test_the_fine_mesh/figures/fine_mesh_test.png)

*From activity 19, clean rows: found and missed rings as the delivered method draws them (middle column of each block).*

## What does not work, and why

- **Without a nested model, no cavity is seen.** The locked finalist saw the cavity in 0 of 4 observations of two made-up cavities, each clean and noisy ([13](../13_score_topology_cases/results.md)). On a released ring both boundary solvers drew one filled region, with contrast errors of 0.73 and 1.10 ([14](../14_reconstruct_a_released_ring/results.md)). The hole was lost at the model choice, not in the data or the fit ([15](../15_diagnose_ring_recovery/results.md)).
- **About four rings in ten are still missed.** Most fail one test: the fitted core comes out a little above the 1.15 air ceiling while the hole is in the right place. In activity 19, seven of the original's nine missed ring observations fail that test, six on it alone ([19](../19_test_the_fine_mesh/results.md)).
- **Do not loosen the ceiling on this evidence.** At the accepted boundary, air ties or helps on 2 of 3 missed rings but hurts on only 1 of 3 solid copies; two copies already had an air core in their nested fit. What protects against false holes is the held-back gain test ([20](../20_check_the_core_estimate/results.md)).
- **Neither a longer schedule nor a finer mesh earns its cost.** The longer schedule lost, 3 of 5 against 4 of 5 ([18](../18_validate_the_revised_schedule/results.md)). The 128-node mesh gained one scene of ten clean, tied under noise, and took 3.5 times the fit time ([19](../19_test_the_fine_mesh/results.md)). No one-factor change beat the original in development ([17](../17_revise_the_ring_schedule/results.md)).

## The command

```bash
PYTHONPATH=solvers:. python -B -m experiments.decide_cavity.decide --input OBS.npz --output OUT_DIR
```

One observation file in; a decision, its reasons, the selected map and the cost out, in 5 to 9 seconds. It reproduces the frozen activity 19 calls and maps exactly for three files from committed source ([21](../21_deliver_the_cavity_decision/results.md)).

**Limits.** This acquisition and the MNIST material range 1 to 2.5 only; a CYLINDER file is refused. It must run inside a Git checkout, into a new folder. `cavity_not_supported` is not evidence of a solid object: the rule missed 8 of 20 rings ([21](../21_deliver_the_cavity_decision/results.md)).

## What remains open

- **The missed rings.** Any change to the 1.15 test, or a core refit before it, is a rule change and needs its own blind test with solid copies ([20](../20_check_the_core_estimate/results.md)).
- **Everything beyond one centred ring.** Off-centre rings, several holes, a ring beside other objects, and scenes with three or more objects were not tested blind ([13](../13_score_topology_cases/results.md), [19](../19_test_the_fine_mesh/results.md)).
- **Other data.** One release, one transmitter, one frequency, simulated fields ([14](../14_reconstruct_a_released_ring/results.md)). No independently characterised hollow specimen was identified among the measured cases ([01](../01_design_pipeline_extensions/results.md)).
- **A single method for both sets.** The CYLINDER finalist refuses the MNIST range ([14](../14_reconstruct_a_released_ring/results.md)), and the cavity command refuses the CYLINDER range ([21](../21_deliver_the_cavity_decision/results.md)).
- **Scenes already used.** MNIST zeros up to index 305 are open and cannot serve as a blind test again ([19](../19_test_the_fine_mesh/results.md)). The 23-case CYLINDER reserve is still sealed.
