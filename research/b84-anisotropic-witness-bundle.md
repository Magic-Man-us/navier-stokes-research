# B84: anisotropic witness-bundle scout at s=0

Date: 2026-08-29

Status: **exact GO for the 592-dimensional restricted Galerkin block; NO-GO for treating that
block as invariant or as an infinite-tail certificate.**

The B83 positive-form direction is a metric artifact on this finite block: after adjoining its 80
real tail coordinates, the restricted operator is Hurwitz and admits an exact rational
nondiagonal Lyapunov metric.  The enlarged block nevertheless has large, exactly nonzero leakage
to 21,368 omitted real coordinates.  Nothing here controls a residual, nonlinear self-map,
cocycle, infinite tail, continuation, global regularity, or the Clay problem.

## 1. Locked reconstruction

The final read-only check observed repository HEAD

```text
cf629d7859cc622180778fcba73b4e44a14f9b5d
```

and these unchanged source hashes:

```text
B79 proof f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109
B79 test  8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a
B80 proof 979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7
B80 test  c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22
B83 scout 9afc52843e85adee838b1c6bbeca5be0821dbada8083f4ab3dd46a8f3ca2c467
```

B80 remained an untracked candidate; its hashes identify the exact bytes used.  No repository file
was edited.

The normalized operator is

```text
A0 = L^(-1) DN(c0) - L^(-2) Lambda,       L=4394,
```

in the real Hermitian transverse coordinates and adapted diagonal metric used by B82.  The center
support/digest are 44 and

```text
2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608.
```

B83's exact viscosity-Schur witness uses low coordinate 14,

```text
((0,0,4), second transverse basis, real phase),
```

and 80 distinct real tail coordinates.  Those coordinates occupy 40 representative Fourier
modes.  Appending them to all 512 `E4` coordinates therefore gives an exact 592-dimensional
coordinate set with no duplicates.

## 2. Exact restricted matrix and block structure

Direct exact action reconstruction gives

```text
dimension       592
nonzero entries 3216
matrix digest   8ab619ad4c36614d2ffd15d09801df26312e6ca352ab5040504c144229808c92.
```

The undirected exact nonzero graph has 51 components.  Their sizes are

```text
82,
28 x 6, 20 x 6, 14 x 8, 12 x 4, 10 x 4,
1 x 22.
```

All 80 added coordinates and two low coordinates lie in the single 82-dimensional component.
The remaining 510 coordinates are unchanged low-only B82 components.  This exact decomposition is
why a dense 592-dimensional certificate is unnecessary.

## 3. Floating spectral screen

In adapted orthonormal coordinates, blockwise double-precision diagnostics give

```text
full restricted spectral abscissa   -4.9508033471481391e-8
imaginary part of rightmost value    5.4369865861805963e-9
relative right eigen-residual         3.3720876744664489e-16
numerical abscissa                   866.41349114516311
operator two-norm                  1740.3032710251573
Henrici departure                  1834.4340380868089
commutator Frobenius norm       4309489.2510744249
global eigenvector condition       1.682517926682102e15.
```

The block is profoundly nonnormal: positivity of the fixed-metric symmetric form does not imply a
positive spectral abscissa.  The global eigenvector-basis condition also makes the floating sign
alone unsuitable as a theorem.

The critical 82-dimensional block has a better separated rightmost pair:

```text
spectral abscissa            -8.244785907339720e-7
imaginary part                3.499821129934401e-8
left/right eigenvalue condition 1107.4400723614374
right residual                9.768281928072303e-14
left residual                 8.811766220815829e-14.
```

These values are diagnostics only.  Hurwitzness below comes from rational inequalities, not from
the floating eigenvalues.

## 4. Exact rational nondiagonal Lyapunov certificate

A direct numerical solution of

```text
A82^T P + P A82 = -G82
```

used the full real 82-dimensional component.  A fail-closed check rejected a tempting 41-complex-
coordinate shortcut because this real component is not closed under phase pairs.

The numerical solve used a `6724 x 6724` Kronecker operator occupying 361,697,408 bytes.  In adapted
coordinates the resulting diagnostic metric had

```text
lambda_min(P) ~= 0.0076920553991955964
lambda_max(P) ~= 9.788980887680896e10
condition(P)  ~= 1.2726092545699277e13,

lambda_min(-A^T P-PA) ~= 0.77823913261047284
lambda_max(-A^T P-PA) ~= 1.4172705227848741.
```

