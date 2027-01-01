# B72: a rational shell constant sharpens the positive-dissipation radius

## Statement

For the exact two-scale datum, scale `L_c=4394`, Taylor center, two cutoff charts, and all source
locks sealed by B71, the B71 fixed-datum local theorem extends from

```text
[2e-9,1.1230100968053876e-5]
```

to the gap-free common window

```text
[2e-9,1.1230101277635185e-5].                              (1)
```

The extension changes only the full-lattice algebra constant in the B70 error-energy inequality.
It uses a rational upper bound on the exact shell sum instead of first rounding its square root to
an integer. Every tail transfer is then recomputed at the resulting radius. The integer lattice
constant in the B71 primitive-transfer bounds is deliberately retained.

At the immediately adjacent `1e-21` grid point, the Riccati polynomial is negative at its convex
vertex but positive at the positive-dissipation radius cap. No diagnostic interval is evaluated at
that rejected point. Thus (1) is a frozen-grid local theorem, not a continuum-maximality theorem or
an opposite-sign result.

## Sealed source

The executable locks the exact B71 proof and test bytes:

```text
proofs/b71-quadratic-flux-two-cutoff-window.md
SHA-256 1caad9af6057e55af6a34a85a09745afa2467c098d79bb789250fd2496f51c44

tests/test_b71_quadratic_flux_two_cutoff_window.py
SHA-256 96c8b53fb19fb26e4a48514a8c6cea6ab083a20cd5f62fa4216f59a902ee1a67.
```

B71 in turn locks the B70 theorem and the exact quadratic cutoff-flux covectors. B72 does not
reconstruct, alter, or weaken those objects.

## Rational lattice-shell lemma

For the B46/B55 weight at dilation `L`, the full-lattice shell calculation gives

```text
sum_(k in Z^3) b(k)^(-2) <= S_L,
S_L=32L^3+12L^2+(20/3)L+1.                                (2)
```

At `L=4394`, exact rational arithmetic gives

```text
S_L=8,144,950,666,843/3.
```

B57 used the integer ceiling `C_L=1,647,721`. Instead set

```text
C_L^*=6,590,883/4=1,647,720.75.
```

The certificate checks the strict comparison without evaluating a square root:

```text
(C_L^*)^2-S_L=5,489,579/48>0.                             (3)
```

It follows from (2)-(3) that the Cauchy--Schwarz convolution constant may be taken to be `C_L^*`.
The unchanged elementary weight inequality and norm-one Leray projector therefore give

```text
||B^(1/2)N_L(f,g)||_2
 <=C_N^* ||Bf||_2||Bg||_2,
C_N^*=(5/2)C_L^*=32,954,415/8.                            (4)
```

This is exactly `5/8` below B70's `8,238,605/2`. The proof remains valid first for finite Fourier
sums and then on `H^2` by density. No finite-support or tail Wiener hypothesis is introduced.

The distinction between constants matters. Equation (4) replaces `C_N` only where B70 invokes the
full-lattice nonlinear product bound. B72 retains B71's safe integer `C_lat=1,647,721` in every
primitive tail transfer. In particular, (3) is not used to silently shrink unrelated error boxes.

## Sharp low-root closure

Retain B70's exact lower-moment mixing polynomial `mu`, integrated mixing `I_mu`, and residual
forcing `F`. With (4), the error-energy estimate is

```text
(1/2)(Y^2)' +(1-C_N^*Y/2)Z^2
 <=mu(s)Y^2+C_N^*Y^3+d(s)Y.                              (5)
```

The corresponding integrated first-exit polynomial is

```text
p_H^*(R)=F(H)-[1-I_mu(H)]R+C_N^* H R^2.                  (6)
```

For every accepted right endpoint, 256 exact rational bisections select an upper bracket for the
smaller positive root and check

```text
p_H^*(R)<0,
R<2/C_N^*,
1-C_N^*R/2>0.                                             (7)
```

The B70 regularized `Y_epsilon` first-exit argument applies verbatim to (5)-(7). The strict positive
dissipation coefficient supplies the same Galerkin compactness and lower-semicontinuity passage;
the sealed strong solution is recovered without assigning a Wiener norm to its tail.

At the terminal horizon in (1), the exact bracket has the approximate display values

```text
R=4.855191633655156610e-7,
1-C_N^*R/2=1.367014981763537445e-17,
p_H^*(2/C_N^*)=-4.418940808167232318e-24.                 (8)
```

