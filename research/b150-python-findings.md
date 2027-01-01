# B150 implementation findings

Date: 2026-08-30
Status: implementation and complete focused verification finished

## Structural findings

- The degree-by-degree explosion is caused by retaining only the `+e`
  right-comb path. The complete `+/-e` chain is a nearest-neighbor operator
  with identical `-i lambda` signs and is skew-Hermitian.
- Fourier transform in the chain index converts every normal-form degree into
  one scalar heat equation on a circle with a purely imaginary potential.
  Its homogeneous norm contracts for arbitrary prescribed low-mode history.
- The bivariate indices `(p,q)` are essential. The one-sided coefficients can
  have an enormous independent-mode dual norm, while the complete bivariate
  adjoint remains the dual of a contraction.
- The first monotone Fock coefficients reproduce B148's `g` and B149's `h`
  exactly. This links the new object to the sealed evidence chain.
- Factorial total-degree decay gives an entire functional and owns the full
  coefficientwise Leray--Hopf defect identity, but the crude absolute bound is
  as large as `exp(849)` and has no quantitative value.
- Exact optimization disproves an all-finite-degree extrapolation of the old
  witness: its upper bound crosses below the B146 budget at degree 1143 and
  decreases thereafter.

## Remaining gate

The complete unknown is now the signed integral of

```text
D_xV[F_e]+D_cV[R].
```

The most efficient next action is a finite exact residual witness search. A
large adverse rational witness would reject the Fock ansatz cheaply. If none
appears, the next theorem must exploit the contractive ladder propagator to
bound the off-ladder residual without reverting to the useless absolute Fock
majorant.