The large condition number makes this floating solve unsuitable by itself.  Every real entry of
`P` was therefore rounded to the exact dyadic grid `2^-40`, after which both matrices were rebuilt
from the exact rational `A82` and factored by exact rational LDL:

```text
P40 matrix digest
  20e7c92e72ce4b208f251fdaba811849b0f494de88f1910dcd054cc090661142

P40 exact LDL
  all 82 pivots positive
  minimum pivot ~= 1259618.7017960178
  ordered pivot digest
  400ccb31ada004b1fa2fad9a4bfaeb1e99828fd70d37988ef5362dd1c1a96d73

Q40=-(A82^T P40+P40 A82) matrix digest
  d65b6565b57eea1448eb101aa1754020fa013109de4f41ff9cf9416b984d0f47

Q40 exact LDL
  all 82 pivots positive
  minimum pivot ~= 31.454725439190558
  ordered pivot digest
  228e554bf56f201476f6f7e14fc66f67cbb8d4424c78d22aa275b664591deee9.
```

The matrices are not diagonally dominant; LDL is essential.  Since the other 510 coordinates are
exactly the unchanged B82 low-only components, B82's prior exact fixed-`G` LDL applies there.
Taking `P40` on the 82 block and `G` on the other 50 blocks yields an exact block-diagonal,
nondiagonal Lyapunov metric for the complete 592-dimensional restricted operator.  Therefore that
finite restricted operator is rigorously Hurwitz.

## 5. Exact leakage boundary

The 592-dimensional space is not invariant under `A0`.  Exact full action of its basis directions
produces

```text
21368 omitted real coordinates
43580 nonzero leakage entries
leakage digest 698d7f8cfc5bd8836c9572b29cdeb51aa55cf9cb4cf131a8faed93f012b4d844.
```

In adapted coordinates, floating diagnostics are

```text
leakage operator two-norm ~= 1740.2841603368609
leakage Frobenius norm    ~= 24547.06669157605.
```

The Frobenius norm was accumulated as an exact rational square; its fraction digest is

```text
2974b661c3fea29dee0348050757867582039cabdc88e32b987ffa72469e94c1.
```

Thus the exact finite Lyapunov certificate must not be promoted as contraction of the infinite
linearized equation.  The leakage is comparable to the entire finite-block operator norm, not a
small perturbation justified by the present ledger.

## 6. Reproduction and resources

Primary exact/spectral/leakage scout:

```text
/tmp/b84_anisotropic_bundle_scout.py
SHA-256 ebe0d8edb5bb1525edaf0ada55c73e2c63510f35fc2167477cafa38e27bac37f
```

Final run:

```text
OPENBLAS_NUM_THREADS=32 /usr/bin/time -v .venv/bin/python \
  /tmp/b84_anisotropic_bundle_scout.py
exit 0; wall 4:54.81; user 352.53 s; system 2.81 s;
CPU 120%; max RSS 643780 KiB; swaps 0.
```

Lyapunov/rounding/exact-LDL scout:

```text
/tmp/b84_lyapunov_attempt.py
SHA-256 c4411f0c01bae9d3857401e6ddbb8dbe4692fdd0f425001670a94e3e03969aea
```

Final exact-LDL run:

```text
OPENBLAS_NUM_THREADS=32 /usr/bin/time -v .venv/bin/python \
  /tmp/b84_lyapunov_attempt.py
exit 0; wall 3:07.45; user 325.86 s; system 3.66 s;
CPU 175%; max RSS 1578508 KiB; swaps 0.
```

An earlier monolithic dense spectral attempt was interrupted before producing evidence and was
superseded by exact graph-block decomposition.  No repository file was written or modified.

## 7. Next blocker

The immediate finite metric problem is solved, but the infinite-tail problem is not.  A sound next
step must either:

1. enlarge the anisotropic block through a controlled closure of the 21,368 omitted coordinates
   and prove the closure terminates or leaves a genuinely small far-tail coupling; or
2. combine the exact `P40` block with a relative far-tail commutator estimate and a rigorous Schur
   bound for both directions of the 43,580-entry leakage operator.

Simply calling the 592-dimensional certificate an invariant cone, discarding leakage, or reusing a
B79 stretching covector as a state-equation tail bound would be invalid.
