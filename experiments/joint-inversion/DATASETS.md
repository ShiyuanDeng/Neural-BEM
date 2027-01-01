# Data and transfer checks

Use one manifest per split with blinded case IDs. The truth evaluator can map a case back to its base shape, pose, contrast, noise and dataset. The policy sees only declared public settings and observations already acquired. Keep all transforms, rotations, noise draws and frequency subsets of one object in the same split.

## D0. Independent checks and historical scenes

Run the companion analytic circle test first. It uses a plane wave and far-field observations. It does not validate a near-field line-source implementation by itself. Use a matched analytic cylinder or an independently converged forward reference for the actual instrument. Reuse historical ring cases only for regression and timing. Keep previously examined stars and rods marked as seen.

## D1. Fresh simulated rings

The starter directories contain 8 smoke and 32 development geometries with checksums. They are truth contours, not measured signals. Follow SHAPES.md for geometry generation. Use the existing local simulator to synthesize the fields. Never generate test data with the exact discretization used to invert it.

1. Begin with the project's supported acquisition geometry, unknowns, frequency band and noise. Export them explicitly. A concrete starting example, when supported, uses a 65 mm nominal equivalent-area radius, background relative permittivity 4 and 0.4–1.2 GHz. For the main fresh comparison offer all policies the same nine frequencies spaced by 0.1 GHz. Keep locations continuous. If using a physical scanner with a bundled sweep, record how many values are exposed by each trigger and apply the same rule to all methods.
2. Start with one nominal scatterer-to-background permittivity ratio q from the historical range. Add q near 1.5, 2.5 and 4 as separate stress tests when supported by the physical prior. q = 4 in background 4 requires interior 16. If the original range ends at 15, label q = 4 as extrapolation. Inference must not know the true q. Vary size and position within common admissible bounds and rotate each base contour. Keep true clearance and reject invalid scenes before comparing any method. Log exclusions.
3. For smoke use a noiseless check and a single realistic noise level. For development use 2 independent draws at the main noise level. For confirmation precommit draws and test 40, 30 and 20 dB as separate conditions if meaningful. Use a fixed physical noise reference per experiment, such as the RMS field on a frozen calibration target. With circular complex Gaussian noise of RMS s, each component has standard deviation s/√2. Never normalize each candidate angle by its own peak. Report achieved SNR.
4. Use deterministic noise keyed by case, public acquisition coordinates, frequency and repeat index. The same request on the same case returns the same value across methods. Replaying a stored value gives no new information. Log identical initial measurements. A different selected location gets a draw from the same noise model. For correlated noise, generate one latent calibration or spatial field per case and evaluate it consistently across requests.
5. Use distinct truth and inversion meshes, and an independent forward discretization or solver on a subset. Check mesh convergence, especially at the notch and highest frequency. If the inverse representation is limited, project each exact outline onto the allowed family offline to measure its attainable error floor. An approximate projection gives a diagnostic reference, not a proven lower bound. Never initialize the inversion with it.

## D2. Transfer under controlled changes

Freeze the candidate and rivals before opening these cases. Generate held-out base shapes in separate `test` and `shift` directories with fresh recorded seeds. Use balanced families. Change one stressor at a time first. Then run one combination selected in advance. Do not automatically run the full Cartesian product.

| Shift | Paired comparison | What to learn |
|---|---|---|
| Geometry | New realizations of the four standard families, then rounded boxes withheld from development | Does the strategy depend on the shape distribution? |
| Electrical size | Target high-band ka near 2, 3.3, 5 and 8 where feasible | When do extra modes pay for themselves? Record actual ka, defining a as equivalent-area radius, and which physical parameter changed. |
| Contrast or noise | Low and high q, higher noise, including a weak-scattering control | Does gain survive uncertainty in material? |
| Instrument mismatch | Matched model, then a plausible gain/phase drift, placement error or shared Tx/Rx error with documented units | Does apparent co-location preference survive common errors? |
| Forward model | Refined truth solver or independently generated fields | How much does fitting the simulator affect the result? |

