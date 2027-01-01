# B154 Python findings: exact one-mode heat-corrector obstruction

Date: 2026-08-30
Status: proven
Scope: exact executable conditional rejection of
`SmallL2RemainderAroundY1`; no evolved-center, response, adjoint, endpoint, or
regularity result

## TDD record

The first importable B154 skeleton exposed the requested public builder. The
focused command

```text
env PYTHONPATH=src:tests .venv/bin/pytest -q \
  tests/test_b154_nonautonomous_affine_response_boundary.py
```

collected the test, reached the builder, and failed only at
`NotImplementedError`: one expected RED failure in 0.17 seconds.

## Exact source attachment

The builder strictly revalidates the B153 certificate with mathematical
digest

```text
134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e.
```

It then reconstructs the B56 launch, `J1`, `J2`, `F1+`, and the complete
omitted field `S1`. The replay matches:

| object | exact result |
| --- | --- |
| `F1+` count | `680` |
| `F1+` digest | `34f1596bd70c1fb6ce734268acdbab6a2fb6bdaba0611875264c10bccff076ce` |
| `S1` rows | `6810` |
| `S1` field digest | `073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef` |
| `S1` support digest | `460d009766c60d6e5e82d6b8dd999384e5200f4b25bebef8178ac8529e80b977` |
| `S1` rate digest | `c1821e43f5dc741106edab732cd05c7c7758e8ed6afc3c2bb3b19765ccf90d97` |

This makes the selected row an extracted consequence of the source-locked
convolution rather than a copied proof constant.

## Selected exact mode

The reconstructed mode and rate are

```text
k*=(-13182,0,0),
a=|k*|^2=173765124.
```

The coefficient is real, transverse, outside `F1+`, and accompanied by its
Hermitian reflection. Its exact square has digest

```text
ec5cf2581c40c1e0d68c205503fb6b82ae76250d2f86da961e5184e0612941bd.
```

The displayed mode alone is used below; no factor of two is inserted.

## Exact heat lower bound

At `T4=1/2500000`,

```text
a*T4=43441281/625000>1.
```

The exact rational part of the endpoint heat response is

```text
(a*T4-1)/a^2
=42816281/18871448949209610000000,
```

with digest

```text
d37558a5a8ce41c6af895e8afa5c5e0f1ed1c1b9208a5d9594ed5b2c023ec18a.
```

Because `exp(-a*T4)>0`, the actual kernel is strictly greater than this
rational. No floating exponential or numerical endpoint norm is used.

## One-mode integer proof

Multiplying the coefficient square by the squared rational kernel lower bound
gives the exact reduced `L*` fraction with digest

```text
44d5b2a867bab08d3c0b4cc86921f6b398e895da8c22cef3fd665de601c2a2a6.
```

The threshold comparison is done by positive integer cross-multiplication.
The left-minus-right margin is

```text
16836513783165735537536547751524276510086620001759968797753371658674137626670805015882548753277102255045759289263782464000000
```

and has digest

```text
265f68feed153c2ae605b5e5df0d4cf4d1b8736c1d06799977ac35468b010654.
```

Its strict positivity proves

```text
||Y1(T4)||_2>1800000000.
```

## Conditional representation stop

The complete 44-row Hermitian launch, summed with no half-lattice factor, has

```text
||U0||_2^2
=967008584927576231996621488774239040472640130
 /1282667061888222790430743663641849
```

and digest

```text
32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96.
```

Exact positive margins prove

```text
868276^2<||U0||_2^2<868277^2.
```

For every B56-launched Leray-Hopf weak solution, the energy inequality
`||u(T4)||_2^2<=||U0||_2^2` therefore proves `||u(T4)||_2<868277`.
Under the stored decomposition

```text
h=Y1+rho at T4,
h=(I-P_(F1+))u,
```

orthogonal projection gives `||h(T4)||_2<868277`. The reverse triangle
inequality and exact subtraction give

```text
||rho(T4)||_2
>1800000000-868277
=1799131723.
```

Therefore

```text
SmallL2RemainderAroundY1
 := [||rho(T4)||_2<=1799131723]
```

is false under precisely those assumptions.

This does not prove that the actual tail is large. It does not invalidate the
heat equation or reject `F1+`. It proves that the frozen forcing history
`t*S1` demands a non-small compensating remainder in coefficient `L2` at the
endpoint.

## Open affine-response boundary

B154 records the exact algebraic definitions for the projected Galerkin
center, the B122 triangular center, their defects, affine responses,
remainders, and common terminal adjoint. None is promoted as an enclosed
trajectory or infinite-dimensional identity. The design is retained so the
next packet can compare both centers under one signed target budget without
reusing the failed frozen forcing.

## Executable truth boundary

The frozen B154 mathematical digest is

```text
8c1e882449b3f09dea50680874ac4b9f666fd072cddbb521909d626e17b1eb83.
```

The certificate leaves false every projected-center or B122 trajectory,
affine response, adjoint evolution and cylinder passage, actual-history
remainder tube, signed or complete residual budget, endpoint, action gate,
B146 improvement, B106/B95 entry, lifespan, existence, uniqueness,
continuation, global or arbitrary-data regularity, and Clay claim. Numerical
full-`Y1` norms from the preflight are deliberately absent from theorem
evidence.
