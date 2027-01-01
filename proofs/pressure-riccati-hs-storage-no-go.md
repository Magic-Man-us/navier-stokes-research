# Pressure--Riccati no-go for locally bounded Sobolev storage below H5/2

## Statement

Write, on the fixed torus, the dangerous-region candidate in either endpoint orientation as

```text
integral_0^T [Qcal_nu(u)-theta r_+(u)^2-C0 nu^2 lambda1^2] dt
  <= +/- [Z(u(T))-Z(u(0))].                                  (1)
```

Here `theta` is any fixed finite real number. Fix a real Sobolev order `0<=s<5/2`. Suppose that
one n-independent functional `Z` is uniformly bounded on one whole local `H^s` ball:

```text
M_Z,s(R_star)
  =sup{|Z(a)|: a smooth, mean zero, divergence free,
                 ||a||_Hs<=R_star}<infinity.                 (2)
```

Then, for every fixed `nu,lambda1>0`, finite `C0>=0`, and every pair `(R_star,Z)` satisfying
(2), neither orientation of (1) can hold for every smooth Navier--Stokes trajectory in the
dangerous region. The counterfamily has a shrinking physical time interval. This is an
endpoint-storage exclusion only; it is not a continuation theorem.

## 1. Exact two-scale periodic source

Let `v` be the authenticated ten-signed-mode pressure--Riccati source and set

```text
w(x)=v(x)-(1/6)v(3x).                                        (3)
```

The two Fourier supports are disjoint. With `V0=(2*pi)^3`, direct Gaussian-rational convolution
gives the per-volume integrals

```text
K(w)/V0 =37/3,       E(w)/V0=45/2,       P(w)/V0=195,
R(w)/V0 =7/2,        Qp(w)/V0=150377/546, Qnu(w)/V0=2.       (4)
```

With

```text
r=R/E,
H=Qp/E,
G=Qnu/E+(R/E)(P/E),                                          (5)
```

this becomes

```text
r(w)=7/45,
H(w)=150377/12285,
G(w)=194/135>0.                                              (6)
```

The exact replay also checks all twenty signed modes for Hermitian reality and transversality and
checks that the zero Fourier mode of

```text
q(w)=-partial_i(w_j) partial_j(w_i)                          (7)
```

vanishes. The original ten modes remain an authenticated connected rank-three subfield. No claim
that a different support graph on all twenty modes is connected is needed.

## 2. Freeze one compact Euclidean witness

Choose a periodic vector potential `A_per` with `curl A_per=w`. For Følner cutoffs `chi_L`, put

```text
W_L=curl(chi_L A_per).                                       (8)
```

The standard expanding-cube estimates used by the preceding localized dangerous-storage theorem
give a smooth compactly supported, mean-zero, divergence-free field and the density limits

```text
(K,E,P,R,Qnu)(W_L)/|Q_L|
  ->(K,E,P,R,Qnu)(w)/|T^3|.                                 (9)
```

All quantities in `r` and `G` are local finite-derivative integrals. Equations (6) and (9) therefore
allow one sufficiently large localization scale to be selected once and frozen, producing one
compact field `W` with

```text
r(W)>0,             G(W)>0.                                 (10)
```

This `W` is nonzero. A nonzero compactly supported Euclidean field cannot be translation-invariant
in any nonzero direction. Therefore, once one copy fits strictly inside each expanding torus, its
periodization is outside every rotated 2D or 2D3C class; the diffeomorphic pullback below preserves
that genuinely three-dimensional property.

The sign of `H(W)` is irrelevant. The pressure Hessian is a bounded degree-zero multiplier, so its
pairing is finite and uniformly bounded under the Sobolev bounds used below. Consequently this
argument does not require a favorable localized pressure sign or a numerical pressure-convergence
rate.

This step is analytic. The certificate records the hypotheses and conclusion of (8)--(10), but it
does not pretend to provide a finite value of `L` or explicit Fourier coefficients for `W`.

## 3. Uniform small-nonlinearity interval

Periodize the one fixed `W` on

```text
T_n^3=R^3/(2 pi n Z^3)                                      (11)
```

for all sufficiently large integers `n`. Fix

```text
max(0,s-1/2)<alpha<2,       eta_n=n^-alpha.                  (12)
```

On the expanding torus solve the rescaled equation

