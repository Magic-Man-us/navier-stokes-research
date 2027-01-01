# B139 extended correction horizon review

Date: 2026-08-29
Verdict: GO from exact-replay, functional, and hostile reviewers

## 1. Reviewed bytes

All three reviewers examined the same files:

```text
4970de279dbd2f9df8c4ffe16d89a9ecfff7bd13f677df1e938884e4af1f9c47  proof
d8dfd3705c2cbff09d8ca720d2d7c1a862508350e618655e2263ad206251112f  implementation
8139cdfb69d3bdfcfae39352b95d528afcde0218043c1108049f069f443a2571  test
```

The frozen mathematical payload is 214,425 bytes and has digest

```text
d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3.
```

No reviewer edited the repository.

## 2. Independent exact replay

The exact reviewer rebuilt the Laurent tree directly at the new endpoint,
without importing B139. All 20 ungraded and all 100 retained-grade
coefficients matched coefficientwise with the exact `s^(n-1)` rescaling. The
replay independently recovered

```text
x_T=256170843891/1562500000000,
q_T=22286863418517/50000000000000,
1-q_T=27713136581483/50000000000000>0.
```

It recomputed the unresolved tail using the new denominator, charged the
complete remainder to every retained grade, recovered all six ordered exterior
pairs, and matched every frozen digest. Manual JSON reconstruction from sealed
B138 data produced the same 214,425 bytes and mathematical digest as the B139
builder.

The exact strict margins include

```text
horizon extension:         353/9600000000000000,
source-cap margin:         22741/12500000,
Volterra-square margin:    74237/1187500,
self-map proof margin:     15/128,
contraction proof margin:  11/16,
discriminant proof margin: 1/32.
```

The direct replay also ran hostile variants with `s^n`, the old tail
denominator, a single grade-remainder charge, and unordered exterior pairs.
Every mutation diverged from the frozen oracle.

## 3. Functional review

The functional reviewer found no theorem-level gap. In particular:

- Laurent coefficient extraction has exact time degree `n-1`, including the
  grade-resolved coefficients.
- The strict new Cayley ratio gives a uniform M-test on the enlarged slab.
  Absolute convergence of the quadratic double series and termwise Duhamel
  integration recover the projected mild equation, and B125 uniqueness
  identifies it with exact `c2`.
- B138's ordered weakly singular Volterra construction remains valid with the
  new endpoint and center cap. It supplies the complete causal
  infinite-dimensional operator, not a finite-core surrogate.
- The correction sign, invariant ball, contraction, gluing, and symmetry
  closures are correct.
- Restarted short-Volterra uniqueness extends beyond the `5/4` fixed-point
  ball to all `C([0,T];W)` mild solutions.
- Fixed exponential weights and the parabolic bootstrap justify spatial
  analyticity and classical smoothness.
- Classical uniqueness correctly identifies the B139 branch with B92--B93 on
  the common interval.

The reviewer noted one nonblocking presentation choice: B139 cites the
byte-locked B138 source-sign, gluing, uniqueness, and bootstrap arguments
instead of reproducing them. The dependency is explicit, locked by the test,
and mathematically sound.

## 4. Hostile review

The hostile reviewer reported no high-, medium-, or low-severity finding. It
independently reconstructed every coefficient, remainder, grade, ordered
source pair, and rational radius gate. It specifically rejected the following
failure modes:

- reusing the old unresolved-tail denominator;
- using `s^n` instead of `s^(n-1)`;
- omitting the unresolved remainder from exterior grades;
- treating the ordered source pairs as unordered;
- substituting a smaller inverse cap without proof; and
- forging the previous B92--B93 endpoint.

It also confirmed that only the positive majorants are rescaled, the B138
Volterra cancellation is unchanged, the source sign is correct, uniqueness is
stated in the right space, and the continuation and non-Clay scope are honest.

## 5. Verification

Reviewer and root runs jointly established:

```text
B139 focused tests:                         4 passed
B125/B133/B134/B137/B138/B139 adjacency:   53 passed
Ruff:                                       passed
Ruff formatting on owned Python paths:     passed
strict mypy on owned Python paths:          passed
```

The adjacent root run completed in 23.20 seconds with 364,064 KiB maximum RSS
and zero swap. B139 therefore certifies the fixed B56 solution through
`T=27/(25*10^12)`, strictly later than the prior explicit endpoint. It proves
no reusable continuation step, indefinite continuation, arbitrary-data
regularity, blowup exclusion, or Clay Millennium solution.
