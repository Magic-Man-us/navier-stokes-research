# B85: one-hop closure and finite spectral screen at s=0

Date: 2026-08-29

Status: **strong floating evidence of a positive eigenvalue in the finite one-hop closure; not yet an
exact spectral theorem.**  The component containing B84's exact 82-dimensional Lyapunov block has
a consistently reconstructed eigenvalue near `+68.916643011519`, with small right and left
residuals and moderate eigenvalue condition.  Exact trace and sign-structure shortcuts do not prove
the sign, so a rational interval eigenpair certificate remains a separate obligation.

This report is finite and read-only.  It is not an infinite-tail contraction or instability
theorem, residual estimate, nonlinear self-map, cycle, continuation theorem, global-regularity
claim, or Clay claim.

## 1. Locked reconstruction and one-hop definition

The final read-only hash check observed repository HEAD

```text
480e99ac3e142eb347fccba0a681d58cee99cbc6
```

and unchanged B79/B80 hashes:

```text
B79 proof f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109
B79 test  8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a
B80 proof 979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7
B80 test  c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22
```

B80 remained an untracked candidate; these hashes identify the observed bytes.  The B85 scouts
also fail closed on the B83/B84 scratch sources:

```text
B83 exact Schur scout 9afc52843e85adee838b1c6bbeca5be0821dbada8083f4ab3dd46a8f3ca2c467
B84 primary scout     ebe0d8edb5bb1525edaf0ada55c73e2c63510f35fc2167477cafa38e27bac37f
B84 Lyapunov scout    c4411f0c01bae9d3857401e6ddbb8dbe4692fdd0f425001670a94e3e03969aea.
```

Let `V84` be B84's exact 592-coordinate space.  The one-hop closure used here is exactly

```text
V85 = V84 + span{coordinate axes occurring in A0 V84},
A0  = L^(-1) DN(c0) - L^(-2) Lambda,   L=4394.             (1)
```

Every output was reconstructed by the exact Fourier action before coordinate deduplication.  The
result is

```text
initial real coordinates  592
added real coordinates  21368
V85 real dimension      21960
coordinate-ledger digest
a0211031614a780c2ae0b01936e03da97ca10c44d50268173997317a58a357c3.
```

## 2. Exact sparse restricted matrix and graph

The restricted `P85 A0 P85` matrix was built column by column from exact rational actions.  Only
its sparse floating image was retained for spectral iteration; every exact nonzero fraction was
fed to the canonical digest first:

```text
dimension       21960
exact nonzeros  292224
exact-entry digest
7dbc42bd4c238064aac24f1f4be86ed6ed58f0403c7dfd943499a1b8ed64332b.
```

The exact undirected nonzero graph has 27 components.  The largest sizes begin

```text
2264,
1124 x 8,
1116 x 2,
796 x 5,
788, 780 x 2, 468, ...
```

The component containing B84's witness coordinate

```text
((0,0,4), second transverse basis, real phase)
```

has dimension 2264.  Exact directed-graph decomposition shows that this entire component is one
strongly connected component; the positive spectral diagnostic is not coming from an accidentally
triangular union of smaller invariant blocks.

## 3. Positive finite spectral diagnostic

The sparse matrix was transformed by the same adapted diagonal similarity as B82--B84.  Three
independent restarted-Arnoldi seeds on the 2264-dimensional component produced

```text
seed 7   lambda ~= 68.91664302242448 - 3.49e-9 i, residual 7.59e-6
seed 29  lambda ~= 68.91664301151836 - 6.52e-13 i, residual 3.13e-12
seed 83  lambda ~= 68.91664301151899 + 8.22e-13 i, residual 6.89e-12.
```

A separate higher-dimensional refinement of seed 29 and an independent transpose Arnoldi run give

```text
right lambda  68.916643011519312 + 2.7312e-13 i
right residual 7.0245e-12

left lambda   68.916643011519142 + 5.4476e-13 i
left residual  2.7245e-12

|left^* right|       0.80485929771833153
eigenvalue condition 1.2424531875756002.
```

Taking the normalized real part of the right vector independently gives

```text
Rayleigh value  68.916643011518815
real residual    4.275989439220582e-12.                    (2)
```

Thus a floating sign error would require an error roughly thirteen orders of magnitude larger than
the observed residual, despite a well-conditioned target eigenpair.  This is compelling finite
spectral evidence, but it is not interval arithmetic and is not labeled an exact eigenvalue proof.

