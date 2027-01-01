# The moving normal-residual energy has both exact signs

## Scope

This note studies the component of

```text
h=grad_E^T log(S/D)
```

orthogonal to the two endpoint directions `Y` and `Z`. The projection is differentiated with its
frame; it is not frozen. Two exact smooth rank-three periodic Fourier fields prove that the
instantaneous normal-residual energy derivative at the production threshold has both signs. A
six-representative field gives more: along its single shape ray the derivative is affine in the
physical amplitude coordinate and changes sign inside the admissible interval `y>-3`.

This is a statewise and local-trajectory theorem. It does not bound the residual beyond the short
interval supplied by continuity, does not prove a uniform or macroscopic persistence theorem,
does not give a continuation estimate, and does not solve the Clay Millennium problem.

## Shape system and moving projection

Use coefficient-sum Parseval on the periodic cube, let `Lambda=-Delta`, and write

```text
(v,v)_E=1,
N(v)=P(v cross curl v),
S=(v,N(v))_E>0,
D=(v,Lambda v)_E,
H=log(S/D),
h=grad_E^T H.
```

The nonsingular normalized Navier--Stokes shape system is

```text
v_tau=yY+3Z/2,

Y=N/(2S)-v/2,
Z=N/S-Lambda v/D,
y+3=3cS/(nu D)>0.                                        (1)
```

Here `u=cv`, `c>0`, and `d tau/dt=2nu D/3>0`. The production threshold is `y=0`, where
`c=nu D/S` and `v_tau=3Z/2`.

At a state where `Y,Z` are independent, define the coordinate-free map and its Gram operator

```text
L:R^2 -> T_v M,       L(a,b)=aY+bZ,
G=L*L,
alpha=G^(-1)L*h,
P_W=L G^(-1)L*,       P_perp=I-P_W,
h_perp=P_perp h=h-L alpha.                                (2)
```

Let `V` be any tangent velocity and use the sphere Levi--Civita derivative. Direct
differentiation of `G alpha=L*h` gives

```text
G_V=(nabla_V L)*L+L*(nabla_V L),

alpha_V=G^(-1){(nabla_V L)*h+L* nabla_V h-G_V alpha}.      (3)
```

Substituting (3) into the derivative of `h-L alpha` gives the full moving-projector identity

```text
nabla_V h_perp
 =nabla_V h-(nabla_V L)alpha-L alpha_V.                    (4)
```

Since `h_perp` is orthogonal to the range of `L`, the last term vanishes only after pairing.
Thus

```text
R_V=(1/2)d||h_perp||_E^2/ds
   =(h_perp,nabla_V h-(nabla_V L)alpha)_E.                 (5)
```

Equation (5) retains both frame-rotation terms
`alpha_1 nabla_V Y+alpha_2 nabla_V Z`. Omitting them is the frozen-frame error this certificate
is designed to prevent. The regression computes `alpha_V` from (3), constructs the full field in
(4), applies the sphere tangent projection, and verifies exact field equality. It then pairs that
field with `h_perp` and independently verifies the shortened scalar identity (5).

For the Navier--Stokes velocity in (1), linearity in the applied direction gives

```text
R_v(y)=A_v y+B_v,                                         (6)

A_v=R_Y,
B_v=R_(3Z/2).
```

This affine law is statewise along a fixed shape ray. It is not a closed evolution equation for
`h_perp` because `v`, `Y`, `Z`, and the projection all move along an actual trajectory.

## Complete exact Fourier reconstruction

For a Hermitian finite Fourier field the executable proof constructs

```text
curl(f)_hat(k)=i k cross f_hat(k),

B(f,g)_hat(k)
 =P_k sum_(p+q=k) f_hat(p) cross [i q cross g_hat(q)],

N(f)=B(f,f),
N'_f[g]=B(g,f)+B(f,g).                                    (7)
```

The stretching gradient and Hessian are reconstructed weakly from

```text
DS(v)[xi]
 =(xi,N(v))_E+(v,N'_v[xi])_E,

D^2S(v)[xi,eta]
 =(xi,N'_v[eta])_E+(eta,N'_v[xi])_E
  +(v,N'_xi[eta])_E.                                     (8)
```

If `K=-K` is the occupied signed support, every nonzero action `DS(v)[xi]` obeys
`m+p+q=0` with `p,q in K`. Thus the complete dual domain for `A=grad_E S` is contained in
`K union (K+K)`. Every positive representative there is evaluated on two transverse integer
vectors and both real phases.

The Hessian action has a larger, direction-dependent domain. If `M=-M` is the signed support of
the applied direction `V`, a nonzero `D^2S(v)[xi,V]` can have the test mode in `K+M`. At the
threshold, `V=3Z/2` and `M` is contained in `K union (K+K)`, so the dual Hessian domain reaches
through `3K`. The executable proof therefore reconstructs `H_S[V]` on

```text
K union M union (K+M).                                  (8a)
```

