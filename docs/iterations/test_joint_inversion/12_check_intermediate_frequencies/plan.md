# Check the four intermediate frequencies

1 January 2027 · investigator-placement · R00 extension · parent
[02](../02_check_local_solver/plan.md) and [03](../03_check_invalid_endpoint/results.md).
The local assignment asks for real frequency choices at five links.
Before using a nine-frequency menu, check only the four new frequencies.
Keep terminal settings unchanged. No fits or reserve objects.

Use 0.5, 0.7, 0.9 and 1.1 GHz on the same three registered cases and
four antenna pairs as 02. Apply the same field tolerances. Expect
modal cutoffs 64 and 96 and independent nodal 512 fields to agree
within .01 noise SD, including reciprocity. Confirm the private
fit model on the circle, comparing the four intermediate frequencies
against the full nine-frequency rows for both fields and derivatives.
Require agreement within 1e-9 absolute on those rows. Verify the
mixed five-frequency order and LU labels. Stop on any failed check.

One thread on CPU 6 as in 02. No policy comparison or noise draw.
Estimate under 25 s and 1 MB from 02. Preserve failures in
[output](../../../../results/joint_inversion/2027-01-01_check_intermediate_frequencies/).
Run once with `bash experiments/joint-inversion/local/cpu.sh menu.py`.
