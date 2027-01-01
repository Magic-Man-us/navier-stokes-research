# B141 endpoint restart findings

Date: 2026-08-29
Status: pre-implementation inventory

## Owned boundary

B141 owns a parameterized weighted-Wiener restart theorem and one exact B140
instantiation. It must not alter sealed B137--B140 artifacts. The proposed
production path is `src/ns_persistence/certification/endpoint_restart.py`; its
focused test is `tests/test_b141_endpoint_restart.py`.

## General restart estimate

Let `v` be mean-zero, Hermitian, and transverse with `||v||_W<M`. In
`X_delta=C([0,delta];W)`, define

```text
Phi(u)(t)=exp(t Delta)v+K Q(u,u)(t).
```

The B138 bounds give

```text
||K||_(C W_-1 -> C W)<=sqrt(2 delta/e),
||Q(a,b)||_(W_-1)<=||a||_W ||b||_W.
```

For `delta=1/(16M^2)` and the ball `||u||<=2M`, the common nonlinear gain is

```text
L=4M sqrt(2 delta/e),
L^2=2/e<14/19<49/64,
L<7/8.
```

Thus `Phi` maps into the stricter `15M/8` ball and contracts by less than
`7/8`.

## B140 instance

B140 gives

```text
||u(T)||_W<2231500+3/2<2231502=:M.
```

Therefore

```text
M^2=4979601176004,
delta=1/79673618816064,
T+delta
 =13850153234011/12449002940010000000000000
 =1.112551205968297...*10^-12.
```

The old and restarted Duhamel formulas glue by the heat-semigroup law. This is
a genuine reusable local restart theorem, unlike B139--B140's direct-from-zero
rescaling.

## Remaining global obstruction

The certified output bound is only `2M`. Naively iterating gives
`M_n=2^n M_0` and step sizes proportional to `4^-n`; their guaranteed sum is
finite. B141 therefore supplies a reusable restart map but not global
continuation. A global theorem still needs an a priori mechanism preventing
weighted-norm growth or forcing the restart-step sum to diverge.
