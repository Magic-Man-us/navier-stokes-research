> [!CAUTION]
> **RETIRED — DO NOT LAUNCH.** This permanent record preserves the frozen B123-v1
> triangular preflight contract reviewed at SHA-256
> `d159fc0695ffb4f8709991cc20ca6ef2c8ff940ab7616c7dc941c8d93debb73b`.
> It is superseded by the exact `E_2` vertical-band projected center. The review
> applies to the original bytes below, not to this banner-prefixed permanent file.

# B123 immutable triangular-center floating preflight contract

Date: 2026-08-29

## Status and purpose

This document freezes a bounded floating experiment for the B122 triangular
center.  It is a run contract, not a completed run and not a PDE validator.
No numerical value from a future execution is accepted unless every field,
gate, environment lock, resource limit, and digest below is present in one
terminal ledger.

The experiment evolves only

```text
p_t=Delta p+Q(p,p),              p(0)=P0,
(b_n)_t=Delta b_n+DN(p)b_n,      b_n(0)=E_nS0,   n=1,2.
```

Negative grades are reconstructed by Hermitian conjugacy.  The source
`Q(b,b)` is diagnosed but no correction equation is evolved.  A completed
ledger scouts a future storage design; it certifies no trajectory, residual
radius, endpoint handoff, continuation, or Clay claim.

## 1. Frozen scientific inputs

The implementation must reject a byte mismatch before allocating an FFT
array.  The minimum source-lock table is

| artifact | SHA-256 |
| --- | --- |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `proofs/b119-nonlinear-projection-graph.md` | `5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81` |
| `tests/test_b119_nonlinear_projection_graph.py` | `f12e20cc67e25e33f4741e7227930a4bcf4867b05c2d3c2715115862ce4fc8b4` |
| `research/b122-2d3c-linearized-shear-recenter-route.md` | `b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d` |
| `/tmp/b122_route_hostile_review.md` | `cd5a77a5d7a909e5af1510981a9d49ce95adcbd4a8e4415a877a7ab58f093579` |

The hostile review is pre-repair provenance: it reviewed route SHA
`a031718317210c5990b8fffab1ba74161fc74573e1a429bab53abb06a2ff837f`
and returned `REVISE`; it does not approve the current route bytes.  The
post-repair exact-change disposition is limited to these observed corrections
in the current locked route: equation (9) is declared exactly equivalent to
the repository rotational kernel with the fixed minus sign; the raw shear
rotational vector is distinguished from its Leray-projected zero; the three
systems are scoped to center-evolution blocks; and Section 5 is called a
design sketch whose missing immutable fields are supplied here.  No
post-repair theorem or numerical validation is inferred.  Replacing either
locked route byte string or this provenance requires a new B123 schema
version; it may not mutate a run under this version.

Before launch, the runner source, its strict Pydantic-v2 run-definition
schema, and any compiled extension must have non-placeholder SHA-256 values
in the manifest.  Missing hashes return `SourceLockMismatch`.  The run
definition is itself canonical JSON and its SHA-256 is the root input to all
later payload digests.  The launcher must also receive the externally frozen
SHA-256 of this contract, compare it with these exact bytes, and place it in
the run definition; this avoids an impossible self-referential hash field in
the contract itself.

## 2. Exact state and lattice representation

Use transformed horizontal coordinates `(a,b)` with physical wave vector

```text
k_h(a,b)=a(-46,9)+b(9,46),
|k_h|^2=2197(a^2+b^2).
```

For each grid size `N`, store three complex Fourier components for each block:

```text
p_hat[j,a,b],        vertical grade 0,       j=1,2,3,
b1_hat[j,a,b],       vertical grade +1,
b2_hat[j,a,b],       vertical grade +2.
```

`p_hat` is Hermitian.  The stored `b1_hat,b2_hat` are complex and need not be
Hermitian individually.  Reconstruct negative grades only by

```text
b_(-n)(-a,-b)=conj(b_n(a,b)),       n=1,2.
```

