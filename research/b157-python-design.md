# B157 Python design: bounded B122 spacetime resource pilot

Date: 2026-08-30
Status: proven
Scope: exact B122 launch/lattice replay, deterministic resource arithmetic,
process-tree preallocation gates, and a synthetic small-grid center/tangent/
transpose-dataflow check; no physical `N=2304` or `N=3072` run, validated
physical adjoint, trajectory enclosure, endpoint theorem, lifespan, uniqueness,
continuation, regularity, or Clay claim

## Purpose

B157 is the preallocation packet for the B155/B156 physical B122 pilot. It
answers a narrow engineering question before large arrays are authorized:

```text
Can the exact source conventions, lattice, terminal covector, FFT wiring,
ETDRK2 dataflow, resource arithmetic, and process-tree stop gates be made
executable without allocating a physical grid?
```

The answer is yes. The packet does not answer whether the physical pilot will
fit, whether its floating center or adjoint is accurate, or whether any PDE
bound follows from it.

## Source and exact-input boundary

The public builder rehashes thirty-four upstream artifacts before constructing any
array. The locks include the hostile-reviewed B155 contract, the final B156
preflight, the B122 proof and test, the retired B123 contract and review, the
exact B56 proof/test/launch constructor, and the complete local Python import
closure loaded by importing the B157 module in a fresh interpreter. That
closure contains 25 repository Python modules. Twenty-four are locked by the
module; the B157 test locks the module itself to avoid recursive self-locking
and checks exact isolated-manifest equality. The B56 launch crosses the public
boundary through the existing exact-field `TypeAdapter` with strict validation.

Fresh exact replay then reconstructs

```text
g1=(-46,9,0),                 |g1|^2=2197,
g2=(9,46,0),                 |g2|^2=2197,
g1 dot g2=0,
k(a,b,n)=a*g1+b*g2+n*e3,
|k(a,b,n)|^2=2197*(a^2+b^2)+n^2.
```

Every launch mode is mapped to an integral `(a,b,n)` coordinate and every heat
rate is reconstructed. The exact launch census is `44=40+4`; the complete
field, planar field, shear field, planar quadratic, four grade-preserving
linearized outputs, and projected shear self-interaction receive the sealed
B122 digests.

The maximum launch horizontal coordinate is `754`. It is an oracle result, not
permission to place the physical launch on a small grid. The synthetic grid
never aliases, truncates, or evolves the B56 coefficients.

## Terminal covector

The terminal target is reconstructed in physical and lattice coordinates:

```text
k0=(-338,1690,0)=k(14,34,0),
|k0|^2=2970344,
g_k0=(-25i/52,-5i/52,0),
g_-k0=conj(g_k0).
```

The complete Hermitian pair gives

```text
[g,u(T4)]_R=-Im u_(k0,x)(T4).
```

No small-grid terminal vector is identified with this physical mode. The
small-grid test uses a separate synthetic projected covector solely to exercise
the forward-tangent/backward-transpose wiring.

## FFT and strict-mask conventions

For a grid of size `N`, logical coordinates map by

```text
i=a mod N,                  j=b mod N.
```

The retained mask is exactly

```text
3*abs(a)<N and 3*abs(b)<N.
```

Equality is excluded. Inputs, bilinear outputs, stages, and accepted states are
masked. The diagnostic transform convention is

```text
coefficient -> physical: ifftn(..., norm="forward"), sign +,
physical -> coefficient: fftn(..., norm="forward"), sign -,
differentiation: i*k.
```

NumPy FFT is used only by the synthetic diagnostic. B155 requires a
SciPy/DUCC physical backend. B157 neither validates equivalence between those
backends nor authorizes substituting NumPy for the physical runner.

The synthetic rotational kernel is compared against a second implementation
that performs direct coefficient convolution, exact logical-coordinate
addition, curl, and Leray projection without an FFT. A mixed grade `0,1 -> 1`
oracle uses both ordered interactions. Both paths produce six nonzero
coefficients and agree below `1e-12`; their complete binary output digests and
both observed error scalars are stored and revalidated independently.

## Cancellation-safe heat factors

The scalar and array heat-factor paths implement

```text
x=lambda*h,
Phi1=h*sum_(m=0)^24 (-1)^m*x^m/(m+1)!,
Phi2=h*sum_(m=0)^24 (-1)^m*x^m/(m+2)!.
```

The mandatory 25-term branch is used when `x<=1/8`, including equality and
`lambda=0`. For `x>1/8`, the runner uses

```text
Phi1=-expm1(-x)/lambda,
Phi2=(expm1(-x)+x)/(lambda*x).
```

The branch, term count, formulas, recurrence denominators, and both returned
Phi values are serialized. The `PhiEvaluation` validator recomputes both
values from `(lambda,h)`; changing a value while retaining the branch is not a
valid replay.

