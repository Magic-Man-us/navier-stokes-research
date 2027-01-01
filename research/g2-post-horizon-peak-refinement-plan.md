# G2 fixed-field post-horizon peak refinement preregistration

Status: frozen before implementation and before any post-horizon numerical
trajectory.

Date: 2026-09-05.

## Question and claim ceiling

This checkpoint asks one narrow question. Starting from the two exact fields
sealed by the G2 fixed-field trajectory diagnostic, does the accepted
iteration-5 field reach a resolved interior enstrophy maximum after
`T=0.015`, and does the previously observed reduction in signed-stretching
cancellation remain stable under independent spatial and timestep
refinement?

The strongest possible positive conclusion is:

```text
Claim: two named smooth trigonometric initial fields have a resolution-stable
       family of strict-dealiased IFRK4 approximations through a qualified
       Hermite-estimated interior enstrophy event, with the reported balance
       and cancellation diagnostics.
Status/evidence ceiling: E2 resolution-stable spectral evidence.
Clay door: none.
Classification: calibration reconnaissance.
```

Even a complete pass is not a refined-grid optimization, convergence of a
continuum Navier--Stokes solution, a causal pressure-depletion result, a
cascade generation, singularity evidence, a regularity estimate, or a Clay
result. In particular, `eta`, `tau`, and `sigma` remain literally undefined.
This checkpoint contains no parent/child structure segmentation, half-scale
localization, spatial registration, rescaling, shape-correlation rule, or
repeatability rule from which a cascade generation could be inferred.

The implementation must not run a post-horizon trajectory until this plan,
its implementation, its frozen configuration, and its tests are committed.
Changing a number or a selection rule below after inspecting post-horizon
output opens a new checkpoint; it cannot repair this one.

## Authoritative inputs

The runner must reproduce and require these upstream identities before the
first PDE step of any new hierarchy member:

| Object | Required SHA-256 |
| --- | --- |
| N=24 reconnaissance result | `dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b` |
| N=48 fixed-field reevaluation result | `a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db` |
| N=48 trajectory diagnostic result | `2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69` |
| initial N=48 integrated state | `4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d` |
| accepted iteration-5 N=48 integrated state | `f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa` |

Before any step of a new hierarchy member, the public runner must call the
sealed old diagnostic path, serialize its strict result in memory, recompute
its SHA-256, and require
`2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69`.
The implementation exposes a monotone new-hierarchy-step counter. A
corruption test changes each old authority in turn and proves that the counter
remains zero. The first counted step has left endpoint `t=0`; it may not begin
until the old diagnostic replay and all input preflights have passed. The old
replay performs its own sealed short integrations as validation work; those
steps are not counted as part of the twelve new trajectories.

The N=48 runs start from those two integrated-state arrays exactly. The N=96
inputs are constructed only by mapping every signed N=48 Fourier mode to the
same signed N=96 mode and filling every other coefficient with positive
binary64 zero. The mapping must preserve every embedded complex128
coefficient bit for bit. It must not normalize, optimize, smooth, interpolate,
or otherwise change a coefficient. The preflight records the raw N=96 embed
hash and the hash after the first target-grid Leray projection, and verifies
exact zero outside the embedded support.

Every trajectory is integrated afresh from `t=0`. No run may restart from,
splice onto, or trust a serialized `t=0.015` state. Before each integration,
the raw and projected inputs must pass the existing finite, shape, dtype,
layout, exact-zero-mean, exact-dealias-mask, Hermitian, divergence, and
initial-enstrophy gates. The implementation must also establish that all three
timestep variants at a fixed grid use identical initial-state bytes.

## Frozen equations and normalization

The domain is the unit periodic cube `[0,1)^3`, Fourier wave numbers are
`2*pi*k`, the viscosity is `nu=0.01`, and the initial enstrophy target is
`E(0)=37`. The solver is the existing fixed-step integrating-factor RK4 map.
Every stage and terminal state is Leray projected and uses strict
componentwise dealiasing

```text
abs(k_i) < N/3,  i=1,2,3.
```

All numerical-library thread variables equal one before NumPy is imported.
Parallelism is across independent processes only. The report restores the
canonical ordering specified below, independent of worker completion order.

For a projected Fourier state, let `V=1` and define

```text
K = (V/2) sum_k |u_hat(k)|^2,
omega_hat = i kappa cross u_hat,
E = (V/2) sum_k |omega_hat(k)|^2,
H = V Re sum_k conj(u_hat(k)) dot omega_hat(k),
P = V sum_k |kappa|^2 |omega_hat(k)|^2.
```

