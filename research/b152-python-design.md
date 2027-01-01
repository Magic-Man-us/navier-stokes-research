# B152 exact reachable Fock-jet certificate design

Date: 2026-08-30
Status: proven
Scope: exact finite core, material jets, row-zero Taylor boundary, and one selected homogeneous channel

## Goal

B152 owns the finite, exact information needed before a reachable-set tube can
be attempted. It does not turn local Taylor information into an interval
statement. The executable boundary proves four things:

1. the frozen B56 launch and the depth-five Hermitian target ladder form the
   declared 66-mode core;
2. the complete material jets `J1`, `J2`, and `J3` reconstruct exactly;
3. the complete row-zero residual coefficients through order two agree by two
   independent algebraic paths; and
4. one explicitly selected homogeneous degree-three ancestry resums exactly,
   giving an all-time sign for only its paired degree-four residual channel.

Every action, tube, tail, complete interval-sign, endpoint, and regularity flag
remains false.

## Boundary inputs

The builder accepts exactly two inputs:

- a `B151FockResidualObstructionCertificate`; and
- an `ExactGaussianFourierField` launch.

The B151 object crosses the boundary through
`B151FockResidualObstructionCertificate.model_validate_json(..., strict=True)`.
The launch crosses through the strict `EXACT_FIELD_ADAPTER`. The builder then
checks the frozen B151 mathematical digest, launch support count, launch field
digest, and the launch facts already attached to B151. A model instance is not
trusted merely because its Python type is correct.

## Model packet

The public certificate has a single mathematical ledger so the top digest is a
canonical hash of one typed payload.

| Model | Owned evidence |
| --- | --- |
| `B152SourceReplayLedger` | strict B151 and launch attachment |
| `FiniteCoreLedger` | depth, support census, support digest, heat rates, ordered-pair census |
| `MaterialJetLedger` | exact formulas, complete and core-projected counts and field digests, invariants |
| `PolarizationDelayLedger` | launch rows, `A2`, `A3`, delayed chain coordinate, bare cubic nonclaim |
| `SelectedHomogeneousAncestryLedger` | unique launch pair, two shear-first trees, rate identities, Duhamel formula, selected all-time sign |
| `CompleteResidualJetLedger` | complete `C1`, `C2`, `B2`, two reconstruction paths, selected subblock separation |
| `B152TruthLedger` | exact claims and fail-closed unproved gates |

Every model uses Pydantic v2 with `extra="forbid"`, `frozen=True`,
`revalidate_instances="always"`, `strict=True`, and `validate_default=True`.
Reusable numeric meanings use semantic aliases rather than unconstrained model
fields.

## Exact finite core

With `e=(0,0,1)`, `k0=(-338,1690,0)`, and
`r_d=(k0_x,k0_y,-d)`, the core is

```text
F=supp(U0) union {+/-r_d : -5<=d<=5}.
```

The builder reconstructs this set, rather than accepting a stored support.
It enumerates every ordered `(p,q)` in `F x F` for which `p+q` is in `F`, the
set of outputs reached by those pairs, every heat rate, and the maximum heat
rate. The canonical support digest hashes the sorted integer-mode list.

## Complete material-jet replay

The implementation evaluates the exact Leray-projected Fourier bilinear map
using the B144 `_bilinear_value` primitive. Sparse fields delete coefficients
that cancel to the exact zero vector. It then reconstructs

```text
Q0=Q(U0,U0),

J1=-Lambda U0+Q0,

J2=-Lambda J1+Q(J1,U0)+Q(U0,J1),

J3=-Lambda J2+Q(J2,U0)+2Q(J1,J1)+Q(U0,J2).
```

The certificate freezes complete counts and exact-field digests, not a sample
of modes. It separately freezes the projection of each jet onto `F` and the
positive target-horizontal-fiber counts. Mean-zero, Hermitian, transverse, and
invariant-Gamma properties are checked on every replayed coefficient.

## Polarization delay

For `q=r_2` and `b=(1690,338,0)`, the builder evaluates the normalized chain
coordinate on `U0`, `J1`, `J2`, and `J3`. It reconstructs

```text
J2_q=A2*(1,-5,-4394),

c2(0)=c2'(0)=c2''(0)=0,

c2'''(0)=i*A3.
```

The exact scalar fractions and reduced-fraction SHA-256 digests are frozen.
`A3*T4^3/6` is retained only as the exact bare Taylor term. Its accompanying
remainder-enclosure flag is a literal false.

## Complete row-zero residual by two paths

The direct path expands the complete target convolution coefficient at each
Taylor order and adds the exact neighboring-chain term:

```text
R_d=(b dot Q_r_d(u,u))/lambda
    +i*lambda*(x*c_(d+1)+conj(x)*c_(d-1)).
```

The independent chain path uses

```text
R0^[n]=coefficient_n(c0'+lambda*c0)
       +coefficient_n(i*lambda*(x*c1+conj(x)*c_-1)).
```

At order two this requires `J3` through the `c0'` term. Both paths must produce

```text
R0(t)=C1*t+(C2+i*B2)*t^2+O(t^3).
```

The selected `(2e,r_2)` pair is reconstructed independently with both Fourier
orders. Its coefficient is stored as a strict positive subblock of the
complete `B2`; a validator rejects equality or reversal.

## Selected homogeneous ancestry

The executable selection is not inferred from the complete `J2` value. The
builder enumerates unordered nonvertical launch pairs summing to `k0` and
finds the unique pair

```text
alpha=(6591,2197,0),
beta=(-6929,-507,0).
```

It verifies the selected leaves and their Hermitian reflections, the common
heat rate `H`, and the vanishing complete ordered interaction of `alpha` with
`beta`. It then reconstructs both shear-first trees using the additional leaf
`-2e`:

```text
(alpha,-2e) then beta,
(beta,-2e) then alpha.
```

Their exact sum must equal `A2*(1,-5,-4394)`. The rate ledger reconstructs

```text
L=|r_2|^2,
delta=2H+4-L,
2H+4=L+delta.
```

The certificate records the finite Duhamel identity

```text
u_q,sel^[3](t)
=A2*exp(-L*t)*(1-exp(-delta*t)*(1+delta*t))/delta^2*v
```

and the complete ordered interaction with the degree-one `2e` row. Since
`A2>0`, `delta>0`, and `exp(y)>1+y` for `y>0`, this one selected degree-four
imaginary residual is positive and its degree-zero dual pairing is negative
for every positive time. The complete degree-four homogeneous sum remains
unsigned.

## TDD and mutation order

The first importable test called the public builder and failed at its deliberate
`NotImplementedError`; collection and imports succeeded. After implementation,
the focused tests run in this order:

1. source and 66-mode core;
2. complete jets and polarization delay;
3. selected ancestry and all-time selected sign;
4. complete residual and independent path equality;
5. strict JSON replay, truth boundary, direct owning-ledger mutations,
   predecessor mutation, and launch mutation; and
6. source locks.

The mutation gate changes the core support digest, `J3` count, `A3`, ancestry
pair census, complete `B2`, a false truth flag, the top digest, the predecessor
digest, and the launch support. Every mutation must fail at a strict boundary.

## Explicit theorem boundary

The certificate proves no action bound, rational center tube, tail-energy
envelope, complete residual sign on a time interval, signed finite residual
integral, endpoint target bound, B106/B95 entry, strong or mild lifespan,
uniqueness, continuation, global regularity, arbitrary-data regularity, or
Clay result. Floating numerical scout output is not a model field, digest
input, or theorem premise.