## Synthetic center and transpose-dataflow pilot

The canonical diagnostic uses `N=6`, 16 fixed ETDRK2 steps, and

```text
T=1/10000,                  h=1/160000.
```

It stores grade-zero `p` and positive grades `b1,b2`; negative grades are
reconstructed by Hermitian reflection for the complete 16-pair defect census.
The evolved equations use the actual B122 rotational forms

```text
N_p=B(p,p),
N_b1=B(p,b1)+B(b1,p),
N_b2=B(p,b2)+B(b2,p).
```

The tiny synthetic datum has no physical interpretation. It is selected only
to make each code path nonzero while satisfying the mask and transverse
projection. Zero-mode, mask, planar Hermitian, reconstructed-shear Hermitian,
and transverse gates are checked initially and finally.

The canonical packed real state has dimension `162`. For each accepted step,
the implementation applies the exact tangent update to all basis columns and
forms its dense real Jacobian. The reverse pass multiplies by the literal
matrix transpose. Agreement of terminal tangent and initial adjoint pairings
is therefore a tautological algebraic check that serialization, stage order,
packing, and reverse traversal are wired consistently. It is not evidence that
the physical matrix-free B122 adjoint has been implemented correctly.
The two canonical pairing scalars are frozen and revalidated independently of
the top digest, so a coordinated pairing/defect/top-digest mutation fails at
the owning small-grid ledger.

The public configuration accepts only the canonical
`(grid_size,step_count)=(6,16)` replay.
There is no public `N=64` dense-Jacobian path: a larger diagnostic request is
rejected by Pydantic before any resource snapshot or array exists. The builder
strictly revalidates even an existing `SmallGridPilotConfig` instance, so an
unchecked `model_copy(update={"grid_size":64})` cannot bypass the boundary.
The final-state and mathematical digests are mandatory for every complete
B157 certificate.

## Resource arithmetic and preallocation gate

One complex horizontal plane costs exactly `N^2*16` bytes. The center stores
nine planes. An adjoint grade radius `M` stores `3*(2M+1)` planes. Thus:

| grid | radius | plane bytes | center bytes | adjoint bytes | center + adjoint |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2304 | 4 | 84,934,656 | 764,411,904 | 2,293,235,712 | 3,057,647,616 |
| 3072 | 6 | 150,994,944 | 1,358,954,496 | 5,888,802,816 | 7,247,757,312 |

These are exact raw-array lower-level arithmetic, not complete workspace
bounds. The B155 `30--50 GiB, 6--14 h` and `50--75 GiB, 18--36 h` projections
are stored explicitly as unbenchmarked contract ranges. Their order and exact
declared endpoints are revalidated. Sixteen steps imply a ceiling multiplier
of `125` to a 2,000-step target.

Before and after the small run, Linux `/proc` is traversed from the current PID
through all descendants. The before-run snapshot is validated before the
small allocation; the after-run snapshot is validated immediately afterward.
The gate records process-tree PSS, maximum one-process RSS, process-tree
`VmSwap`, live threads, and host `MemAvailable`. It stores only the larger of
the two endpoint PSS observations and does not claim continuous sampling.
Acceptance requires

```text
tree PSS < 80 GiB,
single-process RSS < 96 GiB,
MemAvailable > 16 GiB,
tree VmSwap = 0,
live threads <= 30.
```

The deterministic unit boundary uses injected `ResourceSnapshot` values. One
separate integration test reads live `/proc` and applies the same validator.
The public builder itself always uses the live path and fails before the small
run when the first endpoint is unsafe, then checks again after the run. The
future physical pilot also has a `70 GiB` stop threshold. Passing B157's small
gate does not authorize the physical allocation; separate review is serialized
as mandatory.

## Determinism and validation boundary

The physical-run schema requires lexicographic traversal, fixed `2^16`
coefficient reduction chunks, one-thread pairwise reduction within and across
chunks, and fixed checkpoint/recompute scheduling. B157 records these
requirements but does not execute the physical reduction or checkpoint code.

All certificate records are strict, frozen Pydantic v2 models with forbidden
extras, validated defaults, and mandatory instance revalidation. Standalone
validators recompute exact identities and resource arithmetic. The top digest
covers the stable ledger while excluding runtime resource samples and elapsed
nanoseconds. Mutation tests first validate an unmodified JSON baseline, then
attack source, exact, each kernel error scalar, resource ranges, Phi outputs,
pilot, truth, allocation, and top-digest boundaries and assert the owning error
location and message.

## Truth boundary

B157 proves only that the bounded executable mechanics above replay. It
freezes false all claims that a physical grid was allocated, the SciPy/DUCC
backend or physical matrix-free adjoint was validated, the physical center or
target was computed, any trajectory or residual was enclosed, or an endpoint,
lifespan, uniqueness, continuation, global, arbitrary-data, or Clay theorem
was proved.
