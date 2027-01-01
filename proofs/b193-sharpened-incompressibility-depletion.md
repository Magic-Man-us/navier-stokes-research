# B193 sharper centered incompressibility depletion

## Statement and inherited scope

Let `u` be a nonzero smooth, real, mean-zero, divergence-free solution of the
unforced three-dimensional periodic Navier--Stokes equations on the cube of
side `2*pi`. B191's sealed packet (commit
`79b3163982fb12b070f2bbb9dd8ca38b6e22dc14`) supplies the fixed-direction
decomposition, the centered energy cancellation, and the scalar periodic
Agmon premise. This packet rechecks B191 transitively and sharpens only its
advective factor:

```text
|S| <= (97/100)(2^(5/4)/pi) E^(3/4) D^(3/4) sqrt(1-alpha/x),
alpha=E/H, x=D/(2E).                                           (1)
```

The display is non-strict globally and strict when `x>alpha`. At `x=alpha`
the centered vector is zero, hence `S=0`; a globally strict version would
wrongly assert `0<0` for a one-shell shear.

It follows, by the B191/B190 clock argument, that

```text
E(0)H(0) <= (100000000/88529281) pi^4 nu^4                     (2)
```

is a closed global-smooth-continuation class for the stated periodic unforced
class. This is not an all-data theorem and is not a Clay-problem claim.

## 1. Exact `97/100` defect comparison

Use B191's normalized branches

```text
g=(1-r)^(1/4)(1-s)^(1/4),
h=2g sqrt(r)+(rs)^(1/4)[sqrt(1-r)+sqrt(r)],
m=min(g,h).
```

Put

```text
k=97/100, d=1-k^4=11470719/100000000,
e=1-k^2=591/10000.
```

Suppose for contradiction that `m(r,s)>=k`. Then `g>=k`, and the monotone
first branch gives `r<=d` and

```text
s <= (d-r)/(1-r).
```

Consequently the product is controlled exactly, not numerically:

```text
e^2-r(d-r)/(1-r)=(r-e)^2/(1-r) >= 0,
rs <= r(d-r)/(1-r) <= e^2.                                    (3)
```

The monotonic branch reduction gives

```text
h <= 2k sqrt(d)+sqrt(e)(k^2+sqrt(d)).                         (4)
```

The hand calculation uses the rational enclosures

```text
sqrt(e) < 152/625,
sqrt(1+k^2) < 697/500,
```

with squared gaps `289/6250000` and `73/31250`, respectively. The remaining
radical is enclosed by `sqrt(d)<5297/15625`; substituting these rational
enclosures into (4) gives the checked intermediate value
`9462394/9765625`, which is below the recorded branch cap. Thus the branch
comparison is

```text
h <= 94626669/97656250 < 97/100,                              (5)
97/100-94626669/97656250=199787/195312500>0.
```

This contradicts `m>=k`, so `sup m<97/100`. Combining the inherited
fixed-direction inequality with Leray contraction and centered
Cauchy--Schwarz proves (1). The strictness statement is only for `x>alpha`:
there `(-Delta-alpha)u` is nonzero and the defect factor is strictly below
`k`; at `x=alpha`, both sides of (1) vanish.

## 2. Generalized envelope and the endpoint

Set `X=81rho^2/(16pi^4)`, `delta=alpha/X`, and `q=x/X`. Equation (1) gives

```text
theta <= 4k q^(1/4)sqrt(q-delta)-3q.                          (6)
```

For `q>delta`, (6) is strict. For `q=delta`, `S=0` and
`theta=-3delta`, strictly below the optimized value because the unique
maximizer is interior (the right derivative at the endpoint is `+infinity`).
Thus every nonzero state satisfies `theta<M_k(p)` without falsely making
(1) strict at equality.

At `y=1-delta/q`, the exact stationary algebra is

```text
delta=k^4(y+2)^4(1-y)/(81y^2),
M_k=k^4(y+2)^3(3y-2)/(27y^2),
p=16pi^4y^2/[k^4(y+2)^4(1-y)].                                (7)
```

At `y=2/3`, this gives

```text
p0=42187500 pi^4/88529281, M_k=0.
```

The same coupling identity as B191 gives the forward-invariant threshold

```text
p1=100000000 pi^4/88529281.                                  (8)
```

The strict optimized conclusion at `p=p1` yields `dp/dtau<0`; local existence
moves equality data into the open invariant region. This is why the closed
endpoint in (2) is covered even though the centered estimate itself is only
non-strict at `x=alpha`.

## 3. Boundary

As `p` tends to infinity, `M_k(p)` tends to
`k^4=88529281/100000000`, so `gamma p M_k-2` eventually has the wrong sign
for this scalar barrier. B193 does not claim a sharp constant, construct
saturating NSE fields, prove all-data continuation, settle regularity or
blowup, or solve the three-dimensional Navier--Stokes Clay problem.
