# Recheck the selected repair and every original failure

1 January 2027 · Coordinator · User “next fix those 20 cases”.
Freeze five from [20](../20_repair_crossed_fits/results.md) against
the concurrent adaptive control. Same limits, paired evaluation,
seeds and CPU assignment scheme as 20. Original 19 is regression only.
Count recovered and newly failed cases separately. Aim to rescue all
20 and retain all 44. Check transfer on 32 new validation shapes, seed
20270121 also for poses with split 3. Two draws each. Expect at least
half as many failures and lower mean loss than control. No tuning.
Allow 90 s and 90 MB for 256 paths. Preserve any failures. Output
under results/joint_inversion/2027-01-01_repair_{validation,new}.

```sh
bash experiments/joint-inversion/local/cpu.sh repair.py validation adaptive five
python experiments/joint-inversion/make_shapes.py --split validation --count 32 --seed 20270121 --out results/joint_inversion/2027-01-01_repair_new/contours
bash experiments/joint-inversion/local/cpu.sh repair.py new adaptive five
```
