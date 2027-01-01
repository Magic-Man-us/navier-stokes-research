# An exact Fourier obstruction to naive moving-gradient absorption

## Scope

This note derives the full-gradient energy identity for

```text
H(v)=log[S(v)/D(v)],       h=grad_E^T H(v)
```

on the normalized enstrophy sphere and gives two exact smooth rank-three periodic Fourier
states for which the complete viscous commutator pairing has opposite signs. At one state the
commutator is more negative than the positive Laplacian form:

```text
(h,C_H)_E/||Lambda h||_2^2<-1.
```

Consequently the principal Laplacian term and its complete same-scale commutator do not have a
universal favorable sign, and no universal absorption estimate with relative constant less than
one can follow from those two terms alone.

The statement is deliberately narrow. It concerns the full tangent gradient `h`, not its
component orthogonal to `span{Y,Z}` and not a translation-modulated gradient. It does not
establish a `K_S`-only obstruction: the normalized-gradient commutator `C_H` also contains the
exact quotient and sphere-normalization terms. It does not rule out cancellation with the Euler
Hessian term, another observable, a moving-frame or rotation term, or a spacetime estimate. It
does not prove continuation, blowup, or global regularity. This certificate does not solve the
Clay Millennium problem.

All analytic identities are asserted at a smooth real mean-zero divergence-free periodic shape
with `S>0`. The finite Fourier certificates lie in every Sobolev class, so all gradients,
Hessians, and commutators below are ordinary finite-dimensional objects. No claim is made that
these maps are bounded on the bare enstrophy sphere without the displayed smoothness.

## The moving-gradient commutator

Use coefficient-sum Parseval on `Q=(R/2pi Z)^3`; multiplication by the common volume does not
change any ratio below. Write

```text
(f,g)_E=<curl f,curl g>_2,
Lambda=-Delta,
N(v)=P(v cross curl v),
S(v)=(v,N(v))_E,
D(v)=(v,Lambda v)_E.                                      (1)
```

Let

```text
M={v:(v,v)_E=1},
Pi_v xi=xi-(v,xi)_E v.                                    (2)
```

Denote the enstrophy-Riesz gradient and its derivative by

```text
A(v)=grad_E S(v),       J_v=DA(v).                         (3)
```

Thus, for every smooth divergence-free direction `xi`,

```text
(xi,A)_E=DS(v)[xi],
(xi,J_v eta)_E=D^2S(v)[xi,eta].                           (4)
```

Homogeneity gives `DS[v]=3S` and `J_v v=2A`. Since
`DD[xi]=2(xi,Lambda v)_E`, the ambient gradient of `H=log(S/D)` has radial
component one. Its tangent gradient is therefore

```text
h=A/S-2Lambda v/D-v.                                      (5)
```

Put

```text
r=Lambda v-Dv,       (v,r)_E=0,                           (6)

K_S(v)=J_v(Lambda v)-Lambda A(v).                         (7)
```

The last field is reconstructed without an adjoint formula through the exact weak identity

```text
(xi,K_S)_E
 =D^2S(v)[xi,Lambda v]-DS(v)[Lambda xi].                  (8)
```

Let

```text
rho=||Lambda v||_E^2-D^2>=0.                              (9)
```

Differentiating (5) in the tangent direction `r`, using `J_v v=2A`,
`DS[r]=DS[Lambda v]-3DS`, and `DD[r]=2rho`, gives

```text
C_H=nabla_r h-Pi_v Lambda h

 =Pi_v{
      K_S/S
      +[D/S-DS(Lambda v)/S^2]A
      +[2+4rho/D^2]Lambda v
   }.                                                     (10)
```

Here `nabla` is the Levi--Civita derivative on the enstrophy unit sphere. Equation (10) is an
identity, not a definition chosen to fit the examples. The exact regression reconstructs both
sides independently and proves field equality on each witness.

## Exact full-gradient energy identity

The nonsingular palinstrophy-clock shape system can be written

```text
v_tau=(y+3)Y-(3/(2D))r,

Y=N/(2S)-v/2.                                              (11)
```

Since `h=grad_E^T H`, covariant differentiation and (10) give

```text
nabla_tau h
 =(y+3)nabla_Y h
  -(3/(2D)){Pi_v Lambda h+C_H}.                            (12)
```

Pairing with `h` yields the exact energy identity

```text
(1/2)d/dtau ||h||_E^2
 +(3/(2D))||Lambda h||_2^2

 =(y+3) Hess_M H[Y,h]
  -(3/(2D))(h,C_H)_E.                                     (13)
```

The equality

```text
(h,Lambda h)_E=||Lambda h||_2^2                           (14)
```

uses the enstrophy pairing. Thus the same-scale viscous part in (12) is governed by

```text
V_H(v)=||Lambda h||_2^2+(h,C_H)_E.                        (15)
```

