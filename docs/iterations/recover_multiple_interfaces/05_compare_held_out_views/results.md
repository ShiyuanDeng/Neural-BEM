# Synthetic topology comparisons on two held-out views

**All three topology decisions were unresolved.** For each known scene, the matching family predicted both reserved views with about 0.10% relative error. On the known disk, both two-interface fits reached the pair-clearance limit. This left the false-positive control unresolved and blocked affirmative structural claims for the other two scenes. [Plan](plan.md) · [Held-out fields, errors, gains and decisions](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/scores.json)

## What the two views showed

Each entry is the complex scattered-field residual norm divided by the observed norm of one complete transmitter view. Each view contributed 21 receiver rows. The predeclared adequacy ceiling was 0.03 on each view.

| Known scene | Fitted family | View 2 error | View 5 error | Training endpoint |
|---|---|---:|---:|---|
| Disk | Disk | 0.001004 | 0.001019 | Eligible |
| Disk | Siblings | 0.304535 | 0.519608 | Active pair clearance |
| Disk | Nested | 0.008833 | 0.008652 | Active pair clearance |
| Siblings | Disk | 0.575700 | 0.779657 | Eligible |
| Siblings | Siblings | 0.001059 | 0.000976 | Eligible |
| Siblings | Nested | 0.512488 | 0.864665 | Active pair clearance |
| Nested | Disk | 0.148768 | 0.171950 | Eligible |
| Nested | Siblings | 0.330865 | 0.525835 | Active pair clearance |
| Nested | Nested | 0.000948 | 0.000981 | Eligible |

A positive gain below means the second family had lower error. Each gain has a predeclared uncertainty of 0.002002002. Support for a richer family or a peer required a gain above 0.01 after subtracting uncertainty on **both** views, plus the fit, adequacy and control checks.

| Known scene | Comparison (first minus second) | View 2 gain | View 5 gain |
|---|---|---:|---:|
| Disk | Disk minus siblings | −0.303531 | −0.518589 |
| Disk | Disk minus nested | −0.007829 | −0.007632 |
| Disk | Siblings minus nested | 0.295702 | 0.510957 |
| Siblings | Disk minus siblings | 0.574641 | 0.778680 |
| Siblings | Disk minus nested | 0.063212 | −0.085008 |
| Siblings | Siblings minus nested | −0.511429 | −0.863689 |
| Nested | Disk minus siblings | −0.182097 | −0.353885 |
| Nested | Disk minus nested | 0.147820 | 0.170969 |
| Nested | Siblings minus nested | 0.329917 | 0.524854 |

**Disk control.** The disk predicted both views best. The nested endpoint also met the 0.03 error ceiling. The siblings and nested endpoints lay just 0.07479 mm and 0.00567 mm above their required pair separation, respectively. Both fell inside the 0.10 mm exclusion margin, leaving the one-body claim unresolved.

**Separate bodies.** The siblings fit had the lowest error on both views. The nested competitor stopped just 0.00026 mm above its required pair separation. The raw gains favour siblings on both views, but the unresolved control and the constrained nested competitor prevent a placement claim.

**Nested core.** The nested fit had the lowest error on both views. The siblings competitor stopped 0.04630 mm above its required separation. The unresolved control and this constrained competitor again leave the topology unresolved.

## Training evidence

The nine fits ran on 1 December 2026 from 02:33 to 02:34 UTC. Each used the opt-in CPU nodal region fitter, band-1 sliders, 96 nodes per interface, a 0.05 m length unit and one BLAS thread. All candidates used the six training transmitters 0, 1, 3, 4, 6 and 7 at 3 GHz. [Runner and exact inputs](../../../../experiments/compare_interface_topologies/run_known.py) · [Prescribed starts, bounds and stopping rules](plan.md)

Independent circular series generated 21 masked receiver rows per source on the 1.67 m ring. Each view had independent PCG64 complex noise scaled to 0.001 of its clean norm. All three candidates for a given truth used byte-identical training data. Each candidate had one prescribed start, positive free interior permittivities, fixed air, a ±75 mm box and a 0.25 log-material step limit.

All nine fits completed and improved full-training B5 loss. Five passed the endpoint checks. Four fell within the pair-clearance margin. No eligible endpoint had a verified collapse. Each endpoint link includes the geometry checks, and the adjacent fit directory contains all trials.

| Known scene | Fitted family and endpoint | Initial B5 loss | Final B5 loss | Accepted moves | Work units | Stop |
|---|---|---:|---:|---:|---:|---|
| Disk | [Disk](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/disk/disk/endpoint.json) | 0.0223401 | 4.95770e−7 | 5 | 18 | Gradient tolerance |
| Disk | [Siblings](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/disk/siblings/endpoint.json) | 0.308982 | 0.123693 | 4 | 20 | No decreasing step |
| Disk | [Nested](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/disk/nested/endpoint.json) | 0.0488104 | 3.49830e−5 | 8 | 36 | No decreasing step |
| Siblings | [Disk](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/siblings/disk/endpoint.json) | 0.468734 | 0.231144 | 16 | 92 | No decreasing step |
| Siblings | [Siblings](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/siblings/siblings/endpoint.json) | 0.105041 | 4.83868e−7 | 5 | 24 | Gradient tolerance |
| Siblings | [Nested](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/siblings/nested/endpoint.json) | 0.434751 | 0.298576 | 7 | 32 | No decreasing step |
| Nested | [Disk](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/nested/disk/endpoint.json) | 0.0297314 | 0.0143663 | 9 | 30 | Gradient tolerance |
| Nested | [Siblings](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/nested/siblings/endpoint.json) | 0.297394 | 0.136625 | 4 | 20 | No decreasing step |
| Nested | [Nested](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/train/nested/nested/endpoint.json) | 0.0262168 | 4.77079e−7 | 5 | 24 | Gradient tolerance |

The fits charged **296 of 2,160** permitted work units. The largest fit used 92 of 240 units and 16 of 22 allowed moves. There were no retries. Endpoint checks and held-out forward evaluations were outside the fit-work count.

## Freeze and scoring record

Each training run was committed and pushed separately. The nine-endpoint manifest was then pushed at `b3bfaa6ff`. The score command verified every recorded hash before generating views 2 and 5. It used each original endpoint, including the four with active clearance. Held-out scores were pushed at `2e98e2106`. [Frozen manifest](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/frozen.json) · [Score record](../../../../results/multiple_interfaces/2026-12-01_compare_held_out_views/scores.json)

The stored complex rows reproduce all 18 reported errors. Fifteen focused runner and endpoint checks passed before fitting, including altered receipts and failed or unresolved controls. The shared scorer's 15 earlier checks are recorded in `89cd34762`. [Runner checks](../../../../experiments/compare_interface_topologies/test_run_known.py) · [Endpoint checks](../../../../experiments/compare_interface_topologies/test_known_checks.py) · [Scorer checks](../../../../experiments/compare_interface_topologies/test_comparison.py)
