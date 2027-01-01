# B237 Python findings

## Inherited evidence

B236 preserves one highly coherent odd low direction through `Ny=13`. Its
total residual decreases, but the vertical collar remains near `4e-5` while
the horizontal exterior falls. The next possible confounder is whether the
4096-point FFT omitted numerically relevant vertical action.

## Pre-run findings

1. The finite candidate uses only `|m|<=64`, but multiplication by the entire
   heat profile produces infinitely many output frequencies. A sampled FFT
   evaluates only one finite census.
2. Doubling the sampling grid adds a precisely identifiable asymmetric signed
   frequency set. Measuring its residual directly is stronger than comparing
   only aggregate totals.
3. B234's Gaussian profile and negligible B236 Nyquist-edge fractions predict
   stability, but that prediction is not substituted for a run.
4. Grid stability cannot bound frequencies outside the 8192 census. It only
   determines whether an analytic Gaussian-tail enclosure is the next honest
   step.
5. B235's strict 4096 experiment model and B237's 8192 action requirements are
   separate contracts. A structural residual-kernel interface preserves both.

## Stop/go rule

The thresholds in `research/b237-python-design.md` were frozen before the
canonical output existed. Any failed parity, overlap, residual-change, or
new-band threshold parks the current Galerkin sequence. A complete pass allows
only a separated `Nz` replay followed by an outward analytic-tail design; it
does not promote the finite observations into a kernel theorem.

## Canonical run

B237 passes every predeclared sampling-stability threshold. The 4096-to-8192
relative changes are:

| `Ny` | total residual | vertical residual | low overlap | high overlap |
|---:|---:|---:|---:|---:|
| 9 | `3.6613e-13` | `4.1841e-12` | `1.0000000000000000` | `0.9999999999999989` |
| 11 | `1.2389e-13` | `1.9188e-12` | `1.0000000000000000` | `0.9999999999999998` |
| 13 | `5.2502e-14` | `9.7272e-13` | `1.0000000000000000` | `1.0000000000000000` |

The actual 8192 totals are

```text
2.1291133887821226e-4,
1.7962486693281595e-4,
1.5591218773362072e-4.
```

The exact signed set difference adds 4,096 frequencies:

```text
-4096,...,-2049 and 2048,...,4095.
```

Its normalized residuals are `1.7533e-16`, `1.5177e-16`, and `1.3590e-16`.
These account for only `6.78e-25`, `7.14e-25`, and `7.60e-25` of total
residual energy. The 8192 Nyquist-edge fractions remain below `1.9e-26`.

On `|j|<=128`, the sampled profile coefficient arrays for shifts one through
three agree relatively within `6.3e-16`. Cross-operator norms are identical in
binary64; graph norms and B233 defect proxies change by at most `2.93e-13`.
Finite singular values are the most sensitive diagnostic, changing by at most
`5.50e-12`, more than three orders below `1e-8`; this diagnostic was recorded
but was not part of the frozen pass rule.

The persisted payload digest is
`d7456083cd5d80c06d0125da78d27cba1449e809bb94513778d7182046e071cd`.

## Decision

The B236 trend is not a 4096-grid sampling artifact at the tested cutoffs.
The next falsifiable gate is a separated vertical-cutoff sweep at `Ny=13` on
grid 8192. It must determine whether the `4.73e-5` vertical collar decreases
as `Nz` grows. Only after that behavior is known is an outward analytic
Gaussian-tail enclosure worth constructing.

This decision does not bound frequencies beyond the 8192 census, prove an
infinite cutoff limit, or decide an adjoint kernel.

## Post-change scan

The final Python scan parsed 379 files and 9,262 functions. It reports the
unchanged 844 pre-existing findings: 843 incomplete-annotation review sites
and one broad exception, with zero B237 findings.

The final Pydantic scan parsed 379 files, 1,953 models, 16,489 fields, and
2,567 boundary calls with zero parse errors. Its 198 findings remain the same
pre-existing categories: 176 `model_construct` calls, 21 required nullable
fields, and one in-function `TypeAdapter`. None is in B237.