```text
partial_sigma V_n=Delta V_n+eta_n N_n(V_n),
V_n(0)=W^(n),                                                 (13)
```

where `N=-P[(V dot grad)V]`. Raw inhomogeneous `H5` energy estimates, Sobolev algebra and
embedding, and the degree-zero pressure-Hessian multiplier have constants independent of the
torus side length and uniform for `0<=eta<=1`. They give a common `H5` bound. Uniform `H3`
continuity preserves the strict initial signs of `r` and `G` in (10) and supplies a bound for
`H-theta*r^2`. Thus there are analytic constants

```text
c>0, rho>0, g>0, C<infinity, n_0<infinity                  (14)
```

such that, for `n>=n_0` and `0<=sigma<=c`,

```text
r(V_n(sigma))>=rho,
G(V_n(sigma))>=g,
|H(V_n(sigma))-theta r(V_n(sigma))^2|<=C.                   (15)
```

Only the finiteness of the already fixed `theta` is used in the last bound. Increasing `n_0` so
that `eta_n C<=g/2` gives

```text
G(V_n)+eta_n[H(V_n)-theta r(V_n)^2]>=g/2.                   (16)
```

The common interval and the constants in (14) are analytic-only existentials. They are not outputs
of the exact checker.

## 4. Exact pullback and the adverse integral

Define a true fixed-torus Navier--Stokes solution by

```text
b_n=nu eta_n n,
u_n(t,x)=b_n V_n(nu n^2 t,n(x-x_0)),
T_n=c/(nu n^2).                                              (17)
```

The map from the fixed torus to the expanding torus has `y=n(x-x_0)` and exact Jacobian
`dx=n^-3 dy`. The pressure--Riccati covariance is

```text
Qcal_nu(u_n)-theta r_+(u_n)^2
 =nu^2 eta_n n^4
    {G(V_n)+eta_n[H(V_n)-theta r(V_n)^2]}.                   (18)
```

Indeed `r(u_n)=nu eta_n n^2 r(V_n)>0`, so the positive part in (18) is exactly `r`. Integrating
(16)--(18) over (17) yields

```text
integral_0^Tn [Qcal_nu-theta r_+^2-C0 nu^2 lambda1^2] dt
 >=(c nu g/2)n^(2-alpha)-C0 c nu lambda1^2 n^-2.             (19)
```

Because `alpha<2`, the right side tends to positive infinity.

## 5. Both endpoints enter every fixed `H^s` ball

For `0<=s<5/2`, the uniform `H5` bound from Step 3 and the exact Jacobian give

```text
||u_n(t)||_Hs^2
 <=C_s b_n^2 n^(2s-3)
 =C_s nu^2 n^(2s-1-2alpha),       0<=t<=T_n.                (20)
```

The lower inequality in (12) is exactly

```text
2s-1-2alpha<0.                                               (21)
```

Hence both endpoint norms tend to zero, and for all sufficiently large `n` they lie in the ball
from (2). Therefore

```text
|Z(u_n(T_n))-Z(u_n(0))|<=2 M_Z,s(R_star).                    (22)
```

The right side of (22) is fixed, while (19) diverges. This contradicts (1) with either endpoint
orientation and proves the theorem.

## 6. Sharp boundary of this family

At `s=5/2`, endpoint shrinkage requires `alpha>2`, whereas adverse-integral divergence requires
`alpha<2`. At `alpha=2` both relevant powers are order one. Thus this family supplies no
`H^(5/2)` endpoint-storage no-go.

It also does not refute an n-dependent functional, one unbounded on every local `H^s` ball, a
history term, or a fixed positive physical horizon. It controls no Clay-eligible continuation norm.
The decisive sign `G>0` is local and viscosity-side; the argument identifies no pressure-Poisson
property absent from Tao's averaged equation. It therefore does not pass the Tao filter, and this
result does not solve a Clay case.

## Machine-evidence boundary

The certificate machine-replays (3)--(7), the exact `n^-3` Jacobian, the algebra in (18), and the
rational exponents in (20)--(21). For rational `s` and `alpha`, it chooses a perfect-power
subsequence `n=m^q`, making every sampled power an exact `Fraction`. The extension to arbitrary
real `s`, arbitrary real finite `theta`, the compactification, and the common uniform interval
remain analytic mathematics in this proof.
