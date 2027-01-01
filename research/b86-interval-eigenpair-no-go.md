# B86 bounded interval/eigenpair certification screen

Date: 2026-08-29

Status: **the requested finite real eigenvalue was not certified.**  The exact localized Schur
route is ruled out by a two-cycle obstruction, and the scalar bordered Newton/Krawczyk route is
singular at working precision because the target is an apparent double eigenvalue.  This report
preserves those two validation obstructions; it does not turn the B85 floating diagnostic into a
theorem.

## Frozen inputs and reconstructed object

The two B86 programs fail closed on the B85 scripts and replay the exact Fourier actions.  The
observed hashes are

```text
B82 exact scout             446299e7ac50e89c1b3b44b2f8c82c23263d2cbf371f7534ed0b567d0e463873
B83 exact Schur scout       9afc52843e85adee838b1c6bbeca5be0821dbada8083f4ab3dd46a8f3ca2c467
B84 bundle scout            ebe0d8edb5bb1525edaf0ada55c73e2c63510f35fc2167477cafa38e27bac37f
B84 Lyapunov scout          c4411f0c01bae9d3857401e6ddbb8dbe4692fdd0f425001670a94e3e03969aea
B85 closure scout           7348dc1524a3ca47311b6e1079069b23b99bda664aaef07ad7a1c642c91e42ba
B85 spectral refinement     5aea9779843252411c8b18f658186cd1853f9bed2616e649d8e09a65a53a3dfc
B86 localization scout      25c2704db53061827d6e3155746ef8b1c224b3357ee06978c7b94ecbcc098c20
B86 bordered scout          27a28466506013435ff1ea3042d98f787d72e60085beb64877516b828ff1f53c
```

The final B86 scripts additionally lock the current B67, B79, and B80 proof/test bytes and the
B57/exact-action implementation bytes.  The B83 historical source ledger names B79 proof/test hashes
`f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109` /
`8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a` and the
then-candidate B80 proof/test hashes
`979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7` /
`c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22`.
At the final read, the repository B80 proof had become, and B86 now locks,
`20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835`, while its test
hash remained the same.  The proof bytes do not enter the matrix construction, and the replayed
matrix agrees exactly with B85.  The historical discrepancy is recorded rather than hidden.

```text
B67 proof/test  8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862
                1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4
B79 proof/test  f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109
                8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a
B80 proof/test  20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835
                c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22
B57 generator   edbfd33ccf3dfa48ae5c52c65aabac87886058c19617fe6017e53bdd00a4a2a7
exact actions   a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
```

Both runs reconstructed

```text
one-hop coordinate count       21,960
exact nonzero matrix digest    7dbc42bd4c238064aac24f1f4be86ed6ed58f0403c7dfd943499a1b8ed64332b
critical component dimension   2,264
critical exact-column digest   fccf785b9ac200db98e4c8c38fb51cedfa35c72a62660c533f160bee63b27c52
floating target                68.916643011519312
right residual                 7.0245175225473544e-12
```

No matrix or action was built on the 367,524-coordinate next omitted layer.  The B85 helper does
enumerate that next record set while forming the one-hop closure; B86 did not expand it.

## 1. Exact obstruction to the localized Schur route

For a selected core, write the exact rational critical matrix in block form with complement `D`.
At a real `lambda`, a standard comparison/H-matrix resolvent certificate would require a positive
vector `w` such that

```text
(lambda - D_ii) w_i > sum_(j != i) |D_ij| w_j.                 (1)
```

All diagonal denominators were positive at the rational lower endpoint `lambda=689/10`.  Define

```text
M_ij = |D_ij|/(lambda-D_ii),   i != j,       M_ii=0.
```

Condition (1) implies `rho(M)<1`.  In each of the complements obtained by deleting the top 4,
top 20, or top 100 coordinates of the refined eigenvector, local critical indices 292 and 845
remain and give the exact two-cycle product

```text
M_292,845 M_845,292
  = 11361159688251987924557140819714737910
    /343810325736742579946275674863921947
  = 33.044847224720321... > 1.                               (2)

canonical cycle digest
  8b405ba3fcca8cbd5c072f729d11b6ab123d6c1b39c97f54e1ac3c5657f733f9
```

Since `(M^2)_292,292` is at least the product in (2),
`rho(M)^2=rho(M^2) >= (M^2)_292,292 > 1`.  Thus no choice of positive diagonal
weights can make (1) true for any of the three requested localized cores.  This is an exact
obstruction to this Schur-resolvent proof, not just a failed floating search.

