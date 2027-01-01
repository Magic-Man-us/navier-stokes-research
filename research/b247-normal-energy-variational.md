# B247 normal-energy variational result

## Result

B247 replaces the B246 two-sided residual-product estimate by an exact
one-sided variational identity. With

```text
T = D_Q^(-1/2) Q A_q Q D_Q^(-1/2),
f = D_Q^(-1/2) K,
H = beta^2 I + T* T,
```

skew-adjointness of `T` gives

```text
Herm(F) = beta [D_P + f* H^-1 f].
```

For every injective finite trial map `V`, define

```text
M_V = beta^2 V*V + (TV)*(TV),
L_V = beta [D_P + (V*f)* M_V^-1 (V*f)].
```

Then

```text
L_V <= Herm(F)
```

in Loewner order. If one trial range is contained in another, the lower
matrices are ordered in the same direction. A directed proof that one finite
`L_V` is strictly positive therefore proves invertibility of the exact B233
Feshbach operator and full adjoint.

This is a substantive change in the proof burden. B246's explicit rate needs
the full high-to-high norm `||E_N T Pi_N||`, whose available structural bound
decays only algebraically. B247 needs only finite Grams of chosen columns:
`V*V`, `(TV)*(TV)`, and `V*f`. The analytic profile tail is therefore required
only columnwise for a frozen finite trial map.

## Exact residual-directed enrichment

The optimized trial response and normal residual are

```text
X_V = V M_V^-1 V* f,
R_V = f - H X_V.
```

They satisfy

```text
V* R_V = 0,
f* H^-1 f - (V*f)* M_V^-1 (V*f) = R_V* H^-1 R_V.
```

For a weak low direction `c`, let `v=X_V c`. The corresponding residual is

```text
r = f c - beta^2 v + T(Tv).
```

The plus sign is forced by `H=beta^2 I-T^2`. Adding `r` to the common trial
space and jointly reoptimizing all eight low right-hand sides produces a
positive-semidefinite rank-one Schur gain. If the exact residual is nonzero,
its gain in the targeted direction is strictly positive.

## Exact false-Galerkin sentinel

The artifact reconstructs the rational example

```text
beta = 1
T = [[0,-2],[2,0]]
f = [1,1]
```

with `H=5I`. Ordinary coordinate Galerkin corrections on nested dimensions one
and two are `1` and `2/5`; they decrease and the first is not a lower bound.
The normal-energy trial corrections are `1/5` and `2/5`. The first residual is
exactly `[0,1]`, its exact gap is `1/5`, and the wrong residual sign gives
`[8/5,1]`, violating the normal equation.

With low term `-1/2`, the one-mode ordinary calculation falsely reports
`+1/2`, while the exact full value is `-1/10`. This regression prevents the
exterior-flux term from being silently dropped.

## Binary64 candidate discovery

The B247 scout rebuilt the sealed B245 `(Ny,Nz)=(129,224)` sampled system. Its
initial optimized eight-column normal-energy lower matrix had minimum
`-9.88049221e-9`. A 16-column primal/dual basis gave `-9.61994456e-9`; adding
the normalized source gave `-9.30994722e-9`.

Sixteen eight-column transport powers produced a 152-column trial basis. The
minimum rose monotonically to `-3.58672274e-9`, while the second negative
eigenvalue crossed positive. Five subsequent one-column normal-residual
enrichments gave

```text
columns    sampled minimum eigenvalue
152       -3.58672274e-9
153       -2.74763272e-9
154       -1.94023735e-9
155       -1.14505948e-9
156       -4.56190991e-10
157       +1.39342520e-10
```

The run used 291.13 seconds wall time, 1,857.72 user CPU seconds, 41.58 system
CPU seconds, 56,037,468 KiB peak RSS, and zero process swap.

This is unsealed local reconnaissance, not a certificate. The 56 GB trial
basis was not persisted for independent replay. The scout uses binary64 normal
equations and restricts every transport output back to the sampled mode set.
In particular, its construction of `T(Tv)` omits transport that exits the set
on the first action and reenters on the second. That is exactly the positive
exterior-flux term that the rational no-go forbids us to ignore. The analytic
profile tail and the final matrix are not directed.

## What changed and what did not

B247 proves:

- the exact Hermitian normal-energy identity;
- a finite trial Loewner lower bound;
- monotone improvement under nested trial spaces;
- an exact residual-gap identity and targeted enrichment rule;
- failure of ordinary first-order Galerkin monotonicity.

B247 records, without promoting it to proof evidence:

- an unsealed positive binary64 sampled-model reconnaissance value at 157
  columns.

B247 does not prove:

- that the 157-column candidate survives exterior reentry or directed error;
- a positive exact lower matrix for the intended B234 analytic profile;
- current adjoint-kernel triviality;
- external source compatibility;
- a nonlinear stationary root;
- trajectory control or Navier--Stokes regularity;
- a Clay solution or literature novelty.

## Next falsifiable gate

Freeze a smaller, conditioned version of the successful trial space and
directly enclose

```text
V*V,
V*f,
(TV)*(TV)
```

including every analytic exterior coefficient. Use directed LDL or Cholesky
for both the trial metric and the final eight-by-eight `L_V`. The target margin
is only `1.39e-10`, so candidate conditioning and exterior-reentry size must be
measured before investing in a full interval replay.

## Artifact identities

```text
proof SHA-256
323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5

source SHA-256
4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17

payload SHA-256
b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61

report SHA-256
94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529
```

## Verification

Eleven focused tests pass. The stable B233--B247 transitive suite passes 138
tests in 219.17 seconds (`3:39.49` wall time), with 19,545,404 KiB peak RSS and
zero process swap. Repository Ruff, focused formatting, strict mypy over 357
source and test files, report replay, and `git diff --check` pass. Both
deterministic scanners parse 399 Python files without error and have zero B247
finding. Both independent final hostile rereviews return `GO`.