Preserve the public domain, scanner support and prior across competitors. When varying frequency to change ka, document simultaneous changes in wavelength, array aperture and noise behavior. A scene that cannot fit the ring is infeasible, never silently clipped. Keep the shift family unavailable to development. If the family is used for tuning, generate a different untouched shift experiment.

## D3. Institut Fresnel 2001

- [Published data index](https://iopscience.iop.org/article/10.1088/0266-5611/17/6/301/data) and [acquisition paper, sections 5–6 and Table 1](https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf). Resolve the actual data link from the index. Prefer existing unmodified local copies with known provenance.
- Select `dielTM_dec8f.exp`. Expect 36 source positions × 49 allowed receive positions × 8 frequencies = 14,112 complex records, 1–8 GHz. Tx and Rx radii are 720 and 760 mm. Preserve the recorded 60°–300° relative receiver mask. No co-located measurement is available.
- Read the 10-line header and verify seven columns. Source index uses 10° increments, receiver index 5°. Use the recorded indices. Convert GHz consistently and subtract incident from total field once. Check phase convention and geometry independently.
- Replay a common starting set plus different allowed measurement policies. Use the round rod for center, size, spurious boundary ripples, material bias and prediction on a fixed withheld tuple set. It cannot show that genuine high-order detail was recovered. This previously examined object is a diagnostic, not a new independent shape population.

## D4. University of Manitoba EIGOR

- [Laboratory index](https://home.cc.umanitoba.ca/~lovetrij/EMILab/mwt_data.html), [tomographic dataset 1](https://home.cc.umanitoba.ca/~lovetrij/EMILab/research/EIGOR/Tomographic_Dataset_1.zip) and [repository paper, Table 1 and Fig. 6](https://doi.org/10.1109/MAP.2011.6138442). Verify filenames, columns, units and record counts against what is downloaded. Record checksums, version, permitted uses and any missing records.
- Use the calibrated nylon cylinders for instrument checks before the E-shaped target. Look for `tomographic_nylon_4p0_inch_calibrated.txt` and `tomographic_nylon_1p5_inch_calibrated.txt`. Freeze all calibration choices before revealing the E data. Keep raw total-field S-parameters separate from the calibrated scattered field.
- Evaluate `tomographic_e_phantom_calibrated.txt`. Expect 24 × 23 off-diagonal tuples per frequency at 3–6 GHz with 0.5 GHz spacing, 3,864 complex records. Report published permittivity near 2.3 at 5 GHz as nominal. Quantify geometry and registration uncertainty if digitizing Fig. 6b. Check whether the representation can express the concavities. A single-valued polar radius may fail. If so, report the representation limit and evaluate prediction and identifiable features. Do not silently change the model only for the proposed arm.
- **Optional separate test.** [Radar dataset](https://home.cc.umanitoba.ca/~lovetrij/EMILab/research/EIGOR/RADAR_Dataset.zip) lists E-target and incident self-channel data. Inspect header, frequency range, reference planes, drift and calibration before fitting. Raw Sxx includes antenna response and direct returns. Never append it directly to the calibrated off-diagonal data. If the channels cannot be put on a common, validated scale, keep this a diagnostic of monostatic repeatability.

## Fixed replay rules

Hold out a common evaluation mask before selection, stratified over frequency and angle, for example 20% of supported tuples grouped with reciprocal or repeated equivalents. Fit and select using only the remaining support. No interpolation of hidden readings. Score normalized prediction error ‖d_pred − d_meas‖₂ / ‖d_meas‖₂ on exactly that same withheld set. Declare fixed per-frequency calibration from independent reference measurements and report its cost. Do not refit gain against the withheld values.

When reliable geometry is available, report shape, boundary and material errors with their reference tolerances. Otherwise use prediction error, known landmarks and repeatability. Report results per physical object. Varying the initial views or masks tests sensitivity on that object and does not increase the number of independent targets. Report unavailable data as pending. Simulated replicas must remain labeled synthetic.
