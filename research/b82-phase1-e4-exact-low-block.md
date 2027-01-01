# B82 Phase 1: exact E4 low-block contraction screen

Date: 2026-08-29

Status: exact read-only scout. This report proves a contraction statement only for the
512-dimensional `E4` Galerkin block of the normalized variational equation along the B79/B80
Taylor center. It does not control the infinite tail, low/high cross coupling, center residual,
nonlinear error, a self-map, a recurrence, or a cycle. It is not a continuation or global
regularity result.

## 1. Correction to the preliminary B82 screen

The preliminary report `/tmp/b82_anisotropic_lyapunov_cocycle_screen.md` used the unnormalized
operator `DN(p4)-Lambda` in its numerical low-block experiment. The sealed B57 normalized equation
instead has the factors

```text
v_s = L_c^-1 B(v,v) - L_c^-2 Lambda v,
L_c = 4394.
```

Therefore the preliminary matrix diagnostics and their near-`-1` logarithmic norms are
superseded. This Phase-1 report uses the correct normalized operator throughout:

```text
A(s) = L_c^-1 DN(p4(s)) - L_c^-2 Lambda.
```

The correction does not change the qualitative conclusion that the scalar `1.451...` comparison
factor need not be the finite low-block cocycle norm. It does change the scale and every matrix
digest.

## 2. Locked source snapshot

The scout failed closed on these bytes:

| Artifact | Status | SHA-256 |
|---|---|---|
| `proofs/b79-mode-weighted-high-window.md` | sealed | `f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109` |
| `tests/test_b79_mode_weighted_high_window.py` | sealed | `8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a` |
| `proofs/b80-symmetric-mode-weighted-window.md` | current untracked candidate | `979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7` |
| `tests/test_b80_symmetric_mode_weighted_window.py` | current untracked candidate | `c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22` |

The interval is

```text
0 <= s <= H80,
H80 = 12877599369500853 / 10^21.
```

B80 was untracked at the observed checkout. Its hashes identify the exact candidate bytes used;
this report does not call them sealed.

## 3. Normalized coefficient recurrence and targeted c4

Write

```text
p4(s) = sum_(i=0)^4 s^i c_i.
```

For `B(a,b)=Pi(a cross curl b)`, the sealed normalized recurrence is

```text
(n+1)c_(n+1)
 = L_c^-1 sum_(j=0)^n B(c_j,c_(n-j))
   - L_c^-2 Lambda c_n.                                  (1)
```

The scout reconstructed the full sealed `c0,c1,c2,c3` prefix through B67. It then computed every
`c4(p)` needed by the finite block directly from (1). No full 341,258-mode `c4` field was built.

The signed `E4` ball contains 256 modes. Its exact difference set

```text
D4 = E4-E4
```

contains 1,797 modes and satisfies `|p|_2<=8`. Only `c_i(p)` for `p in D4` can contribute to
`P4 DN(c_i) P4`.

As an internal normalization check, the scout independently rebuilt `c3(p)` from (1) for every
one of the 1,797 difference modes and required equality with the full sealed B67 `c3` field before
constructing `c4`.

The nonzero restricted supports and exact field digests are:

| Field | Nonzero modes in `D4` | Restricted-field SHA-256 |
|---|---:|---|
| `c0` | 4 | `f19dfee406e549a861e809daba62491d3ebe5a926d3a98fac7b383acd98b2978` |
| `c1` | 4 | `6c0943895e1e730fa6c7ef40e3cb006d60622c8eb11fb5327ad97eec1950f998` |
| `c2` | 4 | `9dd19840bf876062ff99654e3e9985849d409fe8beb76a7df8c198e8a85d01f8` |
| `c3` | 4 | `11e0305b93559762fb9a3dadd42a270dc0e586e617dbccc5f9164f3b2832098e` |
| targeted `c4` | 12 | `06866798eecb66c12ba7972245d657b1837a1f01d933e62e1fada81be040dc72` |

The targeted `c4` modes are exactly

```text
(0,0,+/-1), (0,0,+/-2), (0,0,+/-3),
(0,0,+/-4), (0,0,+/-5), (0,0,+/-6).
```

This is an exact recurrence construction, not an independent replay of the full c4 generator.

## 4. Real Hermitian E4 coordinates and metric

For each representative nonzero `k in E4`, the scout used the repository's two integer transverse
basis vectors and phases `1,i`. Hermitian reversal supplies `-k`. The resulting real dimension is
512.

