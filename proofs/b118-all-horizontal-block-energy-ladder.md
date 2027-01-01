# B118: all-horizontal block-energy ladder

Date: 2026-08-29

## Theorem and exact scope

Let `a=H+D1` be the exact B96 first-Picard center on

```text
0<=t<=T,       T=1/2500000.
```

Use B117's all-horizontal vertical projection `Q_M`, its signed diagonal form

```text
mathfrak D_S(v)
=sum_k (|k_h|^2+k_3^2-S_bar)|v_k|_2^2,                 (1)
```

and the even cutoff chain

```text
M_0=448292,
M_j=M_0+2j,       1<=j<=N,
N=25854,
M_N=500000.                                             (2)
```

For a homogeneous signed linear correction with zero `Q_(M_0)` initial data
and no directly projected tail source, put

```text
X_j^2=integral_0^T mathfrak D_S(Q_(M_j)w(t)) dt,
Y_j^2=integral_0^T mathfrak D_S(B_(M_j,2)w(t)) dt.       (3)
```

At every actual step,

```text
X_j^2<=(41/59)Y_j^2,
X_j^2<=(41/100)X_(j-1)^2.                               (4)
```

If the parent dissipation is nonzero, both comparisons can be made strict.
If both sides vanish, the non-strict statement avoids the false expression
`0<0`.

The complete homogeneous products satisfy the universal bounds

```text
X_N^2<=10^-10008 X_0^2,
X_N  <=10^-5004  X_0.                                   (5)
```

The contraction coefficients are strictly below the displayed decimal
constants.  Consequently both inequalities in (5) are strict when `X_0>0`.
When `X_0=0`, the recurrence gives `X_N=0`, and the universal non-strict
form correctly records equality instead of the false statement `0<0`.

The theorem also proves the sharp local dual-source recurrence in Section 6.
It does not certify the source entry gains needed for an inhomogeneous PDE
application.

## Frozen inputs

| artifact | SHA-256 |
| --- | --- |
| `proofs/b117-all-horizontal-vertical-boundary-graph.md` | `4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0` |
| `tests/test_b117_all_horizontal_vertical_boundary_graph.py` | `ca81d8f0214dd2a963fd05737b04cd65adf635f81b9af88c8b4aa53d65fc5560` |
| `proofs/b115-homogeneous-even-cutoff-ladder.md` | `c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2` |
| `tests/test_b115_homogeneous_even_cutoff_ladder.py` | `5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924` |

The permanent executable additionally locks these proof bytes before
reconstructing its certificate.

## 1. Actual cutoff indexing

The first actual step is at `M=448294`:

```text
Q_448292 -> Q_448294.                                   (6)
```

B117's promoted comparison was evaluated at `M=448292`, which would be the
endpoint of a different step starting at `448290`.  It cannot simply be
repeated at the cutoffs in (2).  Sections 2--3 prove that both normalized
B117 gates are strictly decreasing on the entire later range.  Thus the
base comparison controls all 25,854 actual step cutoffs
`448294,448296,...,500000`.

## 2. Low-horizontal gate is strictly decreasing

Use the exact upward caps frozen by B117 and abbreviate

```text
A=A_3>0,
B=K A_h+G>0,
c(M)=B+A M,
S=S_bar>0,
d_p(M)=(M-1)^2-S,
d_q(M)=(M+1)^2-S.                                      (7)
```

The normalized low-horizontal gate is

```text
ell(M)=c(M)/sqrt[d_p(M)d_q(M)].                         (8)
```

Let

```text
P(M)=d_p(M)d_q(M)=(M^2+1-S)^2-4M^2.
```

Differentiating `ell(M)^2` shows that it is strictly decreasing exactly when

```text
H_L(M)=c(M)P'(M)-2A P(M)>0.
```

Direct exact expansion gives

```text
H_L(M)
=2A[M^4-(S-1)^2]+4BM[M^2-(S+1)].                       (9)
```

B117 proves `d_p(448292)>0`.  Therefore for every later `M>1`,

```text
M^2>S+1,       M^4>(S-1)^2.
```

