# B140 sharper correction horizon certificate design

Date: 2026-08-29
Status: implementation contract before frozen output

## 1. Dependency locks

The B140 certificate nests the strict B139 certificate and freezes its
mathematical digest. Tests lock the B139 proof, three-review record,
implementation, and focused test bytes. All new arithmetic reconstructs from
the nested sealed B138 tree data, not from rounded B139 output.

## 2. New tree and source ledger

The ledger stores the exact `11/10` rescaling, B139 and B92--B93 comparison
margins, recomputed term-21 remainder, all total and grade-resolved
coefficients, all six ordered exterior pairs, and canonical component digests.
Every grade receives the complete unresolved remainder. Acceptance requires

```text
q_tree<23/50,
center<2231500,
(C_2,C_1,C_0)<(3/4,13/6,2231204),
source<61/8<8.
```

## 3. Fractional exponential proof

The certificate reconstructs

```text
q_V^2=(44/19) Cbar^2 T<203/16,
x=203/16-12=11/16,
exp(x)<2361/1184<2,
exp(q_V^2)<2(87/32)^12.
```

The `2361/1184` value is derived from the quadratic term and a geometric tail
whose ratio is `11/48`; it is not an unexplained decimal oracle.

## 4. Nonlinear radius

Freeze source cap `8`, inverse ceiling `117/800`, and radius `3/2`. The model
reconstructs sharper exact self-map, contraction, and discriminant values from
the stored inverse upper, while the proof records the transparent simplified
margins.

## 5. Fail-closed tests

Tests first fail because the production module is absent. After implementation
they must prove:

- exact extension beyond both B139 and B92--B93;
- new denominator and exact homogeneity digests;
- fivefold grade remainder assignment and six ordered source pairs;
- all grade, source, exponent, inverse, and radius gates;
- frozen strict JSON round-trip;
- rejection of forged scale, remainder, grades, source cap, fractional
  exponential cap, inverse, radius, and prior endpoint; and
- current B139 source locks with no temporary-path dependency.

A written theorem and three independent exact-byte GO reviews are required
before B140 is called certified.