The fixed adapted diagonal metric is

```text
G[k,basis,phase]
 = 2 (1+|k|_2^2/L_c^2)^2 |basis(k)|_2^2.                 (2)
```

The factor two accounts for the Hermitian pair. The metric digest is

```text
4c4d02e10280d7509a0951916d5efd30994f6e4ceefa5e0c2fb77f63c52b01ef.
```

Its maximum exact diagonal entry is

```text
g_max = 11928639353328128 / 23298085122481
      ~= 512.000848594112,
sha256(g_max num/den)
  = bf5b1639468af5bb1badba529a145dace84e001b4c8cbbecf9188dba4a1191dc.
```

## 5. Five exact rational Galerkin matrices

Define

```text
A(s) = sum_(i=0)^4 s^i A_i,

A_0 = L_c^-1 P4 DN(c0) P4 - L_c^-2 Lambda_E4,
A_i = L_c^-1 P4 DN(c_i) P4,  1<=i<=4.                   (3)
```

All entries are exact rational coordinates. Their row-major fraction digests are

```text
A0  96f5f5f7ba166494ad7cde727a6077925eb4bfcb72808d3774cabffa5086ab8d
A1  2fea1f5f5e4fbe8ae3c0947984595afbac1ef97de6b7d72580ec7b86020bf7c9
A2  05309a7f1c05f85579aa91697f4a319422d106c9f7c4f936f402be119a87d18b
A3  2ab22cc1ed123bf547a514b1f187c32600dd6728a9fad1aef87a1c3c3d840a4d
A4  90cf1a08256660f0df2fbc620f9a6baa7e3e91af221c464a44cf82c9f7ceafb9
```

Because every input and output mode lies in `E4`, filtering each center field to `D4` is exact.
It does not discard a contribution to these five matrices.

## 6. Exact Gershgorin result: failure at s=0

For a candidate rate `eta`, set

```text
S_eta(s) = A(s)^T G + G A(s) + 2 eta G.                 (4)
```

Negative diagonal strict row dominance would imply `S_eta(s)<0`. The exact test fails already for
`eta=0` at the point `s=0`; therefore no temporal subdivision can repair this Gershgorin
certificate.

The worst row is index 28:

```text
mode        (0,1,0)
basis       first transverse basis
phase       real

diagonal = -372769400574169 / 1799286511231318290064
         ~= -2.0717623249399514e-7

absolute off-diagonal row sum
         = 30267608987259 / 34601663677525351732
         ~= 8.747443264388057e-7

row rate capacity
         = -1201146266763299 / 7197146790464016386884
         ~= -1.6689200619817543e-7.
```

Canonical fraction digests are

```text
capacity     614ee56159c9d828f823913ca02e1e53974970d3fbb71f80a9300f4f49493301
diagonal     e274d7bd5ad8a8d95fbd485aedeab09ee828485607a31524b00b91a175c5f46c
off-diagonal 29bb135b1bbcdb49a560517a04b7bcf1fa1fc12f7a236594fe1f2ff278a91f82
```

This is failure of a sufficient diagonal-dominance proof, not evidence that the symmetric matrix
has a positive eigenvalue.

## 7. Exact blockwise LDL alternative

At `s=0`, the graph of nonzero entries of `-S_0(0)` splits into 52 exact coordinate blocks. The
largest block has dimension 28. The nontrivial component sizes are

```text
28 x 6, 20 x 6, 14 x 8, 12 x 4, 10 x 4,
```

with 24 singleton blocks.

Each block was factored exactly as

```text
-S_0(0) = L D L^T.
```

Every one of the 512 exact pivots is strictly positive. The minimum pivot is

```text
36784504563635942282678128524937935082749585309885702336911691653
/
205426323090914062782926957833234978476566690671184384356734724274111168,
```

with fraction digest
`6ddbb3cec02c86acc26faf8fcd91abeafa71cb8202342afbdb03e92a7c7e22a0`.
The ordered 512-pivot digest is
`49d4fbeec9034ffade44274393b356f7c16ff9688dd940067afbd924c39b0ae4`.

For each block, exact triangular inversion gives the rigorous Euclidean lower bound

```text
lambda_min(L D L^T)
 >= min(D) / (||L^-1||_1 ||L^-1||_infinity).             (5)
```

Taking the minimum over all blocks gives

