# Exact local threshold departure in both directions

## Scope

This note combines the exact sign-indefinite threshold family with the nonsingular physical-time
shape--ray system. It produces two actual smooth periodic Navier--Stokes solutions starting at
zero enstrophy production: one immediately enters negative production and one immediately enters
positive production. Integer Navier--Stokes dilation transports both local behaviors to arbitrary
finite bandwidth while making the normalized kinetic change over the same palinstrophy-clock
segment scale like `n^(-2)`.

The result is local. Its lifespan may depend on the datum before dilation, and no uniform amount
of physical time is asserted. It does not construct blowup, prevent a more refined spacetime
estimate, prove global regularity, or solve the Clay Millennium problem.

## Exact threshold data

Work on `Q=(R/2pi Z)^3`, with volume `V=(2pi)^3` and viscosity `nu>0`. Let `w_delta` be the smooth
real Hermitian divergence-free field from
[the sign-indefinite certificate](threshold-crossing-sign-indefinite.md). Its four positive
representatives are

```text
( 1, 0,0) -> (       0, -2+3i,  2-2i),
( 0, 1,0) -> (    1+2i,      0,     2i),
(-1,-1,0) -> (   -2+3i,   2-3i, -1+3i),
( 0, 0,1) -> (   delta,      0,      0),
```

with conjugate coefficients at the negative modes. Put `x=delta^2`. Complete exact convolution
in the cited certificate gives the per-volume quantities

```text
h=(w,w)_E/V=204+2x,
s=S(w)/V=4,
d=D(w)/V=348+2x,

q4/V=-144/5+212x,
q3/V=-40,
q2/V=1272+4x.                                             (1)
```

For positive amplitude `a`, set `u_0=a w_delta`. Enstrophy production is

```text
E'(0)=S(u_0)-nu D(u_0)=V a^2(as-nu d).                    (2)
```

Therefore the exact threshold amplitude is

```text
a_delta=nu d/s=nu(x+174)/2.                               (3)
```

In particular,

```text
a_(1/3)=1567nu/18,       a_(1/2)=697nu/8.                 (4)
```

Both threshold data retain the rank-three support witnessed by the three coordinate-axis modes.

## Exact second derivative and forward local behavior

For a smooth solution, `u_t=N(u)-nu Lambda u`. Differentiating
`E'=S(u)-nu D(u)` at `u=a w_delta` and using the definitions of `q4,q3,q2` gives

```text
E''(0)=V[a^4 q4_bar+nu a^3 q3_bar+nu^2 a^2 q2_bar],       (5)
```

where the bars are the per-volume values in (1). Substitution of (3) yields

```text
delta=1/3:
E''(0)=-[375514227437099/1180980] nu^4 V<0,

delta=1/2:
E''(0)= [28213381479641/20480] nu^4 V>0.                  (6)
```

Every `u_0` is a smooth finite Fourier datum, so periodic strong local well-posedness gives a
unique smooth solution on some forward interval. Since `E'(0)=0` and `E''(0)` is nonzero,
continuity gives an `epsilon_delta>0` such that

```text
delta=1/3:       E'(t)<0 for 0<t<epsilon_(1/3),
delta=1/2:       E'(t)>0 for 0<t<epsilon_(1/2).            (7)
```

Thus these are actual local Navier--Stokes trajectory statements, not merely statewise signs.
The theorem asserts no explicit lower bound for either `epsilon_delta`.

The same conclusion follows from the desingularized system. Normalize

```text
v_delta=w_delta/sqrt(Vh),       D(v_delta)=d/h,
```

and put `y=4x_ray-3`, where `x_ray` is the amplitude-ray coordinate. At (3), `y=0`. The exact
threshold identity is

```text
y_tau=(9/2)C(v_delta),       d tau/dt=2nuD(v_delta)/3.     (8)
```

The two certified values give

```text
C(v_(1/3))=-140541283229/1988946090,
C(v_(1/2))= 23752695041/77729440,                          (9)

y_t(0)/nu=-152928491/423090       at delta=1/3,
y_t(0)/nu= 174225147/111520       at delta=1/2.            (10)
```

Since `y=3E'/(nu c^2D)`, equations (7) and (10) have the same sign content.

The nonsingular vector field also turns the threshold directions into genuine crossings from
nearby production states. At `delta=1/3`, continuity supplies a neighborhood of the threshold
datum where

```text
y_tau<=-9|C(v_(1/3))|/4.
```

For all sufficiently small `epsilon>0`, choose the same shape and the amplitude

```text
a=a_(1/3)(1+epsilon/3),
```

so `y(0)=epsilon`. Smooth dependence and the shrinking crossing time keep the trajectory in that
neighborhood until it crosses `y=0`, no later than

```text
tau=4epsilon/[9|C(v_(1/3))|].                             (11)
```

At `delta=1/2`, the amplitude `a=a_(1/2)(1-epsilon/3)`, with sufficiently small
`0<epsilon<3`, starts at `y(0)=-epsilon` and crosses upward by the analogous bound with
`C(v_(1/2))>0`. These are forward local crossings; no backwards parabolic solution is assumed.

## An exact second-order tangential entry

The two transverse signs do not imply that every threshold contact is transverse. Define the
next material scalar

```text
J_C(v)=DC(v)[Z(v)].                                       (12)
```

Differentiating the nonsingular system at `y=0` gives the actual trajectory jets

```text
C_tau=(3/2)J_C,
y_tau=(9/2)C,

y_tautau
 =(27/4)C^2+(27/2)C(1/2+B)+(27/4)J_C.                    (13)
```

For the complete sign family, exact full-support `Fraction` convolution gives

