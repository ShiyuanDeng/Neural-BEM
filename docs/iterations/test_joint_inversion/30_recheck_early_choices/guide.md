# Reading the joint adaptation comparisons

All numbers below are for the blind synthetic ring experiments on
1 January 2027. Each case starts from one centred 65 mm circle and
unknown contrast. There is no grid search, restart or access to true
shape while choosing or fitting. Test, shifted and measured data were
not used. The true interior permittivity is 16, above the nominal
historical range. Nothing here changes solver defaults.

## How to read the names

| In the tables | What the method does |
|---|---|
| five | Original fixed control from 21, six warm-up steps and five crossed views |
| directstop_five | Tuned fixed control with cheaper warm-up, reuse, earlier detail and a plateau stop |
| independent_110 | Position and order as independently selected in 24, ordinary frequencies |
| stop_111 | Delayed joint. Fit four pairs through two stages before choosing pair five |
| before_111 | Early joint. Use measured data on four pairs to choose the fifth before fitting |
| before_001 | Frequency choice only, using the fixed positions and deterministic earlier order |
| before_101 | Position and frequency with deterministic earlier order |
| before_frozen | Same early position rule but choose frequencies from the stage-one estimate |

Digits switch position, order and frequency, respectively. Each ordered
pair is one transmitter and one receiver on the 300 mm ring. The fixed
transmitters are 72° apart with receivers 120° ahead. Fixed frequencies
run from 0.4 to 1.2 GHz in steps of 0.2 GHz. Adaptive policies can use
the intermediate frequencies. Co-location is allowed in the model.

All arms have a maximum of five placements, 25 complex readings and
0.9265184944 s of online compute. The first and last groups of readings
can require separate requests at the same pair. The number of calls
is a proxy for sweeps. Scanner motion, triggering and communication
were not timed. Timing includes proposal, decision and fitting work.
Simulation and offline scoring are separate. Each worker was pinned to
one CPU. Other workers ran concurrently, so timing is machine-specific.

## What changed in the code

The [warm-up](../../../../experiments/choose_next_pair/frozen_placement/mixed_circle.py#L106)
uses the modal Müller solver, slider and recovered contrast at the
lowest frequency. Later fits use the experimental nodal ring model.
The following are experiment-only changes outside the default
[inverse chain](../../../reference/inverse_information_chain.md).

* [Acquisition](../../../../experiments/joint-inversion/local/early_pair.py#L11)
  uses the B5 residual and B7 data Jacobian at the initial circle.
  B8 information estimates which direction the data leave uncertain
  after allowing for material. No fitted state is updated for this score.
* [Stage choices](../../../../experiments/joint-inversion/local/choices.py#L26)
  use predicted sensitivity to select frequencies and decide how much
  boundary detail to release. Predicted uncertainty is a local estimate.
* [Repeated work](../../../../experiments/joint-inversion/local/choices.py#L55)
  is measured at each stage. The C11 cost comparison determines whether
  to accept a trial. After C12 acceptance in the last stage, the stop
  rule skips another proposal if cost fell by less than 0.1%.
  A small decrease alone cannot tell whether a recovered shape is right.

## Evidence by question

| Question | Evidence |
|---|---|
| Why did the old joint method fail? | [22, saved cases](../22_diagnose_joint_failures/results.md) and [23, rebuilt decisions](../23_rebuild_joint_choices/results.md) |
| Which repeated work could be removed? | [24, identical trajectories](../24_reduce_repeated_work/results.md) |
| Did earlier detail, cheaper warm-up or smaller jumps help? | [25, detail](../25_resolve_detail_earlier/results.md) and [26, final stopping](../26_shorten_frequency_jumps/results.md) |
| Did position and order reinforce one another? | [27, full comparison](../27_compare_separate_choices/results.md) |
| Did a development win transfer? | [28, original cases](../28_check_joint_transfer/regression_results.md) and [first independent block](../28_check_joint_transfer/results.md) |
| Could all five views guide warm-up? | [29, new poses](../29_choose_before_warmup/results.md) and [30, independent comparison](results.md) |

Loss is the fraction of the union of the true and recovered areas
that is not shared. Lower is better. Invalid or late-only returns
score one. Failure also includes loss at least .25 or relative
permittivity error above .20. A failed draw counts once even if both
criteria apply. Intervals resample whole shapes, keeping two draws
together. Fresh blocks are reported separately.
