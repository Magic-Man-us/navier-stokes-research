---
title: Signed vertical-boundary flux for the B106 bridge
created: 2026-08-29
status: theorem-design
---

# Signed vertical-boundary flux for the B106 bridge

## Core observation

The B110 absolute block estimate sees an unbounded `|m|` multiplier because
80 nonzero-grade `D1` rows have nonzero vertical velocity.  That derivative is
part of divergence-free transport.  In an unweighted physical-`L2` energy it
is skew and cancels exactly.  After a sharp vertical projection, it survives
only as flux across the projection boundary.

Because the B106 center has exact vertical bandwidth `b=2`, only the two input
shells immediately below a vertical cutoff can cross it in one interaction.
This replaces a same-space norm for an unbounded infinite chain by a recursive
boundary-shell inequality.  High-grade viscosity makes its transfer factor
asymptotically proportional to `1/M`, so iterating cutoffs can recover a
factorial tail without taking absolute values of internal transport.

This is a theorem design.  No application constant, endpoint enclosure, B95
entry, continuation theorem, or general-regularity result is claimed.

## Exact projected transport identity

Let `a(t,x)` and `w(t,x)` be real, periodic, divergence-free fields.  Let
`Q_M` be the orthogonal Fourier projection onto vertical grades `|m|>M` and
`P_M=I-Q_M`, for an integer `M>=b`.  Put

```text
q=Q_M w,
p=P_M w,
T_a v=(a dot grad)v.
```

Periodicity and `div(a)=0` give

```text
Re <q,T_a q>_L2=0.                                     (1)
```

If the vertical Fourier support of `a` lies in `|r|<=b`, then an input grade
`|m|<=M-b` cannot cross into `|m|>M`.  With the boundary-shell projector

```text
B_(M,b)=projection onto M-b<|m|<=M,
```

the portal identity is

```text
Q_M T_a P_M = Q_M T_a B_(M,b).                         (2)
```

Both statements are exact.  Equation (1) retains all cancellations among
tail grades, including the vertical derivative.  Equation (2) says that the
only low-to-tail transport derivative acts on finitely bounded vertical
grades.

## Linearized tail inequality

Fix the standard dissipative sign by writing the correction linearization as

```text
w'=Delta w-P_L[(a dot grad)w+(w dot grad)a]+g,           (3)
```

where `P_L` is the Leray projection.  Pairing with divergence-free `q` removes
`P_L`.  Define `s_a(t)` by the exact upper-form inequality

```text
-Re <v,(v dot grad)a(t)> <= s_a(t)||v||_L2^2            (4)
```

for every divergence-free `v` in the declared sector.  This definition owns
the sign convention; an application may use the supremum eigenvalue of the
matching signed symmetric gradient or a sharper validated form bound.

The internal transport term vanishes by (1).  The low-to-tail pieces of both
`(a dot grad)p` and `(p dot grad)a` obey (2).  Since

```text
||grad q||_L2^2 >= (M+1)^2||q||_L2^2,                  (5)
```

the upper Dini derivative `e_M=||Q_M w||_L2` satisfies

```text
D^+ e_M <= -delta_M e_M+c_M e_(M-b)+h_M+f_M,            (6)

delta_M=inf_t[(M+1)^2-s_a(t)].                          (7)
```

Here `f_M=||Q_M g||_L2`.  The term `h_M` is a separately declared portal from
all sectors not included in this vertical hierarchy.  For a low-horizontal
sector `|k_h|<K_h`, a direct outward choice is

```text
c_M=sup_t[||a||_Linf sqrt(K_h^2+M^2)+||grad a||_Linf],  (8)
```

because the boundary-shell input has `|m|<=M`.  A signed finite-block form may
replace (8), but it may not omit either transport or stretching.

If horizontal and vertical projections are combined, the cancellation in
(1) still holds for the internally retained field: the full inner product
`<q,T_a q>` is zero, and outputs orthogonal to `q` do not contribute.  The
equation must nevertheless charge every high-horizontal-to-low-horizontal
portal in `h_M`; B105 does not make that portal vanish.