A universal estimate `(h,C_H)_E>=-theta||Lambda h||_2^2` with `theta<1` would make (15)
strictly favorable. The first exact field below disproves even the non-strict case `theta=1`.
It does not determine the sign of the complete right side of (13), because the Euler Hessian
term remains.

## Complete exact Fourier reconstruction

For a Hermitian finite Fourier field, the regression uses

```text
curl(f)_hat(k)=i k cross f_hat(k),

B(f,g)_hat(k)
 =P_k sum_(p+q=k) f_hat(p) cross [i q cross g_hat(q)],

N(f)=B(f,f),
N'_f[g]=B(g,f)+B(f,g).                                    (16)
```

It evaluates every positive representative in

```text
K union (K+K),                                             (17)
```

using two exact integer transverse vectors and both real phases. Each witness has seventeen
positive representatives in (17), hence 68 real transverse coordinate directions. The cubic
Hessian is reconstructed as

```text
D^2S(v)[xi,eta]
 =(xi,N'_v[eta])_E
  +(eta,N'_v[xi])_E
  +(v,N'_xi[eta])_E.                                      (18)
```

Equations (4), (8), and (18) are checked on all 68 directions. There is no projection back to
the occupied four-representative support and no floating-point arithmetic.

This finite reconstruction is global, not a sample of an arbitrarily chosen box. Let `K=-K` be
the signed support of `v`, and let `xi` be supported at one signed mode `m`. Every summand in
`DS(v)[xi]` is a trilinear interaction containing `m` and two modes `p,q in K`; it can be nonzero
only if

```text
m+p+q=0.
```

Hence `m in -(K+K)=K+K`. The three terms in (18) obey the same triad condition. Applying
`Lambda` only multiplies a Fourier coefficient and does not change its support, so both weak
actions in (8) vanish outside `K+K`. Thus `A` and `K_S` vanish there, while (5) and (10) add at
most the original support `K`. The signed `K union (K+K)` domain in (17) is therefore complete
for all four reconstructed fields.

## A rank-three field with net viscous sign reversal

Let `w_-` have the following four positive representatives, with conjugate coefficients at the
negative modes:

```text
(1,0,0) -> (       0,      -1+i,    -1+3i),
(0,1,0) -> (   -1-3i,          0,      3+i),
(1,1,0) -> (       0,          0,     -1-i),
(0,0,1) -> (   -3+3i,       3+3i,         0).             (19)
```

Every coefficient is perpendicular to its wavevector, Hermitian symmetry makes the field real,
and the three coordinate-axis representatives prove Fourier rank three. Direct exact
convolution gives

```text
(w_-,w_-)_E=144,
S(w_-)=8,
D(w_-)=152,
||Lambda w_-||_E^2=168,
DS(w_-)[Lambda w_-]=32.                                   (20)
```

Normalize `v_-=w_-/12`. Then

```text
(v_-,v_-)_E=1,
S=1/216,
D=19/18,
||Lambda v_-||_E^2=7/6,
DS[Lambda v_-]=1/54.                                      (21)
```

The exact support sizes, counting signed nonzero modes, are

```text
A: 24,       K_S: 8,       h: 26,       C_H: 26.          (22)
```

Complete Fraction contraction gives

```text
(h,K_S)_E=3829/5130,

||h||_E^2=4111123/1805,

||Lambda h||_2^2=34489603/6498,

(h,C_H)_E=-4041913613/617310.                             (23)
```

Therefore

```text
(h,C_H)_E/||Lambda h||_2^2
 =-4041913613/3276512285<-1,                              (24)

V_H(v_-)
 =-42522296/34295<0.                                      (25)
```

The raw cubic commutator pairing in the first line of (23) is positive. The reversal in (25) is
a property of the complete normalized-gradient commutator (10), not of `K_S` in isolation.

This does not make the complete threshold derivative adverse. At `v_-`, the two endpoint
directions are independent and exact projection onto `W=span{Y,Z}` gives

```text
det Gram(Y,Z)=3285/38,

P_W h=(-51974/6935)Y+(309/73)Z,

||P_(W perp)h||_E^2=742698/1387>0.                        (26)
```

Thus the state also has the genuinely unobserved component identified by the earlier residual
splitting. The Laplacian form is not orthogonal across this decomposition:

```text
(P_W h,Lambda P_W h)_E
 =3589425981619/865696050,

(P_(W perp)h,Lambda P_(W perp)h)_E
 =38963956068/48094225,

(P_W h,Lambda P_(W perp)h)_E
 =8447226912/48094225.                                    (27)
```

At the production threshold `y=0`, exact differentiation also gives

```text
Hess_M H[Y,h]=-701937066006/171475,

-(3/(2D))V_H(v_-)=1148101992/651605>0,

(h,nabla_tau h)_E
 =-40004672252382/3258025<0.                              (28)
```