The decimals in (8) are not decision values. The executable stores and compares the underlying
fractions and freezes the complete radius-ledger digest
`cdb1e93f643fcdf089da65666ae4cd8cd6451a84f66cb3adb4ca2308863f955d`.

## Recomputed tail transfers

The radius change in (8) propagates into all five primitive errors. B72 therefore recomputes, rather
than imports, the generic energy/enstrophy/palinstrophy transfers and B70's mixed-Hilbert stretching
transfer. For the flux coordinate it retains B71's exact quadratic cutoff covector and uses

```text
R2=6A0 Z_ge3 Y+3(Z^2-z1^2)Y+3(A0+Z)Y^2+Y^3,
epsilon_F=L_c^3(KF0+b KF1+b^2 KF2)Y+L_c^4 C_lat R2.       (9)
```

Here `Y` is the new exact radius while `C_lat` remains the old safe integer. The exact
old-minus-new identity from B71 is reconstructed at the new radius. At the terminal horizon, the
high- and low-cutoff total flux transfers are approximately `2.2969319508553946e15` and
`2.2971145685526311e15`; their respective improvements over the pre-B71 transfer are about
`4.4689133392312018e17` and `4.4689133392279238e17`.

## Gap-free two-cutoff slab

The new interval is one exact slab:

```text
[1.1230100968053876e-5,1.1230101277635185e-5].            (10)
```

Its width is exactly `309,581,309/10^21`. The interval arithmetic evaluates each physical
primitive polynomial on the whole slab, adds the recomputed high-order and state-tail boxes, and
checks the six inherited gates together with B71's two sign-cone prerequisites. The following are
decimal renderings of the exact slab lower margins:

| chart | `X` | `P` | `T` | `G` | `H_gamma` | `P2` | `D=2EP-X^2` | `-F_q+` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| high | `4.1524e19` | `2.9962e27` | `3.2589e20` | `2.6260e36` | `7.8677e63` | `9.8311e27` | `5.3451e38` | `6.3234e16` |
| low | `4.1524e19` | `2.9962e27` | `3.2589e20` | `5.3879e36` | `1.6143e64` | `2.1056e26` | `4.2823e38` | `1.2974e17` |

All 32 `H_gamma` corners are positive in both charts. The sign-cone products
`T_-D_-` are about `1.7419e59` and `1.3956e59`, and the exact corner minimum is no smaller. The
schedule margin and corner digests are

```text
a0325cd2df2308efb6b4cb0eaa7be4e151aeace2896ddb3a00344929fad682b2
0bf079e35f4eed032ec3dfd95b22e14e3c32993a05fb930251de8ce9034162d3.
```

Together with the sealed B71 common window, (10) proves the gap-free union (1). B71's extra
sign-cone conditions remain prerequisites only on the B71/B72 extension, not retrospective claims
about every earlier slab.

## Exact adjacent failure

Let

```text
H_next=0.000011230101277635186.                            (11)
```

At (11), `I_mu(H_next)<1`, the positive-dissipation cap is
`R_cap=2/C_N^*=4.855191633655156676e-7`, and the convex vertex is approximately
`7.196652723887844532e-3`. Exact arithmetic gives

```text
p_(H_next)^*(vertex)<0,
p_(H_next)^*(R_cap)>0,
SHA-256(p_(H_next)^*(R_cap))
=86c763577302210ecfcefcf1cac4a7d7a87e4edaf67913d6c07ef8446f5e5b7f. (12)
```

Since `0<R_cap<vertex`, convexity and `p(0)>0` put the lower root above the cap. Hence no radius at
(11) satisfies both `p_H^*(R)<0` and positive dissipation. The executable deliberately stops before
constructing diagnostic boxes there. The positive-dissipation radius cap is therefore the sole
classified failure; no diagnostic sign at (11) is asserted.

## Executable checks and scope

`tests/test_b72_rational_shell_radius_window.py` locks the B71 bytes, reconstructs (2)-(4), freezes
the sharp low-root bracket, recomputes every transfer, certifies the gap-free slab and both endpoint
charts, checks the adjacent cap classification, and rejects source, shell, schedule, boundary, and
scope forgeries through frozen Pydantic v2 models. Its deferred test replays the complete B71
transitive certificate.

This is a local, exact-data, two-cutoff interval theorem. It does not prove crossing, recurrence, an
open-ball or P1 estimate, arbitrary-data continuation, blowup exclusion, or a continuum-optimal
endpoint. In particular, it proves no global regularity theorem. It proves no Clay Millennium problem solution.