## Recursive tail transfer

Assume `delta_M>0` and zero initial correction.  Put

```text
eta_M(T)=(1-exp(-delta_M T))/delta_M
        <= min(T,1/delta_M).                            (9)
```

Variation of constants in (6) gives the finite-horizon supremum bound

```text
E_M(T) <= eta_M(T)
          [c_M E_(M-b)(T)+H_M(T)+F_M(T)],               (10)

E_M(T)=sup_(0<=t<=T)e_M(t),
H_M(T)=sup_(0<=t<=T)h_M(t),
F_M(T)=sup_(0<=t<=T)f_M(t).                             (11)
```

For cutoffs `M_j=M_0+jb`, iteration yields

```text
E_(M_N) <= [product_(j=1)^N eta_(M_j)c_(M_j)] E_(M_0)
 +sum_(ell=1)^N eta_(M_ell)[H_(M_ell)+F_(M_ell)]
      product_(j=ell+1)^N eta_(M_j)c_(M_j).             (12)
```

When `s_a`, `||a||_Linf`, and `||grad a||_Linf` are uniform while
`K_h` is fixed,

```text
c_M=O(M),
delta_M=M^2+O(M),
eta_M c_M=O(1/M).                                      (13)
```

Thus the homogeneous product in (12) has factorial decay.  Unlike the first
B110 application attempt, this conclusion does not assign a bounded norm to
the `|m|` transport multiplier.  It uses its exact skew cancellation and owns
the derivative only on the finite boundary shell.

## B106 application obligations

The application must use the exact first-Picard center `a=H+D1`, whose
vertical support lies in `{-2,-1,0,1,2}`.  It must:

1. prove the identity (1) in the repository's coefficient normalization and
   rotational form, including the Leray pairing;
2. reconstruct all 658 center rows and prove the bandwidth-two portal identity
   (2), rather than infer it from a grid;
3. select `K_h,M_0,N,T` before evaluating a tail value;
4. validate `s_a(t)`, `||a(t)||_Linf`, and `||grad a(t)||_Linf` on the whole
   slab, including finite-center exponential evaluation and rounding;
5. replace the crude scalar `s_a` by signed core/storage data wherever its
   exponential loss would dominate, without using frozen B108 coefficients as
   a nonautonomous theorem;
6. own the complete high-horizontal sector and both directions of its portal
   through the B109 partition, using B105 only for the frozen diagonal;
7. enter every center defect, quantization error, time residual, and nonlinear
   contribution in `F_M` or in the complete mixed bilinear fixed-point map;
8. use (12) only for the linearized tail unless a separate nonlinear shell
   flux inequality is proved; and
9. trace the final combined norm into all three B106 endpoint quantities.

The first falsifiable packet should reconstruct the exact boundary-support
logic and outward coefficients in (7)--(8) for predeclared cutoffs, then
evaluate every factor in (12) with directed arithmetic.  A nonpositive
`delta_M`, a factor at least one, or an unowned `h_M` is a named route failure,
not evidence about the true solution.

## Relationship to the active architecture

```text
Krylov core and return       B108/B109 exact signed arithmetic,
low-horizontal vertical tail B111 boundary-flux hierarchy,
relative smoothing fallback  B110 Gamma-tail theorem,
high-horizontal all grades   B105 diagonal plus perturbation and portals,
nonlinear correction         mixed bilinear radii polynomial,
endpoint                     complete B106 box, then B95.
```

B111 and B110 are complementary.  B110 supplies a general relative-parabolic
bound when interaction kernels can be controlled.  B111 is sharper for the
transport part because it retains exact skew cancellation and confines the
unbounded derivative to a boundary portal.

## Truth boundary

The identities (1)--(2) and hierarchy (6)--(12) are conditional on the stated
regularity, sector, support, and portal hypotheses.  No B106 constants have
been inserted, and the nonlinear term is not closed.  This design proves no
trajectory, basin entry, continuation theorem, arbitrary-data regularity, or
Clay result.