For grade `n`, define

```text
k_n=(k_h,n),
lambda_n(a,b)=2197(a^2+b^2)+n^2,
P_n(k)=I-k_n tensor k_n/lambda_n       when lambda_n>0.
```

At the zero grade-zero mode use `P_0=0` and require the coefficient itself to
be exact binary `+0`.  The stored divergence constraints are

```text
k_h dot p_hat_h=0,
k_h dot b_n_hat_h+n b_n_hat_3=0.
```

The exact B56 launch must reconstruct `44=40+4` modes.  `P0` is the 40-mode
grade-zero field.  The positive-grade initial data are

```text
b1_hat(0,0)=(1,0,0),
b2_hat(0,0)=(2/9,0,0),
```

and every other positive-grade coefficient is exact zero before conversion
to binary64.

## 3. FFT normalization, grids, and dealiasing

Run the grids sequentially, coarse first:

```text
N_c=3200,       C_c={(a,b): 3|a|<3200 and 3|b|<3200},
N_f=4096,       C_f={(a,b): 3|a|<4096 and 3|b|<4096}.
```

Thus the largest retained coordinate magnitude is `1066` on the coarse grid
and `1365` on the fine grid.  Inputs, every nonlinear output, every stage, and
every accepted state are multiplied by the strict componentwise mask.  A
coefficient outside the mask must have binary `+0` real and imaginary parts.

Use SciPy `scipy.fft.fftn/ifftn` on the last two axes with

```text
fftn(...,norm="forward",workers=28),
ifftn(...,norm="forward",workers=28).
```

This convention represents the trigonometric polynomial as a direct sum of
its stored coefficients.  No torus-volume or `N^2` factor is inserted in the
coefficient norms below.  All comparisons use these normalized coefficients.

The common comparison region and the fine annulus are exactly

```text
C_common=C_c,
A_fine=C_f setminus C_c.
```

No relative-amplitude support threshold defines either set.  Coefficients on
all lattice points in the declared sets participate.

## 4. Repository rotational kernels and exact initial oracles

For exact or floating fields use the repository kernels

```text
B(x,y)_k=P_k sum_(ell+r=k) x_ell cross (i r cross y_r),
Q(x,y)=[B(x,y)+B(y,x)]/2,
DN(p)b=B(p,b)+B(b,p).
```

The evolved nonlinear right sides are

```text
N_p=Q(p,p)=B(p,p),
N_b1=DN(p)b1,
N_b2=DN(p)b2.
```

The implementation must evaluate these rotational forms directly.  A
convective-form scout may be recorded only after an independent modewise
comparison verifies

```text
DN(p)b=-P[(p dot grad)b+(b dot grad)p].
```

Before time integration, both grids must compare their generic pseudospectral
kernels against exact Gaussian-rational sparse convolution for:

1. `Q(P0,P0)` on every exact nonzero output and the exact-zero complement;
2. `DN(P0)E_1S0` and `DN(P0)E_2S0` on every exact output and complement;
3. `Q(S0,S0)=0` after Leray; and
4. divergence, Hermitian partners, the zero mode, and strict-mask ownership.

For a nonzero oracle `F`, require

```text
||F_float-F_exact||_2/max(1,||F_exact||_2)<=2^-40,
||F_float outside exact support||_2/max(1,||F_exact||_2)<=2^-40.
```

For `Q(S0,S0)=0`, require

```text
||Q_float(S0,S0)||_2/[1+A(S0)^2]<=2^-40.
```

The exact launch gates are also reconstructed:

```text
A(S0)=22/9,       D(S0)=26/9,
||S0||_(coeff,L2)^2=170/81.
```

The small oracle suite must contain mandatory rejecting mutations of the
rotational sign, the factor in `DN`, one Leray denominator, one horizontal
wrap index, and one cancelled-zero output.  A mutation that does not change
the terminal status to `ExactOracleFailure` invalidates the runner.

## 5. Cancellation-safe ETDRK2 and integer time scheduler

