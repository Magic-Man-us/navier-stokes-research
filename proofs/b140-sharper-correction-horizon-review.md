# B140 sharper correction horizon review

Date: 2026-08-29
Verdict: GO from exact-replay, functional, and hostile reviewers

## 1. Reviewed bytes

All reviewers examined identical files:

```text
33bb3ffa7024dc3a989446c2a6a69ea8307469115dd76d49c7c341ca7a89a74d  proof
a317e4300a892ef4ed4aef937835ce99198a277c0d1bd0a0fe1b4e8db8f9f35b  implementation
3365f4f21e982a42a3158eba508beeb47d9f54805f678909ce004c451fcf74d7  test
```

The hashed ledger is 312,979 bytes with mathematical digest

```text
f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed.
```

The enclosing certificate JSON is 313,079 bytes. No reviewer edited the
repository.

## 2. Exact replay

Without importing B140, the exact reviewer rebuilt all 20 ungraded and all 100
retained-grade Laurent coefficients directly at `T=1.10*10^-12`. They matched
the exact `(11/10)^(n-1)` rescaling coefficientwise. The replay independently
recomputed the term-21 tail, charged it to all five grades, recovered the six
ordered exterior pairs, and matched all component digests:

```text
04999e416e0bfec3531d3b4cb7bee092bf1a1dc92bf4e18bb57714e95c1fb2a6  tail
b70cde0bf503f3b99a5a176423a31bcf0bfa36868744e3de50fc75f1e0906b72  coefficients
15168de7acceb3395ff2443038472e547a93b802908d032af1a6faa97ee00c0d  center
df710aa4ff5859155c958fe9ad3f2d08bb437b7c0b5794451fdce6fee24eddd2  grade coefficients
9bc23d4fc9ae577b71659d1adb3dab21ab6c5092408b61cb9d7f2062bafa8c38  grade ledger
255d612b29eeefb14d5398bc4e6e7bb865b89022ff0b276a4cd9ebff39fcf995  exterior pairs
6eb5a186b63ef7447aab8fbf88a97ccbb2d121e345fa0a52ae508fdf124fa21c  source
```

Manual JSON reconstruction produced exactly the same 312,979 bytes and
mathematical digest as the implementation.

The reviewer also matched the new Volterra square, fractional exponential
cap, right inverse, self-map, contraction, and discriminant fractions. The
simple proof margins are

```text
203/16-q_V^2:       502351/190000000,
2-2361/1184:        7/1184,
self-map:           3/3200,
contraction:        449/800,
discriminant:       6311/20000.
```

## 3. Functional review

The functional reviewer found no theorem-level or implementation mismatch.
It confirmed:

- the new tree ratio re-runs the B137 M-test and absolute quadratic
  double-series argument on the enlarged slab;
- B125 uniqueness identifies the summed series with the same exact global
  projected center;
- every exterior grade receives the complete new remainder, and the six
  ordered pairs give the claimed source bound;
- the exponential tail comparison is strict because the first tail ratio is
  `11/48` and all later ratios are smaller;
- `203/16=12+11/16` has no missing exponential factor;
- B138's complete operator-norm-convergent causal Volterra series remains the
  relevant inverse;
- the source signs cancel and symmetric polarization recovers the full mild
  equation;
- restarted short-Volterra estimates extend uniqueness beyond the contraction
  ball to every `C([0,T];W)` mild solution; and
- the smaller-weight analytic-semigroup bootstrap gives analyticity and
  classical smoothness.

The proof correctly calls the result direct-from-zero and does not promote it
to a restart theorem. Its detailed inverse construction is inherited through
explicit byte-locked B139/B138 dependencies rather than repeated in full.

## 4. Hostile review

The hostile reviewer reported no high-, medium-, or low-severity finding. All
nine planned mutation families were rejected:

1. `s^n` instead of `s^(n-1)`;
2. stale or rescaled B139 remainder;
3. missing grade remainder;
4. unordered exterior pairs;
5. wrong Volterra square;
6. wrong fractional exponent split;
7. unproved smaller inverse;
8. source-cap or radius mismatch; and
9. forged prior horizon.

For example, incorrectly rescaling B139's remainder gives
`0.0059818037534372231`, strictly below the correct B140 value, while
truncating the fractional exponential tail gives the invalid lower value
`985/512`. Both variants fail the frozen oracles.

## 5. Verification and boundary

Root and reviewer verification established:

```text
B140 focused tests:                         4 passed
B125/B133/B134/B137/B138/B139/B140 chain:  57 passed
Ruff:                                       passed
Ruff formatting on owned Python paths:     passed
strict mypy on owned Python paths:          passed
```

The adjacent root run completed in 28.08 seconds with 366,704 KiB maximum RSS
and zero swap. B140 certifies the exact B56 full solution through
`1.10*10^-12`. It is not an endpoint restart theorem, indefinite continuation,
arbitrary-data regularity theorem, blowup exclusion, or Clay Millennium
solution.
