# XRR Fitter Algorithm

## Coordinates And Units

Input files store instrument `2θ` in degrees. The incident angle and momentum
transfer are

```text
θ = 2θ / 2 + Δθ
qz = (4π / λ) sin(θ)
```

Angles are converted to radians only for trigonometric functions. Length uses
Å, momentum transfer uses `Å⁻¹`, and complex X-ray SLD uses `Å⁻²`.
`read_xy()` derives `qz_a_inv` directly from the stored `two_theta_deg`, the
explicit import offset, and `BeamSpec.effective_wavelength_a`.

The fitted offset domain is intersected with the positive incident-angle domain
of the selected data. Initial hypotheses use the same bounds. Infeasible analysis
probes retain their constraint reason; known numerical analysis failures retain
the search result with an explicit review status.

## Complex SLD And Wavevector

Passive absorption is represented by a nonnegative imaginary SLD:

```text
ρ = ρ′ + iρ″,  ρ″ ≥ 0
kz,j = sqrt((qz / 2)² - 4π(ρj - ρfronting))
```

`_layer_kz()` preserves the complete complex difference from the fronting
medium. It selects `Im(kz) < 0`; on the real axis it selects `Re(kz) ≥ 0`.
Only an exactly zero relative imaginary SLD receives the versioned
`1e-36 Å⁻²` branch selector.

Filename tokens that parse as chemical formulae use composition and density.
Element densities come from periodictable; sourced compound densities and a broad
absolute-density domain for unknown compounds are defined in `services/materials.py`.
Both SLD components scale with density, so absorption adds no independent degree
of freedom. Unparsed tokens use direct nonnegative real and imaginary SLD. There
is one material parameterization throughout search, analysis and joint fitting.
Nominal formula SLD is cached by formula, reference density and wavelength.

## Fresnel, Roughness, And Parratt

The ideal interface amplitude and Nevot–Croce correction are

```text
rj,j+1 = (kz,j - kz,j+1) / (kz,j + kz,j+1)
rj,j+1 ← rj,j+1 exp(-2 kz,j kz,j+1 σj²)
```

The roughness factor is not clipped. Its magnitude can exceed one in an
evanescent region; candidates with ideal reflectivity above the configured
physical threshold are diagnosed by the fitting layer.

`parratt_reflectivity()` starts at the backing interface and recurses upward:

```text
βj+1 = exp(-2 i kz,j+1 dj+1)
Xj = (rj,j+1 + Xj+1 βj+1) / (1 + rj,j+1 Xj+1 βj+1)
R = |X0|²
```

`abeles_reflectivity()` is an independent characteristic-matrix
implementation used for internal cross-checks; it does not call Parratt.

## Resolution

`gaussian_smear()` convolves in q space. Relative, absolute, and per-point
standard deviations combine in quadrature:

```text
σq,total² = (η qz)² + σq,absolute² + σq,point²
```

A q-domain instrument may declare an independently calibrated `relative_sigma`
and/or `relative_sigma_bounds`. A value alone is fixed; a range supplies the hard
domain, with its midpoint used only when no center is declared. Every compiled
search stage retains that domain, and explicit parameter settings may narrow it
but cannot silently expand it. With no calibration, the existing resolution
initialization and bounds remain unchanged. No sample-specific resolution or
additional search budget is inferred.

`theta_domain_smear()` is the mutually exclusive expert angular-divergence
mode. Both functions use normalized Gauss–Hermite quadrature with per-point
orders `17 → 33 → 65`. The first finer value is accepted when

```text
|Rfine - Rcoarse| ≤ max(1e-12, 1e-4 |Rfine|)
```

The ideal model is evaluated at `abs(q)` for nodes that cross the physical zero
boundary, giving an even extension without dropping nodes or changing the
Gauss–Hermite normalization. If 33→65 still fails, the 65-point value is returned and
`GaussHermiteConvergenceWarning` plus a structured `PhysicsDiagnostic` records
the affected point indices. Confidence treats that diagnostic as an accuracy notice
(see the manual-recovery rules below), and the automatic quality gate keeps it as a
physical-diagnostic review reason.

## Beam And Instrument Model

For monochromatic Cu Kα, one wavelength-specific stack is evaluated. For a
mixed Kα beam, material SLDs and stacks are expanded independently at `λ₁` and
`λ₂`, then each receives its own q grid, Parratt calculation, and resolution
convolution:

```text
Rmix = (Rλ1 + r21 Rλ2) / (1 + r21)
```

The footprint factor is

```text
F(θ) = 1                              when θfp = 0
F(θ) = min(1, sin(θ) / sin(θfp))      otherwise
```

A fitted spill angle has the geometric domain `[0, 90]` degrees; a detected
critical edge is a search feature, not an upper bound. Proposals span the recorded
angular scale in `log1p(angle / median_spacing)` while the optimizer retains the
same linear physical coordinate. Resolved small positive angles are checked
against acquisition spacing when interpreting a lower-bound hit.

Background families are

```text
Bconstant(qz) = B0
Blinear(qz) = B0 + B1 qz
Bpower(qz) = B0 + B2 qz^-p,  B2 ≥ 0,  1 ≤ p ≤ 4
```

`instrument_reflectivity()` composes them in this order:

```text
Rmodel = S · F(θ) · Rsmear + B(qz)
```

Thus neither scale nor footprint multiplies the background.

## SLD Depth Profile

`sld_depth_profile()` returns read-only depth and complex SLD arrays. Sharp
interfaces use exact piecewise media values. Rough interfaces use ordered
error-function transitions whose nonnegative media weights sum to one, so a
stack with passive input media cannot acquire negative absorption in the
displayed profile.

## Interface Transition Kernels

An `InterfaceTransition` replaces the Névot-Croce roughness of one incident
interface with an explicitly discretized composition profile. The normalized
coordinate is `t = 0` at the incident side and `t = 1` at the layer material
side; each kernel `f(t)` returns the fraction of the layer material, satisfies
`f(0) = 0` and `f(1) = 1` exactly, and is monotone non-decreasing.

Shape constants are fixed, not fitted: `ERF_HALF_WIDTH_SIGMAS = 2.0`,
`TANH_HALF_WIDTH = 2.0`, `EXPONENTIAL_RATE = 4.0`. Without them "an erf
transition" carries no numerical meaning, because the mapping from a declared
width to a slope is exactly what these constants pin down. Each kernel is
renormalized by its own value at the endpoints so the contract holds:

| kind | `f(t)` |
| --- | --- |
| `erf` | `0.5 * (1 + erf(2 * (2t - 1) / sqrt(2)) / erf(2 / sqrt(2)))` |
| `linear` | `t` |
| `tanh` | `0.5 * (1 + tanh(2 * (2t - 1)) / tanh(2))` |
| `sine` | `0.5 * (1 - cos(pi * t))` |
| `exponential` | `(1 - exp(-4t)) / (1 - exp(-4))` |
| `step` | `0` for `t < 0.5`, else `1` |

### Composition Of Several Branches

A transition holds one or more weighted branches, each with its own kind and
declared width. Weights are normalized at construction time, so what is stored
and written to disk always sums to one. The discretized region spans the widest
branch, `W = max(b.thickness_a)`. At depth `z` each branch is evaluated at its
own normalized coordinate `t_b = clip(z / b.thickness_a, 0, 1)` and the
fractions are combined by weight:

