# B140 sharper correction horizon findings

Date: 2026-08-29
Status: pre-implementation inventory

## Owned boundary

B140 owns a second direct-from-zero horizon certificate. It must not modify the
sealed B137--B139 files. The proposed production path is
`src/ns_persistence/certification/sharper_correction_horizon.py`; its focused
test is `tests/test_b140_sharper_correction_horizon.py`.

## Exact endpoint data

Set

```text
T=11/(10*10^12)=1.10*10^-12,
s=T/10^-12=11/10.
```

The sealed homogeneous coefficients rescale by `s^(n-1)`. The unresolved
term-21 tail must be recomputed with the new Cayley denominator. Independent
preflight gives

```text
q_tree=9079833244581/20000000000000<23/50,
R_21(T)=0.006072234907598634...<61/10000,
||c2||_(C_TW)=2231208.7854538225...<2231500.
```

The simple grade caps

```text
C_2<3/4,       C_1<13/6,       C_0<2231204
```

give the exterior source bound

```text
4 C_1 C_2+2 C_2^2<61/8<8.
```

## Sharper exponential split

With `Cbar=2231500`, the Volterra exponent satisfies

```text
q_V^2<2410122649/190000000<203/16=12+11/16.
```

For `x=11/16`, the exponential series after its linear term has successive
ratio at most `11/48`, so

```text
exp(x)<1+x+(x^2/2)/(1-11/48)=2361/1184<2.
```

Together with `e<87/32`, this yields

```text
||S||<2(87/32)^12/2231500<117/800.
```

At radius `3/2`, the simplified self-map cap is `4797/3200<3/2`, the
contraction cap is `351/800<1`, and the discriminant is greater than
`6311/20000>0`.

## Scope

This would extend B139 by exactly `1/50000000000000` and the B92--B93 endpoint
by `109/1920000000000000`. It remains a direct construction from the original
datum at time zero. It is not a restart theorem and cannot yet be iterated
indefinitely.