On the collocation grid, put `A=grad u`, `Smat=(A+A^T)/2`, and
`q=omega^T Smat omega`. The signed cubic stretching is

```text
S = V mean(q).
```

It is spectrally exact under the strict mask. The following quantities are
collocation-grid diagnostics and are not continuum integrals or suprema:

```text
S_plus  = V mean(max(q,0)),
S_minus = V mean(max(-q,0)),
S_abs   = S_plus + S_minus,
G_inf   = max_grid ||Smat||_F,
chi_mag = S_abs/(2 E G_inf),
chi_cancel = S/S_abs,
chi_stretch = S/(2 E G_inf).
```

The implementation must reconstruct `S_abs=S_plus+S_minus`,
`S=S_plus-S_minus`, and `chi_stretch=chi_mag*chi_cancel` within the frozen
algebraic tolerance. Degenerate zero denominators follow the already sealed
diagnostic convention and may not be replaced by artificial zeros.

The direct balances are

```text
dK/dt = -2 nu E,
dE/dt = S - nu P.
```

Write `g=dE/dt=S-nu P`. Fourier-RHS and direct evaluations of both derivatives
must be retained independently.

## Frozen run matrix and horizon

The final time is

```text
T_post = 0.12 = 8 * 0.015.
```

The runner always continues to `T_post`, even if an apparent peak occurs
earlier. It may stop early only on a nonfinite state, a nonfinite RK stage, a
stage-CFL violation, or a structural failure. Such a stop seals a failed run
with its complete valid prefix; it is not a shorter successful horizon. If no
qualified event exists by `0.12`, this checkpoint fails. Extending the horizon
again requires a new preregistration written without inspecting any data after
`0.12`.

Both fields are run in every member of the full two-by-three hierarchy:

| Grid | Timestep label | `dt` | Steps to `0.12` |
| ---: | --- | ---: | ---: |
| 48 | `h0` | `0.00025` | 480 |
| 48 | `h1` | `0.000125` | 960 |
| 48 | `h2` | `0.0000625` | 1920 |
| 96 | `h0` | `0.00025` | 480 |
| 96 | `h1` | `0.000125` | 960 |
| 96 | `h2` | `0.0000625` | 1920 |

The canonical order is grid 48 before grid 96, then `h0`, `h1`, `h2`, then
the initial field before the accepted iteration-5 field. The primary reference
is N=96 at `h2`.

Scalar diagnostics are recorded at every native endpoint. Fourier states are
retained on the common analysis lattice

```text
Delta = 0.0005,
t_n = n Delta,  n=0,...,240.
```

Thus `0.015`, `0.105`, and `0.12` are common endpoints. Every analysis
endpoint occurs after an even number of native steps for all three timesteps,
so its balance uses native-step composite Simpson quadrature without mixing
quadrature rules.

## Execution envelopes and discriminated statuses

Every run has exactly one discriminated execution envelope:

- `completed` contains all `step_count+1` ordered native scalar rows, all 241
  ordered retained states, the exact terminal index and `t=0.12`, resource
  measurements, and a completed-run digest;
- `failed_prefix` contains only the contiguous valid rows `0,...,q`, the
  retained analysis states whose indices do not exceed `q`, the last valid
  index and time, the attempted next index, failure phase, failure kind,
  offending value and ceiling when finite, resource measurements, and a
  failed-prefix digest. It cannot contain a terminal, event, refinement, or
  scientific-pass verdict.

There is no partially completed envelope. A nonfinite attempted state is
described in failure metadata and is never inserted into a strict finite
scalar model. The complete valid prefix is flushed and sealed atomically.

The checkpoint has exactly one status, with this precedence:

1. `infrastructure_invalid` for a schema, hash, checkout, environment,
   process, filesystem, serialization, resource-preflight, atomic-publish, or
   public-replay failure. It carries no scientific verdict.
2. `resolution_inconclusive` if infrastructure is valid but any run has a
   `failed_prefix`, or any structure, identity, CFL, Lu--Doering, balance,
   temporal-order, spatial-comparison, shared-state, modal-interiority, or
   tail gate fails. It carries no peak or mechanism verdict.
3. `scientific_failed` only when all twelve envelopes are `completed`, every
   infrastructure and resolution gate passes, and a preregistered event,
   interiority, decay, gain, decomposition-sign, or cancellation-sign gate
   fails.
4. `scientific_passed` only when all twelve envelopes are `completed` and
   every gate in this document passes.

The status is reconstructed from primitive gates. A caller cannot supply or
override it. In particular, a resolution failure cannot be relabeled as
scientific evidence against a peak, and a full numerical completion cannot
hide a scientific falsifier inside an infrastructure status.

