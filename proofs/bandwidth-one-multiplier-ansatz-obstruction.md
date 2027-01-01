# A bandwidth-one multiplier-Ansatz obstruction

## Scope

This note rules out one proposed algebraic certificate for full stationarity of a
bandwidth-one Fourier shape. It proves only that the degree-six ideal-membership
certificate fails. It does not prove that a bandwidth-one stationary shape exists
or does not exist and does not rule out higher-degree or real-radical certificates.
It does not solve the Clay Millennium problem.

## Exact polynomial convention

Complexify the real Hermitian coefficient space. For every signed mode `k` in
the bandwidth-one cube and polarization `sigma in {0,1}`, let `z_(k,sigma)` be
the coefficient of an integer vector `b_(k,sigma)` perpendicular to `k`. Choose
the same two vectors at `k` and `-k`. All coefficients below are then rational.

After removing the common factor `i`, the trilinear stretching coefficient is

```text
T(a,b,c)
  = |k_a|^2 b_a . [b_b cross (k_c cross b_c)]
```

when `k_a+k_b+k_c=0`, and is zero otherwise. Let `S_tilde` be the resulting cubic
on the bandwidth-two coefficient space and let `S(z)` be its restriction to
bandwidth one. For a signed mode `r` in the bandwidth-two cube outside the
bandwidth-one cube, define

```text
q_(r,sigma)(z) = partial S_tilde / partial z_(r,sigma) at outer coefficients zero.
```

Each `q_(r,sigma)` is quadratic in the 52 complexified bandwidth-one variables
and has translation character `-r`.

The proposed certificate is

```text
S(z)^2 = sum_(r,sigma) R_(r,sigma)(z) q_(r,sigma)(z),        (1)
```

where every `R_(r,sigma)` is a quartic polynomial of character `r`. Both sides
of (1) are homogeneous of degree six and translation invariant.

## An unsupported monomial

Use the integer transverse-basis rule replayed in the focused test and abbreviate

```text
x = z_((0,0,1),0),
y = z_((0,1,-1),1),
w = z_((0,-1,0),1).
```

Exact evaluation of `T` gives

```text
[x y w] S = -2.
```

No other cubic divisor of `x^2 y^2 w^2` occurs together with its complementary
cubic divisor in `S`. Therefore

```text
[x^2 y^2 w^2] S^2 = (-2)^2 = 4.                            (2)
```

For a term on the right of (1) to contribute to this monomial, its quadratic
factor must be one of

```text
x^2, y^2, w^2, xy, xw, yw.
```

The mixed pairs have bandwidth-one complementary characters, so they occur in
no outer derivative. The three square pairs point to the double modes
`-(0,0,2)`, `-(0,2,-2)`, and `-(0,-2,0)`; their trilinear coefficients vanish
for both transverse polarizations. Hence every character-compatible quartic
monomial times every outer quadratic has coefficient zero at `x^2 y^2 w^2`.
Together with (2), this contradicts (1).

The test in
[test_bandwidth_one_multiplier_ansatz_obstruction.py](../tests/test_bandwidth_one_multiplier_ansatz_obstruction.py)
regenerates `S` and every outer `q_(r,sigma)` with integer arithmetic, verifies
that the target coefficient is exactly `4` as `Fraction(4)`, and exhausts the
compatible quartic monomials without constructing the full multiplier matrix.
