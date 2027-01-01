# B169 forced stationary-shape regularity

## Result and boundary

This note proves one analytic implication needed by the B168 fixed-slice plan. On
the side-`2pi` torus, a constrained `H2` shape whose `log Theta` derivative is a
finite unit-mode coordinate forcing lies in `H3`. The proof also supplies an
explicit `H3` bound and a multiplier bound using only `H2` data.

This closes only the forced regularity bootstrap. It does not construct or
certify a constrained root, eliminate its multiplier, certify a full stationary
point or local maximum, establish a sharp constant, prove a Navier--Stokes
trajectory theorem or regularity theorem, or solve the Clay problem.
In particular, it proves no stationary point.

## Spaces and Fourier convention

Let

```text
T3 = (R/(2pi Z))^3,       Lambda=-Delta.
```

All fields are real, mean-zero, and divergence-free. Thus their Fourier
coefficients satisfy

```text
w_hat(-k)=conjugate(w_hat(k)),       k dot w_hat(k)=0,       w_hat(0)=0.
```

Let `V=(2pi)^3`. The Hilbert spaces used here are

```text
E = dot H1,     (f,g)_E=<curl f,curl g>_L2,
X = dot H2,     (f,g)_X=(f,Lambda g)_E.
```

For divergence-free fields,

```text
||w||_E^2 = V sum_(k!=0) |k|^2 |w_hat(k)|^2,
||w||_X^2 = V sum_(k!=0) |k|^4 |w_hat(k)|^2.
```

The smallest nonzero wave number is one, so `X` embeds continuously and
densely into `E`, with `||h||_E<=||h||_X`. Smooth mean-zero
divergence-free trigonometric polynomials, denoted `T`, are dense in both
spaces.

The functional is

```text
e(w) = (1/2)||w||_E^2,
S(w) = (w,N(w))_E,
D(w) = (w,Lambda w)_E = ||w||_X^2,

log Theta(w) = constant + 4 log|S(w)| - 3 log e(w) - 3 log D(w).
```

The assumption `S!=0` is enough; no positivity choice is needed because the
derivative of `log|S|` is `DS/S`.

## Stretching derivative as an `E*` functional

Write

```text
omega=curl w,       eta=curl h.
```

The physical vortex-stretching form and its variation are

```text
S(w) = integral omega_i omega_j partial_j w_i dx,

DS(w)[h] = integral [
    eta_i omega_j partial_j w_i
  + omega_i eta_j partial_j w_i
  + omega_i omega_j partial_j h_i
] dx.                                                        (1)
```

For periodic divergence-free `h`, integration by parts or the Fourier identity
gives

```text
||eta||_L2=||grad h||_L2=||h||_E.
```

The first two terms of (1) use the `L2-L4-L4` Holder pairing and the third uses
`L4-L4-L2`. Therefore

```text
|DS(w)[h]| <= C_S(w)||h||_E,                                 (2)

C_S(w)
 = 2||curl w||_L4 ||grad w||_L4 + ||curl w||_L4^2.           (3)
```

The coefficient two in (3) is the sum of the first two distinct terms in (1);
the final coefficient is one. If `w in H2`, then `curl w,grad w in H1`, and
the three-dimensional embedding `H1 -> L4` makes `C_S(w)` finite. No `H3`
regularity has entered.

The other first variations are

```text
De(w)[h] = (w,h)_E,
DD(w)[h] = 2(h,Lambda w)_E = 2(h,w)_X.                       (4)
```

Consequently, initially as a functional on `X`,

```text
D log Theta(w)[h]
 = 4 DS(w)[h]/S
   - 3(w,h)_E/e
   - 6(h,Lambda w)_E/D.                                     (5)
```

The factor `-6` is the product of the logarithmic factor `-3` and the quadratic
variation factor `2` in (4).

## Forced bootstrap theorem

**Theorem.** Suppose

```text
w in X,
e(w)>0,       D(w)>0,       S(w)!=0,
D log Theta(w)=ell in X*,
ell extends to an element of E*.
```

Then `w in dot H3`, hence `w in H3`, and

```text
||Lambda w||_E
 <= (D/6)[
      4 C_S(w)/|S|
    + 3 sqrt(2e)/e
    + ||ell||_E*
 ].                                                          (6)
```

**Proof.** Equality in `X*` means that (5) equals `ell[h]` for every `h in X`,
and in particular for every `h in T`. Isolating the only term not known a
priori to be `E`-continuous gives

```text
(6/D)(h,Lambda w)_E
 = 4 DS(w)[h]/S - 3(w,h)_E/e - ell[h].                       (7)
```

Equations (2), (7), Cauchy--Schwarz in `E`, and the assumed `E*` extension of
`ell` imply

```text
|(h,Lambda w)_E|
 <= (D/6)[
      4 C_S(w)/|S|
    + 3||w||_E/e
    + ||ell||_E*
 ] ||h||_E.                                                  (8)
```

Because `||w||_E=sqrt(2e)`, (8) has the coefficient shown in (6). This proves
that the functional

```text
h -> (h,Lambda w)_E,       h in T,
```

extends uniquely and continuously to `E`. Riesz representation in the closed
real mean-zero divergence-free subspace of `dot H1` produces a unique `q in E`
such that

```text
(h,q)_E=(h,Lambda w)_E       for every h in T.               (9)
```