## Pointwise and prefix gates

The frozen ceilings remain:

| Gate | Ceiling |
| --- | ---: |
| finite and state structure | `1e-12` relative, exact mean and strict-mask zero |
| Fourier/direct `dK/dt`, `dE/dt` | `1e-10` relative |
| chi and positive/negative reconstruction | `1e-12` relative |
| every even native Simpson K/E prefix | `1e-3` relative |
| paired between-field balance | `1e-3` relative |
| stored derived arithmetic | `1e-14` relative |
| every RK stage and terminal CFL | `0.4` |
| Lu--Doering ratio | `1` |

The CFL is

```text
max_grid |u| * dt / (1/N)
```

and is evaluated at all four RK stages and the terminal state of every step.
The Lu--Doering convention remains

```text
domain=[0,1)^3;
E=one_half_vorticity_l2_squared;
constant=27/(8*pi^4*nu^3).
```

It is a safety tripwire, not a discriminating mechanism test.

For every even native prefix, composite Simpson quadrature must close

```text
K(t)-K(0) + 2 nu integral_0^t E(s) ds = 0,
E(t)-E(0) - integral_0^t S(s) ds
             + nu integral_0^t P(s) ds = 0.
```

The denominator for each normalized residual is the maximum absolute
magnitude of its individual terms and `1e-14` times the corresponding initial
invariant. A difference balance cannot substitute for the two individual
trajectory balances.

Between-field decompositions must close independently at `t=0.015`,
`t_anchor_ref`, `t_decay_ref`, and `t=0.12`:

```text
Delta E(t) = Delta E(0)
             + integral_0^t [S_5-S_0] ds
             - nu integral_0^t [P_5-P_0] ds.
```

## Frozen event and tie rules

The peak event is defined only for the accepted iteration-5 field. Each of the
six numerical configurations selects its event independently from its native
endpoint samples.

Starting at `t=0.015`, find the first index `j` such that

```text
g_j > 0  and  g_(j+1) <= 0.
```

Exact zero belongs to the right, nonpositive side. The implementation may not
skip this first bracket in favor of a cleaner or larger later maximum. Define
the full-horizon derivative margin separately for each run by

```text
mu_g = 1e-8 * max over all native samples of
       max(|S|, nu P, E/T_post).
```

The first bracket qualifies only if the exact four indexed inequalities

```text
g_(j-1) >= mu_g,
g_j     >= mu_g,
g_(j+1) <= -mu_g,
g_(j+2) <= -mu_g
```

all hold. Missing `j-1` or `j+2`, a nonfinite value, or failure of any margin
fails the event; the search does not resume at a later bracket.

Let `h` be that run's native timestep and `x=(t-t_j)/h`. Define the cubic
Hermite interpolant

```text
H(x) = (2x^3-3x^2+1) E_j
       + (-2x^3+3x^2) E_(j+1)
       + (x^3-2x^2+x) h g_j
       + (x^3-x^2) h g_(j+1).
```

The event arithmetic is itself gated. Form the power-basis coefficients using
binary64 `math.fsum` or fused multiply-adds:

```text
a =  2 E_j - 2 E_(j+1) + h(g_j+g_(j+1)),
b = -3 E_j + 3 E_(j+1) - h(2g_j+g_(j+1)),
c = h g_j,
d = E_j,
A = 3a, B = 2b, C = c.
```

All coefficients must be finite. Put

```text
tau_coef = 4096 eps max(|A|,|B|,|C|,h mu_g),
tau_x = 4096 eps.
```

If `|A|<=tau_coef`, use the linear equation `Bx+C=0`, require
`|B|>tau_coef`, and take its one root. Otherwise compute

```text
disc = B^2-4AC,
tau_disc = 4096 eps max(B^2,|4AC|,(h mu_g)^2).
```

The discriminant must be finite and strictly greater than `tau_disc`. Compute
its roots with the cancellation-stable formula

```text
q = -(B+copysign(sqrt(disc),B))/2,
x_1=q/A,
x_2=C/q,
```

requiring finite `q` and `|q|>tau_coef/2`. Roots equal within `tau_x`, a root
within `tau_x` of either endpoint, a discriminant within its uncertainty
margin, or a nonfinite quotient fails rather than invoking a fallback formula.
Every root must be classified deterministically as outside `[0,1]` or strictly
inside `tau_x<x<1-tau_x`; an endpoint-margin root is not discarded. There
must be exactly one interior root. It must satisfy

```text
H''(x) = 2Ax+B < -4096 eps max(|2Ax|,|B|,h mu_g).
```

