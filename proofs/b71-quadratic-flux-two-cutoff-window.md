# B71: quadratic cutoff-flux extraction and the two-cutoff window

## Statement and scope

This note extends the sealed B70 local two-cutoff certificate.  It concerns the same exact
finite Fourier initial datum, the same strong solution already enclosed by B70, the same
normalized time `s=L_c^2t`, and the same sharp cutoffs

```text
L_c=4394,                 q_high=17576,                 q_low=8788.       (1)
```

For both cutoffs, exact rational interval arithmetic proves that the six B70 diagnostic gates
`X,P,T,G,H_gamma,P2` remain strictly positive throughout the gap-free common window

```text
[0.000000002, 0.000011230100968053876].                    (2)
```

On the new closed extension slab, it additionally proves the two sign-cone prerequisites
`2EP-X^2>0` and `F_q<0`.  That slab runs from the B70 endpoint
`0.000008387602469384266` through the right endpoint in (2).  The endpoint is the last accepted
point on the frozen `1e-21` grid.  At the adjacent point the B70 Riccati radius has no admissible
value below the positive-dissipation cap; diagnostics are therefore not evaluated there.  This
is a grid-relative enclosure boundary, not a continuum-optimal endpoint.

## Sealed inputs

The executable source-locks the final B70 bytes:

| source | SHA-256 |
| --- | --- |
| `proofs/b70-sharp-tail-two-cutoff-window.md` | `20f4ba2f5dfa8cdd111251b04e7a4f30c65881ad5f7ea6c7bdb91b97a4b774bf` |
| `tests/test_b70_sharp_tail_two_cutoff_window.py` | `16f26be68445ddb63250e505fe38875503bc94c1d06a3c3af9176f7f0378f9f5` |

B70's transitive B57--B69 reconstruction is retained as a separate deferred test.  Before any
quadratic contraction, B71 reconstructs the exact normalized coefficients

```text
c_0:    44 modes, 2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608,
c_1:   658 modes, d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df,
c_2: 7,478 modes, 1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555. (3)
```

## The exact quadratic cutoff-flux covector

For the sharp projector `P_q`, with equality included, write

```text
F_q(v)=<P_qv,P_qN(v)>_L2,             |k|^2<=q^2.          (4)
```

Since `F_q` is homogeneous cubic and `D^3F_q` is symmetric, the coefficient of `s^2` in
`DF_q(c_0+sc_1+s^2c_2+...)[e]` is

```text
g_(F,2,q)[e]=D^3F_q[c_0,c_2,e]+(1/2)D^3F_q[c_1,c_1,e]
             =D^2F_q(c_0)[c_2,e]+(1/2)D^2F_q(c_1)[c_1,e]. (5)
```

The factor `1/2` is mandatory: the second term is the repeated `c_1,c_1` coefficient, not a
second independent ordered pair.

For `p` in one finite field, `r` in the other, `k=p+r`, coefficients `u,v`, curls
`J_pu=i p cross u`, and masks `chi_m=1_(|m|^2<=q^2)`, the direct L2 covector coefficient is

```text
C_q(p,r)=(chi_k-chi_r)(v cross J_pu)
         +(chi_k-chi_p)(u cross J_rv)
         +(chi_p-chi_r)J_k(u cross v),                    (6)
```

followed only by the transverse projection `P_k`.  The target is cutoff-masked; the tangent is
not globally truncated.  No inverse-Laplacian factor is inserted.

The exhaustive contraction processes `329,032` mixed `c_0,c_2` pairs and `216,811` unordered
`c_1,c_1` pairs.  Its complete interaction envelope has `39,855` representative nonzero modes,
corresponding to `159,420` real transverse directions.  Primary `128`-task and replay
`191`-task partitions are each gap-free and produce identical complete covectors.  The aggregate
zero coefficient cancels exactly.  Both fields are checked mode by mode to be Hermitian,
divergence-free, and contained in the complete interaction envelope.  Synthetic `(q,0,0)` and
`(q,1,0)` directions independently verify equality inclusion and exterior exclusion.

The exact field ledger is