The mode is sharply localized: the twenty largest coordinates carry
`0.99999956068879214` of its squared norm and the largest hundred carry
`0.99999999999932021`.  The four dominant axes are

```text
((6841,-7022,-4), basis 1, imaginary)  |v| ~=0.77786495
((6841,-7022,+4), basis 1, imaginary)  |v| ~=0.42245190
((250,-4825,-4),  basis 1, real)       |v| ~=0.40879846
((250,-4825,+4),  basis 1, real)       |v| ~=0.22201500.
```

This localization suggests a bounded Schur/interval certificate rather than a giant dense metric.

## 4. Exact shortcuts that do not close the proof

The exact trace of the full 2264-dimensional strongly connected block is

```text
-34743743109/371293 ~= -93575.001707546326,
sha256(num/den)=e188eb29b86554423294cd1fb369522be40a9852fe12773456e58c79d90c240f.
```

It therefore does not prove a positive real part by averaging the eigenvalues.

The off-diagonal sign graph cannot be made Metzler by a diagonal `+/-1` similarity.  An exact
nonzero-pattern/sign traversal finds a conflicting constraint already between local coordinates 0
and 150.  Consequently a Perron--Frobenius/Collatz rational vector shortcut is unavailable for the
complete block.

A defensible exact follow-up is an interval Newton or Krawczyk certificate for

```text
F(v,lambda) = (Acrit v-lambda v, c^T v-1)=0               (3)
```

on 2265 real unknowns, using the refined right/left pair as preconditioner.  The four-coordinate
core and 100-coordinate `1-7e-13` mass enclosure offer two bounded Schur reductions, but omitted
coordinates must be eliminated with a verified resolvent bound.  Merely rounding the eigenvector
and citing its small residual would not prove existence of a nearby eigenvalue for a nonnormal
matrix.

Because the finite component is already strongly positive spectrally, no Lyapunov metric was
attempted for B85.

## 5. Growth and leakage to the unbuilt second layer

The action of `V85` produces the following next omitted coordinate ledger:

```text
next omitted coordinates 367524
exact leakage nonzeros    1501590
exact leakage digest
2455e96f677107a27c44e67b892ae2bafe47c95447260da1461db6f7dce051e6.
```

The second layer was **not built or expanded**.  It was only enumerated while streaming exact
outputs from the one-hop domain.

The exact adapted Frobenius-square accumulator has digest

```text
98511d9875f55d5583e7ac6d24f913b66b67da10ad3c557fd21657182d99ac3d,
```

and decimal square root

```text
95871.198849002089.
```

A 30-step sparse power iteration estimates the leakage two-norm as `3018.103589067031`.  Its final
`C^T C` residual is `105917.55789582376`, so this number is only a nonconverged diagnostic, not a
rigorous upper bound.  The exact Frobenius norm remains a valid, conservative upper bound.

The coordinate count grows by a factor of about 16.7 from `V85` to the next omitted layer.  Blind
closure expansion is therefore not a scalable route on the present representation.

## 6. Reproduction and resources

Primary exact closure/graph/leakage scout:

```text
/tmp/b85_one_hop_closure_scout.py
SHA-256 7348dc1524a3ca47311b6e1079069b23b99bda664aaef07ad7a1c642c91e42ba

exit 0; wall 22:45.21; user 1719.46 s; system 2.63 s;
CPU 126%; max RSS 594220 KiB; swaps 0.
```

Bounded spectral/SCC/trace refinement:

```text
/tmp/b85_critical_spectral_refine.py
SHA-256 5aea9779843252411c8b18f658186cd1853f9bed2616e649d8e09a65a53a3dfc

exit 0; wall 5:34.99; user 825.83 s; system 3.15 s;
CPU 247%; max RSS 535628 KiB; swaps 0.
```

Commands used the repository `.venv` with `OPENBLAS_NUM_THREADS=32` and `/usr/bin/time -v`.
No repository file was written or modified; pre-existing untracked B80, inventories, caches, and
lockfile state were preserved.

## 7. Verdict

B84's exact finite contraction is not robust under one exact coordinate hop: the resulting finite
critical component has high-confidence, well-conditioned positive spectral evidence.  The next
research decision should be a bounded interval certificate for (3), not another raw closure
expansion and not an infinite-tail claim.
