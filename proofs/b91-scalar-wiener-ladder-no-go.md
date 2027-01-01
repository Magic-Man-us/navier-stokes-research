# B91: nondecreasing scalar heat-Wiener no-go on the B90 slab ladder

## Scope and frozen sources

This packet closes one ambiguity left by B90. It proves that the unweighted
scalar, absolute-value, heat-sensitive Wiener linear gate already fails on
every one of B90's eleven proposed first-slab horizons. The same obstruction
applies to the particular B90 scalar fallback with a nonnegative,
nondecreasing analytic radius, because that weight only enlarges this absolute
estimate. It does not exclude a decreasing analytic radius or a genuinely
mode-resolved propagator.

The proof locks:

```text
research/b88b-fourier-semigroup-majorant-audit.md
  a624722887a1919b44eb2332b449ccec92dd2d30df69a319a6c778c927159939
research/b90-sparse-heat-weighted-route.md
  bc5c79fc6224e009a9743d6608f7a47eeb43b2033e12a23f520d783ca9902c8c
research/b90-hostile-review.md
  6c03e1859fc10961e870c433fb51b2c8be0a26ec6a9ed9d0f76426c785caba45
```

This is a no-go for one sufficient majorant, not a lower bound on the true
linearized Navier--Stokes propagator.

## Exact launch sums and the scalar gate

For the component-box Wiener norm, B88B reconstructs

```text
A0 = 94075756423248719872126 / 35814341567146293,
A2 = 7088081614874018205171829987178 / 35814341567146293.
```

For the exact heat evolution `H`, its scalar cross majorant is

```text
J(t)=sqrt(2/e) sum_k |U0_k|_box/|k| D(|k|sqrt(t)),          (1)
```

where

```text
D(x)=exp(-x^2) integral_0^x exp(y^2) dy.
```

The chosen sufficient linear gate is

```text
2 sup_(0<=t<=T) J(t) < 1.                                  (2)
```

For `x>=0`, the defining integral gives

```text
D(x)>=x exp(-x^2).                                         (3)
```

Also `exp(-y)>=1-y`. Finally `e<3`: after the first two
terms, `1/n!<=1/2^(n-1)`, with strict inequality from `n=3`
onward. Since `2/3>16/25`, this gives

```text
sqrt(2/e)>4/5.                                             (4)
```

Substitution of (3)--(4) into (1) gives the exact lower
majorant

```text
J(t) > (4/5)sqrt(t)(A0-t A2).                              (5)
```

The right side is a lower bound on the scalar majorant itself. It is not an
estimate of the signed propagator norm.

## One rational witness covers all eleven horizons

B90's ladder is

```text
h_j=10^-9/2^j,  j=0,...,10.
```

Its smallest and largest members are

```text
h_min=1/1024000000000,
h_max=1/1000000000.
```

Let

```text
F(t)=sqrt(t)(A0-t A2).
```

On this interval,

```text
2sqrt(t) F'(t)=A0-3t A2
             >=A0-3h_max A2
              =36405755789313332628305255019233
               /17907170783573146500000000
              >0.                                         (6)
```

Thus `F` is strictly increasing. The rational square-root witness

```text
h_min-(9/10000000)^2
  =533/3200000000000000
  >0.                                                       (7)
```

Together with (5), it gives at the smallest horizon

```text
J(h_min)
 > (4/5)(9/10000000)(A0-h_min A2)
 =48163243247895907565425926085006411
  /25467976225526252800000000000000000
 >1/2.                                                     (8)
```

Monotonicity of `F` makes the same strict lower bound valid at every `h_j`.
More explicitly,

```text
2J(h_j)-1
 >35429255135132781165425926085006411
  /12733988112763126400000000000000000
 >0.                                                       (9)
```

Therefore (2) fails at all eleven frozen horizons.

## Consequence for B91

The B91 ledger may not use this nondecreasing scalar absolute heat-Wiener cross
gain and then search over tolerances. The failure precedes the center residual,
roundoff, interval, and infinite-tail budgets. A viable next contract must
either spend analytic radius in time or retain mode or signed-block geometry.
The latter route must test the exact paired identity

```text
P[v cross curl(w)+w cross curl(v)]
 =-P div(v tensor w+w tensor v),                            (10)
```

so that the differentiated factor is the physical output mode. Equation (10)
does not by itself prove a contraction; it only identifies one remaining
propagator whose gain could be enclosed. A decreasing-radius scalar norm is a
separate live route and is not excluded here.

This packet proves no time slab, no entry into the B87 basin, no global
continuation theorem for the datum, no arbitrary-data regularity theorem, and
no Clay Millennium problem solution.

## Replay

```bash
uv run pytest -q tests/test_b91_scalar_wiener_ladder_no_go.py
uv run ruff check tests/test_b91_scalar_wiener_ladder_no_go.py
uv run ruff format --check tests/test_b91_scalar_wiener_ladder_no_go.py
```