The first and third lines are checked both through (12)--(13) and by direct reconstruction along
`v_tau=3Z/2`. Hence the Euler Hessian overwhelms the reversed viscous pair at this particular
threshold state. The no-go theorem is exactly about the principal-plus-commutator sign; it is not
a claim that the complete `h` energy grows. Equation (26) is also only a statewise orthogonal
split. Differentiating its moving projection introduces additional frame-rotation terms not
computed here.

## A rank-three field with the opposite commutator sign

Let `w_+` have positive representatives

```text
(1,0,0) -> (       0,       1-i,       -i),
(0,1,0) -> (      -i,         0,        0),
(1,1,0) -> (    -1-i,       1+i,        i),
(1,1,1) -> (    2+2i,      -1-i,     -1-i).               (29)
```

Again the field is real, mean-zero, divergence-free, smooth, and rank three. Exact convolution
gives

```text
(w_+,w_+)_E=100,
S(w_+)=2,
D(w_+)=264,
||Lambda w_+||_E^2=736,
DS(w_+)[Lambda w_+]=8.                                    (30)
```

For `v_+=w_+/10`, the normalized quantities are

```text
S=1/500,
D=66/25,
||Lambda v_+||_E^2=184/25,
DS[Lambda v_+]=1/125.                                     (31)
```

The signed support sizes of `(A,K_S,h,C_H)` are `(24,20,26,26)`. The exact contractions are

```text
(h,K_S)_E=534272/12375,

||Lambda h||_2^2=7883926/275,

(h,C_H)_E=6281395622/898425>0,                            (32)

(h,C_H)_E/||Lambda h||_2^2
 =3140697811/12878393121>0,                               (33)

V_H(v_+)=32038181864/898425>0.                            (34)
```

Equations (23) and (32) prove that the complete commutator pairing is sign-indefinite even
within smooth four-representative rank-three positive-stretching fields.

## Integer-dilation covariance

For every positive integer `n`, define

```text
(U_n f)_hat(nk)=n^(-1)f_hat(k),
```

and zero elsewhere. Exact Fourier reconstruction gives

```text
A(U_n v)=U_n A(v),
K_S(U_n v)=n^2 U_n K_S(v),
h(U_n v)=U_n h(v),
C_H(U_n v)=n^2 U_n C_H(v).                                (35)
```

Consequently

```text
||Lambda h(U_n v)||_2^2=n^2||Lambda h(v)||_2^2,

(h(U_n v),C_H(U_n v))_E=n^2(h(v),C_H(v))_E.               (36)
```

The ratio in (24) is exactly invariant, so the adverse sign is transported to arbitrarily high
finite Fourier bandwidth. This is a scale-covariant instantaneous obstruction, not a trajectory
or ultraviolet-concentration theorem: the dilated family consists of exact initial states, and
no uniform interval of smooth evolution is asserted.

There is also a precise lower-order corollary. On the adverse dilation family,
`||h(U_n v_-)||_E^2` is invariant, whereas both terms in `V_H` are multiplied by `n^2` and the
base value (25) is strictly negative. Therefore no finite universal constants `C>=0` and
`theta<=1` can make

```text
(h,C_H)_E
 >=-theta||Lambda h||_2^2-C||h||_E^2                     (37)
```

valid for every smooth positive-stretching normalized shape. Indeed, after moving the principal
term to the left, the adverse left side is at most `n^2 V_H(v_-)`, while the proposed remainder
is the fixed number `-C||h(v_-)||_E^2`; (37) fails for all sufficiently large `n`. This argument
does not refute an arbitrary finite same-order commutator bound, a scale-growing coefficient, or
a modified energy.

## Exact conclusion and remaining route

The certificate proves

```text
there is no universal theta<1 such that
(h,C_H)_E>=-theta||Lambda h||_2^2
```

on all smooth positive-stretching normalized periodic shapes. In fact the inequality fails at
`theta=1`. It also proves that `(h,C_H)_E` has no universal sign.

What survives is materially broader than the two-term estimate. Identity (13) still contains
the Euler Hessian. A proof could use a coupled functional, time integration, cancellation among
`K_S` and the quotient-normalization pieces, or a genuinely moving projection. In particular,
this note does not control the orthogonal component
`P_(span{Y,Z})^perp h`, whose energy introduces its own frame-rotation terms. None of those terms
is silently discarded here, and none is proved favorable. The regression establishes a precise
no-go for naive principal-plus-commutator absorption and nothing stronger.

The executable certificate is
[test_fourier_commutator_absorption_obstruction.py](../tests/test_fourier_commutator_absorption_obstruction.py).
It uses only `fractions.Fraction` and complete generated support. These local algebraic facts do
not decide global regularity or finite-time singularity and do not solve the Clay Millennium
problem.