Treat `L_n=-lambda_n` exactly through the semigroup and evolve the combined
triangular state `y=(p,b1,b2)` with Cox--Matthews ETDRK2.  For step `h`, set

```text
E=exp(-lambda h),
Phi1=(1-E)/lambda,
Phi2=(E-1+lambda h)/(lambda^2 h),

a=E y+Phi1 N(y),
ETD2_h(y)=a+Phi2[N(a)-N(y)].
```

At `lambda=0`, use `Phi1=h`, `Phi2=h/2`.  When
`z=lambda h<2^-10`, evaluate `Phi1/h` and `Phi2/h` from their alternating
Taylor series through the first term whose magnitude is below `2^-58`, with
at least four and at most eighteen terms.  Otherwise use binary64 `expm1`.
Nonfinite coefficients or failure to meet the series cap returns
`NonfiniteOrInvariantFailure`.

Time is owned by integer ticks with

```text
one tick=10^-16,
minimum full step=2 ticks,
initial nominal step=10^-12=10000 ticks,
maximum nominal step=2*10^-10=2000000 ticks.
```

Every full step has an even tick count.  One trial computes, from the same
incoming state, one full step and two half steps.  The accepted candidate is
the unextrapolated two-half-step state.  With ETDRK2 order two, define the
local difference field

```text
d=(y_two_half-y_full)/3.
```

For a block `x`, let `S_L2(x0)=max(1,||x0||_L2)`, with analogous initial
scales for `H1` and `A1`.  Define

```text
e_L2(x)=||d_x||_L2 /
 [2^-48 S_L2(x0)+2^-22 max(||x_full||_L2,||x_two_half||_L2)],

e_H1(x)=||d_x||_H1 /
 [2^-46 S_H1(x0)+2^-20 max(||x_full||_H1,||x_two_half||_H1)],

e_A1(x)=A1(d_x) /
 [2^-44 S_A1(x0)+2^-18 max(A1(x_full),A1(x_two_half))].
```

The trial error is the maximum of all nine values for `p,b1,b2`.  Accept
exactly when the error is finite and at most one and all invariant gates pass.
After acceptance:

- if the error is at most `1/8`, double the nominal tick count up to the cap;
- otherwise retain the same nominal tick count.

After rejection, halve the tick count, round down to the nearest positive
even count, and retry from the unchanged incoming state.  Permit at most eight
consecutive retries.  Reaching fewer than two ticks, exceeding eight retries,
exceeding `100000` accepted steps, `120000` attempted steps, or `600000`
nonlinear evaluations returns `EmbeddedStepFailure`.

The scheduler shortens a step to hit the next checkpoint exactly.  Because
all checkpoints have even tick indices, every shortened full step still has
two integer half steps.  A shortened step does not alter the saved nominal
step until the acceptance rule above is applied.

## 6. Exact rational checkpoints

Both independent grid runs must emit states and metrics at this complete
ordered list:

```text
0,
1/10000000000,          # 1.0e-10
1/2000000000,           # 5.0e-10
1/1000000000,           # 1.0e-9
1/500000000,            # 2.0e-9
13/5000000000,          # 2.6e-9
1/200000000,            # 5.0e-9
1/100000000,            # 1.0e-8
1/50000000,             # 2.0e-8
1/20000000,             # 5.0e-8
1/10000000,             # 1.0e-7
1/5000000,              # 2.0e-7
3/10000000,             # 3.0e-7
7/20000000,             # 3.5e-7 = T35
1/2500000               # 4.0e-7 = T4
```

The ledger stores the rational string and integer tick for every row.  Missing,
duplicate, reordered, or off-tick checkpoints return `CheckpointFailure`.

## 7. Norms and diagnostic normalizations

For a grade-`n` Fourier field define `rho_n^2=2197(a^2+b^2)+n^2` and

```text
||x||_L2^2=sum_(a,b) |x_hat(a,b)|_2^2,
||x||_H1^2=sum_(a,b) rho_n^2 |x_hat(a,b)|_2^2,
A1(x)=sum_(a,b) [1+sqrt(rho_n^2)] |x_hat(a,b)|_2.
```