```text
delta_0 ~= 1.0726307323259548e-8,
sha256(delta_0 num/den)
  = 43662e479b56f5017238a2ec6a3a58f16a07566c47fb69394c5e752ae3c95604.
```

No floating eigenvalue is used in (5).

## 8. Uniform exact time perturbation

Write

```text
Delta S(s) = S_0(s)-S_0(0) = sum_(i=1)^4 s^i S_i.
```

For `0<=s<=H80`, exact entrywise triangle bounds give

```text
||Delta S(s)||_2
 <= ||Delta S(s)||_infinity
 <= max_row sum_column sum_(i=1)^4 H80^i |S_i(row,column)|
 = epsilon_time.
```

The equality of the one- and infinity-norm bounds needed for the spectral estimate follows from
symmetry. The exact result is

```text
epsilon_time ~= 1.6029249748028849e-17,
sha256(epsilon_time num/den)
  = 84c8d86a8b435f2a01fdecda7317dc533a180d7b6b1283821d05e642766556b2.
```

Hence, uniformly on the full interval,

```text
-S_0(s) >= u I,
u = delta_0-epsilon_time
  ~= 1.0726307307230298e-8 > 0,
sha256(u num/den)
  = 2f8c3ba4e0f4e97208dd865e04b3da32c72fe86b24f06f0375410e7bddf7a746.
```

This avoids Bernstein subdivision after Gershgorin fails: the exact LDL base point plus exact
polynomial perturbation is stronger for this block structure.

## 9. Certified positive contraction rate

Choose

```text
eta = u / (4 g_max)
    ~= 5.2374460592611071e-12,
sha256(eta num/den)
  = 233fa01e82991ff788b1ac4248eeb2974395e452eae634c39b7985abba5c8dff.
```

Since `G<=g_max I`, equations (4)--(5) give

```text
-S_eta(s)
 = -S_0(s)-2 eta G
 >= (u-2 eta g_max) I
 = (u/2) I > 0                                             (6)
```

for every `s in [0,H80]`. The strict Euclidean margin is

```text
u/2 ~= 5.363153653615149e-9,
sha256((u/2) num/den)
  = ca94f1f9c084c1262da900de7b3c9f5160599cb3ac40c69a920ab78aa4f39fe5.
```

Therefore the exact finite homogeneous Galerkin equation

```text
x' = A(s)x,  x in E4,
```

satisfies

```text
d/ds (x^T G x) <= -2 eta (x^T G x)
```

uniformly on the B80 interval.

Floating generalized logarithmic norms were computed only as diagnostics:

```text
s=0:   -3.1441621181093407e-8
s=H80:-3.1441621181120419e-8.
```

They agree with the sign of the exact LDL certificate but are not part of its proof.

## 10. Resource record and artifacts

The final hash-bearing run reported:

```text
wall time       1:16.36
user time       140.78 s
system time     4.73 s
CPU             190%
maximum RSS     538628 KiB
swaps           0
exit status     0
```

The script is

```text
/tmp/b82_phase1_exact_gershgorin.py
SHA-256 446299e7ac50e89c1b3b44b2f8c82c23263d2cbf371f7534ed0b567d0e463873
```

The script locks all four B79/B80 source bytes before constructing fields, validates c3 on every
difference mode, builds all five exact matrices, records their digests, exposes the exact
Gershgorin failure, and performs the exact block-LDL/time-perturbation proof.

## 11. Exact scope and next obstruction

The certified statement is only

```text
the projected homogeneous E4 variational block contracts in the fixed adapted metric G
on [0,H80].
```

It does not establish that `E4` is invariant under the full linearized equation. In the block
decomposition

```text
L = [ A  B ],
    [ C  D ],
```

this report certifies only `A`. It does not bound `B`, `C`, or `D`. It also omits the additive
Taylor-center residual and the quadratic error term.

Accordingly, it proves none of the following:

- contraction of the full infinite-dimensional cocycle;
- a finite unstable-bundle/tail dichotomy;
- an invariant error ball or local nonlinear self-map;
- a return center, recurrence, or metric cycle;
- arbitrary-data continuation or blowup exclusion;
- global regularity or a Clay Millennium problem solution.

The next proof-relevant calculation is the exact/certified Schur complement for low/high coupling
and the viscous tail. The scalar `1.451...` expansion is now decisively shown not to be an
obstruction inside the exact E4 low block, but it remains possible that the omitted cross/tail or
residual terms prevent a full contraction certificate.
