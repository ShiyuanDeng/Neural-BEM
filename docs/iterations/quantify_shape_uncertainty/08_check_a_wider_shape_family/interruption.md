# Search dispatch stopped on 27 December 2026

The [first launch][manifest] at 20:42:32 UTC stopped on search draw 0.
Before scheduling each phase the launcher writes a durable marker.
The common search read its own marker as a prior result and triggered
the guard against a supplied search start. [Traceback][failure].

The guard ran before the first default search. No oracle state reached
a search and no search solve was made. The 11 local jobs already
dispatched completed 14 family fits. Their [hashes][hashes] cover the
clean inputs and the [interrupted search marker][marker] as well.

Keep the marker as a terminal outcome for both search arms. No repeat
of this draw. Continue only unfinished slots. The local primary comparison
still has 100 planned pairs. Include search draw 0 among all 100 with
no covering answer, and identify this software interruption separately.

The correction reads a previous result before writing the new marker.
The continuation checks the old manifest and all prior records. Only
the launcher may change. All settings, fit and scoring rules and the
primary comparison in the [plan](plan.md) stay fixed.

[manifest]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/manifest.json
[failure]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/failure-1798404165098518949.txt
[hashes]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/at_interruption.sha256
[marker]: ../../../../results/shape_uncertainty/2026-12-27_check_a_wider_shape_family/interrupted_default.json.gz