```
f(z) = sum_b w_b * f_b(clip(z / b.thickness_a, 0, 1))
```

Narrower branches saturate at `1` before the region ends, which is how branches
of different widths compose one profile. Because every kernel is exactly `0` at
`t = 0` and exactly `1` at `t = 1`, and the weights sum to one, the composed
profile also hits both endpoints exactly.

The region is split into `N = max(1, ceil(W / microslab_max_a))` microslabs, and
fractions are sampled at slab *centers* rather than edges, which keeps the first
and last fraction strictly inside `(0, 1)`. Expansion emits exactly `N + 1` rows
per graded layer: `N` microslabs plus one body slab of thickness
`thickness_a - W`. The body slab is emitted unconditionally, even at zero
thickness, so the row count stays predictable. `MAX_TRANSITION_SLABS = 512`
bounds `N`: at 512 rows per interface the Parratt recursion and its analytic
Jacobian stay well inside the cost of an ordinary multilayer, while the profile
resolution is finer than any width a laboratory measurement can constrain.

### Roughness Is Replaced, Not Added

A transition and Névot-Croce describe the same physical broadening of the same
interface. Applying both would widen it twice, so a layer that declares a
transition must declare `roughness_a = 0` (rejected at construction), and
`compile_fit_problem` emits that axis as locked at zero and refuses parameter
settings that reopen it. The layer dialog disables the roughness input while the
transition toggle is on, so the exclusion is visible before commit time rather
than surfacing as a rejection afterwards. Microslab boundaries are numerical
subdivisions rather than physical interfaces, so they carry zero roughness and
stay out of the dynamic roughness limits.

### Displayed Profiles Show Steps, By Design

`sld_depth_profile()` takes its sharp branch when every roughness in the stack
is zero (`physics/sld_profile.py`), which is exactly the case for a structure
whose only interface widths come from transitions. The transition region is then
drawn as `N` discrete steps rather than a smooth curve. That is the true
discretization the reflectivity calculation uses, not a plotting defect — do not
"fix" it by smoothing the display, which would show a profile the model never
evaluated.

## SLD 剖面不确定度带

带由 `McmcReport.samples_physical` 的每一行经 `rebuild_structure` →
`expand_structure` → `sld_depth_profile` 重放得到，按选定界面平移对齐后插值到
所有抽样对齐深度范围的**交集**，实部与虚部分别取 2.5/16/50/84/97.5 分位。

取交集而非并集：并集边缘只有少数抽样支撑，会产生看起来收窄实则无统计意义的伪带宽。
实虚分别取分位而非对复数取模：虚部承载吸收信息，而吸收是 XRR 密度对比的主要来源。

抽样超过 500 条时按 `np.linspace` 均匀抽稀，抽稀比例写进图注。单条抽样重放失败被计数
并跳过，失败率超过 5% 时整体失败而非给出基于少数抽样的带。

默认对齐基底界面：XRR 的基底通常是已知单晶，把不确定度累积推向表面侧符合实际认知。
界面提供切换到表面对齐，因为“带宽在哪里为零”完全取决于这个选择。切换是视图态，不写回项目。

图注写成 `16–84%` 与 `2.5–97.5%` 分位区间而非 1σ/2σ：后验通常不是高斯的，σ 需要额外
假定高斯性才有意义，分位数无歧义。

## Coupled Refinement Starts

The first Stage E seed also refines data-resolved ordinary-layer thickness
modes with all enabled parameters free. Geometry-only coarse searches can lose
these modes while density, roughness, and resolution are held. Feature extraction
uses the full measurement and a signal window selected from its noise floor;
the coarse search grid does not decide which peaks exist. Up to three
spectral peaks must pass the existing structure-evidence threshold. Each peak
is bracketed by half a Fourier bin, `π / (qmax - qmin)`, giving at most nine
additional launches. For a bilayer, two of those slots can pair the strongest
refraction-corrected mode of one film with a neighbor one Fourier bin thick.
The observed peak must lie within one bin of the range between the high-q
limit and the mid-band apparent thickness `d q / sqrt(q² - qc²)`. Both orders
of uncorrected thickness differences remain eligible. The native oxide has
its own declaration and bounds, outside proportional film partitioning. So does
any declared ordinary layer thinner than one Fourier bin, `2π / (qmax - qmin)`,
while another free layer of the stack is resolvable: such a layer has no Kiessig
mode that separates from the zero-frequency term, so the spectral peaks belong to
the resolvable films and the single-film refraction correction applies to a lone
resolvable film. The declaration decides in every stage: a Stage-E context carries
its parent's geometry as initial values, and a parent with a film below one bin
does not take that film's spectral modes away. A stack without a resolvable free
layer shares the peaks as before. Fixed parameters are preserved. Infeasible proposals are discarded before solving.
One of the two existing local restart slots challenges native-interface geometry
with the declared geometry while retaining the resolved films. Periodic structures
retain their existing period hypotheses.

These launches use the normal local budgets, cancellation, exact-start cache,
and work evidence. Later seeds can reuse a materially improved elite. Stage
and fixed-parameter subproblems preserve the original compiled constraint
domains, including generated periodic drift bounds.

## Automatic Quality And Default Import Corpus

`xrr-fit-v2-poisson-22` separates blocking evidence from notices. Analysis failure,
noise-inconsistent residuals, unresolved solution clusters, unresolved structural
boundaries and unstable exhausted searches require review. Physical-zero instrument
parameters and Nevot–Croce applicability notices remain visible without excluding
otherwise qualified measurements from joint refinement or uniformity statistics.
Background uses a `log1p` coordinate relative to the data's noise floor when its
zero boundary is assessed. Correlation alone does not invalidate an identifiable
covariance subspace.

For a single free resolvable film with spectral starts, one of the first
seed's two restarts tests one oscillation across the fitted q range. The other
parameters retain their declarations. All spectral brackets remain available.
An exhausted raw-count robust-log
winner with a nonnegative background within `sqrt(eps)` of zero in unit
space uses dogbox for its existing local retry. A count refit with spare
evaluations probes relative resolution and near-zero free roughness at
feasible offsets of `eps**(1/4)` in unit space. Both widths enter the model
quadratically. For a zero lower bound the count solver uses squared width
above that step and a tangent continuation down to zero, with the Jacobian
transformed by the chain rule. The starting RMS column sensitivities set
the scale. For a free roughness with zero lower bound starting within
`sqrt(eps)` of its unit upper bound and at least four evaluations,
the first solve can use half the allocation rounded up. If
that solve exhausts its share, the remaining evaluations can retry the
same start in unit coordinates. The lower valid objective wins and retains
its own stop reason. Both solves and the probes consume the same allocation.
A probe must improve the objective strictly to request another solve.

With the same free axes and budget, an interior start also reserves half
the allocation, rounding the first share up. After probing narrow widths,
a new roughness cap or an exhausted first share triggers a reflective
least-squares retry from the original coordinates. Up to one third of the
remaining evaluations (at least one) go to this retry. If it exhausts its
share at a valid point, dogbox can refine it with the balance. A better
unfinished point may use any remaining work after comparison. The count
solver compares valid objectives under identical weights and keeps the
selected stop reason. All attempts and probes count against the same limit.

