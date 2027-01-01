# Certified local persistence for a genuinely rank-three datum

## Theorem

On the periodic cube of side length `2pi`, with `nu=1/100`, the explicit datum below has a unique
strong continuum Navier--Stokes solution on `0 <= t <= 1e-6`. Throughout that interval,

```text
E(t) > 0,    Q(t) > 10,    A(t) > 0,    A_dot(t) > 0,
Q = E E'' - 2(E')^2,       A = 2pi nu E' / E^2.
```

This is a datum-specific local theorem. It does not prove global regularity, does not prove
blowup, and does not solve the Clay problem.

## Exact datum

Write `V=(2pi)^3` and use orthonormal coefficients `u_k=sqrt(V) u_hat(k)`, where the repository
uses `u_hat=fftn(u)/N^3`. Set

```text
s = (sqrt(17)-1)/8,       P = (19/20)/(2+s),       lambda = 39/10.
```

The five representative unit-shape coefficients are

```text
(1,0,0):   (0, sqrt(P/2), i sqrt(P/2)),
(0,1,0):   (sqrt(P/2), 0, i sqrt(P/2)),
(1,1,0):   (-i sqrt(sP)/2, i sqrt(sP)/2, sqrt(sP/2)),
(0,0,1):   (-i/(5 sqrt(2)), -1/(5 sqrt(2)), 0),
(1,0,1):   (i/20, -1/(10 sqrt(2)), -i/20).
```

Negative-mode coefficients are conjugates, all other coefficients vanish, and the datum is
`u_0=lambda phi`. The signed-pair energy shares are

```text
P, P, sP, 1/25, 1/100.
```

They sum to `P(2+s)+1/25+1/100=1`, so `K(phi)=1` and
`K(u_0)=lambda^2=1521/100`. The last two pairs carry exactly `1/20` of the energy outside the
first triad's plane.

The two closed triads share `(1,0,0)`:

```text
(1,0,0)+(0,1,0)+(-1,-1,0)=0,
(1,0,0)+(0,0,1)+(-1,0,-1)=0.
```

The columns `(1,0,0)`, `(0,1,0)`, `(0,0,1)` have determinant witness 1. Thus the support has
integer lattice rank three and no common normal. This rules out every rotated-planar and 2D3C
reduction.

## Outward rational replay

Machin's identity encloses `pi`, and rational bisection encloses `sqrt(17)`, `sqrt(2)`, every
energy-share root, every coefficient, and `V^(-1/2)`. All endpoints and arithmetic operations are
`fractions.Fraction`; NumPy is not imported by the certificate path.

For orthonormal coefficients the exact continuum operators are

```text
omega_k = i k cross u_k,
F_k = V^(-1/2) Pi_k sum_(p+q=k) u_p cross omega_q - nu |k|^2 u_k,
Pi_k = I - k k^T/|k|^2.
```

The residual evaluates all 100 ordered pairs of the ten signed initial modes. It retains all 45
generated sums, including zero coefficients and modes outside the initial support. The derivative
`F'(u_0)F(u_0)` evaluates the corresponding 900 ordered pairs and retains all 119 generated
modes. Curl, Laplacian, Leray projection, convolution, and homogeneous norms are applied directly
to these sparse fields.

The replay obtains the strict bounds

```text
||u_0||_1 > 5,      ||u_0||_3 < 9,
||u_0||_4 < 11,     ||u_0||_5 < 14,
||F(u_0)||_3^2 < 18.373252 < (43/10)^2,
E'(0) > 0.446057,   Q(0) > 14.611747 > 14,
A(0) > 0,           A_dot(0) > 0.
```

As an independent algebra check, with

```text
e = 2P(1+s)+3/50,
D = 4P(1+2s)+4/25,
S = sqrt(2P/V)(P sqrt(s)+1/50),
q3 = -10S,
q2 = 8P(1+4s)+12/25,
```

the sparse result overlaps the closed identities

```text
E(lambda phi)=lambda^2 e,
E'(lambda phi)=lambda^3 S-nu lambda^2 D,
E''(lambda phi)=lambda^4 q4+nu lambda^3 q3+nu^2 lambda^2 q2.
```

Only `q4` uses the full sparse convolution enclosure. Independent NumPy oracles at `N=14,26,38`
compare every initial and residual coefficient and independently recompute all four norms, the
residual norm, `E`, `E'`, `E''`, `Q`, `A`, and `A_dot`.

## Local continuum control

Take the constant approximate solution `u_a(t)=u_0`. Its H3 residual is below
`epsilon_3=43/10`. The audited orthonormal Fourier bounds are

```text
K3=323/1000,       G3=219/500,       C2<335/1000.
```

The lattice estimate for `C2` is replayed from the finite cube through radius four and its exact
tail. With `D3<9` and `D4<11`, the linear control coefficient satisfies

```text
-nu+G3 D3+K3 D4 < -1/100+(219/500)9+(323/1000)11 < 8.
```

The Morosi--Pizzocchero a posteriori control inequality is strict for `Rbar(t)=6t` on the larger
open interval `0 <= t < 1/900000`. Standard local existence starts the H5 solution, and the
control theorem continues it through the requested closed interval, with

```text
||u(t)-u_0||_3 <= 6e-6,       ||u(t)||_3 < 10.
```

This argument uses the full continuum residual, not a Galerkin truncation or dealiased fixed-grid
dynamics. It does not invoke 2D3C or global smoothness.

## Persistence of the signs

On the H3 radius-ten ball the same term-by-term vorticity expansion as the audited planar
certificate gives

```text
Lip(Q) <= 6758649/20.
```

Therefore the exact initial lower bound and the H3 control imply

```text
Q(t) > 14.611747 - (6758649/20)(6e-6) > 12.584152 > 10.
```

Also `E(t)>(5-6e-6)^2/2>0`. Since `A(0)>0` and

```text
A_dot(t)=2pi nu Q(t)/E(t)^3>0,
```

both `A(t)` and `A_dot(t)` remain positive on the full interval.

Replay the certificate with:

```sh
python3 -m pytest tests/test_sparse_diagnostics.py tests/test_certified_genuinely_3d.py -q
```