`H1` here is the seminorm.  For a reported positive grade `b_n`, multiply the
squared `L2,H1` sums by two and the `A1` sum by two so the number represents
the complete Hermitian `+/-n` pair.  Temporal acceptance may use the stored
positive-grade form because the common factor cancels.

Freeze the B119 source norm at

```text
s=1,       sigma=0,       Omega(n)=1+|n|,
||f||_Y1^2=sum_k Omega(k_3)^2 [1+|k|^2] |f_k|_2^2.
```

The source `g=Q(b,b)` is assembled in all grades `-4,...,4`; its reported
`L2`, `H^-1`, and `Y1` norms are

```text
||g||_L2^2=sum_k |g_k|_2^2,
||g||_(H^-1)^2=sum_k |g_k|_2^2/[1+|k|^2],
||g||_Y1^2=sum_k (1+|k_3|)^2[1+|k|^2]|g_k|_2^2.
```

The zero mode uses denominator one in `H^-1` but must be exactly zero under
the kernel gate.

To avoid an infeasible three-dimensional strain grid, set `c=p+b`, with both
Hermitian grades of `b` reconstructed, and define the integrated strain
diagnostic explicitly as the coefficient-Wiener majorant

```text
s_W(c)=sum_k |k|_1 |c_hat_k|_box,
I_W=sum_over_accepted_steps h [s_W(c_start)+s_W(c_end)]/2.
```

`|component|_box=|Re|+|Im|`.  `I_W` is
an unsigned pointwise strain majorant evaluated by trapezoid on the accepted
floating path.  It is not the exact integral of the signed maximum eigenvalue
and must not be labeled as such.

All norm reductions use fixed lexicographic `(grade,a,b,component)` chunks of
`2^16` coefficients, one-thread pairwise summation within each chunk, and
one-thread pairwise summation of chunk totals.  Worker-dependent reductions
are forbidden.

## 8. Temporal invariants and source support

At every trial stage and accepted state require finite coefficients, exact
strict-mask zeros, and

```text
hermitian_error(p)<=2^-38,
source_hermitian_error(Q(b,b))<=2^-38,

max_k |k dot x_hat_k| /
 max(1,max_k |k| |x_hat_k|_2)<=2^-38
```

for each stored block, using the appropriate grade.  The source builder must
enumerate only ordered grade pairs from `{-2,-1,1,2}` and assert that every
output grade lies in `[-4,4]`.  At time zero its complete source norm must pass
the exact-zero oracle from Section 4.  A forbidden grade, missing ordered
pair, source Hermitian failure, or nonzero source zero mode returns
`SourceSupportFailure`.

## 9. Coarse/fine spatial gates

At every checkpoint, restrict the fine state to `C_common` and compare it
coefficientwise with the coarse state.  For each block `x=p,b1,b2` and norm
`Z=L2,H1,A1`, define

```text
delta_Z(x)=Z(x_fine_common-x_coarse)/
 max(1,Z(x_fine_common),Z(x_coarse)),

eta_Z(x)=Z(x_fine_annulus)/max(1,Z(x_fine_full)).
```

The immutable state thresholds are

| gate | `L2` | `H1` | `A1` |
| --- | ---: | ---: | ---: |
| common-region `delta` | `2^-15` | `2^-14` | `2^-12` |
| fine-annulus `eta` | `2^-18` | `2^-16` | `2^-14` |

For the complete source `Q(b,b)`, require at every checkpoint

```text
delta_Y1(source)<=2^-12,
eta_Y1(source)<=2^-14.
```

Any common-region state or source failure returns
`SpatialCommonRegionFailure`.  Any fine-annulus failure returns
`OuterAnnulusFailure`.  These are screening tolerances, not truncation-error
enclosures.  They may reject the candidate but cannot validate the omitted
fine-grid tail beyond `C_f`.

