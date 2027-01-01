# Clay-facing Navier-Stokes research charter

Status: active program charter.

The destination is one of Fefferman's four official statements for the
three-dimensional incompressible Navier-Stokes equation. A checkpoint is not
Clay-facing because it uses fluid mechanics. Its equation, dimension, domain,
data class, and time quantifiers must match the named door.

Primary source: [Fefferman's official problem statement](https://www.claymath.org/wp-content/uploads/2022/06/navierstokes.pdf).

## Scope rule

Every new checkpoint states:

- claim and status;
- Clay door `A`, `B`, `C`, `D`, or `none`;
- the missing implication to that door;
- a result that would falsify the direction;
- evidence level;
- `calibration` or `destination`.
- a common provenance row plus a discriminated track-specific row, so G2-only
  optimizer/scaling fields are never fabricated for exact, dyadic, G3, radial,
  or CAP checkpoints.

Calibration is not destination. Numerical evidence is not a continuum theorem.
A theorem for a modified equation, Euler, two dimensions, a stationary state,
a Galerkin system, a weak-solution class, or a bounded domain does not inherit a
Clay door.

## Current boundary

B259 is the last B-series checkpoint. It studies a stationary, `y`-independent
two-dimensional block of a modified equation. Its Clay door is `none`. There is
no B260.

G1 production attempt A2 passed the full frozen internal calibration on source
revision `66788ae62a1f54bc0eb5627fc2e4a458429ed564`. Two independent
post-publication audits reconstructed the strict report, rehashed all 20
artifacts, and replayed the decisive raw states without finding a false-pass
path. This promotes the periodic numerical instrument to E2 internal
calibration only.

G2 Gate 8A v3 passed its frozen derivative-oracle protocol on source revision
`c5d3785e03b10773b73363ae349248bad7761cb4`. Two independent
post-production audits regenerated its four fixtures and 22 terminals exactly,
rebuilt its 69-row ledger byte-for-byte, rehashed every artifact, and
independently reconstructed every passing scientific gate. This is E2
calibration of the implemented discrete tangent on two fixtures. It is not an
adjoint, projected-gradient, optimizer, scaling, continuum, or Clay result.

G2 Gate 8B v1 ran its exact reverse-stage adjoint and fixed-enstrophy
projected-manifold calibration once on source revision
`d51ee3641769ed0cd729b90a3b0b6fb1ddd4dfe8`. The process returned exit code
`0`, but its canonical checkpoint fails mandatory public replay because the
recorded final status retains four historical staging entries that canonical
replay does not normalize. Two independent postproduction audits classify v1
as `infrastructure_invalid`. A diagnostic-only replay found no second defect,
but it is not registered evidence and does not authorize an optimizer.

G2 Gate 8B v2 passed the repaired one-shot protocol on source revision
`d927028206d40d1b5bd4e9fe533cf9e6eefbfe65`. Its new authorization tag binds
an exact 77-path closure. The sole production process returned exit code `0`,
and two independent auditors each ran the unmodified public replay once on the
published checkpoint. Both replays returned exit code `0` and reproduced the
full archive, graph, evidence, trajectory-digest, 3,346-row ledger, report, and
payload identities without changing a retained byte. This is E2 calibration
of the implemented finite discrete adjoint and fixed-enstrophy manifold
gradient on the frozen fixtures. It is not an optimizer, scaling, continuum,
or Clay result.

The G2 optimizer protocol is now frozen in
the private plan `g2-finite-time-optimizer-gate.md`
at SHA-256
`2c53a413b63d1d359b72a14f48fe5c112ef7e5b7f7246d7e8354ac408055544f`.
Three independent read-only reviews pinned GO to those exact 1,338 lines; the
[preregistration audit](g2-optimizer-preregistration-audit.md) records the
false-pass paths removed. Gate 8C production remains separately unauthorized.

A separate non-production runner has now inspected five accepted projected-H1
ascent steps on the frozen `N=24`, `E0=37`, `T=0.015` sentinel. Its terminal
enstrophy rose from `36.61406810279782` to `38.05088888010808`. Exact
fixed-field transfer to `N=48` and half-timestep reevaluation retained a
positive separation: the temporal objectives were `36.61406810279841` and
`38.05088944810164`, so the gain `1.4368213453032297` exceeded the combined
endpoint uncertainty `5.679941494918239e-7`. The first fixed-field
implementation received NO-GO because fifth-field identity checks occurred
after initial-field PDE work and identical `N=48` inputs were not captured.
Repair `b81a4a9a4ce61dc6f9c6bdaa9bb79c259157cdc8` made all source, target, and
transfer gates fail before any objective call and proved identical raw-byte
reuse. Independent review then returned GO. The complete result SHA-256 is
`a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db`;
the four source/transfer field hashes and full replay record are in the
[preregistration audit](g2-optimizer-preregistration-audit.md). This remains E1
fixed-field numerical reconnaissance, not refined-grid optimization or a
continuum result. The dependent trajectory diagnostics below also remain E1
because their terms and tails have no independent refinement.

The fixed-field trajectory and depletion checkpoint is now sealed at commits
`eaa5646194c056d43703ab8f80695429dc24f48c` and
`2a0ecc84b815f4b5edfce93110d3e0debd3060d2`. Its final result SHA-256 is
`2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69`.
On the frozen `N=48`, `nu=0.01`, `T=0.015`, `dt=0.00025` execution, all
pointwise and even-prefix balance gates passed. The terminal separation
`1.4368213453032297` decomposed into extra accumulated signed stretching
`1.7762043987318958`, extra viscous loss `-0.3393830534287622`, and negligible
initial difference, with closure residual `1.2434497875801753e-13`. Endpoint
`chi_mag` was lower for the fifth field while `chi_cancel` was much larger.
This supports a finite-window cancellation observation, not pressure causation
or a continuum depletion mechanism. The fifth-field enstrophy peak remains at
the terminal sample, and the tail values are record-only. See the
[trajectory audit](g2-trajectory-depletion-diagnostics.md).

An exact E3 counterexample now closes one proposed A/B route. On the true
three-dimensional periodic equation, the packet
[`quartic-strain-pressure-coercivity-no-go.md`](quartic-strain-pressure-coercivity-no-go.md)
proves the quartic strain identity and gives a smooth, real, mean-zero,
divergence-free, lattice-rank-three trigonometric polynomial whose interaction
graph on conjugate mode-pairs is connected, with `N4/(2pi)^3=2038/15` and
`D4/(2pi)^3=774`. Scaling its amplitude
refutes every universal instantaneous `N4(u)<=C nu D4(u)` bound above
`a>C nu (5805/1019)` and gives positive initial quartic-strain growth for the
local smooth solution when `a>nu(5805/1019)`. Here `N4` is total Euler strain
production, not the pressure contribution alone. This is a theorem-level
no-go for one Lyapunov route, not an A/B estimate and not a Clay solution. The
surviving analytic target is a trajectory-dependent signed pressure-alignment
estimate with an explicit Tao averaged-equation negative oracle.

A second exact E3 packet now closes the first scalar Pressure--Riccati version
of that instantaneous target. For `r=R/E`, true Navier--Stokes satisfies
`r'=Qcal_nu-r^2`. The same rank-three witness has
`Qcal_nu(A v)/r(A v)^2=201-3 nu/A`, so every dangerous-region statewise bound
with coefficient `theta<201` fails at large positive amplitude. On the
negative ray, `r_+^2=0` while `Qcal_nu(-A v)` grows like `(268/27)A^2`, so the
literal all-state bound fails for every finite `theta`. This is an exact
instantaneous route elimination, not an A/B estimate or a Clay solution. See
the [proof](../proofs/pressure-riccati-depletion-no-go.md),
[research record](pressure-riccati-depletion-no-go.md), and
[replay packet](runs/pressure-riccati-depletion-no-go/README.md).

That obstruction now persists across a fixed positive interval in rescaled
nonlinear time. Under the exact rescaling \(u_A(t)=A U^{\nu/A}(At)\), the adverse
pressure--Riccati integral is order \(A\), while the proposed constant
allowance is order \(A^{-1}\). Standard local Euler/NS inviscid-limit
continuity preserves the exact strict initial margin on a fixed interval in
rescaled time. Thus the same unweighted estimate fails pointwise and after
integration on \([0,c/A]\). This remains a local route-elimination theorem,
not an A/B bound or a Clay solution. See the
[turnover-window proof](../proofs/pressure-riccati-turnover-window-no-go.md),
[research record](pressure-riccati-turnover-window-no-go.md), and
[replay packet](runs/pressure-riccati-turnover-window-no-go/README.md).

The kinetic-ball endpoint escape is now closed for the same literal all-state
proposal. At fixed amplitude and viscosity, the exact integer-frequency
rescaling

```text
u_(a,n)(t,x)=a V^[a/(nu n)](nu n^2 t,nx)
```

converges locally in rescaled variables to the heat flow from the negative
witness. The exact coefficient `G=Q_nu/E+rP/E=4/27` stays positive while
`r<0`. On `[0,c/(nu n^2)]`, the adverse integral grows linearly in `n`, but
kinetic energy stays in one fixed ball. Hence every fixed endpoint functional
bounded on that entire ball contributes only `O(1)` and cannot repair the
inequality in either orientation. This exact E3 kinetic-ball no-go does not
touch dangerous-region-only, derivative/frequency-sensitive, unbounded, or
history-dependent correctors and is not an A/B theorem. See the
[proof](../proofs/pressure-riccati-kinetic-storage-no-go.md),
[research record](pressure-riccati-kinetic-storage-no-go.md), and
[replay packet](runs/pressure-riccati-kinetic-storage-no-go/README.md).

The dangerous-region subquadratic endpoint escape is also closed. For every
`theta<201`, fix `eta>3/(201-theta)` and use the exact family
`u_n(t,x)=nu*eta*n*V(nu*n^2*t,nx)`. Its positive-source margin remains strict
on a fixed rescaled interval. The adverse physical integral is order `n^2`,
while a fixed storage envelope `M_Z(R)=o(R^2)` is `o(n^2)` because the kinetic
radius is order `n`. This E3 theorem reaches the region `r>0` but leaves the
quadratic `O(R^2)` boundary, derivative/frequency-sensitive storage, histories,
and the Tao discriminator open. It is not an A/B estimate. See the
[proof](../proofs/pressure-riccati-dangerous-subquadratic-storage-no-go.md),
[research record](pressure-riccati-dangerous-subquadratic-storage-no-go.md),
and [replay packet](runs/pressure-riccati-dangerous-subquadratic-storage-no-go/README.md).

The quadratic endpoint boundary is now closed under the natural local
boundedness hypothesis. A large-cube Følner cutoff first turns the strict
periodic witness into one fixed compactly supported Euclidean witness; the
zero mean of the pressure-Poisson source closes the nonlocal pressure-Hessian
limit. Periodizing that fixed packet on expanding tori and pulling it back to
the fixed box gives a Jacobian `n^-3`. Kinetic energy is therefore `O(n^-1)`
while the dangerous pressure--Riccati integral is `Omega(n^2)`. Both endpoint
orientations fail for every fixed storage uniformly bounded on one local
`L2` ball, including arbitrary locally L2-bounded quadratic coefficients.
This is an analytic E3 route elimination with machine-replayed source and
covariance, not a continuation estimate or an A/B theorem. See the
[proof](../proofs/pressure-riccati-localized-dangerous-storage-no-go.md),
[research record](pressure-riccati-localized-dangerous-storage-no-go.md), and
[replay packet](runs/pressure-riccati-localized-dangerous-storage-no-go/README.md).

The local-topology boundary is now sharper. The exact two-scale source
`w=v-(1/6)v(3x)` has `r=7/45>0` and viscosity-side
`G=194/135>0`. For every fixed finite `theta` and `0<=s<5/2`, choose
`max(0,s-1/2)<alpha<2` and `eta_n=n^-alpha`. After one frozen compact
localization, the adverse integral is `Omega(n^(2-alpha))`, while both
endpoint `H^s` norms are `O(n^(s-1/2-alpha))` and tend to zero. Neither
endpoint orientation can therefore be repaired by a single n-independent
functional uniformly bounded on one whole local `H^s` ball. This includes
energy-, enstrophy-, and palinstrophy-based endpoint terms. The exponent
window closes at strong `H^(5/2)`. This is an analytic E3 route elimination,
not a continuation estimate or an A/B theorem, and its leading sign is
viscosity-side rather than a true-pressure structure that passes the Tao
filter. See the [proof](../proofs/pressure-riccati-hs-storage-no-go.md),
[research record](pressure-riccati-hs-storage-no-go.md), and
[replay packet](runs/pressure-riccati-hs-storage-no-go/README.md).

The [strong-H5/2 sharpness theorem](../proofs/pressure-riccati-hfivehalf-sharpness.md)
shows that this ceiling is genuine. The normalized stretching rate obeys
`|r(u)|<=C||u||_(H^(5/2))`, and the exact identity is
`r'=Qcal_nu-r^2`. Hence `Z=r` is a locally strong-`H^(5/2)`-bounded endpoint
corrector for every `theta>=1` on dangerous-region intervals. That coefficient
range supplies no regularizing Riccati damping. For the useful range
`theta<1` and `C0=0`, the uncancelled object is exactly
`(1-theta) integral r_+^2 dt`; for `C0>=0`, it is the only positive
nonconstant residual. The main line is now a pressure-specific control of that
history which fails under an averaged sibling and closes a named continuation
criterion.

The frozen G2 post-horizon campaign and its public replay completed all twelve
fixed-field runs through `T=0.12`. Every instantiated run-level numerical and
resolution gate passed, but the accepted field retained strictly positive
`dE/dt` at the terminal sample. None of the six accepted-field runs contained
the preregistered positive-to-nonpositive peak bracket, so the event-dependent
aggregate gates were not instantiated and the campaign status is
`candidate_scientific_failed`. This is an E1 public-replayed negative result,
not evidence of a singularity, regularity, or even the absence of a later
peak. See the [checkpoint result](g2-post-horizon-scientific-failure.md).

The [next locator](g2-accepted-field-peak-location-reconnaissance.md) is only a
reviewed design contract: one accepted-field `N=48` trajectory through
`T=0.20`, used to select a possible event window for a later preregistered
refinement campaign. It is not executable or frozen until its implementation,
tests, exact command, commit, and hashes exist. The parallel exact-analysis
checkpoint is now either a strong-`H^(5/2)` or history corrector with a named
true-pressure discriminator. Endpoint correctors locally bounded below that
topology, and the universal instantaneous scalar Riccati version, have been
falsified exactly.

Separately, the
[nested-window criterion](../proofs/nested-window-door-d-criterion.md) proves
a conditional Door-D implication. If one exact maximal smooth periodic
Navier--Stokes trajectory has localized energy-transfer efficiencies
`eta_j`, scale ratio `m`, and normalized durations `tau_j` satisfying
`limsup_J product_(j<J)(m eta_j)=infinity` and
`sum_j tau_j m^(-2j)<infinity`, then its maximal smooth time is finite. The
proof is complete; the all-generation recurrence hypotheses are not known for
any Navier--Stokes trajectory. The
[bridge record](post-horizon-theorem-bridge.md) isolates that missing
construction.

Current evidence status:

```text
G1: passed; E2 internally calibrated periodic solver; Clay door none
G2 Gate 8A: passed; E2 discrete derivative calibration; Clay door none
G2 Gate 8B v1: infrastructure invalid; public replay failed; Clay door none
G2 Gate 8B v2: passed; E2 discrete adjoint/manifold calibration; Clay door none
G2 Gate 8C/9A plan: frozen; E1 protocol evidence; Clay door none
G2 N24 ascent: reproduced; E1 non-production finite-dimensional observation
G2 N24-to-N48 fixed fields: spatial/timestep components passed; E1 only
G2 trajectory/depletion diagnostic: passed; E1 fixed-field evidence only
G2 post-horizon peak/refinement: E1 public-replayed negative through T=0.12
G2 accepted-field T=0.20 locator: reviewed design only; not executable or frozen
G3: metric design draft; no frozen protocol or evidence
Quartic strain coercivity: exact E3 no-go for one universal instantaneous bound
Pressure--Riccati: exact E3 no-go for every finite theta in the literal bound;
                  its r>=0 restriction also fails below theta=201;
                  fixed endpoint storage bounded on the kinetic ball also fails;
                  dangerous-region subquadratic endpoint storage also fails;
                  locally L2-bounded dangerous-region endpoint storage also fails
Nested-window Door-D criterion: proved conditional implication; recurrence open
A/B pressure-alignment bound: no evidence; derivative/frequency/history target open
Door D: no evidence
Clay solution: open
```

## Track D: dynamic periodic cascade

This track uses the unmodified, time-dependent three-dimensional equation on
`T^3`. It does not apply to door C.

Destination scope line:

```text
Door D, current destination evidence none. Missing implications: construct one
fixed smooth periodic datum and one solution of the unmodified Navier--Stokes
equation; prove
cutoff-uniform convergence of the numerical stages to that solution; prove
every generation occurs on that one trajectory with finite accumulation time;
and deduce divergence of a named continuation-controlling norm. Increasing-
generation observations across different E0 values do not supply this bridge.
```

DNS sees finitely many generations. Its strongest possible output is a
resolution-stable trend with numerical evidence.

### G1 internal identity/refinement calibration

G1 must pass before G2 or G3 counts.

The frozen headline gates are:

- `128^3` Taylor-Green trajectory on `[0,2pi)^3` with `nu=0.01`, fixed
  `dt=0.0025`, and `T=8`, so the trajectory passes through an interior
  enstrophy maximum rather than stopping in its initial transient;
- strict componentwise one-third dealiasing;
- the conventions `K=(1/2) integral |u|^2`,
  `E=(1/2) integral |omega|^2`,
  `S=integral omega_i omega_j partial_j u_i`, and
  `P=integral |grad omega|^2`, with fourth-order composite-Simpson prefix
  quadrature and the nonvacuous normalized residuals frozen in the mainline
  plan;
- kinetic-energy and enstrophy prefix budgets each below one percent;
- direct diagnostic recomputation at deterministic fixtures and every saved
  state;
- diagnostics at every accepted-step endpoint, durable states every two steps,
  fourth-order composite-Simpson prefix quadrature using accepted endpoints
  only, and CFL evaluation at every RK stage;
- timestep and `64^3` versus `128^3` spatial refinement;
- a separate `nu=0`, `N=24`, `T=0.2` normalized connected rank-three helical-
  network test at steps `0.01`, `0.005`, and `0.0025`, in which nonzero-helicity
  and kinetic-energy defects either lie below `256 eps_machine` invariant-
  scaled floors or converge at observed order at least `3.5`;
- Lu-Doering ratio never above one using
  `E=(1/2)||omega||_2^2`, box `[0,2pi)^3`, and the exact denominator
  `(27/(8 pi^4 nu^3))E^3`, labeled as a safety tripwire rather than a
  discriminating validation;
- nonlinear-exercise gates: an interior peak, `E_peak/E(0)>=1.6`, a sign change
  of `dE/dt`, and at least one percent of peak enstrophy outside the initial
  `|k|^2=3` shell;
- deterministic source, parameters, samples, raw outputs, and hashes.

The executable pass criteria live in
[the mainline plan](../../../plans/clay-navier-stokes-mainline.md). A printed
endpoint derivative compared with a multi-step finite-difference window is not
an enstrophy-budget gate.

Falsifiers: nonzero adversarial cutoff alias, either budget at or above one
percent, failed direct identity, failed temporal order, failed spatial tolerance,
failure to exercise nonlinear transfer, nonfinite state, an unresolved frozen-
step CFL ceiling, or a Lu-Doering ratio above one.

Clay door: `none`. Classification: `calibration`.

Production attempt A2 passed every frozen gate. Its canonical report is
`research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json`;
the report-file SHA-256 is
`6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf` and
its embedded payload SHA-256 is
`920fb4697377d45cf0fabad97a34d76b5b0d13b31ec81824bf30f7131a68113a`.
The run used seven single-threaded workers and published approximately 84 GiB
of local raw evidence. The main `128^3` trajectory reached its saved-state
enstrophy maximum at `t=4.885`, with `E_peak/E(0)=1.7300551077321664` and
peak off-shell fraction `0.8182032596351546`. This passes the preregistered
`1.6` gate; it does not satisfy, and is not claimed to satisfy, a factor-two
gate. Worst observed CFL, relative divergence, derivative-identity mismatch,
kinetic budget, enstrophy budget, and Lu-Doering ratio were respectively
`0.050929581789406514`, `6.730576898714935e-17`,
`2.7108587738347345e-14`, `3.3057041203224e-12`,
`5.1021044435362204e-12`, and `4.891668369382795e-10`.

A1 remains recorded as an infrastructure failure with no scientific verdict.
A2 does not establish cutoff-uniform convergence, infinitely many cascade
generations, singularity formation, or any Clay case. Its falsifiers remain a
report/schema/hash/replay discrepancy or any recomputed frozen gate failure.

This is an internal identity/refinement calibration, not a claimed digitized
reproduction of the historical Brachet curve. Such a claim requires a hashed
source table, matched normalization, interpolation rule, and tolerance.

### G2 calibration

The
[Ayala-Protas instantaneous-extreme study](https://arxiv.org/abs/1605.05742)
is the constrained instantaneous-optimization predecessor; it is not a passed
G2 gate. Reproducing its large-branch `R(u)` fit requires a separate G2a
protocol. The
[Kang-Yun-Protas finite-time study](https://arxiv.org/abs/1909.00041) supplies
the adjoint optimization and the reported
`max E(T) ~ (0.224+-0.006) E0^(1.490+-0.004)` fit. It requires a checked
adjoint, `E0_j=100*10^(j/5)` for `j=0,...,5`, a frozen `T` scan and optimizer
ledger, resolved peaks using the largest completely retained isotropic ball,
refinement at every fitted point, and the preregistered base-10 OLS gates in the
mainline plan. G2 runs on the sources' periodic unit cube `[0,1]^3` with
`nu=0.01`, their integral conventions, and Fourier wave numbers `2pi k`; the
normalization-dependent source coefficients are not applied to the G1
`[0,2pi)^3` box. The retained maximum is the largest among preregistered
algorithmic outputs, never a certified global maximum.

Falsifiers: failed gradient check, incomplete decade or ledger, unresolved
isotropic peak or spectral tail, fit outside the frozen slope and prefactor
tolerances, or refinement-sensitive scaling.

Clay door: `none`. Classification: `calibration`.

Gate 8A v3 passed before optimizer development. Its canonical report is
`research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-report.json`;
the external report SHA-256 is
`0afa426007c9f8ab823c81d53e43e23d2cb391387f041f5c69d1f7b077803e39`
and the embedded payload SHA-256 is
`a941e36ed16a6ccdcfb4847cf096b0c6e0c19e1212ca96a8ff5731301f6849ec`.
The primary `epsilon=1e-4` centered-difference/tangent relative error is
`5.275611241466044e-10`; nonlinear state and tangent refinement orders are
`4.000591252764313` and `4.000076782964584`. All 16 component verdicts,
the aggregate verdict, and the exact 69-row ledger pass. See
`research/g2-gate8a-v3-production.md` for the retained false-pass repairs,
artifact hashes, audits, and scope.

Gate 8A's immediate missing implication was the independent reverse-stage
adjoint and fixed-enstrophy projected-manifold gradient check required before
any optimizer run. Gate 8B v2 now supplies that finite discrete calibration:
its report SHA-256 is
`756ed0a746a9d9f1379036d79e3150a493e11520195e4e90d370e4aec2f72267`,
its embedded payload SHA-256 is
`0a18cd8db215495e50fead0a1a408401233aa0f94bb39dd6979f5ee7bb25da5b`,
and all 3,209 mandatory ledger gates pass. The narrowest passing mandatory
margin is `9.791554068929708e-13` at
`gate:g2-adjoint-dt-2p5e-4:unit_shear_target`. Two independent public replays pass
on unchanged retained bytes. See `research/g2-gate8b-v2-production.md`.

Gate 8B v2's missing implication is now a separately preregistered optimizer
that reproduces the published finite-time extreme-vortex result across the
frozen `E0` range with spatial and temporal refinement. It remains falsified
by any schema, source, runtime, authorization, hash, exact-coefficient, ledger,
sign, margin, verdict, or replay discrepancy. Passing Gate 8B does not weaken
the full G2 falsifiers above and does not authorize an optimizer run without a
new frozen plan.

The bounded five-step reconnaissance now also has a sealed trajectory-level
audit on its two fixed `N=48` transferred fields. All 61 endpoint gates and 30
even Simpson prefixes per trajectory pass. Terminal enstrophies are
`36.61406810279841` and `38.05088944810164`; the extra
`1.4368213453032297` is accounted for by extra integrated signed stretching
`1.7762043987318958` and extra viscous loss `-0.3393830534287622`, up to
`1.2434497875801753e-13` closure. The larger endpoint distinction is reduced
sign cancellation, not larger `chi_mag`. The accepted field still peaks at the
terminal horizon, so this does not define a generation. Evidence remains E1
and Clay door `none`. The next falsifier is loss of the peak/cancellation
interpretation under a preregistered post-horizon spatial and timestep
refinement. See the
[sealed fixed-field trajectory audit](g2-trajectory-depletion-diagnostics.md).

### G3 destination measurement

For every preregistered parent-child stage, report:

- `eta_n`, child-band kinetic energy divided by parent-band kinetic energy,
  together with signed nonlinear spectral transfer into the child band;
- `tau_n=(t_(n+1)-t_n)/(ell_n^2/nu)`, with `ell_n=2pi/kappa_n`;
- `sigma_n`, normalized parent-child velocity correlation after the frozen
  scale-two, translation, and cubic-symmetry transformations.

The initial band convention is
`B_n={k:2^-1/2 kappa_n<=|(2pi/L)k|<2^1/2 kappa_n}` with
`kappa_n=kappa_0 2^n`; adjacent centers differ by a factor of two. Report every
stage, the trend with generation and `E0`, event-selection sensitivity,
timestep refinement, and spatial refinement.

The event, interpolation, tie-breaking, signed-transfer, scale-two map,
correlation, translation, cubic-symmetry, trend, and refinement rules are not
yet frozen. On the torus `x -> x/2` is not a canonical same-domain resampling.
Task 10 must choose and test a windowed local dilation or an exact Fourier remap
with an odd-sublattice rule before any `sigma` value is reportable. Current
numeric thresholds are proposals, not pass gates.

Prospective falsifiers, activated only after Task 10 freezes the protocol: no
stable half-scale child, violation of the frozen transfer/time/similarity trend
inequalities, too few resolved stages, or loss under the frozen refinement
denominator.

Clay scope: the destination scope line above. Classification: `destination`.

## Track A/B: depletion discovery

The required output is not a small numerical exponent. It is an identity or
estimate specific to the true Navier-Stokes bilinear form that controls a
Clay-eligible continuation norm.

### Tao negative oracle

[Tao's averaged equation](https://arxiv.org/abs/1402.0290) blows up while
retaining the energy cancellation. Every proposed A/B estimate must:

1. name an algebraic or geometric property of the true `P((u.grad)u)` that the
   averaged operator lacks;
2. show where that property enters the estimate;
3. fail if applied unchanged to the averaged blowup equation;
4. imply control of a known Clay-eligible continuation norm if closed.

Falsifier: the argument uses only energy cancellation and harmonic estimates
shared by the averaged equation, or applies unchanged to its blowup solution.

### Controlled homotopy

The formal convex family

```text
B_theta=(1-theta)B_avg+theta B_true
```

preserves energy cancellation. The first executable pipeline calibration is a
frozen Katz-Pavlovic/Cheskidov dyadic model and a finite cascade prefix. It is
not Tao's operator and cannot discharge the mandatory Tao-specific negative
oracle. The full Tao `R^3` operator is a stretch target. A finite-dimensional, energy-
canceling viscous truncation remains globally bounded and cannot reproduce the
continuum blowup.

A numerical transition is recorded only as
`theta_star(N,h,T,u0,nu,operator_path,detector)`, a path- and window-dependent
finite-dimensional amplification transition. It is not a blowup threshold.

Both endpoints must act on one stated space and pass independent energy-
cancellation checks. A dyadic-to-shell-to-NS ladder is calibration, not a
homotopy. Data and `theta` are continued together. At least two energy-
preserving parameterizations and structured ablations of
`B_true-B_avg` are required because the scalar `theta` turns on every difference
term at once.

Falsifiers: loss of energy cancellation, failure of the preliminary dyadic
prefix or of any later explicitly named averaged-operator prefix, transition
drift under resolution or horizon, dependence on one parameterization, or no
continued branch of initial data.

Before a Tao-to-NS interpolation is executable, freeze the exact averaged
operator, averaging measure, Schwartz datum, viscosity, `R^3` tail
discretization, and finite-generation observable. G1's periodic solver does not
validate this machinery, and no NS conclusion follows without a separate
operator-perturbation stability theorem.

Clay door: `none`. Classification: `calibration for A/B discovery`.

Even without a Tao simulator, every promoted A/B candidate must analytically
name the true-NS property absent from Tao's averaged operator and show where its
derivative argument fails for that operator. The dyadic stage may calibrate the
pipeline and reject candidates, but it cannot promote one past this filter.

### Pressure-Hessian candidates

With `G_ij=partial_j u_i`, use the exact velocity-gradient equation

```text
D_t G=-G^2-Hess(p)+nu Delta G,
Delta p=-tr(G^2).
```

Restricted Euler discards viscosity and the deviatoric nonlocal pressure
Hessian, not the isotropic pressure term. Define
`Q_G=-(1/2)tr(G^2)`, `R_G=-(1/3)tr(G^3)`, and
`H_p_dev=Hess(p)-(1/3)(Delta p)I`. Candidate functionals may use strain,
vorticity, these invariants, and `H_p_dev`.

The first exact candidate has already been falsified in its universal
instantaneous form. With `S=sym(G)`, `Omega=skew(G)`, and

```text
F4=(1/4) integral |S|^4,
N4=-integral |S|^2 S:(S^2+Omega^2+H_p_dev),
D4=integral [|S|^2 |grad S|^2+2 sum_j (S:partial_j S)^2],
```

true Navier--Stokes gives `dF4/dt=N4-nu D4`. The exact packet at commits
`bd6d6eb` and `d9b0582` supplies a smooth full-three-dimensional periodic
field with `N4/(2pi)^3=2038/15` and `D4/(2pi)^3=774`, hence refutes every
finite-coefficient statewise `N4<=C nu D4` estimate by amplitude scaling.
`N4` is the total Euler strain production, not the pressure term in isolation.
The falsified candidate is therefore retired. A replacement must be signed,
trajectory-dependent, strong enough to control a continuation norm, and must
fail for Tao's averaged operator for a named true-equation reason. See the
[proof](../proofs/quartic-strain-pressure-coercivity-no-go.md),
[research record](quartic-strain-pressure-coercivity-no-go.md), and
[replay packet](runs/quartic-strain-pressure-coercivity-no-go/README.md).

```text
Claim: no finite universal C makes N4(u)<=C nu D4(u) hold at every smooth
       periodic state.
Status/evidence: E3 exact theorem at a certified initial instant.
Clay door: none.
Missing implication to A/B: no trajectory-dependent or time-integrated
                            estimate controlling a continuation norm.
Falsifier: an exact identity, witness, artifact-hash, or clean-replay failure.
Classification: route-elimination calibration, not destination.
```

The next scalar Riccati candidate has also been falsified in its universal
instantaneous form. With `E=(1/2) integral |omega|^2`,
`R=integral omega^T S omega`, `P=integral |grad omega|^2`, and `r=R/E`, define

```text
Q_p = integral omega^T (S^2-Hess(p)) omega,
Q_nu = 2 integral Delta(omega).S omega
       + integral omega^T Delta(S) omega,
Qcal_nu = (Q_p+nu Q_nu)/E + nu r P/E.
```

The exact identity is `r'=Qcal_nu-r^2`. On the certified positive-amplitude
ray, `Qcal_nu/r^2` tends to `201`, excluding every `theta<201` statewise bound
on `r>=0`. On the negative ray, `r_+^2=0` and `Qcal_nu` is positive and
quadratically unbounded, excluding the literal all-state
`Qcal_nu<=theta r_+^2+C0 nu^2 lambda1^2` proposal for every finite `theta`.
See the [exact proof](../proofs/pressure-riccati-depletion-no-go.md),
[research record](pressure-riccati-depletion-no-go.md), and
[replay packet](runs/pressure-riccati-depletion-no-go/README.md).

```text
Claim: the literal instantaneous r-positive-part Riccati bound fails for every
       finite theta; its r>=0 restriction fails for every theta<201.
Status/evidence: E3 exact theorem at certified initial instants.
Clay door: none.
Missing implication to A/B: no trajectory-dependent or time-integrated
                            signed corrector controls a continuation norm.
Falsifier: an exact identity, witness, artifact-hash, or clean-replay failure.
Classification: route-elimination calibration, not destination.
```

The exact pressure-Hessian maximum-strain prefilter is now sealed.  With

```text
A_ij=partial_j u_i,  Q=-tr(A^2)/2,  R_A=-tr(A^3)/3,
Hdev=Hess(p)-(2Q/3)I,  X=|S|^2/2,
Pi=S:Hdev,  Xi=(S^2+Omega^2):Hdev,
```

the true pressure equation and material identities are

```text
Delta p=2Q,
D_t Q=-3R_A+Pi-nu tr(A Delta A),
D_t R_A=(2/3)Q^2+Xi-nu tr(A^2 Delta A),
D_t X=B-Pi+nu Delta X-nu|grad S|^2,
B=-tr(S^3)-(1/4)omega^T S omega.
```

For `V=4Q^3+27R_A^2`, the restricted-Euler cubic terms cancel exactly; the
true evolution retains the pressure-anisotropy and both distinct viscous
trace contractions.  The deviatoric Hessian has the structured nonzero curl

```text
partial_k Hdev_ij-partial_j Hdev_ik
  =(2/3)(delta_ik partial_j Q-delta_ij partial_k Q),
```

whereas the full Hessian is row-curl-free.  The six-mode exact control has a
certified global strain maximum `X=18`; complete convolution gives
`Q=-16`, `R_A=-24`, `Pi=-56/3`, `Xi=-256/3`,
`D_t^Euler V=53248`, `B=-68`, and `D_t^Euler X=-148/3` there.  The
nilpotent shear guard has arbitrarily large strain but
`Q=R_A=V=Hdev=B=Pi=0`, so no ratio based only on those invariants can be a
continuation diagnostic.

The analytic part isolates the exact missing statement.  If, on a maximal
smooth interval, every spatial maximizer of `X` obeys

```text
max_[x in M(t)] [B-Pi]_+ <= a(t) Phi(Y(t)),
Y(t)=max_x X(t,x),
```

where `a` is nonnegative and integrable with a bound external to `Y` and the
target norm, and `Phi` is a positive nondecreasing Osgood modulus, then the
maximum Dini lemma gives `D^+Y<=a Phi(Y)`.  Osgood comparison bounds `Y`, hence
controls `L1_t Linfinity_x` strain and continues the solution.  The packet
does not prove this all-data maximum-point hypothesis and defines no averaged
or Tao operator.  Its mathematical, certificate-file, and evidence-summary
SHA-256 values are
`62a54ab9612c96369097ae3aae701fb254819db9cfd6dfbdc4216453340c7d6f`,
`67c98f87a62013b6e4083344d0cb58a0df543a41ea50682052df29d2915a11ff`, and
`89568049a0538ef5e05932e5a63f7d4c916a33cbc9b97b9ee7b59a83e1e77c37`.
See the [proof](../proofs/pressure-hessian-maximum-strain-discriminator.md),
[research record](pressure-hessian-maximum-strain-discriminator.md), and
[replay packet](runs/pressure-hessian-maximum-strain-discriminator/README.md).

```text
Claim: the true pressure closure and maximum-strain identities are exact, and
       the displayed all-maximizer Osgood hypothesis would continue every
       smooth periodic solution satisfying it.
Status/evidence: E3 exact finite-Fourier prefilter plus an analytic conditional
                 theorem; hostile math/code/provenance review clean.
Clay door: none.
Missing implication to A/B: prove the noncircular maximum-point hypothesis for
                            all smooth data and make it fail on a precisely
                            defined averaged sibling for a named true-NS reason.
Falsifier: an exact closure/sign/hash/replay failure, an actual maximizer that
           violates a proposed bound, circular dependence of a(t), or
           unchanged validity for Tao's averaged operator.
Classification: exact discriminator and conditional criterion, not destination.
```

Future pressure candidates must now contain a trajectory-dependent variable,
a time-integrated cancellation, or a different functional. Merely replacing
`r^2` by `r_+^2` does not survive the negative-amplitude witness.

Every candidate passes, in order:

1. dimensional, symmetry, and Navier-Stokes scaling checks;
2. a proved spacetime inequality controlling a predeclared continuation norm,
   such as a precisely specified Serrin `L^q_t L^p_x` norm with `p>3` and
   `2/q+3/p<=1`;
3. the Tao negative oracle;
4. exact differentiation under the true Fourier nonlinearity;
5. adversarial rational finite-Fourier counterexample search;
6. an analytic or interval proof if the finite tests survive.

A finite-support pass means only that the search found no counterexample.

Falsifiers: an exact sign-changing field, no coercivity, circular control of the
target norm, or unchanged validity for the averaged operator.

Clay door: `A` or `B` only after a complete all-data estimate on the matching
domain. Until then: `none`.

### Generate and verify

Candidate generation uses a typed grammar of invariant scalar functionals.
Candidates are rejected deterministically by the filters above. Survivors expose
a human proof obligation. Information-theoretic proposals remain parked until a
PDE quantity and inequality are defined.

Recent machine-discovery systems show that symbolic Lyapunov candidates and
counterexample loops are practical for low-dimensional ODEs; they do not supply
a PDE or Navier-Stokes proof. See
[Zou et al., "Analytical Lyapunov Function Discovery: An RL-based Generative
Approach," ICML 2025](https://openreview.net/forum?id=rqOlUTnKWh).

## Track C/D: profile certification and discovery

The calibration sequence is:

1. build the radial `R^2` Euler spectral/CAP calibration needed to construct
   the Vishik instability used behind the
   [Albritton-Brué-Colombo theorem](https://arxiv.org/abs/2112.03116). The
   cited sources do not supply a ready-made numerical eigenpair, so this is new
   construction; it needs its own analytically sourced radial-vortex benchmark
   and does not depend mathematically on G1;
2. reproduce one three-dimensional axisymmetric Euler-with-boundary computer-
   assisted profile and the published weighted estimates from
   [Chen-Hou analysis](https://arxiv.org/abs/2210.07191) and
   [rigorous numerics](https://arxiv.org/abs/2305.05660);
3. only then open discovery of a three-dimensional viscous profile.

The second step is the year-scale long pole. Public verification code was not
located in the checked primary author/paper records as of 2026-09-02, so its
scope remains provisional. It does not require a linearized spectrum unless the
selected source version publishes one.

The first two steps are calibration and have Clay door `none`. No published
Clay-eligible viscous profile is assumed. An eligible candidate must name door C
or D from its domain and must be discretely self-similar, non-self-similar, or
outside the hypotheses of the classical exact-self-similar exclusions.

Falsifiers: failure of an explicitly sourced calibration, wrong equation or
domain, a candidate inside a no-go class, failure of a predeclared finite-
codimension proof architecture, failed residual contraction, or a quantitative
viscous estimate that rules out the candidate.

## Compute rule

The 32-core, 128-GB workstation is used only after the analytic, diagnostic,
refinement, provenance, and falsifier gates are frozen. More compute changes the
number of resolved generations. It does not change the evidence ceiling.
