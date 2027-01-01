# B141: explicit weighted-Wiener endpoint restart

Date: 2026-08-29
Status: general restart theorem and exact B140 endpoint instance

## 1. General theorem

Use the B137 weighted Wiener spaces `W,W_-1` and Navier--Stokes bilinear map
`Q`. Let `v in W` be mean-zero, Hermitian, and transverse, and suppose

```text
||v||_W<M.                                               (1.1)
```

Define

```text
delta=1/(16M^2).                                        (1.2)
```

Then the periodic three-dimensional incompressible Navier--Stokes equation
with initial datum `v` has a unique mild solution in `C([0,delta];W)`. The
solution obeys

```text
sup_(0<=t<=delta)||u(t)||_W <15M/8<2M.                  (1.3)
```

It preserves the structural subspaces and is spatially analytic and
classically smooth. The theorem is invariant under a time translation, so it
is an explicit restart map at any already certified endpoint.

## 2. Fixed-point estimate

Let

```text
X_delta=C([0,delta];W),

Phi(u)(t)=exp(tDelta)v+K Q(u,u)(t),

(Kf)(t)=integral_0^t exp((t-s)Delta)f(s)ds.             (2.1)
```

B137--B138 prove

```text
||Q(a,b)||_(W_-1)<=||a||_W||b||_W,                      (2.2)

||K||_(C_delta W_-1 -> C_delta W)
 <=sqrt(2delta/e).                                      (2.3)
```

The heat semigroup is a contraction on `W`. It is strongly continuous there:
each Fourier multiplier converges pointwise at time zero and is dominated by
the summable weighted coefficient sequence. Equivalently, approximate by
finite Fourier sums and use contraction on the remainder. Equation (2.3)
also gives `Kf(0)=0` and continuity at the initial time.

Put

```text
A=sqrt(2delta/e),             L=4MA.                    (2.4)
```

Since B138 proves `e>19/7`, (1.2) gives

```text
L^2
 =32M^2 delta/e
 =2/e
 <14/19
 <49/64=(7/8)^2.                                      (2.5)
```

The last exact margin is

```text
49/64-14/19=35/1216>0.                                 (2.6)
```

Therefore `L<7/8`.

On the closed `X_delta` ball `||u||<=2M`, equations (1.1), (2.2), and (2.3)
give

```text
||Phi(u)||
 <M+A(2M)^2
 =M+LM
 <15M/8
 <2M.                                                   (2.7)
```

For two fields in the same ball, bilinearity gives

```text
Q(u,u)-Q(z,z)=Q(u-z,u)+Q(z,u-z),                        (2.8)
```

and hence

```text
||Phi(u)-Phi(z)||<=L||u-z||<(7/8)||u-z||.               (2.9)
```

The space is complete, so Banach's theorem proves (1.3) and existence.

## 3. Structural closure and unrestricted uniqueness

Heat evolution, the Leray-projected bilinear map, fixed-point iteration, and
the `W` limit preserve mean zero, Hermitian reality, and transversality. Thus
the fixed point is an incompressible real periodic mild solution with trace
`v`.

Uniqueness is not restricted to the `2M` ball. If `u,z` are arbitrary
`C([0,delta];W)` mild solutions, their finite slab norms bound the coefficient
in the difference equation (2.8). The weakly singular Volterra gain tends to
zero with the subinterval length. Choose a short subinterval on which that
gain is less than one; causality gives equality there. Repeating over finitely
many subintervals proves `u=z` on the whole restart slab.

The exponential word and vertical-grade weights imply Fourier decay in every
smaller weight. Analytic-semigroup bootstrapping supplies all spatial
derivatives and then time differentiability. When the restart datum is a
smooth certified endpoint, both one-sided equations at the join equal
`Delta v+Q(v,v)`, so the glued solution is classically smooth through the join.

## 4. Exact B140 instance

B140 has endpoint

```text
T=11/10^13                                             (4.1)
```

and decomposition `u(T)=c2(T)+w(T)`. Its exact ledger proves

```text
||u(T)||_W
 <center_upper+3/2
 =2231210.2854538225...
 <2231502=:M.                                           (4.2)
```

Even the simpler displayed B140 caps give
`2231500+3/2<2231502`, with margin `1/2`. Now

```text
M^2=4979601176004,

delta=1/(16M^2)=1/79673618816064
     =1.2551205968296967...*10^-14.                    (4.3)
```

The exact restarted endpoint is

```text
T+delta
 =13850153234011/12449002940010000000000000
 =1.112551205968297...*10^-12.                          (4.4)
```

## 5. Gluing to the original B56 solution

Let `U_T` denote B140's endpoint and let `r(s)` be the B141 restart with
`r(0)=U_T`. Define the piecewise field by the B140 solution before `T` and
`r(t-T)` after `T`.

Apply `exp((t-T)Delta)` to B140's Duhamel identity at `T`. The heat-semigroup
law transports the initial term and the old history integral from `[0,T]` to
time `t`. Adding the restart integral over `[T,t]` combines them into the full
integral over `[0,t]`. Thus the piecewise field is one mild solution with the
original exact B56 trace, not two merely adjacent branches.

B140 endpoint smoothness and Section 3 give classical smoothness through the
join and at (4.4). Unrestricted uniqueness identifies the glued solution with
every other `C_tW` mild solution on the enlarged interval.

## 6. Exact certificate

The executable is `src/ns_persistence/certification/endpoint_restart.py`, and
the focused test is `tests/test_b141_endpoint_restart.py`. The exact restart
scalar digest is

```text
39cc8fd8eccde9109d2f455e7ff0e2f127a465ea078b91e1400cefcfcb532c24,
```

and the 314,829-byte mathematical ledger digest is

```text
d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0.
```

The certificate reconstructs the exact endpoint norm, duration, new horizon,
heat-smoothing square, gain square, strict square and gain ceilings, ball,
self-map, contraction, and both digests from the sealed B140 payload.

## 7. What iteration does and does not give

B141 is reusable. Given any later certified endpoint bound `||v_n||<M_n`, it
supplies another step `1/(16M_n^2)`.

The theorem does not control growth of `M_n`. The safe choice
`M_(n+1)=2M_n` gives

```text
delta_n=delta_0/4^n,
sum_(n>=0)delta_n=4delta_0/3<infinity.                  (7.1)
```

Using the sharper output cap `15M_n/8` improves the geometric ratio but still
leaves a finite sum. The limiting endpoint is not certified without a uniform
endpoint bound or compactness strong enough to provide a trace there.

Thus B141 is the missing explicit restart mechanism, but not a global
continuation theorem. It proves no divergence of accumulated restart times,
arbitrary-data global regularity, exclusion of every finite-time singularity,
or Clay Millennium solution. The next target is now exact: control the growth
of successive weighted norms strongly enough that
`sum_n 1/M_n^2` diverges.
