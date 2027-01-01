# B73: parameterized coercivity extends the two-cutoff window

## Statement

For the exact datum, scale, Taylor center, two cutoff charts, and source locks sealed by B72, the
fixed-datum local theorem extends from

```text
[2e-9,1.1230101277635185e-5]
```

to the gap-free common window

```text
[2e-9,1.2278119742045931e-5].                              (1)
```

The new input is a one-parameter coercivity inequality. B70 used the special parameter value that
splits `sqrt(Y^2+Z^2)` with equal normalization. That choice is valid but not forced. A different
rational parameter enlarges the positive-dissipation cap while changing the cubic Riccati
coefficient by a controlled exact factor.

B73 recomputes the low-root radius, every radius-dependent primitive transfer, 128 exact interval
slabs, both cutoff charts, and all 32 `H_gamma` corners per chart and slab. At the adjacent `1e-21`
grid point the new Riccati polynomial is negative at its vertex but positive at its
positive-dissipation radius cap. Diagnostics are not evaluated there.

## Sealed source

The executable locks the exact B72 proof and test bytes:

```text
proofs/b72-rational-shell-radius-window.md
SHA-256 512ffe8f5a9c300565b0b9d732d8c31b1b34fb9a174eb75863d1eb2a93ed52c5

tests/test_b72_rational_shell_radius_window.py
SHA-256 948c2d3368d0b657ba52971f85d295bd9bb08285d181cb806c7539a6631510c0.
```

B72 locks B71 and supplies the rational full-lattice nonlinear constant

```text
C_N^*=32,954,415/8.                                       (2)
```

The B73 deferred test invokes B72's deferred B71-to-B70 transitive source check as well as the B72
certificate itself.

## Parameterized coercivity lemma

Let `lambda>=1`, put

```text
beta=1/(2lambda),
alpha=(lambda+lambda^-1)/2=beta+1/(4beta).                 (3)
```

For `Y>0`, set `x=Z/Y`. Both sides of the following comparison are nonnegative, and direct squaring
gives

```text
[alpha+x^2/(2lambda)]^2-(1+x^2)
 =(x^2-(lambda^2-1))^2/(4lambda^2)>=0.                    (4)
```

Consequently

```text
sqrt(Y^2+Z^2) <=alpha Y+beta Z^2/Y.                       (5)
```

The executable does not sample (4). It expands both sides as quadratic polynomials in `x^2` and
checks equality of all three rational coefficients.

B73 freezes the simple rational choice

```text
lambda=100/61,
beta=61/200,
alpha=13,721/12,200.                                      (6)
```

This parameter is not asserted to be optimal. It was selected because it leaves a useful terminal
stretching margin while keeping the adjacent failure on the scalar radius cap.

## Parameterized low-root closure

B70's pre-absorption error inequality, with B72's sharper nonlinear constant, is

```text
(1/2)(Y^2)' +Z^2
 <=mu(s)Y^2+C_N^*Y^2sqrt(Y^2+Z^2)+d(s)Y.                  (7)
```

Using (5) gives the exact parameterized form

```text
(1/2)(Y^2)' +(1-C_N^* beta Y)Z^2
 <=mu(s)Y^2+C_N^* alpha Y^3+d(s)Y.                        (8)
```

Retain B70's exact `I_mu(H)` and `F(H)`, and define

```text
p_(H,beta)(R)=F(H)-[1-I_mu(H)]R+C_N^* alpha H R^2.        (9)
```

For every accepted right endpoint, 256 exact rational bisections select an upper bracket for the
smaller root and check

```text
p_(H,beta)(R)<0,
R<1/(C_N^* beta),
1-C_N^* beta R>0.                                         (10)
```

If a first exit from `Y<R` occurred by time `H`, integrating (8) before that exit would imply
`p_(H,beta)(R)>=0`, contradicting (10). For the division-free passage, B70's
`Y_epsilon=(Y^2+epsilon^2)^(1/2)-epsilon` regularization applies to (5) with the same fixed positive
`beta`; the extra term again tends uniformly to zero. Strictness in (10) supplies the positive
dissipation needed for the unchanged Galerkin compactness and lower-semicontinuity argument. No
Wiener norm is assigned to the solution tail.

At the terminal horizon in (1), approximate displays of the exact ledger are

```text
R=7.959330546975664558e-7,
1-C_N^* beta R=2.669652298555508785e-16,
p_(H,beta)(1/(C_N^*beta))=-1.348281640737962439e-22.       (11)
```

The decisions use the stored fractions, not the decimals in (11). The complete radius-ledger
digest is `ab4bedd2000259ea7adb91cc7407f59e9e37f49043ee47a96aa7cfe20ccacc49`.

