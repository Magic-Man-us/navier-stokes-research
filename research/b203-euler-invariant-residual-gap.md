# B203 research record: Euler-invariant residual gap

## Objective

B202 identifies the instantaneous quotient `rho` as the squared alignment
between the centered nonlinearity and the spectral-centroid direction. Its
bounded search does not find a near-saturator, but that observation supplies no
analytic gap. B203 asks whether the two Euler invariants impose an exact
statewise residual that ordinary Cauchy--Schwarz misses.

## Reduction

For `b=C/(2V)` and `r=n-bm`, B202's least-squares identity is

```text
||r||_1^2 = DE A_c (1-rho).
```

Energy and vorticity orthogonality produce two linear measurements of this
same residual:

```text
(r,y) = S-bA,
(r,z) = -b Gamma.
```

The exact `H^-1` Gram matrix of `y,z` packages both measurements. Orthogonal
projection gives

```text
DE A_c(1-rho) >= v^T G+ v.
```

The pseudoinverse and range statement are load-bearing: using the inverse or
determinant formula without separating the singular case would leave a real
logical hole.

## What the theorem resolves

B203 proves:

- the full two-constraint state-dependent gap;
- each scalar one-constraint gap;
- equality requires `S=bA>0` and `Gamma=0`;
- `S<=0` or `Gamma!=0` forces strict `rho<1`;
- a strictly homochiral multi-shell state has `Gamma!=0`, so it cannot
  saturate;
- an exact rational three-coordinate witness saturates the Gram lower bound;
- an exact rational rank-one witness validates the singular dispatch.

The finite-dimensional witness is deliberately described as Hilbert-space
algebra, not as an NSE state. It has an abstract helical curl operator and a
nonlinearity satisfying both Euler orthogonalities, but no claim is made that
the nonlinearity comes from a periodic quadratic convolution.

## What remains open

The right side is state-dependent. It can approach zero if

```text
S-bA -> 0,       Gamma -> 0,
```

or if the invariant directions become badly conditioned. B203 supplies no
uniform lower bound for the normalized Gram quadratic, and therefore no
uniform `kappa<1` for B202.

The next falsifiable gate is to normalize

```text
Delta_inv = v^T G+ v / (DE A_c)
```

and search or estimate it on the B202/B196 families. A useful analytic result
would have to control both the invariant mismatch vector and the smallest
nonzero Gram eigenvalue without excluding the concentrated mixed-chirality
states already present in the program.

## Verification design

The certificate is a strict frozen Pydantic v2 boundary. Its mathematical
digest covers the complete theorem ledger, exact witnesses, and truth flags.
The summary hashes source, proof, research record, evidence README,
certificate, and tests. Focused tests:

- reconstruct the complete rational witness independently;
- check the positive-definite formula and both one-constraint bounds;
- dispatch an exact singular Gram matrix;
- check the homochiral covariance sign with exact rational shell weights;
- reject re-signed witness, Gram, singular-dispatch, and truth mutations;
- reject artifact path and digest changes;
- rebuild certificate and summary byte for byte in place and in a fresh copy.

No existing B200--B202 source or artifact is modified or imported into the
certificate. Adjacent B201 and B202 tests are run only as regression gates.

## Strict conclusion

This is an exact statewise theorem, not an action budget or dynamical barrier.
There is no uniform gap, centered-action upper bound, continuation, global
regularity, or Clay claim, and no literature-novelty claim.
