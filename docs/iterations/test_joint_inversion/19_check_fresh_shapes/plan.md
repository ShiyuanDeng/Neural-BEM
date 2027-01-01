# Check the frozen methods on fresh shapes

1 January 2027 · Coordinator · Follow [18](../18_screen_new_shapes/plan.md)
without tuning on its results. User requested new geometries quickly.
Generate 32 independent validation shapes balanced over the four
families with make_shapes.py, split validation, new seed 20270119.
Pose seed 20270117, split 3. Two paired draws, same six methods as
17, same limits, hardware policy as 18. Primary question and thresholds
as 18. Report whether joint beats both fixed quadrants plus 45° and
that layout with separate frequency choice. Also compare simpler
layouts and staging. A result confined to development is insufficient.
This limited validation cannot certify rare failures or population
transfer. Keep test and shifted splits sealed.

Allow 1–2 minutes for 384 paths on 16 cores and 150 MB. Stop on
broken accounting, retain failures. Output under
results/joint_inversion/2027-01-01_fresh_validation. Generate once,
then run the driver. Append --resume only for interrupted work.

```sh
python experiments/joint-inversion/make_shapes.py --split validation --count 32 --seed 20270119 --out results/joint_inversion/2027-01-01_fresh_validation/contours
bash experiments/joint-inversion/local/cpu.sh fresh.py validation
```