## Recomputed transfers

The parameterized radius differs from both B71 and B72, so B73 reconstructs all five state-tail
errors. The energy, enstrophy, and palinstrophy boxes use the new physical tail `L_cR`. The
stretching box rebuilds the affine, quadratic, cubic, analytic-quartic, mixed-Hilbert, two-tail, and
three-tail terms at `R`.

The flux box retains B71's exact quadratic covector and the conservative integer
`C_lat=1,647,721`:

```text
R2=6A0 Z_ge3 R+3(Z^2-z1^2)R+3(A0+Z)R^2+R^3,
epsilon_F=L_c^3(KF0+b KF1+b^2 KF2)R+L_c^4 C_lat R2.       (12)
```

At the endpoint, the high- and low-cutoff flux transfers are approximately
`4.9259409232493676e15` and `4.9262403153451486e15`. Their exact improvements over the pre-B71
boxes are approximately `8.7572647820500878e17` and `8.7572647820436643e17`. The B72 rational
shell constant is used only in the nonlinear energy coefficient; (12) deliberately retains the
older safe transfer constant.

## Gap-free 128-slab schedule

The extension width is exactly

```text
1,048,018,464,410,746/10^21.                              (13)
```

Let `a` and `b` be the endpoint grid ticks in (13). The 129 frozen boundary ticks are generated by

```text
t_i=a+floor((b-a)i/128),             0<=i<=128.            (14)
```

Thus adjacent slabs `[t_i/10^21,t_(i+1)/10^21]` are nonempty, exactly joined, and cover the full
extension without a floating-point partition. On every slab and in both charts, the executable
evaluates the center polynomials over the whole interval, adds the high-order and recomputed tail
boxes, and checks

```text
X_->0, P_->0, T_->0, G_->0, H_gamma_->0, P2_->0,
D_-=2E_-P_--X_+^2>0, F_q+<0.                              (15)
```

All 32 `H_gamma` corners are positive. On the final slab, decimal renderings of the exact lower
margins are:

| chart | `X` | `P` | `T` | `G` | `H_gamma` | `P2` | `D` | `-F_q+` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| high | `4.1523e19` | `2.9962e27` | `2.0316e17` | `2.6686e36` | `7.9959e63` | `9.8310e27` | `5.3450e38` | `6.4267e16` |
| low | `4.1523e19` | `2.9962e27` | `2.0316e17` | `5.6863e36` | `1.7037e64` | `2.1057e26` | `4.2822e38` | `1.3694e17` |

The exact schedule margin and corner digests are

```text
d89433b6c5ba0fd542593016d4c6c23e44d60f40c4183b6a90e6e6e9484d8303
11ea81f5a81c38a828c84aa1549aec2b67ae92fc5655eb6409810b94ec715051.
```

Together with the sealed B72 common window, (13)-(15) prove the gap-free union (1). The B71
sign-cone prerequisites remain conditions on the B71/B72/B73 extension; B73 makes no retrospective
claim that earlier slabs required them.

## Exact adjacent failure

At

```text
H_next=0.000012278119742045932,                            (16)
```

the integrated mixing remains below one. The positive-dissipation cap is approximately
`7.959330546975666682e-7`, and the convex vertex is approximately `5.578275203137757092e-3`.
Exact arithmetic gives

```text
p_(H_next,beta)(vertex)<0,
p_(H_next,beta)(1/(C_N^*beta))>0,
SHA-256(p_(H_next,beta)(1/(C_N^*beta)))
=6c899d5a6a1fd373d3eedd52ccd05e5938bf3114427c895a3f240a5b5a91f176. (17)
```

Since the cap precedes the vertex, convexity and `p(0)>0` put the lower root above the cap. There is
no radius at (16) with both a negative first-exit polynomial and positive retained dissipation. The
executable stops there and constructs no diagnostic intervals, so (17) is neither an opposite-sign
statement nor a diagnostic failure theorem.

## Executable checks and scope

`tests/test_b73_parameterized_coercivity_window.py` source-locks B72; proves the exact square
identity coefficient by coefficient; freezes the low-root bracket; reconstructs all five transfers,
128 joined slabs, both charts, and every corner; classifies the adjacent cap; and rejects parameter,
schedule, boundary, and scope forgeries with frozen Pydantic v2 models. Its deferred test invokes
the complete B72-to-B71-to-B70 source chain.

This is a local, exact-data, fixed-parameter, two-cutoff interval theorem. It does not prove
crossing, recurrence, an open-ball or P1 estimate, arbitrary-data continuation, blowup exclusion,
parameter optimality, or a continuum-optimal endpoint. It proves no global regularity theorem. It
proves no Clay Millennium problem solution.
