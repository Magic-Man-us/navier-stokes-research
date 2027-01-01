# Temporal Bernstein and an exact initial-jet obstruction

## Exact scope

This note tests a routine route to the proposed parabolic reverse-Holder estimate P1. A scalar
`H^1`-in-time inequality shows that an `L^2` temporal Bernstein estimate at rate `q^2` would imply
P1. An exact family of smooth finite Fourier initial data then shows that the stronger pointwise
logarithmic version of that Bernstein estimate cannot be uniform in Galerkin resolution, even at
one fixed eligible cutoff with uniformly controlled `D`, positive stretching efficiency, and a
positive low kinetic gap.

The family consists of actual smooth Navier--Stokes initial data and every derivative below is the
initial derivative of its unique local smooth trajectory. The conclusion is only an **initial
jet** obstruction. It does not supply a time interval on which the large derivative persists, so
it **does not disprove P1** or the integrated temporal Bernstein estimate. No Leray weak chain
rule, continuation theorem, or regularity theorem is asserted. This packet does not solve
Navier--Stokes regularity.

We use the repository convention

```text
u_t=N(u)-nu Lambda u,                 N(u)=-P_Leray((u dot grad)u),
theta=nu(t-t_0),
u=cv,                                ||Lambda^(1/2)v||_2=1.
```

## Why temporal Bernstein would imply P1

Let `I=[theta_*-h,theta_*+h]` and let `J` be a scalar `H^1(I)` function. For every `s in I`, the
fundamental theorem of calculus, `(a+b)^2<=2a^2+2b^2`, and Cauchy--Schwarz give

```text
|J(theta_*)|^2
 <=2|J(s)|^2+2h integral_I |J_theta|^2.
```

Averaging in `s` over the interval of length `2h` yields

```text
boxed:
|J(theta_*)|^2
 <=h^(-1) integral_I |J|^2
   +2h integral_I |J_theta|^2.                              (1)
```

Put `h=c_0 q^(-2)`. If a cutoff-uniform temporal Bernstein estimate

```text
integral_I |J_theta|^2
 <=Lambda_0^2 q^4 integral_I |J|^2                         (2)
```

were available, (1) would imply

```text
|J(theta_*)|^2
 <=q^2[c_0^(-1)+2c_0 Lambda_0^2] integral_I |J|^2.         (3)
```

This is exactly the P1 reverse-Holder shape. The pointwise inequality

```text
|J_theta|<=Lambda_0 q^2 |J|                               (4)
```

would be a sufficient, stronger route to (2). The exact construction below rules out a
resolution-uniform (4), not (2).

## The B13 base and an isolated rational plane wave

Let `w_0` be the positive-stretching four-representative B13 field. Its nonzero positive Fourier
coefficients are

```text
w_hat(0,0,2) =(4,-2,0),
w_hat(1,0,0) =(0,0,-1),
w_hat(0,1,0) =(1,0,0),
w_hat(-1,-1,0)=(0,0,-i),                                  (5)
```

with Hermitian coefficients at the negative modes. Direct Gaussian-rational convolution gives

```text
||Lambda^(1/2)w_0||_2^2=168,
||Lambda w_0||_2^2=652,
||Lambda^(3/2)w_0||_2^2=2580,
(Lambda w_0,N(w_0))_2=2,
(Lambda w_0,Lambda N(w_0))_2=6,
||w_0||_2^2=46.                                            (6)
```

For an integer `n>=5`, define a Hermitian single-mode field `e_n` by

```text
(e_n)_hat(n,0,0)=(0,8+4i,2),
(e_n)_hat(-n,0,0)=conjugate((e_n)_hat(n,0,0)).              (7)
```

It is divergence-free,

```text
||e_n||_2^2=168,                   N(e_n)=0.                (8)
```

The four real coefficient components in (7) avoid an irrational `1/sqrt(2)` normalization while
making the plane wave have the same raw norm as the base.

Set

```text
a_n=(n^2-1)/(n^2+1),               b_n=2/(n^2+1),
w_n=a_n w_0+b_n e_n,               v_n=w_n/sqrt(168).       (9)
```

The Pythagorean identity

```text
a_n^2+n^2 b_n^2=1                                  (10)
```

proves exactly that `||Lambda^(1/2)v_n||_2=1`. No floating square root enters any tested scalar:
all calculations are performed on `w_n` and divided by the appropriate power of 168.

For `n>=5`, no sum of two base modes reaches `+-(n,0,0)`, no high/base sideband lies in the ball
`|k|<=3`, and the high pair cannot produce a nonzero low mode. Consequently

```text
N(w_n)_hat(+-(n,0,0))=0,
P_3 w_n=a_n w_0,
P_3 N(w_n)=a_n^2 N(w_0).                                  (11)
```

The last equality uses that the complete B13 nonlinear support lies in `|k|^2<=6<9`.

## Uniform state geometry

Write

```text
D_n=||Lambda v_n||_2^2,
H_n=||Lambda^(3/2)v_n||_2^2,
S_n=(Lambda v_n,N(v_n))_2.
```

Equations (6)--(11) give

```text
D_n=(163/42)a_n^2+n^4b_n^2,
H_n=(215/14)a_n^2+n^6b_n^2,
S_n=2a_n^3/168^(3/2).                                     (12)
```

In particular,

```text
0<D_n<163/42+4=331/42<9,
n^4b_n^2 ->4,
S_n>0.                                                     (13)
```

Thus the one fixed cutoff `q=3` remains above `sqrt(D_n)` for the whole family:

```text
D_n<9=q^2.                                                 (14)
```

