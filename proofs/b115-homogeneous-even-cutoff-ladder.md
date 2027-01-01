# B115 homogeneous even-cutoff ladder

Date: 2026-08-29

## Statement

Use the exact B114 caps in the conditional homogeneous part of the B111
low-horizontal vertical hierarchy.  Set

```text
c(M)=B+A_3 M,
B=K_h A_h+G_x,
delta(M)=(M+1)^2-S_bar,
theta(M)=c(M)/delta(M).
```

For the even cutoff chain

```text
M_0=448292,
M_j=M_0+2j,
N=25854,
M_N=500000,
```

every denominator is positive, the 25,854 factors `theta(M_j)`, `1<=j<=N`,
are strictly decreasing, and

```text
product_(j=1)^N theta(M_j)<10^-47622.                 (1)
```

Consequently, if all additive terms in the B111 recursion are deleted, the
coefficient carrying `E_448292` into `E_500000` is below `10^-47622`.

## Exact monotonicity

For `A=A_3`, direct expansion gives

```text
c(M) delta(M+1)-c(M+1) delta(M)
 =B(2M+3)+A(M^2+M-1+S_bar).                           (2)
```

B114 gives `A>0`, `B>0`, and `S_bar>0`.  The right side of (2) is positive
for every `M>=1`.  The certificate also proves `delta(448292)>0`; since
`delta(M+1)-delta(M)=2M+3`, every later denominator is positive.  Dividing
(2) by two consecutive positive denominators proves
`theta(M+1)<theta(M)` throughout the ladder.

## Exact threshold bands

For every denominator `q` below, the executable checks

```text
q c(M_q)<delta(M_q),
q c(M_q-2)>=delta(M_q-2).                              (3)
```

Monotonicity makes `M_q` the first eligible even cutoff.  The disjoint bands
are

| factor bound | first cutoff | last cutoff | count |
|---:|---:|---:|---:|
| `<1` | 448294 | 448370 | 39 |
| `<1/2` | 448372 | 448996 | 313 |
| `<1/10` | 448998 | 455966 | 3,485 |
| `<1/100` | 455968 | 499978 | 22,006 |
| `<1/700` | 499980 | 500000 | 11 |

The counts sum to 25,854 and

```text
448292+2*25854=500000.                                 (4)
```

Thus the first factor is at `448294`; starting the product at `448296` or
claiming that it multiplies `E_448294` would be an off-by-one error.

## Human-checkable product bound

The bands imply

```text
P<1^39 (1/2)^313 (1/10)^3485 (1/100)^22006 (1/700)^11
 =1/[2^313 7^11 10^47519].                            (5)
```

The remaining exact comparison is

```text
2^313 7^11>10^103.                                    (6)
```

Equations (5)--(6) prove (1) without materializing the enormous rational
product.  An independent hostile cross-check did materialize all 25,854
exact factors and placed the product between `10^-62135` and `10^-62134`;
that stronger number is audit evidence rather than the promoted theorem.

## Inhomogeneous boundary

B111's actual iterated inequality has the form

```text
E_(M_N)<=P E_(M_0)
 +sum_(ell=1)^N eta_(M_ell)[H_(M_ell)+F_(M_ell)]
    product_(j=ell+1)^N theta(M_j).                    (7)
```

Equation (1) owns only the first term's coefficient.  A source inserted near
the final cutoff receives few or no later small factors.

## Truth boundary

B115 does not bound `E_448292`, the high-horizontal forward or return portal,
the B109 memory operator, the center defect or residual, time/quantization
errors, the nonlinear correction, a nonzero initial tail, the B106 endpoint
map, B95 entry, continuation, a trajectory, blowup, arbitrary-data or global
regularity, or a Clay result.
