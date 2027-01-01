# Two separated supercritical windows and the failed inherited passage schedule

## Exact result and boundary

Let `u(t)` be the exact strong solution launched from

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394.                    (1)
```

The repaired quartic state-tail theorem controls this solution on the normalized interval
`0<=s<=13/4,000,000,000`, where `s=L_c^2t`. Replaying the same five frozen Taylor fields and
reconstructing every diagnostic interval proves two disjoint positive-orientation windows:

```text
high cutoff q_2=17576: [1/2,000,000,000, 13/16,000,000,000],
low cutoff  q_1=8788:  [1/500,000,000,   13/4,000,000,000]. (2)
```

On each entire window, `X`, `P`, `T`, `G`, `H_gamma`, and `q^2X-P` are strictly positive. Hence
`Gamma>1` throughout both windows. These are scale-indexed supercritical windows in one genuinely
three-dimensional solution, not two independently dilated B55 trajectories.

The inherited B55 passage schedule fails: `H_gamma` is still strictly positive at both proposed
right endpoints, rather than negative. Therefore neither window contains the proposed `Gamma=1`
down-crossing. This is an exact obstruction to those predeclared passage windows, not a claim that the actual trajectory can never cross later.

This theorem is center-only. It proves no open-ball neighborhood, P1 estimate, arbitrary-data
continuation, singularity or blowup, global regularity, or solution of the Clay problem.

## Quartic diagnostic construction

Write the sealed normalized center as

```text
v_4(s)=sum_(n=0)^4 c_n s^n.
```

The recurrence provides the normalized nonlinear coefficients through degree three,

```text
n_d=(d+1)c_(d+1)+L_c^-2 Lambda c_d,       0<=d<=3.        (3)
```

The missing degree-four stretching and flux scalars are obtained without `c_5` from the exact
target contraction

```text
<z,n_4>=L_c^-1 sum_(a+b=4)<z,B(c_a,c_b)>.                 (4)
```

For each cutoff, exact primitive polynomials through degree four are formed for `E,X,P,T,F`.
Their canonical digests are

```text
fade20b94166ed6e68e2db46ed45067f6f4eb06a3cf987422629b4de9f68b8eb  high,
128ddb6180b287f3c95e089b641d315f4245e35398ee645a28f2374c61697637  low. (5)
```

The omitted quadratic degrees 5--8 and cubic degrees 5--12 are enclosed from the sealed Wiener
table. At each slab endpoint, the transfer ledger recomputes the local quartic state tail, scales
it by `L_c`, and applies the full-lattice constant `1,647,721`. Low-mode projection is contractive,
so the same transfer cap is valid for both cutoffs.

## Exact interval outcome

The high-cutoff bridge satisfies

```text
X       >4.1527587430e19,
P       >2.9966853266e27,
T       >4.8258027226e16,
G       >1.3069398692e32,
H_gamma >3.9151351564e59,
q_2^2X-P>9.8318415590e27.                                 (6)
```

At its proposed right endpoint,

```text
6.3629398623e59 <H_gamma<6.3629398631e59.                 (7)
```

The later low-cutoff bridge satisfies

```text
X       >4.1527586674e19,
P       >2.9966852416e27,
T       >1.9302849045e17,
G       >1.0147043467e33,
H_gamma >3.0402085854e60,
q_1^2X-P>2.1044638045e26.                                 (8)
```

At its proposed right endpoint,

```text
4.9406770677e60 <H_gamma<4.9406771417e60.                 (9)
```

All signs in (6)--(9) are decided by exact rational comparison. The decimals only expose scale.
The positive bridge bounds prove sustained `Gamma>1`; the positive right-endpoint lower bounds
rigorously exclude the proposed down-crossings.

## Run evidence and next attempt

The clean 32-worker diagnostic replay took `470.880510953255` seconds under Python `3.14.3`.
Process-tree sampling every `0.5` seconds observed peak aggregate RSS `109,903,347,712` bytes and
peak aggregate PSS `18,193,119,232` bytes, with `119,504,187,392` bytes available at launch.
Telemetry is isolated from the canonical mathematical certificate.

The next attempt does not require another field replay. The 25 exact primitive coefficients and
the complete Wiener/residual ledger are now sealed. They can be used to search later normalized
times for candidate sign reversals, with a time-dependent mixing cap and fresh quartic tail and
diagnostic remainders at every candidate. A later failure of the quartic bootstrap or sign
enclosure must be reported as certificate insufficiency unless an interval forces the opposite
sign.

The canonical interval ledger is
[b57-two-scale-p4-diagnostics.json](b57-two-scale-p4-diagnostics.json). Its generator and focused
replay are
[b57_two_scale_p4_diagnostics_generator.py](../tests/b57_two_scale_p4_diagnostics_generator.py)
and [test_b57_two_scale_p4_diagnostics.py](../tests/test_b57_two_scale_p4_diagnostics.py).
Telemetry is under
[research/runs/b57-two-scale-p4-diagnostics](../research/runs/b57-two-scale-p4-diagnostics/).
