# Earlier joint placement reduced failures, but tuned fixed was faster

1 January 2027 · Coordinator · [Plan](plan.md) · [Methods and activity index](guide.md)
· [All 320 cases and intervals](tables.md) · [Time and shape families](timing.md)
· [Seven failed joint draws](checks.md) · [Run state](../../../../results/joint_inversion/2027-01-01_early_new/state.json)

**Keep the tuned fixed design as the reference.** Choosing the fifth
pair before warm-up improved joint recovery on 160 unseen shapes with
two noise draws each. The full joint rule did not beat fixed under
the registered criteria. Frequency alone had the lowest observed loss
and fewest failures. Its lead over fixed remains uncertain.

| Method | Mean loss | Median / p90 loss | Failed / 320 | Mean material error | Mean online s | Calls |
|---|---:|---:|---:|---:|---:|---:|
| Tuned fixed | 5.20% | 2.37 / 10.46% | 9 | 1.41% | .373 | 5 |
| Independent combination | 7.99% | 2.66 / 19.16% | 26 | 5.97% | .413 | 9 |
| Delayed joint | 7.14% | 2.76 / 14.47% | 17 | 4.49% | .421 | 9 |
| Frequency alone | 4.70% | 2.42 / 9.95% | 6 | .68% | .385 | 10 |
| Early position and frequency | 5.08% | 2.43 / 10.47% | 7 | .94% | .397 | 10 |
| Early with frozen selection | 5.68% | 2.54 / 11.34% | 10 | 2.02% | .400 | 10 |
| Early joint | 5.30% | 2.52 / 11.19% | 7 | 1.33% | .403 | 10 |

Shape loss is one minus intersection over union, so lower is better.
Failure includes loss of 25% or more, relative permittivity error
above 20%, or no valid timely result. The 2,240 paths took 276.66 s
on 16 CPU workers, one thread each. Run 875ffcdd3 used the planned
settings and seed 20270201. No tuning or pooling with previous checks.

## Paired comparisons

* **Early versus delayed joint.** Mean loss fell by 1.84 percentage
  points, paired 95% interval 0.53 to 3.45. Early recovered 13 failures
  and added three. It saved 18.6 ms on average, 95% interval 7.9 to
  29.4 ms. This changes the position score as well as its timing.
* **Early joint versus tuned fixed.** Loss rose by 0.10 points,
  97.5% interval −0.83 to 1.04. Early recovered six cases and added
  four. It cost 29.5 ms more. The required 5% improvement was absent.
* **Early joint versus independently chosen components.** Loss fell
  by 2.69 points, 97.5% interval 0.84 to 5.02. Early recovered 23
  and added four. Both primary comparisons had four shapes with a new
  failure. The conservative upper bound of 5.63% exceeds two points.
* **Frequency alone versus tuned fixed.** Loss fell by 0.50 points,
  exploratory 95% interval −0.002 to 1.164. It cost 12.2 ms more.
  This is a promising simpler rule. There is no established win.
* **Feedback.** The early location uses measured residuals at the
  starting circle. Later boundary changes cannot alter that purchase.
  The interval against frozen selection also includes zero. We found
  no evidence for a useful two-way interaction.

## Why the seven cases failed

Indices below belong only to this block. Five missed the shape
threshold at their first checkpoint. None of the seven hit the clock.
Five were concave stars, one had fine lobes and one had a narrow notch.

| Shape and draw | Diagnosis from the saved trajectory |
|---|---|
| Star 1/1 | The last two polygons were invalid. The fallback at stage three still lost 33.4%, despite residual 1.13 per real value. |
| Star 65/0 | Shape loss reached 17.1% at stage three then rose to 30.2%. Material stayed close. |
| Lobes 87/1 | The first fit missed 57.9%. Material error ended at 129%. Later detail did not recover the outline. |
| Star 93/1 | The outline was poor from the first stage and deteriorated at stage three. Material error was only 3.7%. |
| Star 97/0 | Loss crossed 25% at stage three and stayed high. Final material error was below 1%. |
| Notch 110/1 | Initial loss was 50.5%. Stage three worsened it to 60.0% and final material error reached 87%. Largest loss against tuned fixed. |
| Star 149/1 | The late stages improved loss from 40.6% to 29.2% but material error remained 25.4%. |

Notch 106 draw 1 was the largest gain versus tuned fixed. Its loss
fell from 44.5% to 1.8%. Notch 50 draw 0 was typical at 1.7% final
loss. No single early residual can distinguish these paths reliably.

## Work inside stages

Early joint reused all 1,599 duplicate entry evaluations and all 960
order probes. All 1,600 choices entered fitting. The last pair differed
from nominal in all 320 cases. The frequency ladder changed in 175,
and 316 released detail earlier than the original five schedule.
There were no duplicate exposures. All arms bought five pairs and 25
complex readings. Ten calls for early versus five for fixed can matter
on hardware. Scanner costs are unknown.

Warm-up averaged 117 ms. Early joint spent 38 ms choosing and 364 ms
fitting including warm-up. Stage five took 96 ms when entered. Its
2,472 trials included 1,670 accepts, 122 tiny accepts and 14 trailing
rejects. The plateau stop fired 102 times. The last accept still gained
.00031 on average on comparable paths. Rejection alone is insufficient
evidence of redundancy. [26](../26_shorten_frequency_jumps/results.md)
measured the saving from the stop on identical data.

Five early joint paths reached the internal clock allowance. Four
ended with an invalid polygon. Earlier valid results were retained.
Every path returned within .9265184944 s. See [checks](checks.md)
for noise, forward refinement, work and exposure checks.

**Decision.** Retire delayed joint. Retain early joint as an experimental
alternative. The quickest reference remains five fixed crossed pairs
with earlier deterministic detail, reuse, cheaper warm-up and the
plateau stop. This finishes the requested comparison. No outstanding
runs, change to defaults, measured-data claim or test-set access.