The complements also remain single connected components, of dimensions 2,260, 2,244, and 2,164.
For context only, power iterations on the comparison matrices gave Collatz ranges roughly
`[10.68,14.53]`, exact dyadic trial-weight minimum margins about `-1530`, and adapted symmetric
Gershgorin upper bounds near `2499.06`.  These diagnostics are not needed for the exact cycle
argument.

## 2. Full bordered Newton/Krawczyk attempt

To avoid the failed Schur split, the second program applied a rational diagonal similarity

```text
T = diag(t_i),  t_i = the exact dyadic value of float(sqrt(G_i)),
A_T = T A T^-1.
```

Therefore every entry of `A_T` is still an exact rational; this is not an untracked irrational
metric approximation.  The cached floating midpoint of this exact rational matrix is

```text
/tmp/b86_scaled_critical.npy
size    41,005,696 bytes
SHA256  31ad02f5d3be76ac716e0f9526a53d80d38353847dfc1756181ecca92d23fad5
```

For `F(v,lambda)=(A_T v-lambda v, v_p-1)`, the scout formed the 2,265 by 2,265
bordered Jacobian, interpreted the computed inverse `R` as an exact dyadic matrix, and bounded
conversion and matrix-product error with `gamma_m=m*u/(1-m*u)`, `m=2265`, `u=2^-53`.
For a max-norm ball the Newton map satisfies the sufficient radii inequality

```text
Y + Z0 r + C r^2 <= r,       Z0 + 2 C r < 1,                 (3)
```

where `Y >= ||R F(v0,lambda0)||_inf`, `Z0 >= ||I-RJ0||_inf`, and
`C >= max_i sum_(j<=2264)|R_ij|`.  The exact residual serialization digest was
`82ce314e5dd83946babc209e7d811f466d14be6198319d3bad5a9e9877a94cab`.

The adapted rational scaling reduced the exact residual infinity norm to
`1.1421324533687687e-12` and the maximum exact-to-midpoint Jacobian row-radius to
`2.2658139938662425e-13`, but the bordered system remained nearly singular:

```text
Y       0.055761326114390733
Z0      182.08694187008433
C       5.0499094295693877e12
||R||   5.0499094295699922e12
```

Consequently (3) has no admissible radius (`Z0>1`; the computed discriminant is negative).  The
same attempt in raw integer-frame coordinates was worse (`Z0=4701.63`), confirming that the final
failure is not repaired by the natural adapted scaling.

## 3. Why the bordered Jacobian is singular

A full dense diagnostic on the retained midpoint found the two eigenvalues nearest the target:

```text
68.91664301151944 + 0 i
68.91664301151884 + 0 i
```

The next nearest reported eigenvalues are near `-5.153e-8`, far from the target.  Thus the finite
target is numerically a multiplicity-two real eigenvalue, to about `6e-13`, rather than an isolated
simple root.  A scalar normalization removes only one eigenvector direction, so the bordered
Jacobian retains the second near-kernel direction.  This explains both the `5.05e12` inverse norm
and the failure of the one-vector Krawczyk map.

This double multiplicity is a floating diagnosis, not an exact symmetry theorem.  The next viable
certificate must first construct and verify an exact commuting symmetry/invariant splitting and
run a simple-root certificate in one symmetry sector, or use a two-dimensional invariant-subspace
or spectral-cluster interval theorem.  Repeating a scalar eigenpair Krawczyk calculation at higher
precision without removing the second kernel direction is structurally wrong.

## Commands and resources

```text
OPENBLAS_NUM_THREADS=32 /usr/bin/time -v .venv/bin/python \
  /tmp/b86_interval_eigenpair_scout.py

wall 5:13.32, user 408.08 s, sys 5.22 s, CPU 131%, max RSS 814,996 KiB, swaps 0

OPENBLAS_NUM_THREADS=32 /usr/bin/time -v .venv/bin/python \
  /tmp/b86_krawczyk_scout.py

wall 5:17.14, user 443.16 s, sys 5.37 s, CPU 141%, max RSS 842,148 KiB, swaps 0
```

Both scripts passed `python -m py_compile`.  They wrote only the listed `/tmp` files.  No tracked or
protected repository file was edited.

## Truth boundary

The exact result is limited to the failure of the requested positive-diagonal Schur-complement
resolvent certificate on the finite 2,264-dimensional B85 critical block.  The bordered calculation
is a failed, outward-bounded sufficient test plus a floating multiplicity diagnosis.  It does not
certify an eigenvalue, instability of the infinite linearized operator, a nonlinear self-map,
continuation, blowup, global regularity or irregularity, or any Clay-problem conclusion.