Evaluate `H` by finite Horner/fused arithmetic and put

```text
t_star = t_j + h x_star,
E_star = H(x_star).
```

Both values must be finite. With

```text
tau_E = 4096 eps max(1,|E_star|,|E_j|,|E_(j+1)|),
```

the interpolated maximum must dominate both bracket endpoints:

```text
E_star-max(E_j,E_(j+1)) > tau_E.
```

Failure of this endpoint-dominance margin fails the event. No root, bracket,
endpoint, or discriminant near-tie may be resolved by platform iteration
order.

They are Hermite estimates, not an assertion that an exact continuum maximum
has been located.

For every exact sampled maximum, ties select the earliest physical time. For a
modal-enstrophy maximum, ties select larger `|k|^2` and then the
lexicographically ascending signed triplet, matching the sealed diagnostic.

All six selected events must obey the same first-crossing rule and pass the
uncertainty and temporal-order gates below. Event agreement does not authorize
choosing one configuration's bracket for another configuration.

## Peak interiority, uniqueness, and decay

Every configuration must pass all of the following:

1. The event lies strictly after `0.015`.
2. Its bracket's right endpoint is at or before `0.105`, leaving the complete
   preregistered `0.015` postpeak window.
3. The earliest exact global maximum among all native sampled enstrophies on
   `[0,0.12]` is one of the two event-bracket endpoints.
4. Apart from the two event-bracket endpoints, every sampled enstrophy lies
   below the Hermite `E_star` by more than the peak-enstrophy uncertainty
   defined below. Thus an adjacent bracket endpoint is not falsely rejected
   merely for being close to the interpolated peak, while a later competing
   maximum is rejected.
5. The immediate two-sample sign persistence in the event rule passes.

Each configuration retains its own event estimate for the event-refinement
gate. All cross-configuration state and mechanism observables use one common
anchor selected only from the primary reference N=96/h2 event:

```text
t_anchor_ref = min { n Delta : n Delta >= t_star_(96,2) }.
```

Exact equality remains at `t_star`; it is not advanced one lattice point. The
reference anchor is then used without change in both fields and all six
configurations. Fourier states are never interpolated, and a configuration's
own anchor may not replace the reference anchor after results are visible.

Define

```text
t_decay_ref = t_anchor_ref + 0.015,
D_decay_(N,l) = E_star_(N,l) - E_5,(N,l)(t_decay_ref).
```

The decay passes only if every configuration has the common endpoint and the
reference quantities satisfy

```text
D_decay > U(D_decay)
and
D_decay >= 1e-3 E_star.
```

The same sign and refinement classifications must pass for every hierarchy
member. A boundary maximum, a later equal or larger maximum, an ambiguous
first sign change, or an uncertainty-scale decay is not a completed peak.

## Preregistered primary observables

The only primary numerical claims are built from these quantities:

1. `E_star/E_5(0)` for the fifth-field amplification;
2. `E_5(t_anchor_ref)-E_0(t_anchor_ref)` for the matched peak-anchor
   advantage;
3. `E_5(0.12)-E_0(0.12)` for the fixed terminal advantage;
4. the paired integrated stretching and `-nu P` terms through `0.015`,
   `t_anchor_ref`, `t_decay_ref`, and `0.12`;
5. `chi_cancel` and `chi_mag` contrasts at `0.015`, `t_anchor_ref`, and
   `t_decay_ref`;
6. their Simpson time averages over the fixed event-aligned interval
   `[0.015,t_anchor_ref]`.

For each configuration define

```text
D_cancel = average_[0.015,t_anchor_ref]
           (chi_cancel_5-chi_cancel_0),
D_mag = average_[0.015,t_anchor_ref]
        (chi_mag_0-chi_mag_5).
```

If `chi_mag` or `chi_cancel` is `None` at any native endpoint used by either
average, that configuration's cancellation interpretation is
`scientific_failed`; missing values may not be omitted, imputed, shortened,
or converted to zero. This classification applies only after every
infrastructure and resolution gate has passed.

The limited statement that reduced cancellation remains the larger observed
distinction passes only if

```text
D_cancel > U(D_cancel),
D_mag > U(D_mag),
D_cancel-D_mag > U(D_cancel-D_mag).
```

The stretching/viscous description passes only if the extra integrated
stretching is positive, the extra viscous term is negative, and their net
matched gain is positive at **each** of `0.015`, `t_anchor_ref`,
`t_decay_ref`, and `0.12`, with every asserted sign separated from its own
uncertainty. Failure at any one named time is `scientific_failed`; the report
may not retain the phrase based on a subset. These are associations within an
exact balance decomposition.
They do not identify an intervention, a causal pressure term, or an all-data
depletion law.

