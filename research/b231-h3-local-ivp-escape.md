# B231 research record: H3 is the first exact defeater of the B230 annihilator

## Question

Can B230's nonzero source-span determinant survive the next streamwise
correction channel?

## Differential-observability form

For the B230 two-response system, the left null vector of `L0,L1,L2` gives

```text
a0=det(L1,L2),
a1=-det(L0,L2),
a2=det(L0,L1),
a0 L0+a1 L1+a2 L2=0.
```

The same operator applied to the source is exactly B230's nonzero augmented
determinant. This makes the obstruction a differential annihilator, not just
a numerical rank observation.

## First exact defeater

Admit `P=H3` but no `H6`. The exact `eta=3,5,6` equations become

```text
W K'+4W'K+qJ'+(5/2)q'J+beta D3 P=0,
W K'-4W'K-(2h/3)Q3'+qP'-(3/2)q'P+beta D5 J=0,
qK'-2q'K+WJ'-5W'J+Q3P'-Q3'P=0.
```

At either B227 root, `W=0`, `q!=0`, and `beta!=0`. For the state
`(K,J,J',P,P')`, the coefficient matrix for `(K',J'',P'')`, after ordering
the equations as `eta=6,5,3`, is

```text
diag(q,-beta,-beta).
```

Its determinant is `q beta^2!=0`. The subsystem is therefore a regular
five-dimensional affine local IVP, with a unique smooth local solution for
every initial trace. B230's two-response annihilator no longer supplies a
compatibility condition.

## Verdict

This is a clean negative breakthrough: it identifies the smallest explicit
channel that defeats the B230 obstruction and proves why. It is not a full
stationary solution. `H3` opens other harmonics, especially `eta=4`, plus
`eta=0,1,2` channels after reality completion. The local evolution contains
`beta^(-1)` coefficients and supplies no uniform `X`-budget estimate. The
next search should build a dual identity for the enlarged finite shell system
or a summable shell-flux identity for the infinite tail, rather than prolong
the old two-dimensional annihilator.
