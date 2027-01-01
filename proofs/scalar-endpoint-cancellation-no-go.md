# Scalar endpoint cancellation and an exact PDE residual obstruction

## Scope and domain

This note classifies the first-derivative functionals of the four scalar endpoint variables
`(K,D,y,H)` that can algebraically cancel the unclosed material coefficients in the exact
palinstrophy-clock system. The only fully closed survivors depend on normalized kinetic energy and
physical amplitude, and therefore contain no new full-residual coercivity. Two exact smooth
rank-three periodic states sharpen that limitation: a natural endpoint derivative takes both
signs, and the full sharp-quotient residual has a nonzero component outside `span{Y,Z}` at an
actual Navier--Stokes-admissible finite Fourier state.

All differential identities are asserted at smooth positive-stretching states. When an
enstrophy-Riesz gradient is used, assume that the displayed differential extends to the
enstrophy dual at that state; this is automatic in the finite-Fourier certificates below. No
claim is made that these functionals are `C1` maps on the bare `H1` enstrophy sphere.

The classification is algebraic: it asks which unclosed directional coefficients disappear
coefficientwise from the current exact identities. It does not prove that actual Navier--Stokes
values are freely independent at fixed scalar data and does not rule out a new PDE inequality
relating them. The statewise obstructions do not control a trajectory interval, prove or disprove
global regularity, or solve the Clay Millennium problem.

## Exact scalar endpoint system

Let `u` be a smooth real mean-zero divergence-free periodic Navier--Stokes solution with
viscosity `nu>0`. Put

```text
c=sqrt(2E)>0,       v=u/c,       (v,v)_E=1,
S=(v,N(v))_E>0,     D=(v,Lambda v)_E>0,
y=3cS/(nuD)-3>-3,  d tau/dt=2nuD/3,
H=log(S/D),         K=(1/2)||v||_2^2.                     (1)
```

Positive enstrophy production is `y>0`, and `y=0` is the production threshold. Define

```text
Y=N/(2S)-v/2,       Z=N/S-Lambda v/D,
B=DH[Y],            C=DH[Z].                              (2)
```

The exact nonsingular system is

```text
V:=v_tau=yY+3Z/2,
H_tau=yB+3C/2,
y_tau=(y+3){y(1/2+B)+3C/2},
K_tau=-yK-3/(2D).                                         (3)
```

Let `q=grad_E^T log D`. Since `(v,v)_E=1`,

```text
q=2Lambda v/D-2v=4Y-2Z,
Z=2Y-q/2,
V=(y+3)Y-3q/4.                                            (4)
```

Consequently

```text
(log D)_tau=(q,V)
 =(y+3)(q,Y)-(3/4)||q||_E^2.                              (5)
```

The last two equations in (3) also give

```text
y_tau/(y+3)=y/2+H_tau.                                    (6)
```

No division by `y` occurs. Because `nu,c,S,D,y+3` are positive, the amplitude coordinate

```text
J=log(y+3)-H=log(3c/nu)                                   (7)
```

is well defined on the complete smooth positive-stretching domain, including `y=0`, and

```text
J_tau=y/2.                                                 (8)
```

## Complete first-derivative cancellation classification

Let

```text
F=Phi(K,D,y,H),                                            (9)
```

where `Phi` is `C1` on `D>0,y>-3`. The chain rule and (3), (5)--(6) give

```text
F_tau
 =Phi_K[-yK-3/(2D)]
  +D Phi_D(q,V)
  +[Phi_H+(y+3)Phi_y]H_tau
  +[y(y+3)/2]Phi_y.                                      (10)
```

Thus coefficientwise cancellation of the unclosed material scalar
`H_tau=yB+3C/2` is equivalent to

```text
Phi_H+(y+3)Phi_y=0.                                       (11)
```

At fixed `(K,D)`, the characteristics of (11) satisfy

```text
dH/ds=1,       dy/ds=y+3.
```

Their complete invariant on the connected domain `y>-3` is (7). Hence every `C1` solution of
(11), and only such a solution, has the form

```text
Phi(K,D,y,H)=Psi(K,D,J).                                  (12)
```

Substitution into (10) yields

```text
F_tau
 =Psi_K[-yK-3/(2D)]
  +D Psi_D(q,V)
  +(y/2)Psi_J.                                            (13)
```

If one additionally demands coefficientwise cancellation of every remaining unclosed
shape-direction scalar, without adding a new relation for `(q,V)`, then `D>0` forces
`Psi_D=0`. The fully closed class is therefore

```text
F=Psi(K,J).                                                (14)
```

This last implication is a formal cancellation classification, not an independence theorem for
the set of values realized by the PDE. It leaves open a special `D`-dependent functional closed
by a new Navier--Stokes estimate. The most natural survivor already is the physical energy:

```text
K exp(2J)=9K(u)/nu^2.                                     (15)
```

Thus the four-scalar first-derivative algebra does not manufacture the missing residual
coercivity; after exact cancellation, its basic Lyapunov content is the ordinary energy equality.

On the positive-production chart, the reciprocal ray coordinate gives the same conclusion. If
`r=1/x_ray`, then `0<r<4/3` and the cancellation equation is

```text
Phi_H-rPhi_r=0,
```

whose invariant is `I=log r+H=log(4nu/(3c))=-J+log 4`. This statement is local to `r>0`; it does
not assert a smooth functional at the compactified boundary `r=0`.

## An exact endpoint derivative with both signs

At `y=0`, equations (3)--(5) give

```text
V=3Z/2,       J_tau=0,
(log D)_tau=(3/2)(q,Z),                                   (16)

(q,Z)
 =2(N,Lambda v)_E/(SD)-2||Lambda v||_E^2/D^2.             (17)
```

For an unnormalized field `w` with `h=(w,w)_E`, the normalized value equals `h` times the bracket
in (17) formed from the invariants of `w`.

The rational dynamic-frame witness, in normalized-Parseval convention, has

```text
h=168,       S=2,       D=652,
(N,Lambda w)_E=6,       ||Lambda w||_E^2=2580.
```

Exact substitution gives

```text
(q,Z)=-13104/26569<0.                                     (18)
```

The sign-indefinite threshold family at `delta=1/3` has

```text
h=1838/9,       S=4,       D=3134/9,
(N,Lambda w)_E=12,       ||Lambda w||_E^2=5726/9,
```

and therefore

```text
(q,Z)=3378244/2455489>0.                                  (19)
```

Both are smooth real mean-zero divergence-free rank-three positive-stretching states, and both
certificates retain the complete generated support. Consequently, for every `alpha!=0`, the
natural endpoint weights

```text
G_(alpha,p)=D^alpha exp(-pJ)
```

obey

```text
(log G_(alpha,p))_tau|_(y=0)=(3alpha/2)(q,Z),              (20)
```

which takes both signs independently of `p`. This refutes a universal Lyapunov law for this
weight family. It does not refute every nonlinear `D`-dependent `Psi` in (13).

## A PDE-admissible two-direction residual obstruction

Use the rational dynamic-frame witness again. Let `g_w` be the complete exact enstrophy-Riesz
representative of `D log Theta(w)`, evaluated on all 68 real transverse directions in
`K union (K+K)`. For `v=w/sqrt(h)`, scale the two endpoint directions by `sqrt(h)`:

```text
Y_bar=sqrt(h)Y=42N-w/2,
Z_bar=sqrt(h)Z=84N-(42/163)Lambda w.                       (21)
```

Write `lambda=sqrt(h)`, so `w=lambda v`. Amplitude invariance of `log Theta` and the fixed
enstrophy pairing give

```text
g_w=lambda^(-1)g_v,
Y_bar=lambda Y(v),       Z_bar=lambda Z(v).                (22)
```

Thus `span{Y_bar,Z_bar}=span{Y(v),Z(v)}`, and nonmembership of `g_w` in the first span is
equivalent to nonmembership of the normalized residual `g_v` in the second.

The exact complete-support inner products are

```text
(Y_bar,Y_bar)_E=4861542,
(Y_bar,Z_bar)_E=1584865800/163,
(Z_bar,Z_bar)_E=516667351536/26569,

(Y_bar,g_w)_E=9747837/163,
(Z_bar,g_w)_E=3178007280/26569,
(g_w,g_w)_E=13307732019/9299150.                          (23)
```

Fraction elimination gives

```text
det Gram(Y_bar,Z_bar)=425511388512/26569>0,

det Gram(Y_bar,Z_bar,g_w)
 =7203324519796608/664225>0.                               (24)
```

Therefore

```text
g_w notin span{Y_bar,Z_bar},

||P_(span{Y_bar,Z_bar})^perp g_w||_E^2
 =24306650604/35895775>0.                                 (25)
```

Because `q=4Y-2Z` belongs to the two-direction span and
`grad_E^T log Theta=4grad_E^T H+q`, the residual of `H` has the same nonzero orthogonal component,
up to the factor four. Equations (22)--(25) therefore upgrade the earlier abstract algebraic
obstruction to an exact
smooth Navier--Stokes-admissible Fourier state. It remains instantaneous: no residual-action or
trajectory estimate follows from (25).

The regression reconstructs (18)--(25) from the existing exact Fourier oracles using only
`fractions.Fraction`; no floating-point or truncated-support calculation enters the certificate.