### Observable eligibility matrix

This table is exhaustive for promoted statements. “Order” means the frozen
`3.5` order-or-floor test; “refinement” means the frozen `d_x`, `d_t`, and
`U` arithmetic. An event-dependent anchor does not waive a row: all promoted
event-aligned quantities use the single `t_anchor_ref` fixed above.

| Quantity and anchor | Order | Refinement | Required sign or magnitude | Permitted use |
| --- | --- | --- | --- | --- |
| `t_star`, `E_star`, each configuration | yes | yes | event/interiority and endpoint-dominance gates | Hermite-estimated event only |
| `E_star/E_5(0)` | yes | yes | increase above one separated by `U` | fifth-field finite-run amplification |
| `D_decay=E_star-E_5(t_decay_ref)` | yes | yes | positive by more than `U` and at least `1e-3 E_star` | qualified postpeak decay only |
| `E_5-E_0` at `t_anchor_ref` | yes | yes | positive by more than `U` | matched peak-anchor advantage |
| `E_5-E_0` at `0.12` | yes | yes | positive by more than `U` | fixed terminal advantage |
| `Delta integral S`, `-nu Delta integral P`, and `Delta E` at each of `0.015`, `t_anchor_ref`, `t_decay_ref`, `0.12` | yes | yes | respectively positive, negative, positive by more than `U` at all four times | balance association only |
| `chi_cancel_5-chi_cancel_0` at `0.015`, `t_anchor_ref`, `t_decay_ref` | no: absolute-value collocation diagnostic | absolute chi ceilings | positive by more than `U` at every named time | sampled cancellation contrast |
| `chi_mag_0-chi_mag_5` at `0.015`, `t_anchor_ref`, `t_decay_ref` | no: grid maximum enters denominator | absolute chi ceilings | positive by more than `U` at every named time | sampled magnitude/localization contrast |
| `D_cancel`, `D_mag`, `D_cancel-D_mag` on `[0.015,t_anchor_ref]` | no: absolute-value/max collocation diagnostics | absolute chi ceilings | all positive by more than `U` | limited “larger observed distinction” phrase |
| `K,E,H,P,S` at fixed `0.015` and `0.12` | yes | yes | no promoted sign beyond exact balance | numerical validation and balance |
| `S_plus,S_minus,S_abs,G_inf` at named anchors | no: absolute value or grid maximum | scalar uncertainty only | algebraic reconstruction; no causal sign | collocation description only |
| every enstrophy/palinstrophy tail scalar at every native endpoint | no | fixed tail ceilings over all samples | bounded and within its stated ceiling | finite-grid resolution only |
| shared-core state errors at every common time | no | direct `1e-3` ceilings | nonnegative and within ceiling | spatial/temporal state agreement only |

No quantity may be promoted under a row other than its own. A failed order row
cannot be rescued by calling its anchor nonsmooth after the run, and a
collocation-only row cannot be restated as a spectrally exact continuum norm.

## Frozen refinement uncertainty

For any scalar observable `Q`, first compute the complete derived value inside
each run or matched field pair. In particular, contrasts and decompositions
are formed before their refinement error is evaluated; rounded component
errors are never added in place of recomputing the derived value.

Write `Q_(N,l)` for grid `N` and timestep level `hl`. The reference is
`Q_ref=Q_(96,2)`. With binary64 machine epsilon `eps`, define

```text
r_Q = 256 eps * max(1, max_(N,l) |Q_(N,l)|),

d_t(Q) = max_N |Q_(N,2)-Q_(N,1)|,

d_x(Q) = max_(l in {1,2}) |Q_(96,l)-Q_(48,l)|,

U(Q) = d_t(Q) + d_x(Q) + r_Q.
```

This is an empirical refinement uncertainty, not an interval enclosure. Every
reported nonzero sign must have magnitude strictly greater than `U(Q)`.

For `t_star`, use `T_post` as its physical scale and add one finest timestep
to account conservatively for event localization:

```text
U(t_star) = d_t(t_star) + d_x(t_star) + r_(t_star) + h2.
```

It must satisfy `U(t_star)<=0.0005`.

For each grid and every smooth fixed-time primary quantity, integrated
stretching/palinstrophy primary, and Hermite `(t_star,E_star)` quantity, put

```text
d01 = |Q_(N,0)-Q_(N,1)|,
d12 = |Q_(N,1)-Q_(N,2)|.
```

The temporal order-or-floor gate passes exactly when either

```text
d01 <= r_Q and d12 <= r_Q,
```

or

```text
d01 > r_Q and d12 <= d01/2^3.5.
```