For robust-log and joint fits, the covariance check evaluates zero spill
at fixed remaining coordinates whenever all direct owners permit it. If
the complete objective stays within the profile loss-support tolerance,
the local slope cannot justify a two-sided interval for spill. Its row and
column are withheld after inversion so other axes retain their trade-offs.
This test does not claim a measured zero or a calibrated interval.

A free spill angle can use a spare automatic profile slot after structural
diagnostics. Robust-log scans retain both physical endpoints and concentrate
samples around the first unmasked incident angle (including the fitted offset)
and the fitted spill angle. A joint axis uses only its direct owners and the
full joint objective. A feasible point below the threshold establishes support.
An outer crossing requires a finite, converged nuisance fit if other coordinates
are free. An open upper side or a lower side that reaches neither a crossing nor
physical zero yields `spill_support_not_bracketed` and no profile interval.

When all four slots are occupied, a passed independent fit without parameter
constraints can still document the exact plateau from zero to the first retained
angle if zero is supported at fixed remaining coordinates. The
`flat_footprint_at_fixed_parameters` record has both sides open. Its endpoint
describes the sampling geometry. It gives no measured upper limit. Neither
form of robust-log support has a calibrated confidence level.

For independent robust-log fits and prefits with unmerged raw integer observations,
the final quality check estimates the local response to inverse-intensity weighting.
The linearized system uses the model derivative in intensity units, variance
`max(model, floor) / normalization` and the existing scale prior. Normally a shift must exceed
both 1.96 reported standard errors and the resolution target (the larger of 1 Å
and 2% for thickness, 0.003° for angle offset) to request review.
For native oxide on original region weights without declared uncertainties,
a thickness shift above the resolution target also requests a count review
when the normal half-width exceeds 3 Å and all free roughness axes have
identifiable covariance rows. A wide interval alone cannot trigger this
check. The original discrepancy test still applies at roughness limits and
to the revised fit. The linear step stays within the compiled unit box.
At an active bound, solve again within
the box using bounded-variable least squares (BVLS) with the same rank cutoff
on the scaled system. A failed solve requires review even if an isolated retry
with locked material parameters converges. The linear estimate is never
published as a fit. Roughness profiles keep
the exact physical endpoints even when the optimum is a few ulps away.

An independent automatic fit or a batch member's prefit may use one additional local refinement
on evidence of count sensitivity or a roughness hit at a moving geometric cap.
Only boundary and budget flags may accompany the sensitivity flag. Other
blocking evidence prevents this sensitivity retry. A passing single-curve fit on the original
region weights may also request it if a free roughness has a connected loss support
wider than 3 Å, twice the 1.5 Å point precision target. This extra trigger is
disabled for a reported strong correlation between background and any free
roughness, since count weighting reduces high-angle leverage. A passing joint
prefit keeps its weights because the shared axis gains information from other members. The ordinary
sensitivity and boundary checks still apply. All fitted observations must be unmerged
nonnegative integers consistent with the normalization and have no declared
intensity uncertainties. This heuristic gives no coverage guarantee.

For each fitted point, let `m` be the mean normalized intensity of its adjacent
fitted observations, excluding itself and using one neighbour at an endpoint.
The ordinary refinement multiplies the original region weight by
`(m + floor) ** 0.25` and rescales the
weights to preserve their sum of squares. This interpolates geometrically between
equal log precision and the square-root count precision factor.

A separate single-curve trigger applies on original region weights when
the only blockers are unresolved free layer thicknesses or densities.
It also applies to a passing single curve when a free layer thickness is
strongly correlated with background and has a measured, two-sided loss
support wider than 6 Å. This conservative trigger uses twice the 3 Å
weak-layer resolution target. The support must contain the fitted thickness,
with finite crossings on both sides before any failed probe.
A free roughness must hit its physical zero boundary with connected loss
support wider than 3 Å, reaching zero and closing at a measured upper crossing.
The same raw-count requirements apply. Every neighbour estimate must be
positive and its propagated log standard deviation
`sqrt(max(m, floor) / normalization) / ((m + floor) * ln(10))` must be
at most `c_decades`. Otherwise the review stands. In this case use the
inverse of that standard deviation, proportional to
`(m + floor) / sqrt(max(m, floor))`, times the region weight and preserve
the original sum of squares. This can test a layer and roughness trade-off
even with correlated background. Joint prefits do not use this trigger.

The robust-log
loss, scale prior and quality thresholds stay fixed. Scores across the two
weightings are not comparable. Each final E candidate uses only its own unspent
local and restart evaluations, capped by `local_min_nfev`. If any start lacks
budget the original review stands. Earlier candidates are rescored at their
original coordinates. The final analysis, profiles and gates run again. The
optimizer records identify the weighting on resume. Each qualified member retains
its prefit weights in the joint solve, keeping conflict comparisons on the same
objective. When a joint projection replaces its prefit history, reloading checks
the saved weights against the original and the reconstructed count weights.
An isolated material-locked retry cannot clear a failed count diagnostic
or resolve a multiple-solution classification from the free prefit.
At a physical roughness limit, all direct owners must qualify before the axis
is masked in the joint covariance. The other parameters retain the marginal
uncertainty of the coupled fit. Active derived inequalities remain blocking.
Projects and checkpoints through `-20` require their original version.
Reimport the original observations for `-21`.

A budget-limited winner is stable only when a separate converged final candidate
agrees within `sqrt(machine epsilon)` in unit coordinates and relative objective.
Its budget stop remains in the evidence. Converged TRF results may be projected
onto their reported active bounds only after evaluating the exact boundary and
confirming that it is feasible and no worse than the interior point; this never
upgrades a budget stop. An exact tie means TRF's strict-interior offset changed
nothing the model resolves (a Nevot–Croce factor at zero roughness rounds to one
on both sides), so the bound itself is the converged value. TRF marks every
coordinate within its tolerance of a bound as active, including one whose optimum
lies a few ulps inside it, so each active coordinate is moved to its exact bound on
its own, in coordinate order, and keeps it only when the point stays feasible and
evaluates no worse. A coordinate whose bound is worse no longer vetoes another
coordinate's exact tie.

Before joint refinement a prefit is isolated only by the blocking quality decision
it fails; a prefit with notices alone joins the refinement and the statistics.
Objectives of different curves are not compared with each other: noise draws,
count levels and fringe content differ, so correct fits in one batch spread more
than a median-deviation band of three or four members allows. A wrong basin is
rejected by its own residual and multi-solution evidence.

A joint member whose decision requests roughness profiles is assessed again with
profiles of the matching global coordinates, computed at the joint winner on the
joint objective. Each roughness probe fixes the physical value in Å while the
neighboring thicknesses and their common geometric cap can move. A fixed fraction
of a moving cap would change the measurement during optimization. Infeasible
probes cannot establish a measured crossing. The member decision applies the
single-dataset closure rules to those values. The joint objective has no
likelihood-ratio calibration. Its intervals describe loss support.