not merely on the base-gradient domain. The lower-order fields in `nabla_V h` are already
supported in the union in (9). Directions outside it have zero Hessian action by the triad
condition. No finite box is sampled and no derivative field is projected back to
`K union (K+K)`.

For a tangent direction `V`, the regression independently reconstructs

```text
nabla_V h
 =P_v{
      H_S[V]/S-DS[V]A/S^2
      -2Lambda V/D+2DD[V]Lambda v/D^2-V
    },                                                    (9)
```

where `A=grad_E S`, `(H_S[V],xi)_E=D^2S[V,xi]`, and
`DD[V]=2(V,Lambda v)_E`. It also differentiates (1) directly:

```text
nabla_V Y
 =P_v{N'_v[V]/(2S)-N DS[V]/(2S^2)-V/2},

nabla_V Z
 =P_v{N'_v[V]/S-N DS[V]/S^2
      -Lambda V/D+Lambda v DD[V]/D^2}.                   (10)
```

The outer tangent projections in (9)--(10) may be omitted only inside pairings with
`h_perp`; the exact fields used for the direct projector derivative retain those projections.

## An exact negative threshold rate

Let `w_-` have four positive representatives, with conjugates at their negatives:

```text
(1,0,0) -> (       0,      -1+i,    -1+3i),
(0,1,0) -> (   -1-3i,          0,      3+i),
(1,1,0) -> (       0,          0,     -1-i),
(0,0,1) -> (   -3+3i,       3+3i,         0).             (11)
```

The coefficients are divergence-free, the support contains the three coordinate axes, and
Hermitian symmetry makes the field real and mean-zero. Exact convolution gives

```text
(w_-,w_-)_E=144,       S(w_-)=8,       D(w_-)=152.
```

For `v_-=w_-/12`, the base-gradient domain `K union (K+K)` has seventeen positive
representatives and 68 real transverse directions. For `V=3Z/2`, the complete
direction-dependent domain (8a) has 41 positive representatives and 164 real transverse
directions. The exact `nabla_V h` has 80 signed nonzero modes: 32 lie in the base domain and 48
are additional modes. Their omitted part pairs to exactly zero with `h_perp`, which explains why
the formerly truncated scalar happened to survive; the field reconstruction itself is now
complete. Exact projection gives

```text
det Gram(Y,Z)=3285/38,

alpha=(-51974/6935,309/73),

||h_perp||_E^2=742698/1387.                               (12)
```

At `y=0`, complete moving-frame differentiation gives

```text
R_(v_-)(0)
 =-2579207330830482/913790275<0.                          (13)
```

## An exact positive threshold rate

Let `w_+` have six positive representatives:

```text
(1,0,0) -> (          0,       3-3i,      -1-3i),
(0,1,0) -> (       -2-i,           0,       -2+i),
(1,1,0) -> (        1+2i,      -1-2i,          -1),
(0,0,1) -> (       -3+3i,           0,           0),
(1,2,0) -> (     12-12i,       -6+6i,        6-4i),
(0,2,1) -> (       10+5i,        -2-i,        4+2i).      (14)
```

Again every coefficient is transverse, the field is Hermitian, and the coordinate-axis modes
prove rank three. The unnormalized exact invariants are

```text
(w_+,w_+)_E=5776=76^2,
S(w_+)=312,
D(w_+)=28300.                                             (15)
```

Thus `v_+=w_+/76` is normalized and has

```text
S(v_+)=39/54872,
D(v_+)=7075/1444.
```

Its base-gradient domain has thirty positive representatives and 120 real transverse
directions. For `V=3Z/2`, the complete direction-dependent domain (8a) has 80 positive
representatives and 320 real transverse directions. The exact `nabla_V h` has 156 signed
nonzero modes: 56 lie in the base domain and 100 are additional modes. Again the additional part
pairs to exactly zero with `h_perp`; this orthogonality preserves the scalar in (17), but is not
used to truncate the derivative field. The moving projection data are

```text
det Gram(Y,Z)=9012794877717/33837602500,

alpha_1=-1090619160974706646/6265640073369105,
alpha_2=108826896804859702/1253128014673821,

||h_perp||_E^2
 =13148209178917139618624639/349434746891794985850.       (16)
```

At the threshold,

```text
B_(v_+)=R_(v_+)(0)

=6591303944635969996254677302189477895271698775413
 /8949912919165809278273789368396291417500

>0.                                                       (17)
```

Equations (13) and (17) prove that the full moving normal-residual derivative has no universal
sign even among smooth rational rank-three fields with four to six positive representatives.

## A sign change on one physical shape ray

The slope in (6) for `v_+` is

```text
A_(v_+)

=1164634440681032185579449902130802247511761281
 /4743770098497778769403068569821355875

>0.                                                       (18)
```

Consequently the unique zero is

