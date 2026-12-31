# Check the physical reference for the Fresnel rod

31 December 2026 · Activity 47 · investigator-policy

The user asked to “aim to reduce area error to not visible. say 5%.”
The coordinator assigned this independent check of [41][41] and [45][45].
Another investigator owns all fits. No solver or page changes, new fits,
parameter searches, link selection or tuning against a reference.

## Questions

- How precisely do the 2001 publication and acquisition records locate
  and size this single TM dielectric rod? Is there a better independent
  survey of this same target in this same measurement frame?
- Are signs, units, angles, origin, field conventions and the reference
  consistent from file to score? Is there a specific mistake or a limit
  on what comparison with the published target can show?
- How much missing plus excess area does translation alone cause?
  What translation gives 5%? What do the saved outlines establish under
  nominal, all-data and centroid-aligned scoring?

## Evidence and settings

Read the original article, the laboratory material and available data
descriptions. Check provenance of any proposed correction. Keep source
locations, page or section references and file identities. Distinguish
stated tolerances, rounding, estimates from the fields and unknowns.

Trace the actual 41 and 45 input and scoring code against those records
and saved data. Report a concrete calibration fault to the coordinator
immediately if found. Do not infer a fault from a fitted offset alone.

Use the completed six-link returns of 41 and 45, with the published disk
as the fixed primary reference. Score the *same* outlines at the saved
all-data estimate of position if traceable, then with their own area
centroids matched. Keep radius fixed throughout. No rotation, scaling,
best shift, or use of score to choose a fit. Record any unavailable case.

Use exact equal-disk overlap to isolate translation at the observed
offsets and solve for the 5% distance. Check radius sensitivity separately.
Compare post-run areas with the existing scores. Resolve differences
material to 5%, including any distinction between point means and centroids.

## Budget, checks and outputs

Zero inverse or forward runs. One source check and one geometry summary
from frozen records. A useful result gives the evidence for each reference,
a numerical tolerance and an explicit limit on every claim. A missing
survey or inconclusive check is a finding to record.

From the repository root, inspect the inputs and generate the summary with

```sh
rg -in 'fresnel|dieltm|centroid|area_error' experiments/choose_next_pair
python -m json.tool results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/results.json
python experiments/choose_next_pair/check_fresnel_rod_reference.py
```

Keep the calculations, input hashes and source notes under
`results/active_sensing/2026-12-31_check_fresnel_rod_reference/`.
Write [results](results.md) here with links to original sources, data,
checks, limitations and reproducible calculations. Do not change earlier
records or reopen withheld scoring.

[41]: ../41_recover_fresnel_rod/results.md
[45]: ../45_test_slider_release_on_measured_rod/results.md

## 03:13 UTC · Additional published position before geometry scoring

[Marklein et al.](https://doi.org/10.1088/0266-5611/17/6/304) §2.1
and Fig. 1(a) give a second description for the named file. The coordinator
confirmed “Keep the fixed nominal 30 and label both” and requested “28 mm
as an independent scoring-only check in 47 on saved, frozen fresh general-shape
45/46 endpoints if available, no refits.”

Add the 15 mm disk at (0,+28) mm alongside the three prespecified
comparisons. Include [46's fresh general outline](../46_recover_coarse_rod/plan.md)
if frozen, without opening any fields from 46. Distinguish published
positions for this file from independent measurement of the actual mount.
No data to the fitting agent. Do all calculations within 47, after freeze.

Check the two existing angle conventions using only blank-scene phase
differences near opposition. Compare file bodies with the IOP supplements
after removing ten headers. Use the gf5 Python environment from 45.