For joint stacks of ordinary layers without transitions or expression
constraints, each neighbouring slab imposes a separate thickness minimum.
The scan inverts the existing strict geometry cap for each thickness, taking
the largest required lower bound on shared axes. Locked layers retain their
declared values. Raising thickness to reach the requested slice preserves the
other interfaces' initial physical roughness. The bounded dogleg solver then
refits all remaining free coordinates using the joint residuals, loss and
Jacobian with the fixed physical coordinate eliminated. Other layouts keep
the physical equality constraint. A budget-limited probe can support a value
inside the loss band but cannot establish a crossing above it.

Without cross-dataset expressions, the derivative of shared roughness follows
the member with the smallest effective cap. Exactly tied members contribute
equal weights. The projection removes each member's own cap motion when
encoding the same physical value in its local coordinates.

Covariance retains finite entries for identifiable parameters and explicitly marks
independent unidentifiable nuisance axes. Only those declared rows and columns can
contain null in saved projects. Their exported sigma is blank with a reason; other
parameter uncertainties remain available. A roughness estimate compatible with
physical zero receives a profile support interval. Disconnected profile islands
are not combined into one interval; robust-loss support is not labeled a calibrated
95% likelihood interval.

Profile qualification is per parameter. A covariance matrix on an identifiable
subspace cannot qualify an excluded axis for a likelihood-ratio threshold.
A derived period or fraction needs both thickness axes. Excluded axes use the
exploratory objective tolerance. An eligible likelihood scan retains the
calculated threshold and method even when an open, incomplete, nonmonotonic,
unbracketed or disjoint trace prevents a two-sided confidence statement.
In that case the saved kind is `loss_support`, with no confidence level and
an explicit reason. The workbook, GUI and offline audit use the saved
absolute threshold and the same continuous component as the fit.

For offline count experiments, run
`python tools/count_interval_audit.py calibration.jsonl validation.jsonl`
on two independent samples of the same synthetic design and solver. Each
line records `scenario`, `seed`, input `hash`, fit `valid`, residual flags
`systematic` and `autocorrelation`, and `parameters` by physical name.
Each axis records `truth`, fitted `value`, fixed physical `domain`, covariance
exclusion flag `excluded` and optional normal `bounds` (null if unavailable).
Use the global representable domain, not a moving bound at one estimate.
Repeated seeds or hashes invalidate the split. Missing diagnostics,
fit failures and residual concerns remain in the all-trial denominator.

The radius is the absolute error of rank `ceil(0.95 * (n + 1))` among
eligible calibration trials for each axis. This evaluates marginal
prediction of error under that simulation design. It does not calibrate
an individual fit, the simultaneous coverage of a stack or another design.
Always inspect ties, the number of distinct truths, the withheld axes,
widths, interval yield and independent coverage alongside the normal
approximation. Fixed truths at a boundary can make a wide range cover
every trial. A degenerate calibration or an entirely excluded axis supplies
no empirical range. Neither the radii nor the synthetic truths enter fitting.

A roughness resting on its physical zero or on its moving geometry cap is listed
beside the covariance instead of withholding it. At zero its first-order information
vanishes, because it enters the reflectivity through σ², so the information is taken
with the roughness lifted to 1e-6 Å: the Nevot–Croce exponent stays below 2e-12 for
every kz ≤ 1 Å⁻¹ while the analytic derivative still resolves the axis. The
column-scaled inversion is invariant to that axis' scale, so the other marginals are
those of the σ² coordinate with the roughness free. At the cap the information is
regular and the roughness stays free the same way. Holding the roughness at its limit
instead would drop its trade-off with the neighbouring thickness and report a precise
native oxide the data cannot measure. The fixed-Å profile remains the interval of the
listed roughness, a declared upper bound still withholds the matrix, and a structural
name listed beside an available matrix is decided by its boundary evidence rather than
read as rank deficiency.

A result passes only when every free layer parameter other than a roughness
(thickness, density scale, SLD) is published with an interval the evidence supports:
a covariance σ whose 95% normal interval stays inside the declared bounds, or, where
it reaches them, a fixed-value profile whose support closes on both sides by measured
threshold crossings or reaches a physical zero below. A computed profile outranks
the normal interval, and a support that runs into a declared bound is not a
measurement. Otherwise the decision reports `unresolved parameter uncertainty` and
requests that profile in the slots the other reasons leave free. When the matrix is
withheld beside another blocking reason the result stays in review whatever a layer
profile shows, so no layer profile is requested. Instrument nuisances keep their own
rules.

At the moving cap the solver can adjust geometry within its scaled equality
tolerance of `1e-9` and decode the original target again. A larger violation
leaves the point infeasible. Roughness profiles hold the physical value in Å
while the 49% geometric cap moves
with the neighbouring thickness. A roughness reported at physical zero or at that
moving cap stays a visible boundary notice instead of a blocking hit only when its
fixed-Å profile resolves it: the value lies in the support interval, the interval
closes above the value with a measured crossing, and below it either closes the
same way or reaches zero. At the cap, no profile point may lie more than one
objective delta below the published fit. A declared upper bound stays blocking.
A fixed-Å probe that stops at the SLSQP iteration limit is still a feasible point
and bounds the profile from above, so it counts as support at or below the closure
threshold and never as a crossing.

For single and joint fixed-Å scans, a nuisance parameter reaching a bound
can turn a shallow minimum into a steep rise within one grid cell. The scan
bisects each transition at the recorded closure level (the fitted objective
plus its delta). After the first two bisections, up to five more fixed-value
solves per remaining finite bracket reduce its width to 1/128 of the original
cell. An unmeasured probe cuts the trace. The coarse grid and per-solve limits
stay unchanged. These extra probes can increase analysis time.

The reported interval follows the connected component containing the sampled
minimum. Interpolation uses the square root of the objective increase above
that minimum. Bootstrap comparisons use the same interval and require a
complete trace with both sides closed. The absolute level can locate a
crossing on its own. Clearing a moving-cap hit also requires the recorded
delta to check for a better minimum.

No geometry represents a roughness above the cap of the thickest admissible stack
(every free neighbouring thickness at its declared upper bound, locked ones at
their values). A support that stays inside the threshold until its probes pass that
limit is therefore complete above the value even without a crossing: the roughness
is weak over its whole representable range, its support interval is reported, and
it is a notice rather than an unresolved profile, also at physical zero. Every
probe between the value and the limit must be finite and inside the support, and a
scan that never passed the limit resolves nothing. Such a support never clears a
moving-cap hit, because the same cap then sets the published neighbour thickness.

Roughness enters the reflectivity through its square, so the first-order
information of a roughness coordinate vanishes exactly at physical zero and the
covariance rank test names it unidentifiable. When the fixed-Å profile resolves that
zero as above, the profile is the evidence for the coordinate and the rank
deficiency is not a blocking structural reason. Any other unidentified structural
axis, including one sharing the null space with that roughness, still blocks.

The manual `python tools/verify.py default-import` mode exercises filename import
and `FitConfig.fast` without truth starts or bounds. `tools/default_import_corpus.py
--output /tmp/xrr-corpus` records the development matrix, negative controls and batch;
`--holdout` selects the reserved acquisition matrix. Each output binds its source
commit, time, machine load, truth-domain check and parameter recovery. This is
synthetic verification; approved real-data acceptance remains `NOT_RUN` until the
owner supplies those measurements.


