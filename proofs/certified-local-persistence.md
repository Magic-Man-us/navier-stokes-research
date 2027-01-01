# Certified local persistence for the heterochiral datum

## Theorem

Let the periodic cube have side length `2pi`, let `nu=1/100`, and take the exact positive-ray
optimum of the heterochiral triad in this repository. The corresponding continuum solution is
globally smooth and, on the closed interval `0 <= t <= 1e-6`, satisfies

```text
E(t) > 0,    Q(t) > 10,    A(t) > 0,    A_dot(t) > 0,
Q = E E'' - 2(E')^2,       A = 2pi nu E' / E^2.
```

The global smoothness statement is only about this 2D3C datum. It does not prove generic
three-dimensional regularity, blowup, or any global assertion for arbitrary three-dimensional
data.

## Fourier normalization

The repository convention is `u_hat = fftn(u) / N^3`, hence

```text
u(x) = sum_k u_hat(k) exp(i k.x),             V = (2pi)^3.
```

The orthonormal Fourier coefficient used below is `u_k = V^(1/2) u_hat(k)`. Parseval then gives

```text
||u||_n^2 = sum_(k != 0) |k|^(2n) |u_k|^2.
```

Thus the proof and NumPy code use the same continuum field; only the coefficient normalization
differs. An integer subscript denotes this homogeneous Sobolev norm; the physical `L2` norm is
written explicitly. NumPy is an oracle for comparison and is not part of the certificate.

## 2D3C invariant reduction

All six nonzero initial modes are

```text
+/-(1,0,0),  +/-(0,1,0),  +/-(1,1,0),
```

so every mode has `k_z = 0`. Translation invariance and uniqueness preserve independence of `z`.
Writing `u=(v_1,v_2,theta)` and `grad_2=(partial_x,partial_y)`, the equations reduce to

```text
partial_t v + (v.grad_2)v + grad_2 p = nu Delta_2 v,
div_2 v = 0,
partial_t theta + (v.grad_2)theta = nu Delta_2 theta.
```

The horizontal field is the globally smooth two-dimensional Navier--Stokes solution. With that
smooth velocity fixed, the third component obeys the linear passive-scalar equation and is also
globally smooth. This constructs the specific global smooth three-dimensional solution used by
the local estimate.

## Exact initial bounds

Set

```text
s = (sqrt(17)-1)/8,  V = (2pi)^3,  Z = 1/sqrt(V(2+s)).
```

In the repository Fourier convention, define the unit-energy shape `phi` by the three
representative coefficients

```text
phi_hat(1,0,0)   = Z (0, 1, i)/sqrt(2),
phi_hat(0,1,0)   = Z (1, 0, i)/sqrt(2),
phi_hat(-1,-1,0) = Z (i sqrt(s)/2, -i sqrt(s)/2, sqrt(s)/sqrt(2)).
```

The coefficients at the negative modes are their complex conjugates, and every other coefficient
is zero. Direct Parseval substitution gives `K(phi)=(V/2) sum_k |phi_hat(k)|^2=1`. The positive-ray
optimum and the certified initial datum are

```text
a_star = 8 nu (1+2s) sqrt(V(2+s)) / sqrt(2s),
u_0 = a_star phi,
a_star Z = 8 nu (1+2s) / sqrt(2s).
```

The replay brackets `s` by `3903/10000 < s < 3904/10000`; squaring `8s+1` proves the bracket.
It brackets pi with the alternating series in Machin's identity

```text
pi = 16 atan(1/5) - 4 atan(1/239),
```

using six and three terms, respectively. Every endpoint and subsequent operation is a
`fractions.Fraction`.

Using `a_star Z` in the six conjugate coefficients and summing their weighted squares gives

```text
U_n^2 := ||u_0||_n^2
       = 64 nu^2 V (1+2s)^2 (2+2^n s) / s.
```

The same direct modal substitution into the nonlinear and viscous Fourier operators gives

```text
Q(0) = 4096 V^2 nu^6 (1+2s)^4 (217+339s) / s^3,
A(0) = s / [32 (2pi)^2 (1+2s)(1+s)^2].
```

Substitution of the rational endpoints proves