The coarse checkpoint arrays are stored in retained-index order.  The fine
run reads each coarse checkpoint once, compares, hashes the comparison row,
and then releases it.  Grid runs are never concurrent.

## 10. Signed core/return diagnostic

The diagnostic core is fixed before the run:

```text
K_core={(a,b): max(|a|,|b|)<=64},
P=projection onto K_core,       R=I-P.
```

For each positive grade `n=1,2`, compute from the repository linearized
kernel, excluding heat,

```text
T_forward,n(t)=2 Re <R b_n, R DN(p) P b_n>,
T_return,n(t) =2 Re <P b_n, P DN(p) R b_n>,
T_internal,n(t)=2 Re <P b_n, P DN(p) P b_n>,
T_outer,n(t)  =2 Re <R b_n, R DN(p) R b_n>.
```

Record the signed values, their absolute values, and accepted-step trapezoid
integrals.  Also record the exact decomposition check that the sum of the four
`P/R` pairings equals `2 Re<b_n,DN(p)b_n>`.  Normalize its discrepancy by
`max(1,|total|,sum of the four absolute pairing values)` and require it to be
at most `2^-38`.

There is no principled storage/gain threshold for these floating transfers at
B123.  Therefore `SignedCoreGainTooLarge` is deliberately omitted from the
terminal outcomes.  The diagnostic is mandatory and digested, but no sign or
magnitude is a pass claim.  Choosing a core or threshold after inspecting it
requires a new schema version.

## 11. Canonical payload and digests

Every float is serialized by its little-endian IEEE-754 binary64 bit pattern
as sixteen lowercase hexadecimal digits.  Fractions use reduced
`"numerator/denominator"` strings.  Negative zero is canonicalized to positive
zero only after the exact-zero gates pass.  NaN and infinity are rejected.

Canonical coefficient order is

```text
(checkpoint tick, grid N, block, grade, a, b, component, real bits, imag bits).
```

Required SHA-256 leaves are:

1. run definition and source locks;
2. environment ledger;
3. exact-oracle rows and mutation outcomes;
4. every attempted-step row: incoming tick, full-step ticks, all nine error
   ratios, invariant maxima, accept/reject, retry count, and next nominal step;
5. every checkpoint state coefficient stream;
6. every checkpoint norm, source, spatial-comparison, strain, and signed
   transfer row;
7. resource sampler stream; and
8. terminal outcome and failure detail.

Use ordered chunk leaves of at most `64 MiB`.  The final digest is an ordered
binary Merkle tree with domain-separated leaf and parent tags; duplicate the
last hash at an odd level.  The manifest stores every chunk size/hash, every
section root, and the final root.  Missing/duplicate/reordered chunks or a
Merkle mismatch returns `PayloadIntegrityFailure`.

Canonical JSON uses UTF-8, sorted keys, separators `,` and `:`, and no NaN.
Logs are not evidence unless their bytes are included as a declared leaf.

## 12. Stable environment and resources

The intended host has 32 logical CPUs and 128 GiB RAM.  Use one Python
process, at most 28 SciPy FFT workers, one sampler thread, and at most 30 live
threads total.  Run the coarse and fine grids sequentially.

Freeze and verify before launch:

```text
CPython 3.12.x exact executable SHA-256,
NumPy 2.4.3 exact wheel/extension hashes,
SciPy 1.18.0 exact wheel/extension hashes,
Pydantic 2.12.5,
scipy.fft backend identity and DUCC extension hash,
Linux kernel, glibc, CPU model/microcode/flags,
PYTHONHASHSEED=0, LC_ALL=C, TZ=UTC,
round-to-nearest-even, FTZ off, DAZ off,
OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1,
MKL_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1.
```

The explicit `workers=28` argument owns FFT parallelism.  Any different
version, backend, floating environment, or thread count returns
`EnvironmentMismatch`.