The opt-in `python tools/verify.py manual-recovery` mode executes the documented
manual workflow for both examples, perturbed starts, three count-data structures
and model-error controls. It is outside PR and release mode lists. The default
bootstrap budget stays at eight: runs with fewer than 200 attempted replicates
retain failures and unavailable-interval evidence without a failure-rate veto.
For statistical runs of at least 200 attempts, the existing 20% gate remains.
Budget-ended bootstrap replicates remain failures unless the objective strictly
improves and both the bounded TRF optimality and last accepted step meet the
original `1e-10` convergence scales. Infeasibility and objective increase keep
separate failure reasons. An ideal reflectivity above one cannot produce a trusted or
correlated manual result. A resolved systematic residual or residual ACF keeps the
result at most `可用但相关` with `systematic_residual` or `residual_autocorrelation` as
its reason, as the user guide's confidence section defines; it never reads as a
parameter correlation, and a separated equivalent solution or a missing cluster
still decides the class first. The statistical recovery corpus requires this: its
noise-free exact fits under the weak scale prior and its curves with an unmodelled
high-angle background are recovered, so the gate requires that they are not
`不可信`. The automatic quality gate still sends every such result to review, and a
manual negative control that misses a layer is accepted as `可用但相关` only when its
evidence names the residual. The surface-spectrum screen, like the residual ACF,
reports nothing for residuals whose centered amplitude is at most `1e-8`, because
a rounding-level pattern says nothing about the model. Gauss–Hermite points
left unconverged at the 65-point ceiling are an accuracy notice like Nevot–Croce
applicability: the result is at most `可用但相关` with `gauss_hermite_unconverged` as
its reason. The notice does not bound the error. On the nine statistical Mo/Si cases
with 48–100 periods whose generating curves reach the ceiling, the 65-point values
differ from a 257-point rule by between `1.7e-5` and `0.49` relative at single points.

`python tools/manual_recovery_corpus.py --output /tmp/xrr-manual` runs the ten cases
sequentially, saves checkpoints after each published search stage, and writes
`results.jsonl` plus `results.md` with parameters, truth objective, timing, load and
source identity. At most eight local workers are accepted; the runner adds no
outer parallelism. Use `--cases single-150 --resume` to continue an existing saved
checkpoint. Missing checkpoints fail explicitly; continuation time is marked
separately from a fresh run. A failed acceptance returns a nonzero exit status.
Full manual, automatic corpus and statistical verification are scheduled one at
a time on the final commit. These generated inputs remain synthetic evidence.

## Pinned Refnx Benchmark

The development reference is refnx commit
`3d3808f66a14a8200eba020f8dff53f4d1e059bc`. Run the deterministic 500-stack
air-fronting parity benchmark with:

```bash
python tools/verify.py regression --report-dir /tmp/xrr-r23-regression
```

The benchmark covers `0–20` finite layers, `2–5000 Å` thickness, real SLD
`0–150e-6 Å⁻²`, imaginary SLD `0–20e-6 Å⁻²`, and roughness within the
Nevot–Croce parity domain `min(50 Å, 0.30 d_eff)`. It evaluates every point on
the fixed mixed `qz=1e-4–1 Å⁻¹` grid.

Pinned refnx characteristic-matrix Abeles is the primary oracle. Thick,
absorbing stacks can make that matrix backend nonfinite or finite but
numerically inconsistent at low q. Each point is therefore cross-checked
against the same pinned commit's stable public Python Parratt backend; the
Abeles result is used only where both references agree within the approved
tolerance, and the stable result is used elsewhere. No q point is skipped and
this test-only oracle selection never changes production physics. Separate
analytic tests preserve complete complex non-air fronting behavior and the
independence of the local Abeles implementation.

## ORSO Community Validation Suite

The suite is vendored at commit
`6a01b4a4febfc52cd3881d2147c732dd1701bc8e` under `tests/fixtures/orso`, hash
bound by `index.json` and refreshed only through
`tools/sync_orso_suite.py --fetch`. Tests never reach the network.

Eight unpolarised cases are compared. Layer tables are four columns
(thickness, real SLD, imaginary SLD, top-interface roughness). Data files with
fewer than four columns compare the bare Parratt kernel at `rtol=8e-5`; a
fourth column is a pointwise 1-sigma `dQ` and selects the smeared comparison at
`rtol=0.03`. Both values are the suite's own published tolerances.

The smeared cases carry a convention boundary worth stating plainly. The suite
generated its reference data with a resolution kernel truncated at `±3.5σ`, and
all four reference implementations pin that same limit: refnx's `_INTLIMIT`,
refl1d's `linspace(q - 3.5 dQ, q + 3.5 dQ)`, BornAgain's
`DistributionGaussian(0, 1, 21, 3.5)`, and GenX's `resintrange = 3.5`. Our
production smearing in `xrr_fitter.physics.resolution` is deliberately
untruncated, which is the more faithful convolution but disagrees with the suite
by up to `9.0e-02` at deep interference minima, where the tails beyond `3.5σ`
sample regions one to two orders of magnitude brighter than the minimum itself.
The regression module therefore compares the smeared tier through a
transcription of the suite's own truncated quadrature, and separately holds the
untruncated production path to the same `rtol=0.03` at every non-minimum point.
Neither path relaxes a tolerance and no production numerics change.

The suite covers neutron SLD magnitudes near `1e-6 Å⁻²`. X-ray work runs near
`1e-5 Å⁻²` with a different absorption balance, so passing the suite does not
by itself validate the XRR path. The pinned refnx benchmark above, two orders
of magnitude tighter, remains the primary gate.

## Synthetic Recovery Slow Corpus

The reproducible automatic-fitter stage gate lives in
`tests/acceptance/test_synthetic_recovery_corpus.py`. Its optimizer cases are
marked `@pytest.mark.slow`; focused metric and profile regressions remain in
`tests/regression/` and run through `tools/verify.py regression`.

The corpus is fixed by deterministic integer seeds and generates every curve
with the real `instrument_reflectivity()` path before fitting with the real
`fit_dataset()` API. It does not mock optimizer output and does not hard-code
fitted answers. Each case records two different seeds: `seed` drives curve and
noise generation, while `fit_seed` is passed to
`FitConfig.fast(master_seed=fit_seed)` and drives the optimizer seed tree.

### Corpus Definition

Recovery samples:

- Single layer: generation seeds `11000–11019`; fit seeds `21000–21019`.
- Double layer: generation seeds `12000–12019`; fit seeds `22000–22019`.
- Mo/Si periodic multilayers: generation seeds `13000–13019`, spanning
  `10–100` repeats; fit seeds `23000–23019`.
- Oxide/cap stacks: generation seeds `14000–14019`; fit seeds
  `24000–24019`.
- Angle offset, scale, background, and resolution effects: 20 seeds
  `15000–15019`; fit seeds `25000–25019`.
- Footprint truncation with multiple `θ_fp` values:
  - both geometry-locked and released-fit modes use the same 20 generated
    curves and generation seeds `17000–17019`;
  - locked fit seeds are `27000–27019`, and released fit seeds are
    `27100–27119`.
