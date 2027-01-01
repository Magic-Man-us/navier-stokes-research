# B156 spacetime radii-polynomial hostile review

Date: 2026-08-30
Status: GO for theorem design and executable preflight
Reviewed preflight SHA-256:
`a78f621079993d6e75aaa845ca93f4e25f25e73e4402c3fe4be76636c0d9286b`
Scope: independent algebra, functional-analytic, source, and resource review;
no approximate inverse, radii data, strong-solution theorem, endpoint, or
regularity result

## Exact operator and lattice

The review expanded every term in the three proposed rows. Their sum is
exactly

```text
u=H U0+K Q(u,u),       u=p+b+v.
```

The sign of `Q(b,b)`, both mixed terms, and
`DN(p)b=Q(p,b)+Q(b,p)=2Q(p,b)` match the sealed B122/B149 convention.

The lattice generators satisfy

```text
(-46,9) dot (9,46)=0,
46^2+9^2=2197,
|k(a,b,n)|^2=2197(a^2+b^2)+n^2.
```

The planar, shear, direct-defect, and correction grade ledgers are consistent
with B122.

## Norm and Duhamel bounds

Submultiplicativity of the declared analytic weight closes the coefficientwise
Wiener convolution. B144/B149 supplies an estimate at least as sharp as the
factor-two bound used in B156, so

```text
2 min(T4|k|,1/|k|)
```

is a safe modewise heat-Duhamel factor, and its maximum is bounded by
`2 sqrt(T4)`. The scalar estimate is deliberately not treated as sufficient
for the infinite tail; the proposed certificate must retain the modewise heat
gain.

The preflight now forbids any numerical `Y`, `Z_lin`, or `Z_2` builder until an
immutable configuration chooses positive rational `sigma`, positive component
scales, a genuine finite-block norm, and the product-norm convention on
`(p,b,v)`.

## Newton and terminal-dual algebra

For `T=I-AF`, the stored `Y`, `Z_lin`, and `Z_2` definitions make

```text
P(r)=Y+(Z_lin-1)r+Z_2 r^2
```

a conservative sufficient self-map and contraction gate. The discriminant is
correct. Injectivity of `A` remains separate mandatory evidence: without it, a
fixed point gives only `AF(X)=0`.

The review also reproduced

```text
P_k0 e_x=(25/26,5/26,0),
g_k0=(-25i/52,-5i/52,0),
[g,u]_R=-Im u_(k0,x).
```

The goal-oriented residual identity has the correct signs and quadratic
factor `1/2`.

## Quantifiers and resources

A zero in the declared Wiener spacetime class would construct a mild solution
with spatial `L-infinity` control. That is enough for the stated finite-time
Serrin/weak--strong identification after the remaining hypotheses are
validated. It does not provide global continuation or arbitrary-data
regularity.

At `N=2304`, the declared active slab has 330 complex128 planes:

```text
one block =26.103515625 GiB,
two blocks=52.20703125 GiB,
three blocks=78.310546875 GiB before workspaces.
```

The repaired contract permits at most two total full blocks, including the
midpoint state, and rejects a third before allocation.

All 24 source-table hashes matched current bytes. The B154 commit, tag, branch,
and `HEAD` all resolve to
`60a99b72fe4e3580a93ea33b92b39819724097a3`.

## Verdict boundary

GO means the B155/B156 resource pilot and the first floating `Z_lin` scout are
specified well enough to implement. It does not mean `Z_lin<1`, a radii
polynomial, strong existence through `T4`, a terminal target bound, a global
basin entry, continuation for all time, arbitrary-data regularity, or the Clay
problem has been proved.