```text
U1 < 6,   U3 < 9,   U4 < 11,   U5 < 14,   and U1 > 5.
```

For completeness, the homogeneous embeddings are also enclosed rather than assumed. For the
orthonormal coefficients,

```text
||f||_infinity <= C2 ||f||_2,        ||grad f||_infinity <= C2 ||f||_3,
C2^2 = V^-1 sum_(k != 0) |k|^-4.
```

The cube shell `||k||_infinity=n` contains `24n^2+2` points and `|k|>=n`. Exact enumeration
through shell four and integral tails give

```text
sum |k|^-4 <= finite_sum + 24/4 + 2/(3*4^3),
sum |k|^-6 <= finite_sum + 8/4^3 + 2/(5*4^5).
```

The replay obtains `C2 < 335/1000 < 1`; the analogous H3 constant is also below one. Therefore
the deliberately weaker homogeneous embeddings used below are

```text
||f||_infinity <= ||f||_2,           ||grad f||_infinity <= ||f||_3,
||omega||_infinity <= ||omega||_2 <= ||u||_3.
```

## H3 control

Let `H^n_{Sigma 0}` be the real, zero-mean, divergence-free vector fields on the periodic cube,
completed in the homogeneous norm `||.||_n`, and let `L` be the Leray projection. In the notation
of [Morosi--Pizzocchero, Proposition 4.5 and Eqs. (4.24)--(4.27)](https://arxiv.org/abs/1104.3832),

```text
P(v,w) = -L(v.grad w),
u_t = nu Delta u + P(u,u).
```

Take `u_a(t)=u_0`, which lies in
`C([0,T_a),H^5_{Sigma 0}) intersect C^1([0,T_a),H^3_{Sigma 0})`. Its residual is

```text
e(u_a) = d u_a/dt - nu Delta u_a - P(u_a,u_a).
```

The datum estimator is `delta_3=||u_a(0)-u_0||_3=0`, and the growth estimators are the constants
`D_3=U3` and `D_4=U4`. For this constant approximate solution the residual is `-F(u_0)`, where

```text
F_hat(k) = -nu |k|^2 u_hat_0(k)
           + Pi_k sum_(p+q=k) u_hat_0(p) cross (i q cross u_hat_0(q)).
```

This is evaluated directly for all 36 ordered pairs of the six supported modes. The Leray
projection `Pi_k=I-k k^T/|k|^2` has rational coefficients. The replay brackets `sqrt(s)` and
`sqrt(2)` by rational bisection, performs every complex convolution and projection operation with
outward `Fraction` intervals, and applies

```text
||F(u_0)||_3^2 = V sum_k |k|^6 |F_hat(k)|^2.
```

The datum-specific enclosure is

```text
||F(u_0)||_3^2 < 18337/1000 < (43/10)^2,
||F(u_0)||_3 < 43/10 =: epsilon_3.
```

No amplitude samples or NumPy values enter this residual bound. The published
orthonormal-Fourier estimates provide the rigorous rounded-up constants

```text
K3 = K_3^+ = 323/1000,        G3 = G_3^+ = 219/500.
```

The `K3` bound is proved in
[Morosi--Pizzocchero, Example 3.9, Eq. (3.23), and Appendix C, Eq. (C.16)](https://arxiv.org/abs/1007.4412).
The `G3` bound is proved in
[Morosi--Pizzocchero, Example 3.8, Eq. (3.21), and Appendix C, Eq. (C.8)](https://arxiv.org/abs/1009.2051).
Both papers use the same orthonormal Fourier convention as this proof. The exact constants and
initial bounds give

```text
lambda < -nu + G3 U3 + K3 U4
       < -1/100 + (219/500)9 + (323/1000)11
       = 1497/200 < 8.
```

Proposition 4.5 asks for `R(0)>=delta_3` and the control inequality for the upper Dini derivative

```text
d^+R/dt >= epsilon_3 + (-nu + G3 D_3 + K3 D_4)R + G3 R^2.
```

For `Rbar(t)=6t`, the replay checks this inequality strictly on the slightly larger open interval
`0 <= t < 1/900000`, where `Rbar<1/150000`:

```text
43/10 + 8/150000 + (219/500)(1/150000)^2 < 6 = Rbar'.
```

The endpoint conclusion of Proposition 4.5 extends the exact solution at least through the
control interval and gives `||u(t)-u_a(t)||_3<=Rbar(t)`. Restricting this open-interval conclusion
to the requested closed interval is legitimate because `1e-6 < 1/900000`. Hence

```text
||u(t)-u_0||_3 <= 6e-6,
||u(t)||_3 < 9 + 6e-6 < 10.
```

## Lipschitz control of Q

Let `omega=curl u`, and write

```text
F = u_t = nu Delta u - (u.grad)u - grad p,
H = omega_t = nu Delta omega - (u.grad)omega + (omega.grad)u.
```

Both `F=u_t` and `F(u)-F(v)` are zero mean and divergence free. Their curls are respectively
`H(u)` and `H(u)-H(v)`, so the periodic Fourier identity gives

```text
||grad F||_L2 = ||curl F||_L2 = ||H||_L2,
||grad(F(u)-F(v))||_L2 = ||H(u)-H(v)||_L2.
```

Write `C=335/1000`. The lattice-sum proof above establishes `C2<C` in the same orthonormal
homogeneous norms used here. The vorticity equation and the homogeneous embeddings therefore
yield `||grad F||_L2<=H_M` and `||grad(F(u)-F(v))||_L2<=L_H delta`, where
`H_M=nu M+2C M^2` and `L_H=nu+4C M`.

The vorticity identities, with repeated indices summed, are

```text
E = (1/2)||omega||_L2^2,
E' = integral omega_i omega_j partial_j u_i - nu ||grad omega||_L2^2,
E'' = integral [
        (H_i omega_j + omega_i H_j) partial_j u_i
        + omega_i omega_j partial_j F_i
      ]
      + 2nu integral Delta omega dot H.
```

This full expansion is needed: `K3` alone does not give Lipschitz continuity of `Q`. The two
terms containing one `H` contribute at most `2C H_M M^2`; the `grad F` term contributes at most
`C H_M M^2`; and the viscous term contributes at most `2nu M H_M`. Apply the homogeneous
embeddings to differences term by term on `||u||_3,||v||_3 <= M`, with
`delta=||u-v||_3`. Product differences give

```text
H_M = nu M + 2C M^2,               L_H = nu + 4C M,
B_E = M^2/2,                       L_E = M,
B_Ep = C M^3 + nu M^2,             L_Ep = 3C M^2 + 2nu M,
B_Epp = H_M(3C M^2 + 2nu M),
L_Epp = 3C L_H M^2 + 6C M H_M + 2nu H_M + 2nu M L_H.
```

Consequently,

```text
|Q(u)-Q(v)|
 <= [L_E B_Epp + B_E L_Epp + 4 B_Ep L_Ep] delta.
```

At `M=10` and `nu=1/100`, exact arithmetic proves

```text
H_M<=671/10, L_H=1341/100, B_E=50,
B_Ep=336, L_Ep=1007/10,
B_Epp=675697/100, L_Epp=2700439/1000,
Lip(Q) < 6758649/20 < 338000.
```

Direct algebra at the optimum reduces the initial numerator to

```text
Q(0) = 4096 V^2 nu^6 (1+2s)^4 (217+339s) / s^3.
```

The rational pi and `s` brackets prove `Q(0)>14`. The H3 control now gives, throughout the
requested interval,

```text
Q(t) > 14 - (6758649/20)(6e-6)
     = 119724053/10000000 > 10.
```

## Positivity of A and A_dot

For divergence-free fields, `||omega||_L2=||u||_1`. Since `U1>5` and the H3 error is at most
`6e-6`,

```text
E(t) > (1/2)(5-6e-6)^2 > 0.
```

The exact optimum formula

```text
A(0) = s / [32 (2pi)^2 (1+2s)(1+s)^2]
```

is positive. Finally,

```text
A_dot(t) = 2pi nu Q(t) / E(t)^3 > 0.
```

Thus `A` is strictly increasing from a positive initial value, proving `A(t) > 0` and
`A_dot(t) > 0` on the full closed interval.

Replay the arithmetic with:

```sh
python3 -m pytest tests/test_certified_local_persistence.py -q
```
