# B150 Fock-ladder hostile review

Date: 2026-08-30
Status: mathematical, certificate, and transitive source review GO

## Reviewed claim

B150 isolates the complete `+/-e` interaction on the target horizontal fiber,
proves that its chain-index generating evolution is heat plus a skew potential,
and sums every finite normal-form degree into an entire bivariate Fock
functional. The full solution enters only through one exact off-ladder defect.

The review does not authorize a favorable bound on that defect, a target
endpoint improvement, or any regularity conclusion.

## Exact sign and orientation audit

For every integer `d`, both symmetrized interactions

```text
(e,a) with (r_(d+1),b),
(-e,a) with (r_(d-1),b)
```

equal `-i lambda b`. With `b=(1690,338,0)`, the vector is

```text
(-5019881360 i,-1003976272 i,0).
```

An early design report displayed those coordinates shifted by one component.
The implementation and final proof use the correct orientation. Both scalar
chain signs, the complete two-order normalization, and the absence of an
extra Hermitian factor were independently replayed.

## Bidirectional cancellation

The exact projected chain is

```text
c_d'=-(lambda+d^2)c_d
     -i lambda[x c_(d+1)+conj(x)c_(d-1)]
     +R_d.
```

The off-diagonal operator is skew-Hermitian. The Fourier transform in `d`
therefore has the exact homogeneous identity

```text
0.5 d||C||2^2+||C_theta||2^2+lambda||C||2^2=0.
```

This analytic identity is the proof. Numerical reconnaissance supplied a
useful independent stress test: a 1024-mode chain with physical low history
had full forward/adjoint norms about `0.29773`, below the exact heat ceiling
`exp(-lambda T4)=0.304788...`. Completing the backtracking paths reduced the
one-sided dual norm by about `4.2e128`. The numerical values are corroboration,
not a premise of the theorem.

## Fock coefficient audit

Independent substitution confirmed the bivariate rate

```text
lambda+(p-q)^2+p+q,
```

the two predecessor sources, phase `i(-i)^(p+q)`, chain coordinate `c_(p-q)`,
and terminal value `-1690 Im c_0`. The monotone partial-fraction formula
recovers the B148 and B149 coefficients exactly.

The total-degree bound

```text
sum_(p+q=m)f_pq
<=exp(-lambda s)[2(1-exp(-s))]^m/m!
```

proves the series and all low-coordinate derivatives are entire. Together
with

```text
2lambda[|x|^2+sum_d|c_d|^2]<=E,
```

the fixed-output bounds own the triangular finite-cylinder passage to the
full defect identity.

## Correction to the finite-degree extrapolation

The low-degree obstruction costs cannot be extrapolated to every degree. An
exact upper bound for the complete two-mode witness class satisfies

```text
U_1142^2>X_*^2,
U_1143^2<X_*^2,
```

and decreases thereafter. The first inequality is inconclusive because `U`
is an upper bound. The second proves that this witness cannot consume the
B146 budget from degree 1143 onward. It does not prove a high-degree ansatz
succeeds.

## Residual boundary

The exhaustive residual includes all other convolution pairs, complementary
polarizations, and off-ladder modes. Exact coefficient bounds make

```text
dV/dt=D_xV[F_e]+D_cV[R]
```

well-defined for Leray--Hopf energy solutions, but no favorable sign or
integral below `X_*` has been proved. This is the sole active B150 theorem
gate.

The independently reconstructed mathematical digest is

```text
94da4415d6e633eefc0dc5815ab670ac960ea53379b09e83d990f77a01621ecf.
```

The complete predecessor-backed mathematical, mutation, and populated
38-file source-lock replay passed all nine tests in 439.45 seconds. After this
final review note was frozen, the source-lock gate was rerun separately.

Verdict: GO for the narrow B150 structural theorem. NO-GO for residual,
endpoint, continuation, global, arbitrary-data, or Clay promotion until the
off-ladder defect is controlled.