- Mixed Kα:
  - dual-wavelength and monochromatic modes use the same 20 generated curves
    and generation seeds `18000–18019`;
  - dual fit seeds are `28000–28019`, and monochromatic fit seeds are
    `28100–28119`.

Ambiguity and inverse-crime guard samples:

- Deliberately ambiguous low-q curves: generation seeds `16000–16019`; fit
  seeds `26000–26019`.
- Model-error injection: 20 seeds total, 4 per class:
  - microslab interdiffusion gradient interfaces: generation
    `19000–19003`, fit `29000–29003`;
  - non-Gaussian roughness mixture: generation `19010–19013`, fit
    `29010–29013`;
  - undisclosed extra thin oxide layer: generation `19020–19023`, fit
    `29020–29023`;
  - residual Kα satellite line: generation `19030–19033`, fit
    `29030–29033`;
  - mild nonlinear detector response: generation `19040–19043`, fit
    `29040–29043`.

Noise coverage is rotated through the recovery groups so each condition appears
in at least 20 fixed-seed samples:

- no added noise;
- `1%` lognormal multiplicative noise;
- `5%` lognormal multiplicative noise;
- high-angle additive background noise plus `1%` lognormal noise.

### Acceptance Metrics

The slow recovery gate computes medians and 95th percentiles from the generated
truth and fitted best candidate. Point-estimate errors are included only for
parameters whose profile is closed on both sides and whose generating value is
inside the physical fit bounds by at least `5%` of that parameter span. Open
profile intervals are not forced to hit the point estimate, but the profile
range must cover the generating value and the confidence must downgrade from
`可信`. A primary thickness or period profile that is open on both sides is
treated as a continuous family of solutions and classified `多解`.

For each binary periodic block, uncertainty additionally profiles the joint
derived coordinates `component.i.period_a = d0 + d1` and
`component.i.layer.0.fraction = d0/(d0+d1)`. Holding either derived coordinate
fixed reparameterizes the two bounded layer thicknesses into the fixed value
plus its feasible complementary nuisance coordinate, then reoptimizes every
other parameter with the same residual and a chain-rule Jacobian (the physical
model Jacobian remains analytic; only the two-dimensional bounded coordinate
map is differentiated locally). The
slow gate consumes these joint profiles directly; it does not substitute two
independent layer-thickness profiles for period or fraction coverage.

Thresholds enumerated in design §14.3:

- Thickness and period absolute relative error: median `≤2%`, p95 `≤5%`.
- Layer thickness fraction absolute error: median `≤0.02`, p95 `≤0.05`.
- Relative density absolute relative error: median `≤3%`, p95 `≤8%`.
- Roughness for `σ≥2 Å`: median absolute error `≤1 Å`, p95 `≤3 Å`.
- Angle offset absolute error: median `≤0.002°`, p95 `≤0.005°`.
- Scale and background absolute relative error: median `≤5%`.
- Relative resolution for `η≥0.002`: median absolute error `≤0.001`.

The released-footprint spill-angle threshold is median absolute error
`≤0.02°`, p95 `≤0.05°`.

Additional slow-gate checks:

- Ambiguous samples: no sample may be `可信`, and at least `90%` must be
  `多解` or `不可信`.
- Footprint samples: locked `θ_fp` must remain locked, and released `θ_fp`
  must recover the generating spill angle within the corpus gate.
- Mixed Kα samples: the mixed doublet model must satisfy the same recovery
  metrics; monochromatic fits must expose mismatch by confidence downgrade,
  systematic residual/ACF evidence, or both, and must never be a `可信`
  recovery when thickness/period is biased by more than `5%`.
- Model-error samples: no sample may be `可信` while thickness/period differs
  from the generating value by more than `5%`; the residual ACF downgrade must
  fire for at least `70%` of the model-error corpus. This percentage counts
  the production field `result.uncertainty.residual_autocorrelation`, not the
  broader `systematic_residual` flag or a test-only ACF helper. The production
  check sorts fitted residuals by q and examines the first `min(20, N//5)`
  nonzero lags. Each lag sum is standardized by the square root of the sum of
  squared residual products, allowing independent unequal-variance noise. At
  least two absolute scores must exceed 3. The calibrated detector uses the same
  statistic; the model-error corpus acceptance percentage is unchanged.

### Commands

The slow cases use `FitConfig.fast(master_seed=fit_seed)` and retain its
default `local_workers=4`. Local refinement batches and uncertainty profiles
use `ThreadPoolExecutor` through the ordered service task runner. The GUI uses a
separate spawned background job process; that is not a process pool for fitting.
Stage-B/Stage-E differential evolution currently uses its
default single SciPy worker; `local_workers` does not silently change DE
parallelism. Executable/script entry points must use an
`if __name__ == "__main__":` guard, and a frozen GUI entry point must also call
`multiprocessing.freeze_support()` before creating the application.

Strict collection for the default non-slow selection:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -p no:cacheprovider --strict-config --strict-markers -m "not slow" tests/acceptance/test_synthetic_recovery_corpus.py --collect-only -q
```

Strict collection for the slow corpus selection:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -p no:cacheprovider --strict-config --strict-markers -m slow tests/acceptance/test_synthetic_recovery_corpus.py --collect-only -q
```

Fast generation/metric helper checks that do not run the full slow optimizer
corpus:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -p no:cacheprovider --strict-config --strict-markers tests/acceptance/test_synthetic_recovery_corpus.py::test_slow_corpus_definitions_cover_design_contract tests/acceptance/test_synthetic_recovery_corpus.py::test_recovery_metric_helpers_filter_profiles_and_measure_p95 -q
```

Full slow stage gate, expected to be run separately because it may take a long
time:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -p no:cacheprovider --strict-config --strict-markers -m slow tests/acceptance/test_synthetic_recovery_corpus.py -v
```

Pass/fail evidence belongs to the canonical acceptance receipt generated by the
release gate. This algorithm document defines the thresholds but does not copy
a potentially stale run result.

## Stable Public API

Application and GUI code cross the domain boundary only through
`xrr_fitter.api`. The operation surface is:

```text
new_project()
load_project(path)
save_project(project, path)
inspect_sources(project)
select_active_dataset(project, dataset_id)
select_candidate(project, dataset_id, candidate_id)
set_batch_mode(project, mode)
set_expert_mode(project, enabled)
set_workspace_state(project, state)
clear_fit_results(project, dataset_ids)

import_data(path, beam, import_angle_offset_deg, column_mapping)
add_dataset(project, source_path, instrument, display_name, column_mapping,
            import_angle_offset_deg, beam)
remove_dataset(project, dataset_id)
set_fit_mask(project, dataset_id, mask)
set_instrument(project, dataset_id, instrument)
preview_source_update(project, dataset_id, new_path)
accept_source_update(project, preview)

set_structure(project, dataset_id, structure)
describe_parameters(project, dataset_id)
analyze_structure(project, dataset_id)
validate_parameter_settings(definitions, settings)
set_parameter_settings(project, dataset_id, settings)
validate_structure(structure, beam)
validate_sharing_rules(project, rules)
set_sharing_rules(project, rules)
suggest_oxide_layers(structure)
accept_oxide_suggestion(project, dataset_id, suggestion)
record_oxide_decision(project, dataset_id, decision)

preflight_fit(project)
fit_project(project, progress_callback, checkpoint_callback)
run_mcmc(project, dataset_id, candidate_id, config, progress_callback)
start_fit_job(project, checkpoint_path)
start_mcmc_job(project, dataset_id, candidate_id, config)
export_result(result, output_dir, *, formats=DEFAULT_FORMATS)
```