Moreover `a_n>=12/13`. With `sigma_n=S_n/D_n^(3/4)`, one has the explicit scale-invariant floor

```text
sigma_n^4
 >[2(12/13)^3]^4/[9^3 168^6]>0.                           (15)
```

For the sharp fixed cutoff, define

```text
K_3=(1/2)||P_3v_n||_2^2,
Phi_3=(P_3v_n,P_3N(v_n))_2,
delta_3=2K_3-Phi_3/S_n.
```

Euler energy cancellation and (11) give

```text
Phi_3=0,
delta_3=(23/84)a_n^2>=(23/84)(12/13)^2>0.                  (16)
```

The fixed cutoff therefore has a uniform nondegenerate kinetic gap as well as a uniform
stretching-efficiency floor.

## Exact normalized shape jet

Choose the common physical amplitude

```text
c_n=nu sqrt(168),                  u_n(t_0)=nu w_n.         (17)
```

For a unit-enstrophy shape, direct differentiation of `u=cv` gives

```text
v_theta=-Lambda v+Dv+(c/nu)[N(v)-Sv].                      (18)
```

Multiplying (18) by `sqrt(168)` makes the complete initial jet rational:

```text
U_n:=sqrt(168)(v_n)_theta
 =-Lambda w_n+D_nw_n+N(w_n)
  -[(Lambda w_n,N(w_n))_2/168]w_n.                         (19)
```

At the state (9),

```text
(Lambda w_n,N(w_n))_2=2a_n^3,
(Lambda w_n,Lambda N(w_n))_2=6a_n^3.                       (20)
```

Therefore the material derivative of `D` is the exact rational expression

```text
(D_n)_theta
 =-2H_n+2D_n^2
  +(2/168)[6a_n^3-2a_n^3D_n].                              (21)
```

Equations (9), (12), and (21) immediately yield

```text
D_n ->331/42,
(D_n)_theta/n^2 ->-8.                                     (22)
```

The divergence in (22) already rules out controlling the normalized shape jet from bounded `D`,
positive `S`, and one eligible fixed cutoff alone.

## The actual centered signal

The stronger statement concerns the same centered signal proposed in B30. Put

```text
Gamma_3=D_n delta_3,
R_3=(z/3)Gamma_3,
J_3=D_n^(1/4)R_3.                                         (23)
```

On the positive chart, the intrinsic B33 quotient is

```text
Qsignal=D_n^(1/4)z/3=c_n sigma_n/nu,
```

so `J_3=Qsignal Gamma_3>0`. Logarithmic differentiation, without differentiating the fixed
projector, gives the exact decomposition

```text
(log J_3)_theta
 =(log c_n)_theta
  +(S_n)_theta/S_n
  +(1/4)(D_n)_theta/D_n
  +(delta_3)_theta/delta_3.                                (24)
```

The first, second, and fourth terms in (24) are uniformly bounded in `n`:

- `(log c_n)_theta=2a_n^3/168-D_n` is bounded by (12)--(13).
- For `(S_n)_theta`, use (19). The base part of `U_n` is bounded; its high coefficient is
  `O(n^2b_n)=O(1)`; and its finitely many one-high sidebands are `O(nb_n)=O(n^(-1))`. A nonzero
  cubic stretching derivative containing a sideband also contains one high coefficient
  `O(b_n)=O(n^(-2))`, while its Fourier symbol has degree at most three. The product is `O(1)`.
  A high, opposite-high, and nonzero base mode cannot sum to zero, so there is no omitted
  two-high term. Since `2a_n^3` is bounded away from zero, `(S_n)_theta/S_n=O(1)`.
- The low kinetic derivative uses only the bounded low part of `U_n`. In the derivative of
  `Phi_3`, every high contribution returning to the fixed low ball pairs one `O(n^(-2))` high
  coefficient with an `O(n^(-1))` sideband and one derivative. It is bounded. Equation (16) is
  bounded away from zero, so `(delta_3)_theta/delta_3=O(1)`.

These are finite support estimates, not an appeal to an unresolved Sobolev bound. The exact test
reconstructs every field in (19), the linearized nonlinearity in the last bullet, and all four
terms in (24) using `Fraction` Gaussian arithmetic. Combining (22) and (24) gives

```text
boxed:
(log J_3)_theta/n^2 ->(1/4)(-8)/(331/42)=-84/331.           (25)
```

For orientation, not as the proof of the limit, the exact `n=50` regression is

```text
(log J_3)_theta
=-128127200874614224604291146450987
  /536037559449160954408479785928.                         (26)
```

Thus for every proposed universal constant `Lambda_0`, sufficiently large `n` violates

```text
|(log J_3)_theta|<=Lambda_0 q^2,
```

and hence violates the pointwise temporal Bernstein route (4), at the same fixed `q=3`.

## Truth boundary

- The normalization, support separation, formulas (12), (16), (19), (21), and the limit (25) are
  exact. They are replayed from literal Fourier coefficients, not copied from floating output.
- Every `w_n` launches an actual smooth local Navier--Stokes solution. The result concerns only
  its derivative at `t_0`; the lifespan may depend on `n`.
- A large initial logarithmic derivative does not force a parabolic-width spike. It refutes the
  routine resolution-uniform pointwise estimate (4), but it does not refute the integrated estimate
  (2) and does not disprove P1.
- The state bounds are smooth/Galerkin statements. No weak enstrophy or centered-signal chain rule
  is claimed.
- The packet supplies neither the missing cutoff-uniform parabolic Morrey estimate nor a
  continuation theorem, and it does not solve Navier--Stokes regularity.
