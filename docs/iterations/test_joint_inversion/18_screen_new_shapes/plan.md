# Screen the new development shapes

1 January 2027 · Coordinator · Apply [17](../17_test_supplied_contours/plan.md)
unchanged to the 32 starter dev shapes, eight per family, paired
draws 0 and 1. Manifest SHA-256
03adda2d590cd1c025b59a5c1b5796d7c986873f9974d7a605105ac330f5e8e1.
Seed 20270117 with split 2. Frozen before smoke. The user requested
fast fresh-geometry tests. Include all eight position, order and
frequency switches, frozen feedback, uniform fixed, adaptive positions,
quadrants plus 45° with and without frequency choice. The all-off
setting is uniform in stages. Expect the full rule to miss against
both uneven controls. Report interactions separately.

Use the same budgets, precision, noise, single start, checks and
failure rules as 17. Two-sided 95% intervals with 5,000 paired
resamples of whole shapes after averaging draws, seed 20261231.
Check 5% gain over both rivals, positive intervals and failure
increase upper bound at most two points. Retain uncertainty on rare
events. Compare families and keep failures. No selection by object.

832 paths at about 1.3 s each from activity 14, spread over 16
cores, allow 2–4 minutes and 300 MB. Record CPU per object and
keep both draws there. Reuse only clean forward values across draws.
Save under results/joint_inversion/2027-01-01_fresh_dev.
`bash experiments/joint-inversion/local/cpu.sh fresh.py dev`
Append --resume only after checking for stopped work.