```text
y_*

=-54775379041296149553362969270272669489792510599
 /18259919485469922909639020626205929974838140860,

-3<y_*<0.                                                 (19)
```

The algebraic boundary value is

```text
R_(v_+)(-3)

=-94493386887605186481826048209221022928111
 /1604789836680259867002651850169677500

<0.                                                       (20)
```

The endpoint `y=-3` itself corresponds to zero physical amplitude, so it is not used as a
Navier--Stokes initial datum. Instead take the rational physical value

```text
y=-29999/10000,

R_(v_+)(y)

=-460892881295529078994731483991221431259284127977
 /13424869378748713917410684052594437126250000

<0.                                                       (21)
```

Exact comparison gives `-3<-29999/10000<y_*`. Equations (17) and (21) are therefore two
positive-amplitude points on the same shape ray with opposite signs. For any viscosity
`nu>0`, choose

```text
c=nu D(y+3)/(3S)>0.                                      (22)
```

The finite Fourier datum `u_0=cv_+` is smooth, real, mean-zero, and divergence-free. Local smooth
Navier--Stokes existence and `d tau/dt=2nu D/3>0` make the sign in (17) or (21) the actual
forward physical-time derivative sign at `t=0`. Continuity gives a short one-sided interval on
which the normal-residual energy initially moves in that direction. It gives no uniform interval
and no uniform or macroscopic persistence theorem.

## Lie-bracket augmentation is substantial but incomplete

The search also tested whether the first bracket closes the residual. Let `w_B` have positive
representatives

```text
(1,0,0) -> (       0,       1-i,     -3-2i),
(0,1,0) -> (    -2-i,         0,      2-2i),
(1,1,0) -> (    3+3i,     -3-3i,          1),
(0,0,1) -> (   -3-2i,     -3-2i,          0).             (23)
```

Here `(w_B,w_B)_E=256`, `S(w_B)=6`, and `D(w_B)=404`. Put `v_B=w_B/16` and define

```text
B_1=[Y,Z]=nabla_Y Z-nabla_Z Y.
```

The base-gradient domain again has seventeen positive representatives and 68 real directions.
Exact projection gives

```text
det Gram(Y,Z,B_1)=81460754498191360/936543609>0,

alpha=(-133869562714/8739790803,
       8762579746273/1118693222784,
       -79913045977/124299246976).                        (24)
```

The residual after augmenting by the bracket is strictly nonzero:

```text
||P_(span{Y,Z,B_1})^perp h||_E^2
 =462562269296896/218494770075,

||P_(span{Y,Z,B_1})^perp h||_E^2/||h||_E^2
 =4718597709097636096/96885003252362280221
 <1/20.                                                   (25)
```

For comparison, `span{Y,Z}` alone leaves the fraction

```text
69659312959461056/350070113590294181.
```

Thus `[Y,Z]` removes more than three quarters of the residual left by the two-direction frame,
but it does not observe `h` completely. This is evidence that bracket growth is relevant; it is
not a finite-bracket closure theorem or an observability estimate.

## Integer-dilation covariance

For a positive integer `n`, define

```text
(U_n f)_hat(nk)=n^(-1)f_hat(k).
```

Exact Fourier covariance gives

```text
h(U_n v)=U_n h(v),
Y(U_n v)=U_n Y(v),
Z(U_n v)=U_n Z(v),

nabla_(U_n V)h(U_n v)=U_n nabla_V h(v),
nabla_(U_n V)(Y,Z)(U_n v)=U_n nabla_V(Y,Z)(v).            (26)
```

The enstrophy inner product is invariant under `U_n`. Therefore `G`, `alpha`, `h_perp`, both
coefficients in the affine law (6), its root `y_*`, and `R_v(y)` are exactly invariant:

```text
R_(U_n v)(y)=R_v(y).                                      (27)
```

The two signs and the same-ray critical coordinate persist at arbitrarily high finite bandwidth.
This is a critical-dilation identity for instantaneous states, not an ultraviolet concentration
or a common-time trajectory statement.

## Reproducibility and truth boundary

The executable certificate is
[test_moving_normal_residual_sign_obstruction.py](../tests/test_moving_normal_residual_sign_obstruction.py).
It uses `fractions.Fraction`, reconstructs both the base-gradient and full direction-dependent
Fourier domains, checks that no nonzero derivative mode lies outside the latter, records the
48- and 100-mode extensions missed by the base domain, and proves their accidental scalar
orthogonality. It also checks Hermitian symmetry, divergence freedom, support rank, full-field
and scalar projector differentiation, both exact signs, the affine same-ray zero, bracket
augmentation, and dilation covariance.

The theorem identifies a new obstruction: neither the complete moving normal-residual derivative
nor its value along a fixed shape ray has a universal sign. It does not control the size of the
residual, its time integral, repeated crossings, or the evolution of higher moving brackets. It
does not prove a uniform or macroscopic persistence theorem, global regularity, finite-time
blowup, or solve the Clay Millennium problem.
