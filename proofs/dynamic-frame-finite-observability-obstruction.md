# A finite dynamic-frame observability obstruction

## Scope

This note tests whether several instantaneous Navier--Stokes directions recover
the full shape residual that one material direction misses. It gives two
results:

1. a deterministic finite-Fourier experiment reconstructing the full
   enstrophy-dual residual and its projection onto a quotient Krylov frame;
2. an exact rational rank-three field whose residual is outside the first six
   such directions, together with an exact integer-dilation law producing the
   same obstruction at arbitrarily large bandwidth.

The frame is a frozen-state Krylov frame, not the complete sequence of material
jets along a trajectory. The result does not prove an infinite-frame
observability estimate is false, does not bound residual action on a time
interval, and does not prove regularity or blowup. It does not solve the Clay
Millennium problem.

Work on the `2 pi` periodic cube. All fields are real, Hermitian, mean zero,
smooth, and divergence free. Set

```text
Lambda=-Delta,                  N(v)=P(v cross curl v),
(a,b)_E=<curl a,curl b>_L2,
e(v)=(1/2)(v,v)_E,
S(v)=(v,N(v))_E>0,             D(v)=(v,Lambda v)_E.
```

The numerical implementation uses the volume-integrated `L2` pairing. The
exact rational certificate below instead uses normalized torus measure,
`<f,g>_L2,av=V^(-1) integral f.g`, equivalently coefficient-sum Parseval, with
`V=(2 pi)^3`. Every scale-free identity and every span statement is unchanged
when one convention is used consistently; the exact values and determinant
digest are explicitly in the normalized convention.

The fixed-ray maximum of logarithmic cubic saturation occurs at

```text
c_theta(v)=4 nu D(v)/[3S(v)].                              (1)
```

Its complete residual is the covector

```text
R_v[h]=D log Theta(v)[h]
 =4 DS(v)[h]/S(v)-3 De(v)[h]/e(v)-3 DD(v)[h]/D(v),          (2)
```

where

```text
De(v)[h]=(v,h)_E,
DS(v)[h]=(h,N(v))_E+(v,N'_v[h])_E,
DD(v)[h]=2(h,Lambda v)_E.                                  (3)
```

For finite support `K`, (2) is supported in the complete set
`K union (K+K)`. The experiment evaluates every real transverse coordinate on
the enclosing doubled Fourier cube. Thus its Riesz representative `g_v`,
defined by

```text
R_v[h]=(g_v,h)_E,                                          (4)
```

is a full residual on a certified retained support, not a residual restricted
to the active family.

## The quotient Krylov frame

Let `P` be enstrophy-orthogonal projection off the amplitude direction `v` and
the three translation directions `partial_j v`. Before translation projection,
the ray-optimal normalized shape field is

```text
X(v)=c_theta N(v)-nu Lambda v-a(v)v,
a(v)=nu D(v)/[6e(v)].                                      (5)
```

The choice of `a` makes `(v,X(v))_E=0`. Translation projection then removes
motion that the invariant functional cannot see. Differentiation gives

```text
Dc[h]=(4nu/3)[DD[h]S-D DS[h]]/S^2,
Da[h]=(nu/6)[DD[h]e-D De[h]]/e^2,

DX_v[h]
 =Dc[h]N(v)+c_theta N'_v[h]-nu Lambda h-Da[h]v-a(v)h.       (6)
```

The finite quotient Krylov frame is

```text
H_0=P X,
H_{j+1}=P DX_v[H_j].                                       (7)
```

Normalizing each nonzero `H_j` in the enstrophy norm changes neither its span
nor any projection onto that span. The numerical implementation normalizes to
condition the Gramian; the exact rational certificate leaves the directions
unnormalized.

If the active coordinate bandwidth is `B`, then

```text
supp g_v subset {|k_i|<=2B},
supp H_j subset {|k_i|<=(j+2)B}.                           (8)
```

Evaluating (2) also forms `N'_v[h]` for doubled-support test directions and can
reach bandwidth `3B`. Therefore a case with `m` directions certifies

```text
B_cert=max(3,m+1)B,       3 B_cert<N.                       (9)
```

The second inequality is strict because the repository mask retains only
`|k_i|<N/3`. Every generated field is checked for leakage outside its predicted
bandwidth before roundoff-sized coefficients are truncated.

For enstrophy-normalized coordinate columns `h_0,...,h_(m-1)`, put

```text
G_m=(h_i.h_j),
b_m=(g_v.h_j),
r_parallel=||projection_span{h_j} g_v||_E,
r_perp^2=||g_v||_E^2-r_parallel^2.                         (10)
```

The implementation obtains the numerical rank and projection from an SVD of
the direction matrix, while storing the Gramian and every action in (10).

## Deterministic retained-support search

The exploratory sweep used full representative cubes, standard-normal
parameters from deterministic NumPy seeds, enstrophy normalization, and a sign
choice making `S>0`. For seeds `0` through `15`, `B=1`, `m=4`, and `N=26`, all
sixteen cases had a nonzero orthogonal fraction. The final fractions ranged
from

```text
0.519957052910 through 0.713547139417.                      (11)
```

Seed `5` was extended to six directions. Its prefix fractions are

```text
0.717686969525,
0.717626342829,
0.713667843482,
0.713547139417,
0.712537294564,
0.712500365391.                                            (12)
```

The complete values at `N=26` and `N=38` agree to displayed precision,
including the residual norm, all six singular values, all six residual
actions, and every prefix fraction. The largest retained-support leakage is
below `2e-12` relative to the field scale.

