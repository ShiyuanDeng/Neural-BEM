# The additional four frequencies passed the field checks

1 January 2027 · [Plan](plan.md) · [Checks and work](../../../../results/joint_inversion/2027-01-01_check_intermediate_frequencies/check.json)

**Keep the nine-frequency menu.** At 0.5, 0.7, 0.9 and 1.1 GHz
the largest modal change was 1.71 × 10⁻¹² noise SD or less.
The largest independent nodal difference was below 5.69 × 10⁻¹³
and reciprocity error below 3.31 × 10⁻¹³ noise SD.

Both selected frequency sets reproduced the expected field and
derivative rows exactly on the start circle. Work labels matched
and there was one factorization per frequency. Three smoke objects,
four test pairs, CPU 6, one thread, code `0ab68edf3`. Wall 20.07 s,
peak RSS 1,190,364 KiB. No fit or gain estimate.

Next cross adaptive position, release and frequency at five links.
Run `bash experiments/joint-inversion/local/cpu.sh followup.py --batch 13`
after freezing all arms.