All factors on the right of (9) are strictly positive, so `ell` is strictly
decreasing.  The permanent base gate `ell(448292)<4/5` consequently proves

```text
ell(M_j)<4/5,          1<=j<=N.                         (10)
```

## 3. Infinite high-horizontal gate is strictly decreasing

Let `R_x^+` be B117's fixed rational upper enclosure of the nonzero-grade
horizontal shift radius and put

```text
h=K-R_x^+>0,
C=h^2-S,
R(M)=h^2+d_q(M)=(M+1)^2+C.                             (11)
```

B117's normalized infinite-ray gate is exactly

```text
hig(M)=c(M)/[K sqrt(R(M))].                             (12)
```

Its square is strictly decreasing when

```text
H_H(M)=c(M)R'(M)-2A R(M)>0.
```

After exact cancellation,

```text
H_H(M)/2=(B-A)(M+1)-A C.                               (13)
```

The frozen rational B117 data prove

```text
B-A>0,       C<0.
```

Hence (13) is positive for every `M>=448292`.  The permanent base comparison
`hig(448292)<1/50` gives

```text
hig(M_j)<1/50,          1<=j<=N.                        (14)
```

Combining (10) and (14), with the same orthogonal low/high split as B117,
proves at every actual step

```text
2|Re<q,L_(a_x)p>|
 <(41/50)[mathfrak D_S(p)+mathfrak D_S(q)].             (15)
```

The permanent executable independently checks both strict rational gates and
both consecutive monotonic comparisons at all 25,854 cutoffs.  The proof
still owns the entire infinite horizontal ray; it introduces no horizontal
truncation.

## 4. Disjoint signed-dissipation decomposition

For step `j`, put

```text
q=Q_(M_j)w,
p=B_(M_j,2)w.
```

Because `M_j=M_(j-1)+2`, the Fourier supports satisfy the exact disjoint
identity

```text
Q_(M_(j-1))=Q_(M_j)+B_(M_j,2).                         (16)
```

The form (1) is diagonal in Fourier space.  Its shell weights are positive
on the complete ladder.  Orthogonality in (16) therefore gives, without an
estimate or overlap,

```text
X_(j-1)^2=X_j^2+Y_j^2.                                 (17)
```

This equality is why `41/100`, rather than `41/59`, is the factor relative to
the parent dissipation.

## 5. Factor-of-two audit and homogeneous recurrence

The repository's exact linearization convention is

```text
DN(a)w=2Q(a,w)
       =-P_L[(a dot grad)w+(w dot grad)a].              (18)
```

B117's `L_(a_x)` is the complete bracket in (18), including transport and
stretching.  The tail energy has one cross pairing

```text
Re<q,L_(a_x)p>.
```

The leading `2` in (15) is used once, so the exact energy inequality is

```text
1/2 d/dt ||q||_2^2+mathfrak D_S(q)
 <=(41/100)[mathfrak D_S(p)+mathfrak D_S(q)].           (19)
```

There is no second factor of two on the right.  Integrating (19), using
`q(0)=0`, retaining the nonnegative endpoint energy, and then dropping it
gives

```text
X_j^2 <=(41/100)(X_j^2+Y_j^2).                         (20)
```

Moving the `X_j` term yields

```text
(59/100)X_j^2 <=(41/100)Y_j^2,
X_j^2<=(41/59)Y_j^2.                                   (21)
```

Using (17) directly in (20) gives

```text
X_j^2<=(41/100)X_(j-1)^2.                              (22)
```

This proves both recurrences in (4) with every factor-of-two explicit.

## 6. Exact homogeneous products

Iteration from the first actual step through `M_N` gives

```text
X_N^2 <=(41/100)^25854 X_0^2,
X_N   <=(sqrt(41)/10)^25854 X_0.                       (23)
```

The human exact decimal comparison is

```text
41^31
=99151561540870339022484588445237129558214701225241
 <10^50.                                                (24)
```

Thus `(41/100)^31<10^-12`.  Since

```text
25854=31*834,
12927=31*417,
```

equation (24) proves

