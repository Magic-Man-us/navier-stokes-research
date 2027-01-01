# An exact `H_gamma` sign-reversal bracket on the B46 orbit

## Result and exact boundary

Retain the fixed smooth 2D3C B46 trajectory, the scalar scale `lambda=20`, and all notation from the
sixth-order Hilbert-tail certificate.  Thus

```text
L=2197,                 q=4L,
rho=61,                 s=L^2 t,
G=2T E_q-F_q X,
H_gamma=P G-X^2 T,
M_P2=q^2 X-P.                                                   (1)
```

All interval enclosures in this proof use one common support-uniform horizon

```text
S_H=19/20000000000=9.5*10^(-10).                               (2)
```

Define the two exact rational points

```text
s_-=81190939107588203/10^26,
s_+=81190939107588209/10^26.                                   (3)
```

Their exact distance is

```text
s_+-s_-=6/10^26=6*10^(-26).                                    (4)
```

The exact rational enclosure reconstructed by the regression proves

```text
H_gamma(s_-)/s_-^2 > 4*10^44,
H_gamma(s_+)/s_+^2 < -8*10^44.                                 (5)
```

On the whole closed interval `[s_-,s_+]`, the same calculation proves
`T/s^2>0`, `G/s^2>0`, and `M_P2>0`.  Smoothness therefore gives at least one zero of
`H_gamma` in `(s_-,s_+)`.  This is no uniqueness or first-root claim.  There is no tighter bracket claim.

There is also a nondegenerate exact negative slab

```text
I_-=[13/16000000000, 4063/5000000000000]
   =[8.125*10^(-10),8.126*10^(-10)].                            (6)
```

On `I_-`, exact full-error enclosures give

```text
T/s^2>0,       G/s^2>0,       M_P2>0,
H_gamma/s^2 < -2*10^58.                                        (7)
```

Since `X` and `P` are positive quadratic quantities, while the enclosure gives `T>0`, `G>0`
gives `B_q=G/X>0`, and `H_gamma<0` gives

```text
Gamma=P G/(X^2 T)<1.                                           (8)
```

At `s_-`, (5) and the positive `T,G` enclosure give `Gamma>1`; at `s_+` they give `Gamma<1`.
Thus Gamma passes from >1 to <1 on this exact bracket.  At every zero supplied by continuity,
`Gamma=1`.

## Horizon-dependent Hilbert tail

Let `p_6` be the B51 sixth-order exact center, `e=b-p_6`, `B=I+H`, and

```text
Y(s)=||B e(s)||_2.                                              (9)
```

The residual `R_6=p_6'+Hp_6-exp(-10s)Ap_6` vanishes through degree five.  For an arbitrary
rational horizon `0<S<1/C_grow`, define

```text
K_R(S)=sum_(j=6)^12 |R_j|_(B,1) S^(j-6)
      +(10^7/7!) S sum_(j=0)^6 |A(b_j/j!)|_(B,1) S^j,

C_p(S)=sum_(j=0)^6 |B(b_j/j!)|_(Fourier l1) S^j,

theta(S)=C_grow S,
C_grow=C_A^2/2+C_comm,
K_Y(S)=K_R(S)/[7(1-theta(S))].                                 (10)
```

The second term in `K_R` is the exact seventh-order alternating-exponential remainder.  The
coefficientwise weighted Fourier `l1` quantities in (10) are finite exact upper oracles; the
propagated radius remains the Hilbert quantity (9).  The B51 Galerkin/Fatou argument and

```text
Y'<=C_grow Y+K_R(S)s^6,
exp(theta)<=1/(1-theta)                                        (11)
```

give

```text
Y(s)<=K_Y(S)s^7,                 0<=s<=S.                       (12)
```

Equations (10)--(12) must be recomputed at the chosen horizon.  In particular, the constants from
the shorter B51 horizon `8*10^(-10)` are not valid data for points beyond that horizon.  Every
certificate below evaluates `K_R`, `C_p`, `theta`, and `K_Y` afresh at the common value (2).

## Full center-plus-error enclosure on an arbitrary slab

Let `I=[a,b]` satisfy `0<=a<=b<=S_H`.  Exact Horner evaluation of the center polynomials and
alternating rational enclosures of `exp(-10s)` and `exp(-20s)` give center intervals for

```text
E_q, X, P, T/s^2, F_q/s^2, G/s^2, H_gamma/s^2, M_P2.           (13)
```

Write `K_Y=K_Y(S_H)` and `C_p=C_p(S_H)`, and put

```text
D=2 C_p K_Y b^5+K_Y^2 b^12.                                  (14)
```

This is the complete quadratic difference obtained from `b=p_6+e`.  With `C_A,C_comm` from B51,
the five primitive full-error radii are

```text
dE=b^2 D/2,
dX=L^2 b^2 D,
dP=L^4 b^2 D,
dT=L^4 C_comm D/2,
dF=L^2 C_A D.                                                 (15)
```

The harmless transport exponentials in the last two bounds are discarded using
`exp(-10s)<=1`.  Here `dE,dX,dP` are unquotiented errors, while `dT,dF` are the errors after
division by `s^2`.  Let `|I_c|` mean the larger absolute endpoint of a center interval.  The
complete signal radius is

```text
dG=2(|T_c|dE+|E_c|dT+dT dE)
   +|F_c|dX+|X_c|dF+dF dX.                                    (16)
```

The complete gamma radius is

```text
dH=|P_c|dG+|G_c|dP+dP dG
   +(2|X_c|dX+dX^2)(|T_c|+dT)
   +|X_c|^2 dT,                                                (17)
```

and the P2 radius is

```text
dM_P2=16L^2 dX+dP.                                            (18)
```

Every certified interval is center plus or minus the corresponding full radius.  In particular,
an upper bound for `H_gamma/s^2` adds all five positive groups in (17), and a lower bound subtracts
all five.  No sign cancellation is used.  The exact Pydantic regressions reject omission of any
single product group, a stale horizon, a reversed slab, or the wrong odd/even exponential endpoint.

## Exact evaluations

Applying (10)--(18) with the common horizon (2) gives the two strict point orientations (5), the
positive `T,G,M_P2` enclosure throughout their bracket, and (7) on the whole promoted negative
slab.  As a separate interval-dependency check, the wider rational slab

```text
[163/200000000000, 8151/10000000000000]
 =[8.15*10^(-10),8.151*10^(-10)]                               (19)
```

also has positive lower bounds for `T/s^2`, `G/s^2`, and `M_P2`, and an upper bound
`H_gamma/s^2<-10^59`.

The regression reconstructs the sixth-order center, support-uniform operator constants, residual,
horizon-dependent Hilbert radius, exact rational exponential enclosures, and every product-error
term.  Decimal displays are orientation only; every accepted sign is an exact `Fraction`
comparison.

## Truth boundary

This is a sign-reversal theorem for one fixed smooth finite-launch 2D3C Navier--Stokes orbit.  It
does not prove that the displayed zero is unique or the first zero, does not supply a centered P1
obstruction, does not establish a continuation criterion, and does not control arbitrary 3D data.
The negative `H_gamma` interval shows only that this particular sufficient `Gamma>1` window ends.
It does not imply singularity, and it does not solve the Clay problem.
