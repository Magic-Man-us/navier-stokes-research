# B168 directed N24 tail-multiplier component

Status: **partial exact multiplier theorem proved; the B168 stationary certificate remains open**.

This packet certifies one fixed, finite statement about the canonical B166 center. Let `v12` be
the exact rho12 truncation of the canonical rho16 binary64 vector, renormalized in parameter
coordinates, and let

```text
M_F = sup_x (||grad v12(x)||_F + 2 ||curl v12(x)||_2).
```

The checked result is

```text
M_F <= 47638013/45200000 < 53803/50000.
```

This is the multiplier input contemplated by the B168 tail plan. It is not, by itself, a tail
coercivity theorem or a stationary-point theorem.

## Exact source and coefficient enclosure

The source is
`research/runs/b166-radial-newton/b166_rho16_parameters.json`, SHA-256
`0ed4e1f238e5964a2819127f50a154e89c9285d2b0a0331697714ef3f12c6554`. Each JSON decimal is
first parsed as the canonical binary64 value and then converted to its exact dyadic rational.
The rho12 support uses the same lexicographic order and strict radial condition
`|k|^2 < 12^2` as B166: 3,561 representatives and 14,244 real coordinates.

For the least-absolute-coordinate reference axis `e_r`, the two transverse vectors are enclosed
from the exact formulas

```text
b1 = cross(e_r,k) / sqrt(|k|^2-k_r^2),
b2 = (e_r |k|^2-k k_r) / sqrt(|k|^2(|k|^2-k_r^2)).
```

Rational bisection encloses every square root. A 48/14-term alternating Machin enclosure gives
the pi interval used in `(2*pi)^(-3/2)`. The raw rho12 norm and the volume factor are normalized
with rational inverse-square-root intervals. The final physical coefficients are rounded
outward at scale `2^72`. Their largest interval radius is `2^-72`, so the required
`2^-59` gate holds strictly.

## Root table and direct scan

The 24th root starts from exact rational enclosures of

```text
cos(pi/12) = (sqrt(6)+sqrt(2))/4,
sin(pi/12) = (sqrt(6)-sqrt(2))/4.
```

Outward fixed-point multiplication at scale `2^56` generates all 24 phase intervals. The
terminal recurrence contains `(1,0)`, and the frozen table digest is
`cfe1c7baaaa36814b107a9ebe5e2c37341cf3288c28d06b04f53d6b8d83611a5`.

The C++ scanner visits all `24^3 = 13,824` nodes and all 3,561 Hermitian representatives. It
evaluates `dot(k,j) mod 24` directly and performs 295,363,584 checked signed-128-bit interval
products. It contains no Fourier transform. Each accumulated derivative interval is rounded
outward once more to scale `2^54` before the final squared rational norm comparison. The exact
results are

```text
max_grid ||grad v12||_F <= 39/250,
max_grid ||curl v12||_2 <= 189/1000,
a2 <= 191/250.
```

The release and unoptimized undefined-behavior-sanitized builds produced byte-identical
mathematical JSON. The recorded host observations were 2.74 seconds and 4,096 KiB maximum RSS
for release, and 26.69 seconds and 4,264 KiB for the sanitized build. Timings are not premises.

## Interpolation

For a nearest N24 node, `|x-x_j| <= sqrt(3)*pi/24`. The coefficient majorant gives the direct
Lipschitz estimate

```text
||grad v12(x)-grad v12(x_j)||_F
+ 2 ||curl v12(x)-curl v12(x_j)||_2
<= 3 a2 |x-x_j|.
```

The elementary directed bounds `sqrt(3) < 1733/1000` and `pi < 355/113` yield

```text
sqrt(3)*pi < 123043/22600,
3*(191/250)*(sqrt(3)*pi/24) <= 23501213/45200000.
```

Therefore

```text
39/250 + 2*(189/1000) + 23501213/45200000
= 47638013/45200000
< 53803/50000,
```

with exact margin `999899/45200000`.

## Proof boundary

This packet proves only the fixed rho12 N24 multiplier bound above. It does not direct the
rho12 values of `D`, `S`, or `e`; prove analytic tail coercivity; certify the low Hessian or the
low-collar operator; establish a constrained stationary point; eliminate Ward multipliers; prove
Navier--Stokes regularity; or solve a Clay problem. Every one of those flags is frozen false in
the strict evidence.

Reproduction commands and every frozen digest are in
`research/runs/b168-directed-tail/README.md`.
