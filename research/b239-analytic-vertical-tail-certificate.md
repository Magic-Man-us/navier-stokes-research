# B239 analytic vertical-tail certificate

## Decision

B239 closes the omitted-frequency part of the B238 vertical-grid question for
the exact infinite B234 heat profile:

```text
support rectangle       |n| <= 13, |m| <= 128
signed retained grid    -4096 <= s <= 4095
first positive shift    3968
first negative shift    3969
normalized tail upper   5773 / 10^156
headline theorem cap    1 / 10^152
arithmetic              exact fractions only
```

The result holds for every nonzero vector in the support rectangle, so it
does not depend on accepting any B238 candidate coefficient as numerically
exact. The B238 report SHA-256 is frozen only to identify the configuration
whose vertical-grid boundary is being analyzed.

## Why this route was selected

The initial design considered directed Taylor enclosures for every
exponential and hyperbolic function. That machinery was unnecessary. The
profile is so far from the grid boundary that very coarse elementary bounds
still leave more than 148 orders of magnitude between the analytic tail and
the observed B238 residual.

The certificate uses:

- `M_t > 1/250` from `e^-x > 1-x` and `e^-x < 1/(1+x)`;
- `Q_rho < 1/4` from a ten-term exact rational prefix, an integral tail, and
  `e^(1/4)<4/3`;
- `F_rho < 31/10` from a geometric majorant for `cosh`;
- `C_rho < 20`, then `cosh(C_rho)<3^20`;
- `e^-1/10 < 10/11`, followed by exact rational geometric moments.

This makes the proof short enough to inspect by hand and eliminates all
rounding-library trust from the tail comparison.

## Operator distinction

Three objects must not be merged:

1. `L_infinity`, built from B234's infinite heat series and analytic phase;
2. `L_96`, built from the exact 96-term heat series and its analytic phase;
3. the B234--B238 binary64 sampled/circulant DFT operator.

B239 certifies the outside-grid action of `L_infinity`. The distinction is
real, not bookkeeping: the `Q2` harmonic at vertical frequency 97 is nonzero
for `L_infinity` and zero for `L_96`, while sampled DFT coefficients for `Q1`
and `Q3` also include aliasing and binary64 rounding. No B239 statement adds
the new tail cap to the B238 reported finite residual.

## Exact reconstruction

The certificate recomputes the two asymmetric geometric moments and the final
normalized bound as exact `Fraction` values. Because those fractions have
thousands of decimal digits, the artifact freezes their canonical
`numerator/denominator` SHA-256 values:

```text
S0  9ce6229ba3cd4b623d432cd9aa1dc62765da96dbd91c945e6b00f176c958c1dc
S1  0067bad51ee1e0295321917f6a6bb336a70a71b10283d872bb5d555783445c37
B   da3d00d7574905a994bccc2b32af4cc214b1fbae0e3dacc4cf162724401ecd55
```

The Pydantic validators reconstruct all three digests and then perform exact
integer comparisons against both displayed caps. Tests also freeze the B238
source artifact, reject co-tampered source/tail digests, verify the asymmetric
endpoints, and check the geometric moment identities independently.

## Consequence for the search

Increasing only the vertical FFT grid is no longer the most informative next
move for this profile. The analytic tail outside the existing grid is
certifiably negligible. The next proof gate is to enclose the resolved
analytic coefficients and the sampled-to-analytic operator difference on the
retained grid. In parallel, the next reconnaissance gate remains the B238
recommendation: increase the horizontal cutoff at fixed `Nz=128` and look for
a genuinely cofinal joint path.

## Scope boundary

B239 proves no full residual enclosure and no limiting sequence. It proves no
adjoint kernel, source incompatibility, stationary root, trajectory control,
global regularity, or Clay result. The result is new only within this research
program; no literature novelty claim is made.