The order gate is not imposed only on the quantities marked “no” in the
eligibility matrix because their formulas contain a spatial absolute value or
grid maximum. All event-aligned quantities marked “yes” use
`t_anchor_ref` and retain their order gate; an observed anchor change creates
no post-hoc exemption.

For every dimensional, non-time primary quantity with nonzero reference
scale, require

```text
d_x/max(|Q_ref|,r_Q) <= 1e-3,
d_t/max(|Q_ref|,r_Q) <= 2.5e-4.
```

For `chi_mag`, `chi_cancel`, `chi_stretch`, every named sampled chi contrast,
`D_cancel`, `D_mag`, and `D_cancel-D_mag`, use the absolute ceilings

```text
d_x <= 1e-3,
d_t <= 2.5e-4.
```

A near-zero primary sign cannot pass by dividing by a roundoff-scale
denominator: it must first be separated from `U(Q)`.

## Spectral-tail and shared-state gates

For a divisible grid `N`, let

```text
M_N = floor((N-1)/3),
```

so `M_48=15` and `M_96=31`. At every native endpoint of both field roles in
all six numerical configurations, compute and retain the sealed radial
enstrophy summaries

```text
T_rad_N = E[25|k|^2 >= 16 M_N^2]/E,
X_rad_N = E[|k|^2 > M_N^2]/E,
```

and require `0<=X_rad_N<=T_rad_N<=1`. For a mode set `A`, use

```text
E[A] = (V/2) sum_A |omega_hat(k)|^2,
P[A] = V sum_A |kappa|^2 |omega_hat(k)|^2.
```

Compute both enstrophy and palinstrophy buffer fractions dictated by the
actual strict-mask cube:

```text
B^E_48 = E[max_i |k_i| >= 12]/E             on N=48,
B^P_48 = P[max_i |k_i| >= 12]/P             on N=48,
B^E_96 = E[max_i |k_i| >= 25]/E             on N=96,
B^P_96 = P[max_i |k_i| >= 25]/P             on N=96,
O^E_48_on_96 = E[max_i |k_i| > 15]/E        on N=96,
O^P_48_on_96 = P[max_i |k_i| > 15]/P        on N=96.
```

The frozen maxima quantify over both roles, every applicable configuration,
and every native endpoint from step zero through that run's terminal step:

```text
max_[0,0.12] B^E_48       <= 1e-4,
max_[0,0.12] B^P_48       <= 1e-3,
max_[0,0.12] B^E_96       <= 1e-8,
max_[0,0.12] B^P_96       <= 1e-7,
max_[0,0.12] O^E_48_on_96 <= 1e-4,
max_[0,0.12] O^P_48_on_96 <= 1e-3.
```

The modal enstrophy-density maximum and modal palinstrophy-density maximum
must each lie strictly inside the largest complete radial ball at every native
endpoint of both roles and all configurations. Modal ties use the frozen modal
tie rule. A zero or nonfinite total `E` or `P` makes its fraction undefined and
is `resolution_inconclusive`; no zero replacement is allowed. These
requirements are finite-grid resolution checks, not an enclosure of an
omitted continuum tail.

At every one of the 241 common analysis times through the fixed `T_post=0.12`,
and separately for both field roles, compare the N=96/h2 and N=48/h2
vorticity coefficients on the shared cube
`C15={k:max_i|k_i|<=15}`. Also compare N=96/h2 with N=96/h1 on the full N=96
strict cube `C31={k:max_i|k_i|<=31}`:

```text
d_core_x = sqrt(
    sum_C15 |omega_hat_96-omega_hat_48|^2
    / max(sum_C15 |omega_hat_96|^2, 1e-30)
),

d_core_t = sqrt(
    sum_C31 |omega_hat_(96,h2)-omega_hat_(96,h1)|^2
    / max(sum_C31 |omega_hat_(96,h2)|^2, 1e-30)
),

d_E_x = |E_(96,h2)-E_(48,h2)|
        / max(|E_(96,h2)|,|E_(48,h2)|,1e-30),

d_E_t = |E_(96,h2)-E_(96,h1)|
        / max(|E_(96,h2)|,|E_(96,h1)|,1e-30).
```

Require `d_core_x<=1e-3`, `d_core_t<=1e-3`, `d_E_x<=1e-3`, and
`d_E_t<=1e-3` at every common time. The reference decay endpoint
`t_decay_ref` is one of these fixed shared-state comparisons, but it does not
truncate the required horizon. The terminal enstrophy also retains its
independent scalar-refinement gate at `0.12`.

