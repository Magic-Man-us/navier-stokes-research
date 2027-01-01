# B143 resonance-boundary certificate design

Date: 2026-08-30
Status: implementation contract before frozen output

## 1. Inputs and exact arithmetic

The production builder accepts the exact B56 launch field. Tests reconstruct
that field independently and lock the current B122 proof/test plus the exact
Fourier algebra used for the cross-check. All modes, Gaussian coefficients,
Leray projections, rates, and mismatch values are evaluated with integers and
`Fraction`.

## 2. Canonical unordered rows

For each launch pair `p<=q`, the builder aggregates both ordered projected
interactions before deciding whether the row is zero. Its canonical payload
stores

```text
p|q|p+q|lambda_p|lambda_q|mu|delta|three Gaussian coefficients\n
```

with reduced numerator/denominator pairs. Separate ledgers freeze the planar
rows, full-datum rows, resonant subset, and nonresonant subset. The certificate
must prove that the full nonresonant payload equals the planar payload and that
the resonant aggregate equals `DN(P0)S0` grade by grade.

The source-jet ledger uses a different typed convention: shear mode first and
generated `DN(P0)S0` mode second, without lexicographic reordering. Each row
contains both ordered advective terms, so it reconstructs `DN(S0)DN(P0)S0`
with no extra factor.

## 3. Sharp Gamma theorem and source-jet falsifier

The certificate stores the orthogonal Gamma basis, norm square 2197, allowed
B122 grades, the symbolic mismatch coefficients, and the sharp structural
mismatch-two witness. A second ledger reconstructs the actual first source
jet from `S0` and `DN(P0)S0`, freezes its 640 nonzero rows, mismatch histogram,
360-mode aggregate, and an actual mismatch-two coefficient.

The validator must reject any nonzero mismatch below two, any resonant
B122-grade pair, or any claim that the launch-only gap survives the source
jet.

## 4. Parabolic-kernel and normal-form identities

The proof owns the elementary confluent divided-difference formula and its
uniform bounds. The executable owns exact rate and horizon comparisons for
the sharp witness and records the algebraic coefficients in

```text
(partial_t-Delta)N(b,b)
 =Q(b,b)+N(DN(p)b,b)+N(b,DN(p)b).
```

The signs are fail-closed. The certificate explicitly records that the two
cubic terms remain unbounded and that no interval normal-form estimate has
been proved.

The successor endpoint gate must evaluate the signed affine remainder
`v(T4)-a_B106(T4)+h(T4)` before taking the `A`, `D`, and `R` functionals. A
small correction around an arbitrary center is not itself a small B106
remainder.

## 5. TDD and truth boundary

The focused test is written before the production module and must initially
fail at import. After implementation it checks every exact count, digest,
field equality, mismatch histogram, witness coefficient, strict Pydantic JSON
round-trip, and forgery rejection. It also locks the proof's theorem scope and
nonclaims.

B143 may classify the uniform-gap route and authorize a signed finite-core
plus analytic-tail successor. It may not assert a validated trajectory,
correction radius, endpoint box, B95 entry, global continuation, arbitrary-data
regularity, or a Navier--Stokes/Clay solution.