For each nonzero `k`, choose the real and imaginary Hermitian trigonometric
tests in each of the two transverse directions in `k perpendicular`. Equation
(9) then gives, coefficient by coefficient,

```text
q_hat(k)=|k|^2 w_hat(k).                                     (10)
```

Since `q in E`, (10) yields

```text
||q||_E^2
 = V sum_(k!=0) |k|^2 |q_hat(k)|^2
 = V sum_(k!=0) |k|^6 |w_hat(k)|^2
 = ||Lambda w||_E^2 < infinity.                              (11)
```

Thus `w in dot H3`; (8) and Riesz give (6). Finally, for `|k|>=1`,

```text
(1+|k|^2)^3 <= 8|k|^6,
```

so the mean-zero homogeneous conclusion implies the inhomogeneous estimate

```text
||w||_H3 <= 2 sqrt(2) ||Lambda w||_E.
```

This completes the proof.

## Exact fixed-coordinate dual norms

For one representative nonzero mode `k`, let `phi_(k,j)` be a raw real
Hermitian transverse coordinate direction with parameter `p_(k,j)=1`. The
repository normalization places unit transverse coefficients divided by
`sqrt(V)` at `k` and `-k`. Hence

```text
||phi_(k,j)||_E^2 = 2|k|^2,
||phi_(k,j)||_X^2 = 2|k|^4.                                 (12)
```

The fixed-slice coordinate covector is

```text
x_(k,j)(h)=sqrt(2)|k|^2 p_(k,j)(h).                          (13)
```

Its `X`-Riesz vector is `phi_(k,j)/(sqrt(2)|k|^2)`, so

```text
||x_(k,j)||_X*^2=1.                                         (14)
```

Its `E`-Riesz vector is `phi_(k,j)/sqrt(2)`, so

```text
||x_(k,j)||_E*^2=|k|^2.                                     (15)
```

Equation (15) is the essential weight: an `X*`-normalized non-unit coordinate
is not `E*`-normalized. For example, rho12 coordinate index `1836`, with
`k=(1,1,0)` and component `0`, has

```text
||x_(1,1,0,j)||_X*^2=1,       ||x_(1,1,0,j)||_E*^2=2.
```

The four B168 rows are

```text
index 0:     ((0,0,1), component 0),
index 90:    ((0,1,0), component 2),
index 1745:  ((1,0,0), component 1),
index 1744:  ((1,0,0), component 0).
```

Distinct Fourier modes are orthogonal. The real and imaginary Hermitian
coordinates at the same mode are also orthogonal under the real Hilbert inner
product. Since every selected mode has `|k|=1`, for `lambda in R4`,

```text
||B'lambda||_X*^2=sum_i lambda_i^2,
||B'lambda||_E*^2=sum_i lambda_i^2.                           (16)
```

Thus the forcing required by the theorem is automatically in `E*` and

```text
||B'lambda||_E*=|lambda|_2.                                  (17)
```

## Noncircular multiplier bound

Suppose the constrained equation is

```text
D log Theta(w)=B'lambda in X*.                               (18)
```

By the `X*` orthonormality in (16),

```text
|lambda|_2=||D log Theta(w)||_X*.                             (19)
```

The side-`2pi` Poincare inequality and (2) give

```text
||DS(w)||_X* <= C_S(w),
||De(w)||_X* <= ||w||_E = sqrt(2e).
```

Equation (4) gives the exact third norm

```text
||DD(w)||_X*=2||w||_X=2sqrt(D).
```

Applying the triangle inequality to (5) therefore proves

```text
|lambda|_2
 <= 4 C_S(w)/|S| + 3 sqrt(2e)/e + 6/sqrt(D).                 (20)
```

Every quantity on the right of (20) is defined for `w in H2`. No translation
tangent, Ward identity, or `H3` premise was used. Combining (6), (17), and (20)
gives the fully `H2`-level estimate

```text
||Lambda w||_E
 <= (D/6)[
      8 C_S(w)/|S|
    + 6 sqrt(2e)/e
    + 6/sqrt(D)
 ].                                                          (21)
```

Only after (21) proves `w in H3` is `partial_j w in H2`, making translation
tangents admissible in the constrained `H2` equation. A subsequent Ward-matrix
argument may then try to prove `lambda=0`; that separate directed step is not
part of this theorem.

## Concordance and machine-checkable packet

The repository implementation uses side length `2pi`, physical wave numbers
`2pi k/L`, the strict mean-zero divergence-free projection, and the physical
`L2` inner product in
[`spectral.py`](../src/ns_persistence/spectral.py). Its invariant calculation
uses `e=(1/2)||curl w||_2^2`, the curl stretching pairing, `D`, and
`4 log|S|-3 log e-3 log D` in
[`tangential_stationarity.py`](../src/ns_persistence/experiments/tangential_stationarity.py).
The direct `E`-gradient independently records the factors `4,-3,-6` in
[`b164_radial_newton_preflight.py.txt`](../research/runs/b166-radial-newton/b164_radial_newton_preflight.py.txt).

Exact rational factors, Hermitian norm squares, fixed rows, the non-unit
countercheck, and the truth boundary are frozen in
[`b169-forced-regularity-certificate.json`](../research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json).
The certificate contains no floating numerical evidence.
