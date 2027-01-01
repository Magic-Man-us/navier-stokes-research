# B83 Phase 2: exact s=0 low-tail Schur scout

Date: 2026-08-29

Status: **NO-GO for contraction in the fixed adapted diagonal metric.**  The exact B82
`E4` low-block LDL margin does not survive coupling to the complement.  More strongly, an exact
finite-support Hermitian divergence-free direction has positive symmetric quadratic form for the
full normalized linearized operator at `s=0`.  Thus this is not merely failure of the available
infinite-tail majorant.

This remains a read-only scout.  It is not a residual estimate, nonlinear self-map, cocycle,
continuation theorem, global-regularity theorem, or Clay claim.

## 1. Source snapshot and normalization

The scout was run at repository HEAD

```text
d25ae998211b6d9b5a952edbb34d9db4b359e159
```

and failed closed on:

```text
B79 proof f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109
B79 test  8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a
B80 proof 979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7
B80 test  c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22
```

B80 was still an untracked candidate; the hashes identify its exact observed bytes.  The sealed
center has support 44 and digest

```text
2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608.
```

The operator and metric are the corrected B82 ones:

```text
A0 = L^(-1) DN(c0) - L^(-2) Lambda,       L=4394,
B  = I + Lambda/L^2,
G[k,a,phase] = 2(1+|k|^2/L^2)^2 |a|^2.
```

The reconstructed `E4` matrix has digest

```text
96f5f5f7ba166494ad7cde727a6077925eb4bfcb72808d3774cabffa5086ab8d,
```

exactly the B82 Phase-1 `A0` digest.  All integer transverse frames used for low and tail
coordinates were checked exactly orthogonal.

## 2. A valid tail-tail form bound, and why it cannot close

The relevant state-equation estimate is the sealed B46 transport-commutator lemma, not a B79
stretching covector.  With

```text
Q(a,b)=-(1/L)P(a dot grad b),
h_m=|m|^2/L^2, rho_m=|m|_1/L, b_m=1+h_m,

C_mix(c0)=sum_m |c0_m|_box (h_m/2+2rho_m+2rho_m b_m),
```

the complete advective polarization satisfies

```text
|Re <B y, B{Q(c0,y)+Q(y,c0)}>|
    <= C_mix(c0) ||B y||_2^2.                              (1)
```

The transport term itself must not be declared skew before the commutator and stretching term are
combined.  In the symmetric matrix convention, (1) says only

```text
y^T (LN(c0)^T G + G LN(c0)) y <= 2 C_mix(c0) y^T G y.       (2)
```

Exact evaluation gives

```text
C_mix(c0)
=138618998373401972607347401998311683
 /6675244627495871289876400903464
~=20766.130098426525,

sha256(num/den)
=6c7277e0225de8bbf669d67ad77f5c6fc85544c2a9008f8f1f414799cd704757.
```

Because B82 defines `E4` by `0<|k|^2<=16`, its actual complement starts at `|k|^2=17`, not at
25.  Hence viscosity supplies only

```text
17/L^2 = 17/19307236 ~= 8.8049889689026434e-7
```

times `||By||^2` at the first tail shell.  The ratio `C_mix/(17/L^2)` is
`2.3584504389236713e10`.  Even the more favorable requested radius-five comparison
`25/L^2` loses by `1.6037462984680965e10`.

Equivalently, this bound becomes dissipative only if

```text
|k|^2 > C_mix L^2
      =138618998373401972607347401998311683
       /345737972410751662738074
      ~=4.009365746170242e11,
```

or at integer radius at least 633196.  None of the connected coordinates below reaches that
threshold.  This is the precise missing infinite-tail inequality: one would need a tail-restricted
relative form estimate

```text
Re <By,B{Q(c0,y)+Q(y,c0)}> <= theta ||H^(1/2)By||^2,
theta < 1,                                                  (3)
```

or an equivalent shell/block estimate that retains the transport cancellation and proves a
strictly positive tail denominator.  An `H2 -> H2` operator norm without this commutator loses one
derivative and is not a substitute for (3).

## 3. Exact connected low-tail block

Only modes `k=n+m`, with signed `n in E4` and `m in supp(c0)`, can enter the low-tail block.  After
removing `E4` and using Hermitian representatives, the complete connected set has:

```text
10436 signed modes
 5218 representative modes
20872 real coordinates
minimum |k|^2 = 17
maximum |k|^2 = 1255251572.
```

The exact symmetric cross block

```text
R = A_LT^T G_T + G_L A_LT
```

contains 38032 nonzero rational coordinate entries.  Its canonical sparse digest is

```text
8efa68e922f4a465cd9584ed3d5ec9db8b0fa0cac3d2834703907c6546c31647.
```

Let `M=-S_LL`, where B82 proves `M>0`, and let the viscosity-only tail denominator be

```text
D_nu[j]=2 |k_j|^2/L^2 G_T[j].
```

The optimistic viscosity-only Schur matrix is

```text
M - R D_nu^(-1) R^T.                                      (4)
```

Already its diagonal on low coordinate index 14,

```text
((0,0,4), second transverse basis, real phase),
```

is exactly negative.  It uses 80 nonzero connected tail coordinates and equals approximately

```text
-156262736.62413639,
sha256(num/den)=e73fe902d19b1ce864d0e48f5be93ff546554db23bcfb5dfdada456a22ecf688.
```

The script prints the complete exact fraction.  This proves that the B82 low LDL margin does not
survive even the viscosity-only cross Schur test.  Adding the positive charge from the available
absolute tail bound cannot repair (4); exact tail dynamics could in principle have been more
stabilizing, so the next check evaluated it rather than inferring its sign.

## 4. Exact finite-shell counter-witness for the fixed metric

Take the low coordinate `x=e_14` and set the 80 tail coordinates to

```text
z = D_nu^(-1) R^T x.
```

The resulting real Hermitian divergence-free field `w=x+z` has 82 signed support modes,

```text
16 <= |k|^2 <= 1254970356,
field digest b38b6a845796a89a1e181f5d6434803b57703692f01d1acbfe1a932ef6d3698c,
coordinate-ledger digest 1bf47b0a559c5e65bb6e3fc1c923c4b34d7ad8aafc0b52e83b172a4804d2dc17.
```

The scout then evaluated the *full* normalized `A0`, including exact tail-tail nonlinear action,
not only viscosity.  Coordinate contraction and an independent direct Fourier Hermitian pairing
were required to agree exactly.  They give

```text
w^T (A0^T G + G A0) w > 0,

sha256(exact symmetric form num/den)
=5eb53119c8a38bd6ffcfa1b383b5a22bf189d0320bffcf17a33987877edd66b6,

sha256(||w||_G^2 num/den)
=db54a181d707611e375ade0de076cb3334279808f52b1456e070a4c5244be753,

sha256((symmetric form/||w||_G^2) num/den)
=19c0886cd56b4bb46403bc48e9685c9c473f28fa40389c5ad0aa212dba0e050a,

(symmetric form)/||w||_G^2 ~= 6.6301348509432172.          (5)
```

Thus the fixed adapted diagonal metric is not infinitesimally contracting at `s=0`, even on this
finite Galerkin subspace.  In logarithmic-norm convention for `||w||_G` rather than its square, the
corresponding instantaneous rate is half of (5).  This does not prove growth of the nonlinear
trajectory or rule out a time-dependent, nondiagonal, block, or cone metric.

## 5. Reproduction and resources

Scout:

```text
/tmp/b83_phase2_schur_scout.py
SHA-256 9afc52843e85adee838b1c6bbeca5be0821dbada8083f4ab3dd46a8f3ca2c467
```

Command:

```text
cd .
/usr/bin/time -v .venv/bin/python /tmp/b83_phase2_schur_scout.py
```

Final run:

```text
exit 0
wall 2:33.83
user 223.77 s
system 4.32 s
CPU 148%
maximum RSS 534756 KiB
swaps 0
```

No repository file was edited.  Existing B80/pydantic/cache/lockfile untracked state was preserved.

## 6. Design verdict

The B82 fixed diagonal metric route is falsified at Phase 2, not merely blocked by a loose scalar
tail estimate.  A viable B84-type successor must change the metric or splitting—most plausibly by
including the 80-coordinate cross-scale bundle in a nondiagonal low block, then proving a genuine
relative commutator bound for the remaining far tail.  Reusing a B79 stretching covector or simply
increasing the scalar viscous denominator would be unsound.