Failure of an enstrophy-tail, palinstrophy-tail, modal-interiority, or
shared-state gate means the N=48/N=96 comparison is
unresolved and this checkpoint is inconclusive. It is not evidence that a
Navier--Stokes cascade or peak does not exist. Conversely, small tail mass and
two-grid agreement are not a continuum tail enclosure.

## Selection and interpretation falsifiers

This checkpoint fails its peak question if any of the following occurs:

- no first qualified positive-to-nonpositive event occurs by `0.12`;
- the event is at the new boundary or leaves less than the fixed decay window;
- the first event is skipped, ambiguous, or fails its derivative margins;
- the full-horizon sampled maximum is outside the first event bracket;
- an out-of-bracket competing maximum is not separated from `E_star`;
- the postpeak decline is below its magnitude or uncertainty threshold;
- the peak time, peak value, amplification, matched gain, or balance terms fail
  the frozen spatial, temporal, or order gates.

The previously observed cancellation interpretation is falsified for these
fixed fields if `D_cancel`, `D_mag`, or `D_cancel-D_mag` loses its required
positive uncertainty-separated sign, or if an asserted stretching/viscous
decomposition sign changes under refinement.

An authoritative hash, artifact, public-replay, resource, or other
infrastructure failure produces `infrastructure_invalid`. A field mapping,
structure, identity, Simpson prefix, paired balance, CFL, Lu--Doering,
temporal-order, spatial-comparison, shared-state, modal-interiority, or tail
failure produces `resolution_inconclusive`. No failed hierarchy member may be
silently discarded and neither status has a scientific verdict.

The direction-level conclusion must remain narrower than the run result. An
absent peak by the fixed horizon rejects this post-horizon checkpoint, not all
G2 fields. A resolution failure requests a newly preregistered larger grid; it
does not support regularity. A passed peak does not permit `eta`, `tau`, or
`sigma`, and it does not count as even one cascade generation.

## Durable evidence and replay

The E2 ceiling is available only if the run is durable and independently
replayable. Before worker launch, persist a strict typed configuration and an
attempt marker binding the source revision, every dirty-path hash, all source
result and field hashes, the run matrix, thresholds, environment, requested
worker count, and exact command. The checkout must remain byte-identical for
the entire attempt.

### Resource and launch preflight

The checkpoint destination and its unique staging directory must be on the
same filesystem. Immediately before worker launch, `statvfs` available bytes
on that filesystem must be at least

```text
64 GiB = 64 * 2^30 = 68719476736 bytes.
```

The preflight also records `/proc/meminfo` `MemAvailable` and requires at least
64 GiB, and records the current process-tree RSS and requires it to be at most
16 GiB before the first worker is spawned. At most six worker processes may
be live. Each worker has a 16-GiB address-space guard, and the monitored
aggregate process-tree RSS ceiling is 96 GiB. The per-worker monotonic wall
ceiling is 12 hours and the whole
attempt ceiling is 24 hours. A disk, memory, worker-cap, RSS, clock, or wall
failure is `infrastructure_invalid`; it is not a numerical prefix or a
scientific result. Requested and effective workers, process IDs, start/end
monotonic times, maximum per-worker RSS, and maximum aggregate RSS are
retained. No library thread may supplement the process cap.

### Exact compact run encoding

Each worker owns a never-before-existing `run_id.partial` directory below the
checkpoint staging directory. It streams these files:

- `native-ledger.jsonl`: strict UTF-8, LF terminated, one canonical strict
  model per native endpoint in increasing step order, with no blank lines;
- `states.bin`: headerless little-endian complex128 values for retained common
  analysis states;
- `run-manifest.json`: a strict model binding the envelope discriminator,
  config, role, source hashes, mode order, row/state counts, exact byte sizes,
  resource measurements, and every non-manifest file digest;
- `failure.json` only for a `failed_prefix`, containing its strict failure
  phase and last-valid/attempted indices.

For `M=M_N`, each state in `states.bin` has logical shape
`(3,2M+1,2M+1,2M+1)` and C order. Axes are component `0,1,2`, then signed
`k_x,k_y,k_z`, with each mode axis in the explicit ascending order
`-M,-M+1,...,M`. States are time-major in increasing common-analysis index.
Every absent coefficient is positive binary64 complex zero. A `completed`
file therefore has exact byte size

```text
241 * 3 * (2M+1)^3 * 16,
```

namely `344622288` bytes at N=48 and `2892543696` bytes at N=96. A
`failed_prefix` has the same formula with 241 replaced by exactly the number
of retained common endpoints not exceeding its last valid native index. Extra
bytes, sparse omissions, compression, object arrays, pickle, memory maps, and
host-endian encodings are rejected.