`inspect_sources()` returns an ordered `ProjectValidation` without mutation;
schema/object-graph validation remains an internal construction/save/load
invariant. `load_project()` invalidates stale source-dependent state, while an
explicit source replacement uses `preview_source_update()` followed by
`accept_source_update()`. All other state transitions use their owning
`set_*` operation so invalidation cannot be bypassed by application code.

The persisted `XrrProject` is the declaration and provenance source of truth.
For export, a `ProjectFitResult` is first normalized to its `updated_project`,
then each persisted `dataset.last_valid_result` supplies candidates,
confidence, uncertainty, and reporting arrays. An external result object never
overrides a different persisted graph.

## Parameter Priors

A per-parameter prior is an optional `PriorSpec(kind, parameters)` stored in
`dataset.parameter_priors` beside — never inside — the parameter declaration,
so restoring a parameter's defaults clears its bounds and lock without touching
its prior. Four kinds are supported. `PRIOR_LOG_DENSITY` in `evaluation.py`
gives each kind as an *unnormalized* log kernel; the normalization is applied
separately and numerically (below), so no closed-form `sqrt(2 pi)` constant
appears in the code.

```text
uniform            : log k = 0                                   (parameters: none)
normal(mu, sigma)  : log k = -0.5 ((theta - mu)/sigma)^2
lognormal(mu, sig) : on theta > 0, with x = log theta,
                     log k = -0.5 ((x - mu)/sig)^2 - log(theta)   (-inf at theta <= 0)
soft_range(a,b,s)  : log k = -0.5 (d/s)^2, d = max(a - theta, theta - b, 0)
                     i.e. flat on [a, b] with half-Gaussian tails of width s
```

The `- log(theta)` term of `lognormal` is the change-of-variables Jacobian that
makes its kernel a density in `theta` rather than in `log theta`. `mu`/`sigma`
of `normal` live in physical parameter space; `lognormal` stores `mu`/`sigma` in
log space, so its physical center is `exp(mu)` and its log-space `sigma` is
dimensionless. `soft_range` requires `a < b` and `s > 0`.

**Truncation and renormalization.** Every prior is conditioned on the
parameter's admissible `[lower, upper]` box. `_prior_norm` integrates the
unnormalized kernel over that interval with a deterministic composite
trapezoid grid: every prior gets the same 2049-node base mesh, while localized
normal/lognormal/soft-range features add distribution-aware refinement nodes.
It caches the total mass `Z`; the truncated log density is then
`log k(theta) - log Z` for `theta` in `[lower, upper]` and `-inf` outside. Doing
the normalization numerically on one grid keeps every kind on a single code path
and makes `prior_cdf`/`prior_inverse_cdf` exact inverses by construction. A
prior whose center falls outside `[lower, upper]` is rejected when it is bound
to the parameter definition, not when the `PriorSpec` alone is built; if a
kernel still integrates to a non-positive or non-finite mass, `_prior_norm`
raises rather than returning a degenerate normalization.

**Where the prior enters.** The context compiled for deterministic search stays
prior-free. Persisted priors cross the service boundary as an analysis sidecar;
only then does `with_parameter_priors` copy the parameter definitions into a
temporary analysis context. Parameter priors are summed by
`_parameter_prior_log_density` and added as `+log p(theta)` to
`problem_log_probability`, the robust pseudo-posterior that uncertainty MCMC
samples — they do **not** enter the deterministic least-squares objective, fit
provenance, checkpoint fingerprint, or joint layout, which retain only the data
loss and optional scale prior. The MCMC service first validates the retained fit
against the original context, then supplies the overlaid context to
`run_problem_mcmc`. An empty sidecar returns the original context and contributes
the literal `0.0`, leaving `problem_log_probability` bitwise unchanged.

The parameter panel calls `RANGE_ONLY` **先验范围**: its interval supplies an
MCMC-only `soft_range` prior and does not restrict automatic or manual fitting.
To restrict the deterministic fit, select **自由** and set its lower and upper
bounds. Result publication preserves these original settings and priors.

**Fraction-space priors.** A parameter carrying the `roughness_fraction`
transform is sampled as a fraction of its neighboring thickness, not as an
absolute length. Its prior is therefore stated and evaluated in that same
fraction space; no Angstrom conversion is applied before the density is taken,
which is what keeps the fraction parametrization internally consistent.

**Prior-conflict flagging.** After a fit, a posterior estimate is flagged as
conflicting with its prior when it sits more than `prior_conflict_sigmas`
prior standard deviations from the prior center. The default is `3.0`: a
well-specified prior places roughly 99.7% of its mass within three sigma, so a
posterior beyond that line signals genuine tension between the data and the
prior rather than ordinary sampling scatter, while staying loose enough not to
fire on mild, expected disagreement. The point-estimate path in `report.py`
validates ownership and performs bootstrap, profiles, residual analysis, and
confidence classification with the original context; only the final report
annotation compares the winning `unit_vector` through the sidecar overlay. The
MCMC path in `mcmc.py` runs the same test against the median of the retained
physical samples. `roughness_fraction` is the exception because its prior is
declared in unit-fraction space, so its retained unit samples are summarized
there instead. Computing the median after mapping matters for even sample
counts: nonlinear transforms do not preserve the average of the two central
values.
`prior_conflicts` is informational: it is not profile-selection evidence and
does not change confidence or automatic quality decisions.

**Joint prior-conflict union.** Joint confidence is first computed from the
unaltered global Stage-E ensemble. Once its `candidate_id` is fixed, each
dataset evaluates that candidate's local `unit_vector` against its own sidecar
priors. `JointVariable.members` maps every conflicting
`(dataset_id, parameter_name)` back to the global variable name; duplicates are
removed and the union is emitted in `global_variables` order. This local-first
step is required for shared roughness, whose global
`shared_roughness_physical` coordinate is not any one dataset's prior
coordinate. The report is then copied with the union while the already-computed
confidence and classification evidence remain unchanged.

## Exact Service Objective

For dataset `d`, fitted rows use unweighted physical log residuals:

```text
Delta_di = log10(Rmodel_di + Rfloor_d) - log10(Robs_di + Rfloor_d)
L_C(Delta) = 2 C^2 (sqrt(1 + (Delta/C)^2) - 1)
z_d = (log10(S_d) - log10(S_hat_d)) / tau_S,d       # only when active
J_d = (sum_i w_di^2 L_C(Delta_di) + z_d^2) / N_d
```

`Rfloor_d` is three times the robust high-angle noise: the median absolute
deviation of adjacent steps over the last 20% of valid normalized points, divided
by `0.674 sqrt(2)`. Counts quantize those steps, so in a sparse counting tail at
least half of them can be equal and the median deviation is exactly zero while
counting noise is not. The smallest nonzero deviation, one count for integer data,
is then used, which equals the floor of a one-count median. A tail without any
deviation uses the faintest positive intensity of the scan and the import warns.