Sample the complete process tree every `250 ms`.  Read PSS and per-process RSS
from `/proc/*/smaps_rollup`, `VmSwap` from `/proc/*/status`, disk allocation
from `stat`, and `MemAvailable` from `/proc/meminfo`.  PSS is the aggregate
memory gate; summed RSS is recorded as informational because it can double
count shared pages.

Hard caps are

```text
wall time                         24 hours,
aggregate process-tree PSS       80 GiB,
maximum single-process RSS       96 GiB,
minimum host MemAvailable        16 GiB,
process-tree VmSwap              exactly 0 bytes,
workers                          28,
live threads                     30,
output disk allocation           24 GiB,
open output files                64.
```

Exceeding a cap triggers an orderly checkpoint-free abort and
`ResourceGateFailure`.  The sampler must remain alive until after the terminal
manifest and resource leaf are fsynced.  A missing sampler interval longer
than one second is itself a resource failure.

## 13. Fail-closed outcome priority

Exactly one terminal status is emitted.  If several conditions occur, choose
the first in this priority order while recording all observed flags:

1. `SourceLockMismatch`
2. `EnvironmentMismatch`
3. `PayloadIntegrityFailure`
4. `ResourceGateFailure`
5. `ExactOracleFailure`
6. `CheckpointFailure`
7. `NonfiniteOrInvariantFailure`
8. `EmbeddedStepFailure`
9. `SourceSupportFailure`
10. `SpatialCommonRegionFailure`
11. `OuterAnnulusFailure`
12. `CandidateLedgerComplete`

`CandidateLedgerComplete` requires both grids through `T4`, every checkpoint,
every oracle/mutation, temporal and spatial gate, source/support row, signed
diagnostic, resource sample, chunk digest, and final Merkle root.  It means
only that the bounded floating scout completed under this contract.

## 14. Static feasibility audit on 32 cores / 128 GiB

One dense complex128 `4096 x 4096` component is `256 MiB`.  The nine stored
components of `(p,b1,b2)` are `2.25 GiB`.  Incoming, full-step, half-step,
stage, nonlinear, physical, semigroup-coefficient, and FFT workspaces give a
conservative projected fine-grid peak of `35--55 GiB` PSS.  The coarse peak is
smaller.  Sequential grids therefore fit the `80 GiB` PSS cap with at least
`32 GiB` host headroom.  Fifteen retained coarse checkpoints require about
`10 GiB`; manifests and chunk overhead should keep disk below `16 GiB`, inside
the `24 GiB` cap.

Runtime is the binding risk.  One triangular nonlinear evaluation is roughly
27 two-dimensional transforms: nine for `Q(p,p)` and nine for each
`DN(p)b_n`, with `p` transforms reused.  One one-vs-two-half-step trial uses
five nonlinear evaluations, about 135 transforms.  If the accepted mean step
is near the `2e-10` cap, each grid needs about 2000 accepted steps.  On the
frozen 28-worker SciPy/DUCC backend, the unbenchmarked static estimate is
approximately `10--24 hours` total and `35--55 GiB` peak PSS.  If the mean
accepted step falls materially below `1e-10`, the 24-hour cap is likely to
fire.

Thus the lifecycle is memory-feasible but runtime-marginal on the stated
host.  B123 does not authorize relaxing tolerances, dropping the fine grid,
raising the wall cap, or changing the integrator after launch.  A capacity
failure is an accepted bounded outcome and supplies no evidence about the PDE
candidate.

## Truth boundary

This contract defines a deterministic floating screen for the triangular
center.  Step doubling estimates discretization disagreement; grid comparison
and annulus gates estimate resolution disagreement.  None is an outward
rounding argument or a bound on the continuum tail.  The strain quantity is
the explicitly defined Wiener majorant along the floating path, not an exact
signed strain integral.  The signed core/return values are diagnostics with
no promoted threshold.

No execution has been performed.  No center, source size, nonautonomous gain,
nonlinear radius, endpoint box, B95 entry, trajectory, continuation,
arbitrary-data regularity, global regularity, blowup, or Clay claim follows
from this document or from a future `CandidateLedgerComplete` status.