SHA-256 is computed incrementally while each file is closed and then
recomputed from disk. The canonical run digest hashes the manifest payload
with its own digest field absent, followed by the listed file digests in
lexicographic path order. The worker fsyncs every file and the partial
directory, validates the envelope, counts, sizes, and digests, then performs
one same-filesystem atomic rename from `run_id.partial` to `run_id`. Existing
partial or destination paths are an infrastructure failure; they are never
reused. A controlled failed prefix follows the same flush, digest, fsync, and
rename protocol. Any failure before a valid envelope is sealed produces only
`infrastructure_invalid` attempt metadata outside the scientific run set.

The parent restores all twelve completed or failed-prefix envelopes to the
canonical order before constructing any aggregate. It writes a unique
checkpoint partial directory, recomputes every child digest, writes and
fsyncs the typed aggregate report and artifact index, fsyncs the directory,
then atomically renames it to the final checkpoint name. Parent sync or rename
failure rolls back no scientific claim: the attempt is
`infrastructure_invalid`.

### Public and independent replay

The public replay command does not merely inspect endpoint archives. It
reconstructs both authoritative initial fields, repeats the old diagnostic
hash gate, and reintegrates **all twelve** runs through every native step with
the frozen single-thread environment. It recomputes every native scalar row,
every four-stage/terminal CFL, every Simpson prefix, every retained common
state and state digest, all tail maxima, event selection, refinement
arithmetic, envelope, status, and final report. Exact discrete fields and
hashes must be byte-identical; scalar comparisons use only their explicitly
frozen reconstruction tolerance. A public replay that covers fewer than all
twelve runs cannot validate E2 and must label its narrower coverage rather
than report success.

For a retained `failed_prefix`, “every native step” means every valid recorded
step followed by the recorded attempted step and the same failure
classification; replay may not integrate past the reproduced failure and call
the result complete. A `scientific_passed` E2 candidate necessarily has
twelve `completed` envelopes and is reintegrated through all twelve terminal
steps.

An independently written calculation must additionally recompute the two
N=96/h2 reference trajectories and all aggregate arithmetic before the E2
label is allowed. That narrower independent check supplements; it does not
replace the full public reintegration.

The checkpoint record uses the mandatory provenance row and G2 row:

```text
run_id | rung | E0 | T | nu | N | dt | dealias | optimizer | iterations |
wall | E(T)/E0^1.5 | status
```

Here `optimizer` is `none_fixed_field_replay`, `iterations` is zero, and the
ratio column is populated only as an explicitly defined comparison scalar; it
must not be described as a new optimization result.

## Feasibility estimate, not a pass result

At the sealed `N=48`, `dt=0.00025`, `T=0.015` checkpoint, the largest CFL was
`0.03357880127858375`, only about 8.4 percent of the frozen `0.4` ceiling. The
accepted field's terminal radial tail fraction was
`9.635206292463162e-10`. Holding the velocity scale comparable, changing from
N=48 to N=96 at the same timestep approximately doubles the grid-based CFL to
about `0.067`; `h1` and `h2` reduce it by factors of two and four. The IFRK4
map treats the viscous multiplier exactly. These facts make the hierarchy safe
to attempt, not safe by assumption over the longer horizon. The stage-CFL and
tail gates decide.

One dense N=96 three-component complex128 state is about 42.5 MB in decimal
units. The twelve exact `states.bin` files total `19422995904` bytes before
ledgers and manifests. The 64-GiB disk and memory preflights, six-worker cap,
16-GiB per-worker address-space guard, and 96-GiB aggregate RSS ceiling are
therefore conservative attempt gates on the stated 32-core, 128-GB machine.
Actual RSS and disk consumption must still be measured; resource capacity may
not waive a scientific gate.

## Stop/go rule

`scientific_passed` means every authoritative, completed-envelope, numerical,
event, refinement, tail, artifact, public-reintegration, and independent
reference gate passes. Only this status may be sealed at E2 with the claim
ceiling at the top of this document.

`scientific_failed` means the peak or cancellation question is falsified for
these fixed fields after all infrastructure and resolution requirements have
passed. `resolution_inconclusive` means the stated grids, timesteps, tails,
or complete trajectories are insufficient. `infrastructure_invalid` means
the attempt has no scientific verdict. The precedence and envelope rules are
those frozen above. No status may be converted to `scientific_passed` by
selecting a later peak, shortening or extending the horizon, dropping a
hierarchy member, changing a tolerance, suppressing a native tail sample,
changing the common reference anchor, or redefining a cascade generation
after inspecting the trajectories.
