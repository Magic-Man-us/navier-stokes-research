# B154 Python design: nonautonomous affine-response boundary

Date: 2026-08-30
Status: proven
Scope: executable exact attachment of the B153 heat corrector to one
conditional `L2` representation stop; projected-center, B122, affine,
adjoint, residual-budget, endpoint, lifespan, uniqueness, continuation, and
regularity routes remain open

## Purpose and exact rejection boundary

B154 seals one narrow conclusion. After reconstructing the B153 field
`S1=P_(F1+ perp)J2`, a single exact mode proves

```text
||Y1(T4)||_2>1800000000.
```

For every B56-launched Leray-Hopf weak solution, the exact launch norm and
energy inequality give

```text
868276^2<||U0||_2^2<868277^2,
||u(T4)||_2^2<=||U0||_2^2,
```

so `||u(T4)||_2<868277`. Under the remaining explicitly stored decomposition

```text
h=Y1+rho at T4,
h=(I-P_(F1+))u,
```

orthogonal projection and the reverse triangle inequality imply

```text
||rho(T4)||_2>1799131723.
```

The only rejected predicate is

```text
SmallL2RemainderAroundY1 := [||rho(T4)||_2<=1799131723].
```

The certificate does not reject the exact heat kernel, `F1+`, the actual
tail, either evolved-center proposal, or an adjoint route.

## Boundary and reconstruction

The public builder accepts the sealed B153 certificate and exact B56 launch.
It serializes and strictly revalidates B153, validates the launch through the
reused exact-field adapter, and checks the B153 mathematical digest and launch
attachment.

B154 does not trust the coefficient printed in the proof. It independently
replays `J1` and `J2`, reconstructs the 680-mode `F1+` set, rebuilds all 6,810
rows of `S1`, and compares the resulting field, support, and rate digests with
the B153 ledger. Only then does it extract the selected mode and its Hermitian
partner.

The builder also sums the squared coefficient norm over all 44 validated
launch rows. It uses the complete Hermitian field exactly as serialized, with
no half-lattice factor.

## Strict certificate models

Every record inherits a frozen Pydantic v2 model with strict validation,
forbidden extras, validated defaults, and mandatory instance revalidation.
The models are immutable mathematical certificate records rather than
transport DTOs. JSON serialization is used only at the predecessor and
mutation-test trust boundaries.

### `B154SourceReplayLedger`

This ledger freezes:

- B153 schema, outcome, and mathematical digest;
- launch count and digest;
- `F1+` count and canonical support digest; and
- `S1` row count, complete field digest, support digest, and rate digest.

It records both strict input validations and the fresh complete `S1`
reconstruction.

### `SelectedModeReplayLedger`

The selected row is

```text
k*=(-13182,0,0),
|k*|^2=173765124.
```

The ledger stores the exact three-component Gaussian-rational coefficient,
its reflected coefficient, exact square, and fraction digest. The builder
checks that the row lies outside `F1+`, is real and transverse, and has the
correct Hermitian partner. Its validator recomputes the square and digest and
freezes the exact coefficient; a copied Boolean cannot own the result.

### `LaunchEnergyLedger`

This ledger reconstructs

```text
||U0||_2^2
=967008584927576231996621488774239040472640130
 /1282667061888222790430743663641849
```

with digest
`32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96`.
It stores and recomputes both positive rational margins in the strict bracket
`868276^2<||U0||_2^2<868277^2`. The Leray-Hopf energy inequality then proves
the strict endpoint cap used by the conditional ledger; the cap is no longer
an unproved assumption.

### `HeatKernelLowerBoundLedger`

This ledger owns

```text
K_a(t)=(a*t-1+exp(-a*t))/a^2,
a*T4=43441281/625000>1,
K_a(T4)>(a*T4-1)/a^2.
```

The rational lower bound is reconstructed as

```text
42816281/18871448949209610000000
```

and tied to its SHA-256 digest. The strict endpoint inequality uses positivity
of the exponential; the nonnegative-time identity separately records
`exp(-x)>=1-x`. The positive `Lambda=-Delta` rate convention is part of the
model.

### `OneModeObstructionLedger`

The selected coefficient square and kernel lower bound are multiplied exactly.
The resulting reduced rational `L*`, its digest, the two integer cross-products,
their positive margin, and the margin digest are all serialized. Validators
recompute every rational digest, cross-product, and dependency.

The proof uses only the displayed mode. The Hermitian partner supplies an
additional equal contribution but no pair factor enters the threshold.

### `ConditionalSmallRemainderLedger`

This model keeps every implication visible:

1. the exact launch norm and Leray-Hopf energy inequality prove the strict
   endpoint solution cap;
2. orthogonal projection gives the strict tail cap;
3. the exact one-mode result gives the corrector lower bound;
4. the decomposition and reverse triangle inequality give the remainder
   lower bound; and
5. the strict lower bound negates the declared small-remainder predicate.

The model simultaneously freezes false any statement that the actual tail is
large, the heat kernel is invalid, or `F1+` itself is rejected.

### `NonautonomousDesignLedger`

The exact projected-center, B122-center, affine-response, affine-remainder,
and terminal-adjoint formulas are retained as theorem-design identities. The
model expressly denies an infinite-dimensional adjoint passage. These strings
identify the next objects to construct; they are not numerical enclosures.

## Mutation and digest strategy

The top mathematical digest covers the schema, outcome, and complete ledger.
Standalone ledger validators also fail closed without relying on that top
digest. Coordinated attacks alter:

- the launch square together with its digest, square bracket, and endpoint cap;
- the selected coefficient together with its square and digest;
- the kernel lower fraction together with its digest;
- `L*` together with its digest;
- the integer margin together with its digest;
- the conditional actual-tail flag;
- the adjoint-passage flag; and
- an open projected-center truth flag.

Additional attacks cover the B153 source count, top digest, predecessor
digest, and launch field.

## TDD and source locks

The initial public skeleton imported successfully. Its focused test reached
the builder and failed at the deliberate `NotImplementedError`, providing the
required behavioral RED rather than a collection failure.

The final source-lock tuple covers the four B154 implementation artifacts,
the parent-owned B154 proof and preflight, the immediate B153 test boundary,
B153's complete transitive lock set, and direct locks for the B56 proof and
test plus the B96 launch constructor used by the executable fixture. The B154
proof and preflight are read-only inputs to this packet.

## Nonclaims

All projected-center and B122 trajectories, both affine responses, adjoint
evolution and cylinder passage, actual-history remainder tubes, signed center,
affine and nonlinear budgets, complete residual budget, endpoint, B151 action,
B146 improvement, B106/B95 entry, lifespan, strong or mild existence through
`T4`, uniqueness, continuation, global or arbitrary-data regularity, and Clay
claims remain false.