An independent bandwidth-two probe, seed `7`, has two-direction orthogonal
fraction

```text
0.717566232365                                               (13)
```

at both `N=26` and `N=38`. These are E1 numerical observations, not exact
lower bounds and not a random-distribution statement. They show that adding a
few derivative directions does not automatically align the tested residuals.

The cases are reproduced with

```sh
PYTHONPATH=src python3 -m ns_persistence.experiments.dynamic_frame_observability \
  --seed 5 --active-bandwidth 1 --directions 6 --grid-size 26

PYTHONPATH=src python3 -m ns_persistence.experiments.dynamic_frame_observability \
  --seed 5 --active-bandwidth 1 --directions 6 --grid-size 38

PYTHONPATH=src python3 -m ns_persistence.experiments.dynamic_frame_observability \
  --seed 7 --active-bandwidth 2 --directions 2 --grid-size 26

PYTHONPATH=src python3 -m ns_persistence.experiments.dynamic_frame_observability \
  --seed 7 --active-bandwidth 2 --directions 2 --grid-size 38
```

## Exact six-direction rank-three obstruction

The numerical phenomenon has a rational finite-support witness. This section
uses the normalized torus pairing just specified. Give the four
positive/conventionally selected coefficients

```text
v_hat( 1, 0,0)=(0,0,-1),
v_hat( 0, 1,0)=(1,0, 0),
v_hat(-1,-1,0)=(0,0,-i),
v_hat( 0, 0,2)=(4,-2,0),                                  (14)
```

and impose Hermitian conjugacy. The support has rank three, witnessed by the
coordinate-axis modes, and direct rational convolution gives

```text
(e,S,D)=(84,2,652).                                        (15)
```

The complete set `K union (K+K)` has seventeen positive representatives, hence
68 real transverse coordinate directions. Evaluating (2) on every one of them
reconstructs the exact rational `g_v`. Its nonzero support has thirteen
positive representatives, or 26 signed modes. It annihilates the amplitude and
all three translation gauges exactly.

Equations (5)--(7), with `nu=1`, generate six nonzero rational directions.
Their signed support counts are

```text
24, 60, 138, 274, 474, 754.                                (16)
```

For each `1<=m<=6`, form the exact augmented Gram matrix

```text
Gamma_m=Gram(H_0,...,H_(m-1),g_v).                         (17)
```

Fraction Gaussian elimination gives `det Gamma_m>0` in all six cases. For
example,

```text
det Gamma_1=190088258695624/525>0.                          (18)
```

The complete ordered determinant packet has SHA-256

```text
ebef2812cd39e542a4d3ccd126256d5660424134846f2fb5b836e73669a9221b
```

after serializing each reduced rational as its numerator-denominator pair.
The hash is regression evidence; positivity follows from reconstructing and
eliminating the six exact matrices. Since a Gram determinant is nonzero exactly
when its vectors are linearly independent, (17) proves

```text
g_v notin span{H_0,...,H_(m-1)}       for every 1<=m<=6.    (19)
```

This is an exact finite-Fourier theorem, not an inference from the numerical
values (11)--(13).

For comparison, the unnormalized integral pairing multiplies each of `e`, `S`,
and `D` in (15) by `V`, while leaving all ratios in (2), (5), and (6), the
projection `P`, and every frame direction unchanged. Its Riesz representative
is `V^(-1)g_v`; consequently `det Gamma_m` is multiplied by `V^(m-1)`. Thus the
rational values and hash belong only to the normalized convention, while every
nonzero determinant and span conclusion is convention-independent.

## Exact dilation covariance

For an integer `n>=1`, define the enstrophy-isometric dilation

```text
(U_n v)(x)=n^(-1)v(nx).                                    (20)
```

Periodic change of variables and derivative counting give

```text
e(U_n v)=e(v),       S(U_n v)=S(v),       D(U_n v)=n^2D(v),
N(U_n v)=U_nN(v),    Lambda U_n=n^2U_nLambda.               (21)
```

Therefore

```text
c_theta(U_n v)=n^2c_theta(v),
X(U_n v)=n^2U_nX(v).                                       (22)
```

The amplitude gauge maps by `U_n`, and each translation gauge maps by a
nonzero scalar times `U_n`; because `U_n` is an enstrophy isometry,

```text
P_(U_n v)U_n=U_nP_v.                                       (23)
```

Differentiating (22) in a horizontal direction gives

```text
DX_(U_n v)[U_n h]=n^2U_nDX_v[h].                           (24)
```

For the unnormalized rational frame, induction in (7) yields

```text
H_j(U_n v)=n^[2(j+1)] U_nH_j(v).                           (25)
```

Finally, `Theta(U_n v)=n^(-6)Theta(v)`. Its logarithm differs only by the
constant `-6log n`, so

```text
g_(U_n v)=U_ng_v.                                          (26)
```

Equations (23)--(26) preserve the normalized Gramian, residual actions after
the corresponding harmless column normalization, and the orthogonal residual
fraction. The exact regression checks (21), (25), and (26) directly at `n=3`.
Together with (19), they prove that the first six frozen quotient-Krylov
directions fail to span the full residual for a family of smooth rank-three
finite Fourier shapes with unbounded bandwidth.

This theorem rules out only exact recovery by this fixed six-direction frame,
and any claim that pure dilation makes its missing component disappear. It does
not prove an infinite-frame observability estimate false, does not address a
time-dependent moving frame, and supplies no residual-action upper bound or
exit theorem.