| cutoff | signed support | equality-shell support | field SHA-256 |
| --- | ---: | ---: | --- |
| `17576` | `56,926` | `4` | `eb6272a01330db640ae597764ec2082305199e96a3ea284fd5c3194a92faca95` |
| `8788` | `41,726` | `6` | `528aa732ba5a63d969a0ffa41794fe044fda8e70cae03624bc336ab666037fa4` |

## Adapted Hilbert constants and independent actions

B70 controls the normalized error by
`||(I+Lambda/L_c^2)e||_2<=Y`.  Therefore the dual weight is inserted once:

```text
gtilde_(F,2,q)(k)=L_c^2/(L_c^2+|k|^2) g_(F,2,q)(k),
K_(F,2,q)^2=||gtilde_(F,2,q)||_2^2.                        (7)
```

This is Cauchy--Schwarz in the adapted Hilbert space; there is no Wiener-to-Hilbert density
factor and no second insertion of the weight.  The exact rational ledger is

| cutoff | `K^2` digest | numerator digest/bits | denominator digest/bits | strict ceiling |
| --- | --- | --- | --- | ---: |
| `17576` | `f4cc2848be3386756c34dc1bd955e2d7bf161d0ab0a52837b88df98a27ed5908` | `6bd9e0517f97a73b93d94701805ea2d21ff2850f829fbb052680e262d7139f42`, `350739` | `f8961dc83e589244b5107a7e931c2400b7c12912cc90b301d810eb7115ab0bd8`, `350669` | `35,901,329,212` |
| `8788` | `4524c6ead0653c48a9501095aa9d181a0ec9a284a870fefacda521a469dedc23` | `442878a1acc8c746f91de675c1a8db8ea93fdef75bcb9579d5e50a618b3bb405`, `282018` | `4dd54dcf9e242f5311fe47a7cc845d39236ae872d9619ca306e8379a4ca2549b`, `281945` | `99,004,916,149` |

Exact integer comparisons verify `(Kbar-1)^2<K^2<Kbar^2` in both rows.

A separate cutoff-`2` witness extracts the `t^2` coefficient of
`DF_2(c_0+tc_1+t^2c_2)[e]` by five exact evaluations at `t=-2,-1,0,1,2`.  For all `100`
complete witness directions, that coefficient equals both the literal stock derivative
`D^3F_2[c_0,c_2,e]+(1/2)D^3F_2[c_1,c_1,e]` and the direct covector pairing.  Removing the
`1/2` changes the field.  The witness support is `24`, with field digest
`1ca94c4494d3047b6a6aa1ca73b536ff6d9485b450e5f6b227540c58c1cb80d6` and ordered action digest
`b05ded2680bcd3683193def628e586a3309d0025328df5697f6072e4ecfa11d2`.

On the full fields, `24` real directions drawn from interior, edge, and both equality shells
are checked against a stock convolution and the covector pairing; four directions at the
outside-envelope mode `(1,2,4)` give zero stock action and zero pairing.  The ordered sample
digest is `6babb1c0404b1ce8606d2eae3f57cec5446f45e1d2dda2957961f17851d840d9`.

## Revised physical flux radius

At a slab right endpoint `b`, retain the B70 radius `Y=Y_4(b)` and write

```text
z_n=M_(2,n)b^n,
Z=z_1+z_2+z_3+z_4,
Z_ge3=z_3+z_4.                                             (8)
```

After extracting the constant, affine, and quadratic one-tail actions, every remaining cubic
placement is bounded by

```text
R_2=6A_0Z_ge3Y+3(Z^2-z_1^2)Y+3(A_0+Z)Y^2+Y^3.           (9)
```

Relative to B70, the exact algebraic identity is

```text
R_old-R_2=(6A_0z_2+3z_1^2)Y.                             (10)
```

Thus no one-tail term is dropped.  The exact covector replaces only the degree-two lattice
majorant; the two-tail and three-tail terms retain `C_lat`.  Since physical flux has scale
`L_c^4` and one normalized error contributes one inverse dilation, the complete radius is

```text
epsilon_(F,q)(b)
 =L_c^3(Kbar_(F,0,q)+bKbar_(F,1,q)+b^2Kbar_(F,2,q))Y
  +L_c^4 C_lat R_2.                                      (11)
```

The executable also reconstructs the old and new radii and checks exactly that

