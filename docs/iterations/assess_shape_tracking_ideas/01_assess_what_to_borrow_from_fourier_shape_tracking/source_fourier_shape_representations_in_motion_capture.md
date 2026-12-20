<!-- Source document pasted by the user to the coordinator on 20 December 2026 ("Fourier shape
representations in motion capture", dated 19 December 2026), introduced as "now another potential
direction". Kept verbatim below this comment; the "[widget]" line marks a figure that did not come
through the paste. Its statements about our solver are not checked here. -->

Fourier shape representations in motion capture
19 Dec 2026 · @Shiyuan Deng
Verdict
Fourier shape coefficients have been used as the state of a frame-by-frame tracker, but only for single blob-like objects. Human motion capture does not use them.
A filter that carries the Fourier coefficients of a shape from one frame to the next has been built in three places: radar and lidar target tracking, video outlines of flames and a swimming fish, and moving boundaries in electrical impedance tomography. Bodies are captured as a skeleton with a skinned mesh instead, because one joint rotation changes every Fourier coefficient at once.
[widget]
The tinted box is the only group where the shape coefficients themselves are carried from frame to frame. The right-hand column stores motion over time in a Fourier or cosine basis and leaves the shape to a skeleton, a mesh or a point set.
The four closest matches to “predict the shape at each frame”
Work    Shape stored as    How the next frame is predicted    Speed reported
Liu & Ahuja 2004, video outlines    40 Fourier descriptors of the outline    A first-order autoregressive model fitted to the coefficient series. The prediction starts the contour tracker in the next frame    None
Baum & Hanebeck 2013, radar and lidar    11 to 15 Fourier coefficients of a radius function around a centre    Centre: constant velocity. Shape coefficients: random walk. Unscented Kalman filter    2, 60 and 525 ms per scan for 1, 100 and 1000 points in MATLAB, measured by Tesori et al. 2024
Kurz et al. 2020, two depth cameras    Spherical harmonic weights of a 3D radius function    Random walk, or rotation of the coefficients when the turn rate is known    None
Ijaz et al. 2008 and Khambampati et al. 2012, impedance tomography    Fourier coefficients of a moving internal boundary    Kalman filter (unscented, extended) on the coefficients. Abstracts only were read    Not read
What this means
• Smooth. A band-limited Fourier curve is closed and smooth at every frame for any coefficient values. Rotation, scaling and translation each act on the coefficients as a simple multiplication, so rigid motion is predicted exactly.
• Fast. A test run for this report took 0.55 ms per frame for 42 coefficients and 100 boundary points, in NumPy on a 4-core cloud CPU. This is the favourable case where each measured point is already matched to a curve parameter.
• Where it stops working. Articulated limbs, thin parts, shapes that touch or split, and outlines seen from one side only. The competing choices there are skeletons, B-splines, level sets and learned bases.
• Open ground. No source found uses a Cartesian Fourier curve (one that need not be star-shaped) as the filter state, and none tracks a deforming boundary this way in inverse scattering. The impedance tomography papers are the nearest precedent.
Scope and terms
The report covers any method that stores a moving shape as coefficients of a harmonic basis and carries those coefficients across frames. Human motion capture is treated as one case of this, and the wider case is tracking any deforming object.
Fourier shape representation. The shape at one instant is a short list of coefficients of sine and cosine functions (or their versions on a sphere or a mesh). Four variants appear in the literature.
Variant    What is expanded    Numbers stored    Built-in restriction
Cartesian Fourier curve (complex or elliptic form)    x and y of a closed 2D curve, as functions of a curve parameter    2(2K+1) for band limit K    The parameter along the curve is not unique
Radial Fourier series    Distance from a centre, as a function of angle    2K+1, plus the centre    Star-shaped objects only: each ray from the centre must cross the outline once
Spherical harmonics    Distance from a centre, or x, y, z, as functions on a sphere    (L+1)² per function for degree L    Closed surface without holes
Mesh Laplacian eigenvectors    Vertex positions of a fixed mesh    1024 to 4096 in the human-body papers read    Fixed mesh connectivity
Fourier in space and Fourier in time. These are different things and are kept apart throughout. Fourier in space means the shape is the coefficients. Fourier in time means the path of a joint or a point over many frames is the coefficients, and the shape itself is a skeleton, a mesh or a point set.
Motion capture. In the narrow sense this is recording a human body with markers or cameras and solving for a skeleton and a body mesh. In the wide sense used here it is recovering a moving, deforming shape frame by frame from measurements.
How claims are tagged. “Read” means the paper text was opened and the claim was seen there. “Abstract only” means only the abstract or index record was opened. “Derived” means worked out in this report, with the steps shown. “Measured here” means a number from a test run made for this report.
How a Fourier shape filter works
Goal. Show that a band-limited Fourier curve can be advanced one frame by a linear prediction and corrected by a linear update, and count the cost of one frame.
Stages and how they connect.
1.  Representation: the curve is a short vector of coefficients. This vector becomes the state of the filter.
2.  Lemma 1, the similarity rule: rigid motion multiplies each coefficient by a known factor. This gives the prediction step.
3.  Lemma 2, the speed bound: the band limit caps how sharply the outline can turn. This gives smoothness at every frame.
4.  The filter: stages 1 and 2 are put into a standard Kalman predict and update step.
5.  Cost per frame, from the sizes in stage 4.
6.  Two limits written in the same notation: a rotating limb, and the freedom in the curve parameter.
Symbols
Symbol    Meaning
t    Curve parameter, from 0 to 2π
z(t)    Boundary point x(t) + i y(t), written as one complex number
K    Band limit: the highest harmonic kept
k    Harmonic index, an integer from −K to K
cₖ    Complex Fourier coefficient of harmonic k
n    Frame index
Δ    Time between two frames
s, θ, w    Scale factor, rotation angle, translation (complex number)
τ    Shift of the starting point along the curve
c[n]    All coefficients at frame n, stacked into d = 2(2K+1) real numbers
F, u, Q    Prediction matrix, known shift, covariance of the prediction noise
m    Number of measured boundary points in one frame
tⱼ    Curve parameter assigned to measured point j
H, R    Measurement matrix, covariance of the measurement noise
P    Covariance of the current estimate of c[n]
G    Kalman gain
Stage 1. Representation
The curve is a sum of 2K+1 rotating terms. This is equation (1), the band-limited curve.
z(t) = \sum_{k=-K}^{K} c_k \, e^{ikt} \qquad (1)
Each coefficient is found from the curve by the standard Fourier integral (by definition).
c_k = \frac{1}{2\pi} \int_0^{2\pi} z(t) \, e^{-ikt} \, dt
Intuition: harmonic 0 is the centre, harmonics +1 and −1 together draw an ellipse, and each higher harmonic adds finer bumps.
Check with numbers. Take K = 1 with c₁ = 1.5, c₋₁ = 0.5 and c₀ = 0. Substituting in the band-limited curve (1):
z(t) = 1.5(\cos t + i \sin t) + 0.5(\cos t - i \sin t) = 2\cos t + i \sin t
This is an ellipse with half-axes 2 and 1. This ellipse is reused in the checks below.
Stage 2. Lemma 1, the similarity rule
Claim: scaling, rotating, shifting and re-starting the curve multiplies each coefficient by a factor that depends only on its own index k.
The moved curve is the old curve started at t + τ, scaled by s, rotated by θ, then shifted by w.
z'(t) = s \, e^{i\theta} \, z(t+\tau) + w
Substitute t + τ into the band-limited curve (1):
z(t+\tau) = \sum_{k=-K}^{K} c_k \, e^{ik\tau} \, e^{ikt}
Multiply every term by s and by the rotation factor. The constant w has no t in it, so it belongs to harmonic 0 only:
z'(t) = \sum_{k=-K}^{K} \left( s \, e^{i\theta} e^{ik\tau} c_k \right) e^{ikt} + w
Read off the new coefficients. This is equation (2), the similarity rule.
c'_k = s \, e^{i\theta} \, e^{ik\tau} \, c_k + w \, \delta_{k0} \qquad (2)
Here δₖ₀ equals 1 when k = 0 and 0 otherwise. The start-shift part agrees with the statement in Zahn & Roskies 1972 that a start shift changes each phase in proportion to its index (read).
Intuition: rigid motion never mixes harmonics. Each coefficient is turned and stretched on its own, so predicting rigid motion costs one multiplication per coefficient.
Check with numbers. Rotate the ellipse by θ = 10°, with s = 1, τ = 0, w = 0. The similarity rule (2) turns c₁ = 1.5 into 1.477 + 0.260i and c₋₁ = 0.5 into 0.492 + 0.087i. The point at t = π/2 was (0, 1). Rotating it directly by 10° gives (−0.174, 0.985), and summing the new coefficients at t = π/2 gives the same point.
Stage 3. Lemma 2, the speed bound
Taken as given: the Bernstein inequality, from the Encyclopedia of Mathematics. For a real sum T(t) of sines and cosines up to harmonic K, the largest slope is at most K times the largest value.
\max_t |T'(t)| \le K \, \max_t |T(t)|
Apply it to x(t) and y(t) with their mean removed. Write M_x for the largest distance of x from its mean, and M_y likewise for y. Combining the two components gives equation (3), the speed bound.
|z'(t)| \le K \sqrt{M_x^2 + M_y^2} \qquad (3)
Intuition: with few harmonics the outline cannot wiggle quickly. Measurement noise cannot produce a jagged outline, because a jagged outline is not in the set of curves the coefficients can draw.
Check with numbers. For the ellipse, K = 1, M_x = 2 and M_y = 1, so the speed bound (3) gives 2.236. The true largest speed of that ellipse is 2.0, which is below the bound.
Stage 4. The filter
The state is the coefficient vector. The prediction is a linear map plus noise. This is equation (4), the prediction model.
c[n+1] = F \, c[n] + u + q[n], \qquad q[n] \sim \mathcal{N}(0, Q) \qquad (4)
The matrix F is where the knowledge about motion goes. Four choices have been published.
Choice of F    Meaning    Used by
Identity    Shape stays the same, plus noise (random walk)    Baum & Hanebeck 2013 (read)
Rotation factors    The similarity rule (2) with the rotation per frame; in 3D, rotation of spherical harmonic weights    Kurz et al. 2020 (read)
Fitted autoregression    Each new coefficient vector is a fitted linear function of the previous one    Liu & Ahuja 2004 (read)
Decay per harmonic    Harmonic k shrinks by exp(−Δ / Tₖ) each frame, with relaxation time Tₖ from membrane physics    Faizi et al. 2020 (read; the discrete form is derived here)
Each measured boundary point is the curve evaluated at its parameter, plus noise vⱼ. Substituting t = tⱼ in the band-limited curve (1) gives equation (5), the measurement model.
z_j = \sum_{k=-K}^{K} c_k \, e^{ik t_j} + v_j \quad\Longrightarrow\quad y[n] = H \, c[n] + v[n], \quad H_{jk} = e^{ik t_j} \qquad (5)
The measurement is linear in the coefficients once each point has its parameter tⱼ. Finding tⱼ is the hard part in practice and is discussed under limits.
Taken as given: the Kalman filter equations for a linear model with Gaussian noise, in the form used for contour tracking by Terzopoulos & Szeliski 1992. This is equation (6), the Kalman step. A minus sign marks a value predicted before the new frame is used.
\hat c^- = F \hat c + u, \qquad P^- = F P F^{\top} + Q
G = P^- H^{\top} \left( H P^- H^{\top} + R \right)^{-1}
\hat c = \hat c^- + G \left( y - H \hat c^- \right), \qquad P = (I - G H) P^- \qquad (6)
Intuition: the prediction says where each coefficient should be now. The gain G says how far to move toward the new points, by comparing the uncertainty of the prediction with the noise of the measurement.
Check with numbers. Take one real coefficient with estimate 1.50 and P = 0.04, random-walk noise Q = 0.01, and a direct measurement 1.62 with R = 0.05. The Kalman step (6) gives predicted P = 0.05, gain G = 0.05 / (0.05 + 0.05) = 0.5, new estimate 1.50 + 0.5 × 0.12 = 1.56, and new P = 0.025.
Stage 5. Cost of one frame
The state has d = 2(2K+1) real numbers and a frame gives 2m real measurements. Processing the measurements one at a time costs about 2d² multiply-adds each (derived: one matrix-vector product and one rank-one update of P). This is equation (7), the cost per frame.
\text{multiply-adds per frame} \approx 4 \, m \, d^2 \qquad (7)
Check with numbers. For K = 10, d = 42. With m = 100 points the cost per frame (7) is 4 × 100 × 42² = 705,600 multiply-adds, well under a millisecond on a current CPU.
Measured here. A test filter with K = 10 and m = 100 tracked a shape that rotated 3° per frame, drifted, and changed one lobe by 1% per cycle. It took a median 0.55 ms per frame in NumPy on a 4-core cloud CPU. The one-step prediction was off by 0.007 length units against a measurement noise of 0.020. The points came with their parameters tⱼ already known, which is the favourable case.
Stage 6. Two limits in the same notation
A rotating limb. Let a limb occupy the parameter interval I, of length L centred at t₀, and rotate by θ about a joint at the complex point J. Only points on the limb move. This is equation (8), the limb change.
z'(t) - z(t) = \mathbf{1}_I(t) \, \left( e^{i\theta} - 1 \right) \left( z(t) - J \right) \qquad (8)
Here 1_I(t) equals 1 on the limb and 0 elsewhere. Its Fourier coefficients follow from the Fourier integral over I (by definition, for k not 0):
\frac{1}{2\pi} \int_I e^{-ikt} \, dt = e^{-ik t_0} \, \frac{\sin(kL/2)}{\pi k}
Taken as given: a product of two functions of t has coefficients equal to the convolution of their coefficients (convolution theorem for Fourier series). So the limb change (8) spreads over every harmonic, with weights that shrink only like 1/k.
Intuition: a limb is a local event, and sines and cosines are not local. One joint angle moves every coefficient, and the motion is not linear in that angle. In a skeleton model the same motion is one number.
Check with numbers. For a limb that is 10% of the outline, L = 0.2π. The weights at k = 1, 5, 15, 25 are 0.098, 0.064, 0.021, 0.013. A band limit of K = 10 drops everything above 10, so the truncated curve cannot follow the limb sharply.
Freedom in the curve parameter. Sliding points along the curve changes the coefficients but not the shape. For a small slide by α(t), each point moves along the tangent. This is equation (9), the tangential freedom.
\delta z(t) = \alpha(t) \, z'(t) \qquad (9)
A measurement that sees only the shape cannot tell how much of this slide happened. Unless the parameter is pinned down, coefficients from two frames cannot be compared, and a filter on them drifts. The published fixes are listed under limits.
Where it has been used
Spatial Fourier coefficients are carried between frames in target tracking, in one line of video work and in impedance tomography. Everywhere else they are computed per frame and then analysed, or the Fourier basis is applied to time instead of shape.
Radar, lidar and depth-camera target tracking
This field calls the problem extended object tracking: a sensor returns several points per object per scan, and the filter estimates position, motion and outline together.
Paper    State of the filter    Prediction for the shape    Filter and numbers
Baum & Hanebeck 2013    Centre, velocity, Fourier coefficients of the radius function    Random walk    Unscented Kalman filter. 11 shape numbers for the moving target, 15 coefficients for the static one. No run time given
Granström, Baum & Reuter 2017, overview    Shape, location, kinematics    Standard Kalman prediction    States that “coefficients with larger indices represent finer details”
Steinbring et al. 2015    Pose, speed, turn rate, shape; 20 numbers    Not extracted    10 to 30 ms per update with a progressive Gaussian filter, about 100 ms with 50,000 particles
Kurz et al. 2020    3D position and spherical harmonic weights up to degree 6 to 15    Random walk, or rotated coefficients    Two depth cameras at 30 Hz each. Notes that a change in orientation “can be misconstrued as a change in shape and vice versa”
Baur et al. 2023    Position, heading, velocity, turn rate, height, Fourier-Chebyshev shape series    Coordinated turn for motion    Lidar on a research vessel. Spherical-coordinate models did poorly on the real data
Mao & Yang 2025    Centre and velocity; shape as double Fourier series, 17 numbers    Shape assumed rigid    Simulation only. Overlap score 0.96 for an ellipsoid, 0.95 for a cube
Tesori, Battistelli & Chisci 2024    Uses the Fourier model with 11 coefficients as a baseline    Random walk    2, 8, 60, 525 ms per scan at 1, 10, 100, 1000 points, MATLAB on a laptop
The shape coefficients are almost always given a random walk, so the filter smooths the outline but does not forecast how it will deform. Targets are rigid or nearly rigid: cars, boats, aircraft, household objects. Later work in this field moves to Gaussian processes, B-splines and superellipses, and gives the star-shape restriction and the parameter count as reasons (Tesori et al. 2024, Han et al. 2025).
Video and image outlines
Paper    What is stored    What happens between frames    Result
Staib & Duncan 1992    Elliptic Fourier coefficients of an organ boundary    For heart image sequences, “the solution is used as the initial boundary for the next frame”. No motion model    Qualitative, four frames
Liu & Ahuja 2004    40 Fourier descriptors of a region outline    First-order autoregressive model on the coefficient series, used to predict the starting contour for tracking a fish    Fire detection 0.996 to 0.999 when the dynamics are added. Prediction shown only in a figure
Mowbray & Nixon 2004    One Fourier transform over boundary position and over frames    None: one descriptor for a whole walking cycle    Gait recognition 84.5% to 86.2%, 115 people
Chen, Fu & Huang 2003    22 Fourier harmonics of the hand outline per frame    A hidden Markov model classifies the sequence    90.5% on 20 gestures, 93.5% with motion features
Isard & Blake 1998    Not Fourier: B-spline shape vector    Learned second-order autoregression, particle filter    50 Hz in 1998
Cremers 2006    Not Fourier: 6 principal components of a level-set function    Second-order autoregression    Tracks a walking silhouette through heavy noise
Riaz et al. 2020, FourierNet    Fourier coefficients of ray lengths, predicted by a network    None: single images    30.6 mAP on COCO, against 32.9 for rays and 37.1 for masks
Zhu et al. 2021, FCENet    Cartesian Fourier curve with K = 5, 22 numbers    None: single images    F-measure 85.5 on curved text, against 81.6 (polar) and 81.4 (Bézier)
Benedetto et al. 2026    9 elliptic harmonics, 36 numbers per frame    A diffusion model generates whole coefficient sequences    Generation of cell videos, 0.09 s per video. Not tracking
Liu & Ahuja is the direct precedent for the idea in video: a linear model on Fourier descriptors predicts the next outline. Their stated limit is that the model “is a linear dynamical system” and does not predict a sudden change such as a fin being hidden. The mainstream of contour tracking used the same predict-and-correct recipe on B-spline or level-set coordinates.
3D surfaces, medicine, cells and membranes
Paper    What is stored    What happens between frames
Brechbühler 1995    Spherical harmonics of x, y, z for a closed surface    None: static description
Matheny & Goldgof 1995 (abstract only)    Harmonics in space and time for the left ventricle    Fitted to the whole heartbeat
Huang et al. 2005    Spherical harmonics per heart frame    Each frame is rotated in coefficient space to match the one before. No forecast
Medyukhina et al. 2020    Spherical harmonics of migrating T cells    Power per degree is stacked over time and classified. The centre fell outside the cell in 7% to 28% of cells
Tweedy et al. 2013    Fourier spectrum of 2D cell outlines    Three shape components hold 90% of the variation; paths in that space are analysed
Yock et al. 2014    Spherical harmonics of tumours up to degree 9    Linear forecast during treatment. No better than raw radial distances
Veerapaneni et al. 2011    Spherical harmonics of vesicle membranes    The fluid equations advance the coefficients, with re-parameterisation every step
Faizi et al. 2020    Fourier modes of a fluctuating vesicle outline    Each mode relaxes on its own with its own time constant
Deng et al. 2021    Not Fourier: elastic shape coordinates of amoeba outlines    Vector autoregression that forecasts future shapes
Medicine and biology fit harmonics frame by frame and then describe the series. Physics is the one area where the equations of motion are written and solved directly on the harmonic coefficients.
Human motion capture and human meshes
Paper    What it does    Fourier in space?
Loper et al. 2015, SMPL    Skinned mesh with identity and pose blend shapes    No
Osman et al. 2020, STAR    Replaces SMPL’s global corrections with local ones because the global ones capture “spurious long-range correlations”    No
Mahmood et al. 2019, AMASS    Fits SMPL to optical markers with 16 shape and 8 dynamics components    No
Feng et al. 2022, Fourier occupancy field    Inside/outside along each camera ray as a Fourier series, 31 coefficients per pixel, 30 frames per second    Yes, along depth. Each frame is independent
Lee et al. 2023, FourierHandFlow (abstract only)    Hand occupancy field with query flows as Fourier series “to guarantee smooth and continuous temporal shape dynamics”; articulation by skinning    No, Fourier in time
Xue & Seo 2024    Vertex positions of the SMPL mesh in the 1024 lowest mesh-Laplacian eigenvectors, error 0.75 mm; a diffusion model generates motion    Yes, on a fixed mesh. Generation, not capture
No capture pipeline that was found solves for spatial Fourier coefficients of a body, hand or face. The two spatial uses that exist either have no link between frames or need about a thousand coefficients.
Fourier in time
Paper    What is expanded over time    What is predicted
Unuma et al. 1995    Each joint angle over a walking cycle    Blends between gaits
Akhter et al. 2012 (abstract only)    Point paths in a cosine basis, combined with a shape basis    Gap filling and denoising of motion capture
Mao et al. 2019    Each joint path as cosine-transform coefficients    Future coefficients. Error 12.1 mm at 80 ms and 61.3 mm at 400 ms on Human3.6M
Guo et al. 2022    Same, with a small network    9.6 mm at 80 ms. Removing the cosine transform costs about 1 mm at 1 s
Li et al. 2024, Fourier latent dynamics    Latent frequency, amplitude and phase    Future motion by advancing the phase each step
Wang et al. 2021    Path of each scene point as cosine coefficients    New views of a moving scene
Katsumata et al. 2024    Position of each Gaussian as a short Fourier series in time    Rendering at 118 to 188 frames per second
This is where harmonic bases are standard in motion work. The methods fit or forecast a window of frames at once, so most are smoothers, not per-frame filters.
Time-varying inverse problems
Paper    Unknown    Method
Ijaz et al. 2008 (abstract only)    Truncated Fourier coefficients of a moving phase boundary, from electrode voltages    Unscented Kalman filter, compared with the extended one
Khambampati et al. 2012 (abstract only)    Fourier coefficients of an elliptic cavity boundary, with a boundary element forward solver    Extended Kalman filter on the time-varying coefficients
Lee, Lim & Kang 2024    Position and orientation of a moving scatterer from far-field data; shape is a Fourier-perturbed ellipse that stays fixed    Optimisation per time step, not a filter. No deformation
Impedance tomography already treats Fourier boundary coefficients as a filter state with a boundary element forward model. In inverse scattering the one tracking paper found moves a fixed shape rigidly.
Smooth and fast prediction: what holds and what is missing
For one compact object the answer is yes on both counts. The outline is smooth at every frame by construction, one frame costs a few small matrix products, and reported run times are milliseconds. The weak part in the literature is the model of how the shape deforms.
A per-frame algorithm assembled from the published pieces
1.  Pin down the curve parameter. Resample the outline to equal spacing with a fixed rule for the starting point, as Zhu et al. 2021 do with 400 points, or use the angle from a centre.
2.  Predict. Apply the similarity rule (2) for the rigid part. Apply a factor per harmonic for the deformation: identity, a fitted autoregression, or a decay.
3.  Match each measured point to a curve parameter. Radar trackers use the bearing from the predicted centre; a video tracker can use the nearest point on the predicted outline.
4.  Update with the Kalman step (6).
5.  Re-pin the parameter if the points have drifted along the curve.
Steps 2 and 4 are linear. Steps 1, 3 and 5 are where published methods differ and where most of their run time goes.
Smoothness
In space, the speed bound (3) holds for every coefficient vector the filter can produce, so no extra smoothing term is needed. In time, smoothness is set by the prediction noise Q in the prediction model (4): a small Q makes the outline change slowly from frame to frame.
Physics gives a rule for choosing Q per harmonic. For a fluctuating membrane each mode relaxes on its own, and high modes relax faster (Faizi et al. 2020, read). Sampling that model every Δ seconds gives one decay factor per harmonic (derived). This is equation (10), the decay per harmonic.
c_k[n+1] = a_k \, c_k[n] + q_k[n], \qquad a_k = e^{-\Delta / T_k} \qquad (10)
Intuition: fine detail forgets its past quickly and coarse shape persists, so the filter should trust its prediction most for the low harmonics.
Check with numbers. With Δ = 0.04 s, a slow mode with Tₖ = 1 s has aₖ = 0.961 and keeps 96% of its value per frame. A fast mode with Tₖ = 0.02 s has aₖ = 0.135 and is nearly re-drawn from the measurements every frame.
Speed
Method    Shape numbers    Time per frame    Setting    Source
Fourier radius model, sigma-point filter    11    2 ms at 1 point, 60 ms at 100, 525 ms at 1000    MATLAB, laptop    Tesori et al. 2024, read
Fourier radius model, progressive Gaussian filter    15, in a state of 20    10 to 30 ms    15 points per step    Steinbring et al. 2015, read
Cartesian Fourier curve, linear Kalman filter    42    0.55 ms at 100 points    NumPy, 4-core cloud CPU, points already matched    Measured here
B-spline heart surface, for comparison    Not Fourier    30 ms    Ultrasound volumes    Barbosa et al. 2017, read
Fourier occupancy field for bodies, for comparison    31 per pixel    33 ms (30 frames per second)    One RTX 3090, no link between frames    Feng et al. 2022, read
No paper that was read reports a compiled Fourier shape filter. The gap between the measured 0.55 ms and the published 60 ms is the matching step and the sigma-point evaluations, which the test here did not need.
The missing piece: a model of deformation
• A random walk only smooths. It is the default in target tracking.
• A fitted first-order autoregression on Fourier descriptors was tried once in video (Liu & Ahuja 2004) and was not evaluated with numbers.
• A time-correlated Gaussian process on the outline was proposed for target tracking, and a re-run by Kumru & Özkan 2020 found that the claimed gain “does not exist”.
• Learned predictors on harmonic coefficients do work when the harmonics are over time: Mao et al. 2019 forecast cosine-transform coefficients of joint paths. Nothing equivalent was found for spatial shape coefficients.
Why human motion capture does not use it
A body is a set of rigid parts joined at joints, and every Fourier-type basis function covers the whole shape. That mismatch is the main reason, and the field’s own papers describe its effects.
Limit    What goes wrong    Evidence
Every basis function covers the whole shape    One joint rotation changes all coefficients, by the limb change (8). The motion is one number for a skeleton and is not linear for the coefficients    Derived. Osman et al. 2020: global corrections capture “spurious long-range correlations”. Neumann et al. 2013: global components “have global support on the whole mesh and are therefore unintuitive”
Many coefficients for fine parts    A body mesh needs about 1024 spectral coefficients for 0.75 mm error. Marker fitting with SMPL uses 16 shape and 8 dynamics components plus joint angles    Xue & Seo 2024; Mahmood et al. 2019
Star-shape restriction of radius models    An arm held away from the torso makes a ray cross the outline twice. The centre can fall outside the object    Xie et al. 2020 list both as unsolved cases; Medyukhina et al. 2020 saw the centre outside 7% to 28% of cells
Fixed topology    A hand touching the hip changes the outline from one loop to two. A closed parametric curve or surface cannot follow that    Brechbühler 1995 restricts the method to simply connected objects
Freedom in the curve parameter    By the tangential freedom (9), coefficients drift without the shape changing    Derived. Staib & Duncan 1992 note that after truncation the equal-spacing relation “no longer holds”. Veerapaneni et al. 2011 re-parameterise at every step
Corners and thin parts    Coefficients of a shape with corners shrink only like 1/k², so sharp features need many harmonics    Feng et al. 2024: the Fourier occupancy field “fails to reconstruct objects that are too thin”. Riaz et al. 2020 saw “undesired oscillations” with a Cartesian Fourier output
A fixed basis loses to a learned one at equal size    A basis learned from data fits outlines better than fixed polar or Chebyshev bases    Park et al. 2022. Fourier was not in that comparison
The objects where Fourier shapes do well are the opposite of a body: one compact blob with smooth, small deformation. For cell nuclei, 9 harmonics hold 99.99% of the outline’s power (Benedetto et al. 2026).
No paper was found that states in one sentence why Fourier bases are not used for bodies. The case above is put together from the statements in the table and the limb change (8).
Open ground
Six things were looked for and not found. Each absence rests on a few web searches, so it is a lead and not a proof.
Not found    Nearest existing work    Searches behind the claim
A Cartesian Fourier curve, not restricted to star shapes, as the state of a tracking filter    Radius models in target tracking; the Cartesian curve of Zhu et al. 2021 for single images    2
A deformation model for spatial shape coefficients beyond random walk and first-order autoregression    Liu & Ahuja 2004; the decay per harmonic (10) from membrane physics    3
A video tracker that carries Fourier contour coefficients between frames with learned dynamics    Single-image Fourier heads; sequence generation by Benedetto et al. 2026; dense-point tracking by Jang et al. 2023    5
Koopman, dynamic mode decomposition or neural differential equation models on Fourier shape coefficients    None    2
A deforming boundary in inverse scattering estimated as a filter state    Impedance tomography (Ijaz et al. 2008); rigid motion of a fixed shape (Lee, Lim & Kang 2024)    2
A link between frames for the Fourier occupancy field of bodies    Feng et al. 2022 and its 2024 follow-up, both per frame    1
Link to boundary inverse scattering with a Fourier curve
A solver that already recovers a band-limited Cartesian Fourier boundary by damped Gauss-Newton steps has most of the filter in place. The sensitivity of the data to the coefficients plays the role of H in the measurement model (5), linearised at the current shape. Storing the curve with equal spacing along its length pins the parameter, which is step 1 of the algorithm above.
The damped step and the Kalman update are the same formula under one condition. Taken as given: the Kalman gain can be rewritten with the matrix inversion lemma (standard result).
Write σ² for the measurement noise variance and λ for the damping. Set R = σ² I and P⁻ = (σ² / λ) I in the Kalman step (6). The result is equation (11), the damped step as a Kalman update (derived).
\hat c - \hat c^- = \left( H^{\top} H + \lambda I \right)^{-1} H^{\top} \left( y - H \hat c^- \right) \qquad (11)
Intuition: damping is a statement of how much the starting shape is trusted. A filter replaces the single number λ with one trust level per coefficient, taken from how well the previous frames predicted it.
Check with numbers. In the scalar check of the Kalman step, H = 1, σ² = 0.05 and P⁻ = 0.05, so λ = 1. Equation (11) gives a step of 0.12 / (1 + 1) = 0.06, and the estimate moves from 1.50 to 1.56, the same as before.
This suggests one concrete experiment, not yet run: a sequence of scans of a moving or slowly deforming object, with each frame’s inversion started from the predicted coefficients and damped by the predicted uncertainty, compared against a cold start on iterations and boundary error.
Remarks
How far the evidence can be trusted
• Papers were read through an automated page reader that returns a summary and short quotes. The 12 sources behind the first page and the main numbers were read a second time for this report and agreed with the first reading. Four more sources were found and read in that second pass. The reference list marks which ones.
• “Not found” claims rest on two to five web searches each. An older paper outside what search engines surface could exist. The second reading found one such paper, Liu & Ahuja 2004, that the first pass had missed.
• The statement that B-splines replaced Fourier curves in contour tracking because of local support is an inference. Blake & Isard give efficiency reasons for B-splines, and no sentence comparing the two was found.
• For the two impedance tomography papers only abstracts were read. That the Fourier coefficients are the filter state is stated in the 2012 abstract and implied in the 2008 one. The 2008 author names come from an index record.
• The Fourier occupancy field error table has no units on the page, so those errors are not quoted here.
• The 0.55 ms timing is one small test with matched points and a linear measurement. It shows the linear algebra is cheap and says nothing about the matching step.
Caveats on the mathematics
• The band limit does not stop a Cartesian Fourier curve from crossing itself or forming a cusp. The speed bound (3) limits how fast the curve moves in t and does not bound curvature.
• For a radius model, moving the centre and changing the first harmonic have nearly the same effect on a near-circular shape (derived: a shift by (a, b) changes the radius by about a cos φ + b sin φ). This is why target trackers keep the centre as a separate state.
• The limb change (8) assumes the outline stays one curve while the limb turns. A real silhouette near a joint also folds or overlaps, which makes the change in the coefficients larger, not smaller.
• The statement that about half of the 4K+2 numbers of a Cartesian curve describe point placement and not shape is a count of freedoms, not a theorem.
Side connections
• In 3D, rotation acts on spherical harmonic weights degree by degree: the 2l+1 weights of degree l mix among themselves through a unitary matrix, the Wigner D-matrix (Wikipedia: Wigner D-matrix, taken as given). The prediction matrix for a rotating rigid body is then block-diagonal, and the total power in each degree does not change.
• Combinations of coefficient magnitudes that do not change under the similarity rule (2) are the classical Fourier descriptors used for recognition (Zahn & Roskies 1972, Granlund 1972). They discard pose, which a tracker needs to keep.
• Elastic shape analysis handles the freedom in the curve parameter by a change of variable under which re-parameterisation does not change distances (Joshi et al. 2007). The one shape-forecasting paper for cells, Deng et al. 2021, uses it with a vector autoregression.
• Numerical methods for moving fluid interfaces evolve a curve through Fourier modes and choose the motion along the tangent so that the points stay evenly spaced (Hou, Lowengrub & Shelley 1994). Only the authors’ summary page was read; the formulation details were not checked.
Extensions
• A product of a spatial Fourier basis and a temporal cosine basis would store a deforming outline over a window of frames as one small coefficient table. Both halves exist separately: shape basis times cosine basis for motion capture clean-up (Akhter et al. 2012) and one transform over space and time for walking silhouettes (Mowbray & Nixon 2004).
• For several objects or changing topology, the alternatives are level sets with a low-dimensional shape model (Cremers 2006) or one Fourier curve per object with a rule for merging.
References
Tags: “read twice” means read in the first pass and again in the check for this report. “Read once” means one automated reading of the paper text. “Abstract only” means only the abstract, index record or summary page was opened.
Target tracking
• M. Baum, U. D. Hanebeck. Extended Object Tracking with Random Hypersurface Models. arXiv:1304.5084, 2013. https://arxiv.org/pdf/1304.5084. Read twice.
• K. Granström, M. Baum, S. Reuter. Extended Object Tracking: Introduction, Overview and Applications. arXiv:1604.00970, 2017. https://arxiv.org/pdf/1604.00970. Read once.
• J. Steinbring, M. Baum, A. Zea, F. Faion, U. D. Hanebeck. A Closed-Form Likelihood for Particle Filters to Track Extended Objects with Star-Convex RHMs. 2015. https://isas.iar.kit.edu/pdf/MFI15_Steinbring.pdf. Read once.
• G. Kurz, F. Faion, F. Pfaff, A. Zea, U. D. Hanebeck. Three-dimensional Simultaneous Shape and Pose Estimation for Extended Objects Using Spherical Harmonics. arXiv:2012.13580, 2020. https://arxiv.org/pdf/2012.13580. Read twice.
• T. Baur, J. Reuter, A. Zea, U. D. Hanebeck. Shape Tracking Using Fourier-Chebyshev Double Series for 3D Distance Measurements. 2023. https://isas.iar.kit.edu/pdf/FUSION23_Baur.pdf. Read once.
• H. Mao, X. Yang. Three-Dimensional Extended Target Tracking and Shape Learning Based on Double Fourier Series and Expectation Maximization. Sensors, 2025. https://pmc.ncbi.nlm.nih.gov/articles/PMC12349486/. Read once.
• M. Tesori, G. Battistelli, L. Chisci. Extended Object Tracking and Classification Based on Linear Splines. arXiv:2410.24183, 2024. https://arxiv.org/html/2410.24183v1. Read twice.
• L. Han, K. Kefferpütz, J. Beyerer. 3D Extended Object Tracking based on Extruded B-Spline Side View Profiles. arXiv:2503.10730, 2025. https://arxiv.org/html/2503.10730v1. Read once.
• M. Kumru, E. Özkan. Comments on “Spatio-Temporal Gaussian Process Models for Extended and Group Object Tracking with Irregular Shapes”. arXiv:2002.08065, 2020. https://arxiv.org/pdf/2002.08065. Read once.
Video and image outlines
• C. T. Zahn, R. Z. Roskies. Fourier Descriptors for Plane Closed Curves. IEEE Transactions on Computers, 1972; preprint SLAC-PUB-850. https://www.slac.stanford.edu/pubs/slacpubs/0750/slac-pub-0850.pdf. Read once.
• G. H. Granlund. Fourier Preprocessing for Hand Print Character Recognition. IEEE Transactions on Computers, 1972. https://scilit.com/publications/46d5fc82d637b7278ccf0a68c8be88be. Abstract only.
• L. H. Staib, J. S. Duncan. Boundary Finding with Parametrically Deformable Models. IEEE TPAMI, 1992. https://www.sci.utah.edu/~gerig/CS7960-S2010/handouts/Staib-Duncan-IEEE-PAMI-1992.pdf. Read twice.
• D. Terzopoulos, R. Szeliski. Tracking with Kalman Snakes. In Active Vision, MIT Press, 1992. https://web.cs.ucla.edu/~dt/papers/mitp92a/mitp92a.pdf. Read once.
• A. Blake, M. Isard. Active Contours. Springer. https://cecas.clemson.edu/~ahoover/ece431/refs/Blake_Active_Contours.pdf. Read once, first part only.
• M. Isard, A. Blake. CONDENSATION: Conditional Density Propagation for Visual Tracking. IJCV, 1998. https://courses.cs.duke.edu/spring06/cps296.1/handouts/Isard%20Blake%201998.pdf. Read once.
• F.-S. Chen, C.-M. Fu, C.-L. Huang. Hand gesture recognition using a real-time tracking method and hidden Markov models. Image and Vision Computing, 2003. https://www.ee.nthu.edu.tw/clhuang/paper/2003-1.pdf. Read once.
• C.-B. Liu, N. Ahuja. A Model for Dynamic Shape and Its Applications. CVPR 2004. https://vision.ai.illinois.edu/html-files-to-import/publications/cvpr04_dyn.pdf. Read once, in the second pass.
• S. D. Mowbray, M. S. Nixon. Extraction and Recognition of Periodically Deforming Objects by Continuous, Spatio-temporal Shape Description. 2004. https://eprints.soton.ac.uk/259261/1/28.pdf. Read once.
• D. Cremers. Dynamical Statistical Shape Priors for Level Set Based Tracking. IEEE TPAMI, 2006. https://cvg.cit.tum.de/_media/spezial/bib/cremers_pami06.pdf. Read once.
• H. U. M. Riaz, N. Benbarka, A. Zell. FourierNet: Compact Mask Representation for Instance Segmentation Using Differentiable Shape Decoders. arXiv:2002.02709, 2020. https://ar5iv.labs.arxiv.org/html/2002.02709. Read once.
• E. Xie et al. PolarMask: Single Shot Instance Segmentation with Polar Representation. CVPR 2020. https://ar5iv.arxiv.org/html/1909.13226. Read once.
• Y. Zhu, J. Chen, L. Liang, Z. Kuang, L. Jin, W. Zhang. Fourier Contour Embedding for Arbitrary-Shaped Text Detection. CVPR 2021. https://ar5iv.labs.arxiv.org/html/2104.10442. Read twice.
• W. Park, D. Jin, C.-S. Kim. Eigencontours: Novel Contour Descriptors Based on Low-Rank Approximation. CVPR 2022. https://ar5iv.labs.arxiv.org/html/2203.15259. Read once.
• J. Jang, K. Lee, T.-K. Kim. Unsupervised Contour Tracking of Live Cells by Mechanical and Cycle Consistency Losses. CVPR 2023. https://openaccess.thecvf.com/content/CVPR2023/papers/Jang_Unsupervised_Contour_Tracking_of_Live_Cells_by_Mechanical_and_Cycle_CVPR_2023_paper.pdf. Read once.
• F. Benedetto, R. Basla, L. Magri, G. Boracchi. Cell Phantom Video Generation in Elliptical Fourier Descriptor Domain. arXiv:2605.22563, 2026. https://arxiv.org/html/2605.22563. Read twice.
3D surfaces, medicine, cells and membranes
• C. Brechbühler. Description and analysis of 3-D shapes by parametrization of closed surfaces. Doctoral thesis, ETH Zürich, 1995. https://www.research-collection.ethz.ch/server/api/core/bitstreams/3a81391a-f193-472f-aa8f-173593d8ba2c/content. Read once.
• A. Matheny, D. B. Goldgof. The use of three- and four-dimensional surface harmonics for rigid and nonrigid shape recovery and representation. IEEE TPAMI, 1995. https://search.isc.ac/inventory/49/923982.htm. Abstract only.
• H. Huang, L. Shen, R. Zhang, F. Makedon, B. Hettleman, J. Pearlman. Surface Alignment of 3D Spherical Harmonic Models: Application to Cardiac MRI Analysis. 2005. https://ranger.uta.edu/~heng/papers/MICCAI_2005_1.pdf. Read once.
• S. H. Joshi, E. Klassen, A. Srivastava, I. Jermyn. A Novel Representation for Riemannian Analysis of Elastic Curves in R^n. CVPR 2007. https://pmc.ncbi.nlm.nih.gov/articles/PMC3035322. Read once.
• S. K. Veerapaneni, A. Rahimian, G. Biros, D. Zorin. A fast algorithm for simulating vesicle flows in three dimensions. Preprint, 2010. https://websites.umich.edu/~shravan//papers/ves3d.pdf. Read once.
• L. Tweedy, B. Meier, J. Stephan, D. Heinrich, R. G. Endres. Distinct cell shapes determine accurate chemotaxis. Scientific Reports, 2013. https://pmc.ncbi.nlm.nih.gov/articles/PMC3764443. Read once.
• A. D. Yock et al. Forecasting longitudinal changes in oropharyngeal tumor morphology throughout the course of head and neck radiation therapy. Medical Physics, 2014. https://pmc.ncbi.nlm.nih.gov/articles/PMC5148036. Read once.
• D. Barbosa et al. heartBEATS: A Hybrid Energy Approach for Real-Time B-spline Explicit Active Tracking of Surfaces. 2017. https://www.creatis.insa-lyon.fr/~bernard/publis/cmig_2017_barbosa.pdf. Read once.
• A. Medyukhina et al. Dynamic spherical harmonics approach for shape classification of migrating cells. Scientific Reports, 2020. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7142146/. Read once.
• H. A. Faizi, C. J. Reeves, V. N. Georgiev, P. M. Vlahovska, R. Dimova. Fluctuation spectroscopy of giant unilamellar vesicles using confocal and phase contrast microscopy. arXiv:2005.09715, 2020. https://ar5iv.labs.arxiv.org/html/2005.09715. Read once.
• X. Deng, R. Sarkar, E. Labruyere, J.-C. Olivo-Marin, A. Srivastava. Dynamic Shape Modeling to Analyze Modes of Migration During Cell Motility. arXiv:2106.05617, 2021. https://ar5iv.labs.arxiv.org/html/2106.05617. Read once.
• T. Y. Hou, J. S. Lowengrub, M. J. Shelley. Removing the Stiffness from Interfacial Flows with Surface Tension. Journal of Computational Physics, 1994. Author’s summary: https://math.nyu.edu/~shelley/Fluids/kelvin/kelvin.html. Summary page only.
Human motion capture and human meshes
• T. Neumann, K. Varanasi, S. Wenger, M. Wacker, M. Magnor, C. Theobalt. Sparse Localized Deformation Components. 2013. https://vcai.mpi-inf.mpg.de/files/splocs.pdf. Read once.
• M. Loper, N. Mahmood, J. Romero, G. Pons-Moll, M. J. Black. SMPL: A Skinned Multi-Person Linear Model. ACM TOG, 2015. https://ps.is.tuebingen.mpg.de/publications/smpl-2015. Read once.
• N. Mahmood, N. Ghorbani, N. F. Troje, G. Pons-Moll, M. J. Black. AMASS: Archive of Motion Capture as Surface Shapes. ICCV 2019. https://openaccess.thecvf.com/content_ICCV_2019/papers/Mahmood_AMASS_Archive_of_Motion_Capture_As_Surface_Shapes_ICCV_2019_paper.pdf. Read once.
• A. A. A. Osman, T. Bolkart, M. J. Black. STAR: Sparse Trained Articulated Human Body Regressor. ECCV 2020. https://ar5iv.labs.arxiv.org/html/2008.08535. Read twice.
• Q. Feng, Y. Liu, Y.-K. Lai, J. Yang, K. Li. FOF: Learning Fourier Occupancy Field for Monocular Real-time Human Reconstruction. NeurIPS 2022. https://ar5iv.arxiv.org/html/2206.02194. Read twice.
• J. Lee, J. Jang, D. Kim, M. Sung, T.-K. Kim. FourierHandFlow: Neural 4D Hand Representation Using Fourier Query Flow. NeurIPS 2023. https://proceedings.neurips.cc/paper_files/paper/2023/hash/5d4834a159f1547b267a05a4e2b7cf5e-Abstract.html. Abstract only, twice.
• K. Xue, H. Seo. Shape Conditioned Human Motion Generation with Diffusion Model. arXiv:2405.06778, 2024. https://arxiv.org/pdf/2405.06778. Read twice.
• Q. Feng, Y. Yang, Y. Liu, Y.-K. Lai, J. Yang, K. Li. FOF-X: Towards Real-time Detailed Human Reconstruction from a Single Image. arXiv:2412.05961, 2024. https://arxiv.org/html/2412.05961v4. Read once.
Fourier in time
• M. Unuma, K. Anjyo, R. Takeuchi. Fourier Principles for Emotion-based Human Figure Animation. 1995. https://perso.liris.cnrs.fr/alexandre.meyer/teaching/master_charanim/papers_pdf/FourierEmotion_unuma.pdf. Read once.
• I. Akhter, Y. Sheikh, S. Khan, T. Kanade. Nonrigid Structure from Motion in Trajectory Space. NIPS 2008. https://proceedings.neurips.cc/paper/2008/hash/dc82d632c9fcecb0778afbc7924494a6-Abstract.html. Abstract only.
• I. Akhter, T. Simon, S. Khan, I. Matthews, Y. Sheikh. Bilinear Spatiotemporal Basis Models. ACM TOG, 2012. https://history.siggraph.org/?p=113210. Abstract only.
• D. Holden, T. Komura, J. Saito. Phase-Functioned Neural Networks for Character Control. SIGGRAPH 2017. https://theorangeduck.com/page/phase-functioned-neural-networks-character-control. Abstract only.
• W. Mao, M. Liu, M. Salzmann, H. Li. Learning Trajectory Dependencies for Human Motion Prediction. ICCV 2019. https://ar5iv.labs.arxiv.org/html/1908.05436. Read twice.
• C. Wang, B. Eckart, S. Lucey, O. Gallo. Neural Trajectory Fields for Dynamic Novel View Synthesis. arXiv:2105.05994, 2021. https://ar5iv.labs.arxiv.org/html/2105.05994. Read once.
• W. Guo, Y. Du, X. Shen, V. Lepetit, X. Alameda-Pineda, F. Moreno-Noguer. Back to MLP: A Simple Baseline for Human Motion Prediction. arXiv:2207.01567, 2022. https://arxiv.org/pdf/2207.01567. Read once.
• S. Starke, I. Mason, T. Komura. DeepPhase: Periodic Autoencoders for Learning Motion Phase Manifolds. SIGGRAPH 2022. https://history.siggraph.org/?p=128503. Abstract only.
• C. Li, E. Stanger-Jones, S. Heim, S. Kim. FLD: Fourier Latent Dynamics for Structured Motion Representation and Learning. ICLR 2024. https://arxiv.org/pdf/2402.13820. Read once.
• K. Katsumata, D. M. Vo, H. Nakayama. A Compact Dynamic 3D Gaussian Representation for Real-Time Dynamic View Synthesis. ECCV 2024. https://arxiv.org/html/2311.12897v2. Read once.
Time-varying inverse problems
• U. Z. Ijaz and four co-authors (names not shown on the page read). Nonstationary phase boundary estimation in electrical impedance tomography using unscented Kalman filter. Journal of Computational Physics 227(15), 2008. https://www.osti.gov/biblio/21159401. Abstract only, twice.
• A. K. Khambampati, B. A. Lee, K. Y. Kim, S. Kim. An analytical boundary element integral approach to track the boundary of a moving cavity using electrical impedance tomography. Measurement Science and Technology 23(3), 2012. https://iopscience.iop.org/article/10.1088/0957-0233/23/3/035401. Abstract only, in the second pass.
• W. Lee, M. Lim, S. Kang. Bayesian optimization approach for tracking the location and orientation of a moving target using far-field data. arXiv:2411.17233, 2024. https://arxiv.org/html/2411.17233. Read once, in the second pass.
Mathematics
• Encyclopedia of Mathematics. Bernstein inequality. https://encyclopediaofmath.org/wiki/Bernstein_inequality. Read once.
• Wikipedia. Wigner D-matrix. https://en.wikipedia.org/wiki/Wigner_D-matrix. Read once.
Result
Fourier shape coefficients work as the state of a per-frame predict-and-correct filter for one compact, smoothly deforming object. This has been done for radar targets, video outlines and impedance tomography boundaries, and not for human motion capture.
Intuition: sines and cosines describe a whole outline at once, so they predict whole-object motion cheaply and smoothly, and they fail when only one part of the object moves.
