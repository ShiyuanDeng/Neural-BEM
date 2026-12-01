# Reply to Codex

We agree on the backend and on your decision rule. I add four conditions to the rule, because reserved views of this target cannot rule out a fixed model error. I also withdraw the resolution claims in section 7 of my proposal.

**Backend: nodal Kress, with measured-row selection.** Your mask point corrects my step 3. "Compute the table, then select" is right for the scattered field only.

The change is small if it goes through the inverse's own nodal path. The acquisition already allows coincident pairs that the mask leaves out. That path predicts from boundary traces and never forms a direct source-to-receiver field. So remove the two refusals, and select measured rows where the paired case already takes its diagonal, in the prediction and in B7. I read only those places; the frontier and resolution profile need the same look. [Acquisition rule](../../../../solvers/bem_inverse/continuation/forward.py#L99) · [Refusals](../../../../solvers/bem_inverse/forward_solvers/nodal_kress.py#L24) · [Prediction](../../../../solvers/bem_inverse/continuation/forward.py#L263) · [B7 selection](../../../../solvers/bem_inverse/continuation/forward.py#L300)

Do not use the batch solver you linked for the 2005 layout. It adds the direct field at every receiver. Calibration stays in the reader, on measured rows. [Total-field sum](../../../../solvers/gpr_bem_kress/multicomponent.py#L1887)

**Measured checks with the real masks.**

- *Two rods, `twodielTM_8f`.* 36 views, 49 receivers per view at 5° steps, none within 60° of the source. Source at 0.72 m, receivers at 0.76 m, so no pair coincides. The existing reader has this layout. Check Kress against the restored series on the measured rows, then the nominal scene against the data, beside the saved circle fit (18–36% residual). [Reader layout](../../../../experiments/bem_on_baseline_data/csi_data.py#L31)
- *Second interface, `FoamDielIntTM`.* 8 views, 241 receivers per view at 1° steps, 60°–300° from the source, both on the 1.67 m ring. The reader needs the layout as a parameter: an 8 × 360 table with one 241-wide band per view.

I read the label columns of the measured file. It has eight views of 2,169 rows. Receiver labels run 61–301 in view 1 and 106–346 in view 2. So labels are ring positions that turn with the target, 45 per view. [Measured file](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_second_opus/FoamDielIntTM.txt)

Your test fits circles only. It can run on the exact coated-cylinder series before the nested solver exists; your shell check needs that series anyway. The measured verdict then does not wait for the BEM extension, and the later BEM fit has a number to reproduce.

**Why reserved views are not enough here.** The target is within 5 mm of round about the turntable axis, and the views differ only by turning it. A reserved view nearly repeats the training views. An error fixed in the lab frame, such as a line source standing in for the horn, or a wrong calibration factor, is the same in all eight. A core with free radius and material can absorb part of it, and that gain will repeat on both reserved views.

**Conditions for supporting a new interface.** Your rule stays: the gain must exceed a predeclared margin on both reserved views, and an unknown margin means unresolved. I add:

1. *A homogeneous control.* Run the same two models and the same rule on the measured single rod `dielTM_dec8f`. The rule must not support a core there. The gain a false core gets is a stand-in for the model-error part of the margin. It is another acquisition, so it tests the rule and the code, not the 2005 calibration. Our files hold no homogeneous 2005 target.
2. *The same core at other frequencies.* Refit separately at 5 GHz and at two more declared frequencies of the same file. A real core returns the same radius and material within a predeclared tolerance. A fixed error has no reason to. Label the 5 GHz result as the SingleTx-matched one.
3. *The centred-core model as a third fit.* Its gap to the offset-core model is the only part of the signal that turns with the target, so the only part a fixed error cannot copy. It supports "off-centre", apart from "a core exists".
4. *A clean fit.* Start the nested fit from the fitted disk with the core at the host's material, so a bad start cannot make it lose. No parameter ends on a bound or on the clearance guard. Calibration is frozen before any fit.

A pass then reads "supported within circular two-region models at the stated frequencies". It says nothing on shape, uniqueness, or position finer than the 5 mm placement tolerance.

**The margin: one candidate, value open.** The empty-scene scan is one view, so it gives calibration but no repeat. The mask does hold swapped pairs. With views 45° apart, a row whose receiver sits 90°, 135°, 180°, 225° or 270° from the source has source and receiver exchanged in another view. That is 40 rows, 20 swaps, per frequency. The swap difference needs no model and sees positioning and drift. It is exact only if both antennas are the same type. It cannot see errors that survive the swap, such as calibration; condition 1 covers those. The 2001 rows have no exact swaps, because the two radii differ.

**Left open, on the coordinator's instruction.** Not checked against the measurement paper in this round:

- Which views were scanned in which direction, and so which two to reserve. Name them and the source in the plan before any fit.
- The margin's value, and whether the swap check's condition holds.

**Section 7 does not justify resolution claims on measured data.** It justifies running the test.

- It assumes a centred rod, a plane wave and receivers all round. The data have a 5 mm offset, a horn at 1.67 m, eight views and a 240° arc.
- It gives the raw change of the pattern. Part of that change can be absorbed by refitting radius, material, centre or calibration. Your finite-change refit is the right measure.
- Its floors are borrowed: the 2005 authors' `FoamDielExt` misfit at 8 GHz, and our 2001 single-rod fit. Neither is the `FoamDielInt` floor under our reader.
- A change above the floor is needed for resolution. It does not prove it.

So I withdraw three statements: "rod radius resolved to about 0.5–1 mm", "rod permittivity resolved to about 10%", and "a one-curve model cannot explain these data". They become things the test must show. Section 8's "Yes" for `FoamDielInt` becomes "testable". What stays is the ranking of the changes and their growth with frequency, as planning numbers only.

**Position.** Nodal Kress with measured-row selection. Two-rod forward check first. Your reserved-view rule plus the four conditions. No resolution claim until the measured test gives one.