```text
old-new=L_c^4C_lat(6A_0z_2+3z_1^2)Y
        -L_c^3b^2Kbar_(F,2,q)Y >0.                       (12)
```

At the B71 right endpoint, the new flux transfer radius is approximately
`2.2969314117480305e15` for the high chart and `2.2971140294175560e15` for the low chart.
The exact improvement over the B70 radius is respectively about `4.468912414796687e17` and
`4.468912414793409e17`.

## Sign-cone lemma and the one-slab certificate

For the B65 observable

```text
H_gamma=T(2EP-X^2)-PFX,                                  (13)
```

suppose an interval box satisfies `E_->0`, `P_->0`, `X_->0`, `T_->0`,
`F_q^+<0`, and

```text
D_-=2E_-P_--X_+^2>0.                                     (14)
```

Then every represented state satisfies

```text
H_gamma >= T_-(2E_-P_--X_+^2)>0,                         (15)
```

because `-PFX>=0`.  This is only a sufficient sign-cone lemma.  The executable additionally
reconstructs all `32` independent-box corners and requires every corner to be positive; it does
not substitute the sign lemma for the frozen B65 corner convention.

The entire extension is the single exact slab

```text
[0.000008387602469384266, 0.000011230100968053876].        (16)
```

Its lower margins are

| chart | `X` | `P` | `T` | `G` | `H_gamma` | `P2` | `D_-` | `-F_q^+` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| high | `4.1524e19` | `2.9962e27` | `5.1893e19` | `1.8833e36` | `5.6428e63` | `9.8310e27` | `5.3444e38` | `4.5353e16` |
| low | `4.1524e19` | `2.9962e27` | `5.1893e19` | `3.9462e36` | `1.1823e64` | `2.1046e26` | `4.2816e38` | `9.5033e16` |

The stored exact schedule margin and corner digests are respectively
`9357d57b8f3f4c7593399b72404e364ba47e3ffd260dd919ecfa7d7721f3916c` and
`f22c61a44c301bc4d4f0ad8ddab5085ed802a02417b607b181e0d09b88c1d18b`.

At the terminal point, the high and low `H_gamma` lower enclosures are approximately
`7.867720288104954e63` and `1.614342152923164e64`; the corresponding flux upper enclosures are
`-6.323453711588280e16` and `-1.297498547695257e17`.  The B70 radius is
`4.855190897002585e-7`, with positive dissipation coefficient
`3.960594202185134e-16`.

## Exact adjacent failure

Let `C_N` be B70's nonlinear constant and `R_cap=2/C_N`.  At

```text
b_next=0.000011230100968053877,                            (17)
```

the integrated mixing remains below one and the Riccati polynomial is negative at its convex
vertex.  However, the exact cap value satisfies

```text
p_(b_next)(R_cap)>0,
SHA-256(p_(b_next)(R_cap))
=a95c6d3d397b656bf5e4152fb186db7c4204f1fb486022d0cda3f8af0aec22c4. (18)
```

Since `0<R_cap<vertex`, convexity and `p(0)>0` put the low root strictly above `R_cap`.
Consequently there is no radius with both `p_b(R)<0` and `R<2/C_N`, the condition needed for
positive dissipation in B70's compactness argument.  The executable confirms that the stock B70
radius routine rejects exactly this point.  It deliberately does not construct diagnostic boxes
at (17), so the failure is not evidence for an opposite diagnostic sign.

## Executable boundary and nonclaims

All stored ledgers are frozen Pydantic v2 models with `extra="forbid"`.  Model validators
reconstruct source locks, exact fields, rational norms, witnesses, stock actions, physical
transfers, the one-slab schedule, all corner values, the endpoint boxes, and the adjacent
radius-cap classification.  Forged source locks, covector ceilings, transfers, schedule
digests, boundary flags, and synchronized nonclaim changes are rejected.

The adjacent classification is exactly the positive-dissipation radius cap.

This is a local, exact-data, two-cutoff interval theorem.  The adjacent radius-cap failure is not
an opposite-sign diagnostic theorem.  No continuum-optimal endpoint or result beyond the frozen
grid is claimed.  No crossing, recurrence, open-ball, or P1 conclusion is proved.  No
arbitrary-data continuation or blowup exclusion is proved; no global regularity theorem is
claimed, and no Clay Millennium problem solution is claimed.