```text
(41/100)^25854<10^-10008,
(sqrt(41)/10)^25854
 =(41/100)^12927<10^-5004.                             (25)
```

These are strict bounds on the two contraction coefficients.  Combining
(23) and (25) gives the universal non-strict product bounds

```text
X_N^2<=10^-10008 X_0^2,
X_N  <=10^-5004 X_0.                                   (26)
```

If `X_0>0`, both inequalities in (26) are strict.  If `X_0=0`, (23) gives
`X_N=0`, so equality holds in (26).  Thus the strict product bounds require
`X_0>0`; no zero solution is asserted to satisfy `0<0`.

No logarithm or floating-point number participates in (25).

## 7. Sharp dual-source recurrence

Let a declared source `f_j` enter the `Q_(M_j)` equation and retain zero tail
initial data.  Define its signed-dissipation dual norm by

```text
Z_j^2=integral_0^T sum_(|k_3|>M_j)
 |(f_j)_k(t)|_2^2/(|k_h|^2+k_3^2-S) dt.                (27)
```

Fourier and time Cauchy--Schwarz give

```text
integral_0^T |<Q_(M_j)w,f_j>| dt <=X_j Z_j.             (28)
```

The integrated version of (19) is therefore

```text
X_j^2-X_j Z_j <=(41/100)X_(j-1)^2.                     (29)
```

Solving the quadratic for its nonnegative root proves the sharp local
recurrence

```text
X_j<=Z_j/2+sqrt[(41/100)X_(j-1)^2+Z_j^2/4].            (30)
```

Its componentwise-sharp additive corollary is

```text
X_j<=(sqrt(41)/10)X_(j-1)+Z_j.                         (31)
```

A nonzero tail initial value contributes
`(1/2)||Q_(M_j)w(0)||_2^2` to (29).  It cannot be omitted or silently called
part of `Z_j` without a metric conversion.

## 8. Nested-source rejection and disjoint entry formula

For one physical source `f`, the choices `f_j=Q_(M_j)f` make (30)--(31)
outward, but nested projected sources are not disjoint.  A coefficient above
`M_N` occurs in every one of the 25,854 projected source norms.  Such a sum
may be labeled a coarse repeated-charge bound; it is not a source-owned
inhomogeneous certificate.

The exact no-double-counting decomposition is

```text
C_ell=Q_(M_(ell-1))-Q_(M_ell)=B_(M_ell,2),   1<=ell<=N,
C_infinity=Q_(M_N).                                     (32)
```

For the linear equation, decompose the source and its response by these
disjoint projections.  Define

```text
J_0      =X_0 from initial data and the below-base source response,
J_ell    =X_(ell-1) of the response to C_ell f,
J_infinity=X_N of the response to C_infinity f.         (33)
```

For every `j>=ell`, `C_ell f` lies below `Q_(M_j)`, so the later steps for
that response are homogeneous.  Triangle inequality and (23) give

```text
X_N<=(sqrt(41)/10)^N J_0
 +sum_(ell=1)^N (sqrt(41)/10)^(N-ell+1)J_ell
 +J_infinity.                                           (34)
```

Every source coefficient is assigned once in (34).  The J-entry gains are
not certified by B117 or B118.  They require a complete signed
nonautonomous source solve, including the declared B109 memory and return
blocks.  For a nonlinear source, (32) remains an exact output-shell split
inside a fixed-point map, but B118 provides no nonlinear or global `X_s`
radius.

## Truth boundary

B118 proves persistence of the permanent B117 form along the declared even
ladder, the disjoint block-energy recurrences (21)--(22), the exact products
(25), and the local dual-source algebra (29)--(31).  Formula (34) is a
conditional source-ownership identity whose entry gains remain open.

J-entry gains are not certified, and there is no nonlinear or global `X_s` radius.

There is no certified J-entry gain, source-owned inhomogeneous endpoint,
nonlinear graph radius, B96 correction trajectory, B106 endpoint box, B95
entry, continuation theorem, arbitrary-data or global regularity theorem,
blowup statement, or Clay Millennium problem solution.  In particular this
packet proves no trajectory and makes no Clay claim.