```text
J_C(v_delta)=Q(x)/[150(x+174)^4],       x=delta^2,         (14)

Q(x)
 =81713233851769728
  +550065995980724736x
  -1985795799008313312x^2
  -85174210501183872x^3
  -1493157256184232x^4
  -13752898826880x^5
  -70323109658x^6
  -189550160x^7
  -210675x^8.                                              (15)
```

Here is a direct reconstruction rather than a numerical derivative. Use per-volume pairing
`[f,g]=(f,g)_E/V`, put `z=N(w)/s-Lambda w/d`, and let

```text
N_z=N'_w[z],
M=N'_w[Lambda w]+Lambda N(w),
N''[a,b]=B(a,b)+B(b,a).
```

Then

```text
S_z=[z,N]+[w,N_z],       D_z=2[z,Lambda w],

(q4)_z
 =2[N,N_z]+[z,N'_w[N]]
  +[w,N''[z,N]+N'_w[N_z]],

M_z=N''[z,Lambda w]+N'_w[Lambda z]+Lambda N_z,

(q3)_z
 =-2([N_z,Lambda w]+[N,Lambda z])-[z,M]-[w,M_z],

(q2)_z
 =2[Lambda z,Lambda w]+[z,Lambda^2w]+[w,Lambda^2z].        (16)
```

Differentiating `q4/s^2+q3/(sd)+q2/d^2` with these values yields

```text
J_C(v_delta)=h^2 D{q4/s^2+q3/(sd)+q2/d^2}_w[z].           (17)
```

The `h^2` factor includes both amplitude normalization and the volume convention; all powers of
`V` and all square roots cancel. The parameter mode is a shear, so its self-interaction vanishes
and `N(w_delta)` has degree at most one in `delta`. After inserting the resulting degree bounds in
(16)--(17) and clearing `d^4`, the worst numerator degree is 17. Translation by `pi` in the third
coordinate maps `delta` to `-delta`, so the odd top degree vanishes and the numerator has degree at
most 16 in `delta`, hence at most eight in `x`. Exact evaluation at nine rational-square values
determines (15); four additional values and the noninterpolation value `x=4/9` independently
replay it. The regression also evaluates (16)--(17) directly at every check value, so the
certificate does not trust a fitted floating-point polynomial.

At the two rational endpoints,

```text
J_C(v_(1/3))
 =1696020940847279152798889/1977953274463144050>0,

J_C(v_(1/2))
 =6146018657997475108397/9062798764070400>0.              (18)
```

The cubic polynomial `P` controlling `C` is strictly increasing on `x>=0` and changes sign
between `1/9` and `1/4`. It therefore has a unique root `x_*` in that interval. Every coefficient
of `Q` of degree at least two is negative, so

```text
Q''(x)<0       for x>=0.
```

Strict concavity and (18) place `Q` above its positive endpoint chord throughout
`[1/9,1/4]`. Hence `J_C(x_*)>0` exactly. Let `delta_*=sqrt(x_*)` and choose the exact algebraic
threshold amplitude

```text
a_*=nu(x_*+174)/2.                                        (19)
```

For the resulting smooth rank-three finite Fourier datum,

```text
y(0)=0,       y_tau(0)=0,
y_tautau(0)=(27/4)J_C(v_(delta_*))>0.                     (20)
```

Forward local smooth existence and Taylor's theorem now give `y(tau)>0` for all sufficiently
small `tau>0`. This is an exact second-order tangential entry into positive enstrophy production.
It rules out a universal nonzero-transversality claim at the threshold, but it does not bound
higher-order contacts elsewhere or control later re-entry.

## Exact dilation and the absence of a uniform kinetic crossing toll

Let `u_delta(t,x)` be either local solution and, for an integer `n>=1`, define the exact periodic
Navier--Stokes dilation

```text
u_(delta,n)(t,x)=n u_delta(n^2t,nx).                       (21)
```

The associated enstrophy-normalized shape is `U_n v=n^(-1)v(nx)`. The dilation laws proved in
[the finite dynamic-frame certificate](dynamic-frame-finite-observability-obstruction.md) give

```text
S(U_n v)=S(v),       D(U_n v)=n^2D(v),
C(U_n v)=C(v),       K(U_n v)=n^(-2)K(v).                 (22)
```

For the crossing scalar, `H(U_n v)=H(v)-2log n` and `Z(U_n v)=U_nZ(v)`; differentiating the
first identity in the transported second direction proves `C(U_n v)=DH(U_n v)[Z(U_n v)]=C(v)`.
The ray coordinate is invariant because its factors `c`, `S`, and `D` scale as `n^2`, `1`, and
`n^2`, respectively.

The palinstrophy clocks satisfy

```text
tau_(delta,n)(t)=tau_delta(n^2t),                          (23)
```

after choosing zero at the initial time. Hence the complete normalized ray path `y(tau)` is the
same for every `n`, while

```text
K_(delta,n)(tau)=n^(-2)K_delta(tau).                       (24)
```

At the crossing itself,

```text
y_(delta,n),t(0)=n^2 y_delta,t(0),

K_(1/3,n),tau(0)=-2757/(3134n^2),
K_(1/2,n),tau(0)=-1227/(1394n^2).                         (25)
```

Choose any sufficiently short base palinstrophy-clock interval on which (7) has the asserted
strict sign. Equation (23) supplies the same crossing segment for every dilation, and (24) makes
its normalized kinetic change tend to zero as `n->infinity`. Consequently no positive
scale-independent lower bound on normalized kinetic change per local threshold departure can
follow from the exact dilation-covariant endpoint identities alone.

This does not rule out a toll expressed in a stronger scale-invariant norm, a moving-frame
observable, a commutator functional, or a global constraint coupling successive crossings.