When the scale prior is inactive, the `z_d^2` term is omitted completely.
Region weights remain outside the robust argument, so every data point enters
saturation at the same physical threshold `C`.

The single-dataset local solver passes rows as `Delta_di`. Its custom SciPy
loss uses the following data-row values for `z = Delta_di^2` and
`m_di = w_di^2`:

```text
rho0 = 4 m_di C^2 (sqrt(1 + z/C^2) - 1)
rho1 = 2 m_di / sqrt(1 + z/C^2)
rho2 = -(m_di/C^2) (1 + z/C^2)^(-3/2)
```

An active scale-prior row is Gaussian: `rho0=2 z_d^2`, `rho1=2`,
`rho2=0`. Therefore SciPy's `0.5 * sum(rho0)` equals `N_d * J_d`.

For `K` datasets and `N_total = sum_d N_d`:

```text
J_joint = (1/K) sum_d J_d
alpha_d = N_total / (K N_d)
```

The joint local residual vector still contains raw `Delta_di`; its external
row weight is:

```text
sqrt(alpha_d) * w_di
```

For an active prior row:

```text
rho0 = 2 alpha_d z_d^2
rho1 = 2 alpha_d
rho2 = 0
```

Thus `0.5 * sum(rho0) = N_total * J_joint`. Pre-scaling `Delta`, placing
`alpha_d` inside the soft-L1 argument, or using one global `f_scale` changes
the saturation threshold and is not equivalent.

## Joint Global-To-Local Mapping

Joint compilation creates one stable global unit vector. Unshared variables
retain dataset-qualified identities; validated sharing rules map multiple
local variables to one global coordinate. Scattering copies that coordinate
to every member without averaging or clipping. Density/SLD semantics must
match; instrument resolution/footprint sharing additionally requires the same
nonempty `instrument_id` and compatible active modes. Thickness/period,
roughness, angle offset, scale, and all background families remain local.

Every scalar candidate objective is recomputed from the same `J_d` or
`J_joint` formula used for ranking. Joint projected candidates may retain a
global `ranking_objective`; that value does not replace the dataset-local
reporting objective.

## Service Seed Tree

`SERVICE_SEED_TREE_VERSION = 1`. The service root is:

```text
SeedSequence(project.master_seed,
             spawn_key=(SERVICE_SEED_TREE_VERSION,)).spawn(3)
```

The fixed branches are independent, joint, then MCMC. Independent and MCMC
derive dataset children in sorted dataset-ID order; MCMC derives candidate
children in sorted candidate-ID order. Optimizer generations then use
`SeedSequence(runtime_master_seed).spawn(count)`, so scheduling and persisted
project order do not determine the seed identity.

Bootstrap is a current runtime exception rather than an undocumented fourth
service branch. It derives a deterministic uncertainty seed with:

```text
SeedSequence([config.master_seed, 0x554E434552544149]).generate_state(...)
```

It is not the MCMC branch, is not itself produced by `.spawn()`, and is not
reported as an optimizer generation in `FitResult.child_seeds`. Example-data
generation has its own `EXAMPLE_SEED_TREE_VERSION = 1` domain and separate
generation/project seeds.

## Source Freshness And TOCTOU

Relative source declarations are resolved against runtime `base_directory`
only for I/O. Revalidation hashes raw bytes and returns `ok`, `missing`,
`unreadable`, or `hash_mismatch` without rewriting the declared path or hash.

Fitting and export perform two checks: first validate the current source
identity/hash; then read with the persisted beam, offset, and column mapping
and compare the parsed file's raw-byte hash again. A source changed between
those steps is rejected before result publication or export allocation.

In independent mode, non-current input invalidates only the affected dataset
and its candidate selection. In joint mode, one non-current member invalidates
all derived dataset state and all selections because the result graph is one
transaction.

## Checkpoint Publication And Resume

Checkpoint callbacks receive immutable whole-project snapshots. The service
attaches the new checkpoint before invoking user code; a callback exception
therefore keeps the newest resumable evidence and returns an explicit
`checkpoint_failed` result instead of losing state or claiming success.

Resume validates exact data, structure, instrument, parameter-setting and
config fingerprints, candidate IDs/order, stage summaries, consumed seed
ledger, and—when joint—the global layout plus cross-dataset checkpoint
coherence. A mismatch preserves the previous valid result/checkpoint and
returns an untrusted failure. It never silently drops evidence and starts a
fresh fit; joint failure never falls back to independent fitting.

An execution snapshot binds the entry point, search strategy, actual stages,
declared sources and adopted history values to the ordered candidates, seed,
member roles and sharing layout. Resume validates that binding without querying
the current history directory. Old records without replay data are not given
invented identities. A local or multistart solve is not an A-E prefix.

## Export Publication Model

Export preflight validates the persisted project graph, selected candidates,
source freshness, reporting-array shapes, and legal finite/null state before
allocating a run. Export schema version 2 writes one shared
`project_snapshot.xrrproj.json` at the run root. Each dataset's
`fit_result.json` contains only that snapshot's relative path, byte size, and
SHA-256 instead of embedding the complete project. Relative source paths in the
snapshot are resolved to absolute paths, so the snapshot can be loaded directly
with its fit results and selected candidates intact.

`run_info.fit_execution` distinguishes stages actually executed from those
supporting the retained winner. Execution provenance uses anonymous history
identifiers, not paths into the recipe store. Mask digests cover Boolean bytes;
weight digests cover little-endian float64 bytes. Membership in a joint solve,
an isolated retry and eligibility for each layer statistic are separate facts.

Candidate-owned evidence is exported only when its `candidate_id` matches the
explicitly selected candidate. A mismatch omits MCMC seed/diagnostics,
correlation, profiles, SLD bands, ORSO error bars, and covariance, and records an
explicit absence reason. Multi-dataset workbook rows obtain display name,
category, and unit from the owning parameter definition. Trend plots compare
only names present with one identical unit in every dataset and use a separate
y-axis subplot for each unit.

Artifacts are rendered lazily in sorted path order and released after each
write. Files are hashed in bounded chunks, so one shared snapshot plus the
current artifact bounds serialization memory instead of retaining the complete
batch tree. All dataset and root artifacts are written into one private
`.partial-*` sibling directory. `export_manifest.json` is canonical compact
JSON with a trailing LF and records the relative path, byte size, and SHA-256 of
every other artifact. It excludes itself to avoid a recursive self-hash; the
public `ExportManifest` still includes the manifest file's own record. Files and
direct-child directories are then fsynced.

Only after the complete tree is durable is it published by an exclusive,
same-filesystem, no-replace rename to `<UTC timestamp>-<8hex>`. Any exception
removes only the partial directory owned by that call and propagates the
original error. Existing completed runs are never overwritten.

The CLI prints successful export evidence as exactly three stdout lines while
preserving the run directory on line 1:

```text
<run-directory>
manifest: <run-directory>/export_manifest.json
manifest_sha256: <64-character-lowercase-sha256>
```

The GUI completion summary lists every published path with its byte size and
full lowercase SHA-256.
