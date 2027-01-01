# B142 restart accumulation and basin boundary design

Date: 2026-08-29
Status: implementation contract before frozen output

## 1. Dependency locks

The B142 certificate nests strict B141. Tests lock the B141 proof, review,
implementation, and test, plus the B95 proof and test that define the global
basin gate.

## 2. Selected-mode ledger

The ledger reconstructs the exact launch coefficient at
`k=(6591,2197,0)` from nested B137 data. It stores the B140 heat exponent,
coarse but strict higher-tree and correction bounds, mode weight, and selected
lower bound. It then transports that lower bound across B141, retaining the
heat loss, output derivative, complete path norm, and nonlinear Duhamel upper.

An 18-line canonical `field=num/den` payload freezes every load-bearing
selected-mode scalar and is checked against an independent digest.

## 3. Adaptive scalar ledger

The adaptive no-go stores the positive derivative-polynomial coefficients,
fixed-ball ratio ceiling `4/3`, `e<87/32`, telescoping multiplier `87/768`,
B141 initial norm cap, finite total restart-time upper, and corresponding
finite horizon supremum. It also stores the arbitrary-ball `e` coefficient
`1/16`, rational multiplier `87/512`, and its finite horizon. The proof owns
the universal two-regime quantifier over every scalar ball factor; the
executable owns its exact algebraic certificate.

## 4. Fail-closed tests

Tests first fail because the production module is absent. After implementation
they must verify every selected-mode fraction and digest, both strict
`R>23` exclusions, the adaptive telescoping cap, strict frozen JSON
round-trip, source locks, and rejection of forged mode, heat, tree,
correction, restart, nonlinear, threshold, or telescoping data.

Three independent exact-byte GO reviews are required before B142 is sealed.
